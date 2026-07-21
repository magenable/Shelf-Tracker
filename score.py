"""Score raw audit answers with Claude: Win/Cameo/Miss + winners + sources.

Usage:
  python score.py --latest          # score newest results/*_raw.csv
  python score.py --file results/2026-07-27_raw.csv

Output: same folder, *_scored.csv with added columns:
  result (2/1/0), winners, rationale
Prints the Shelf Score per platform at the end.
"""

from __future__ import annotations

import argparse
import csv
import json
import pathlib
import sys

import yaml

SCORER_SYSTEM = """You score whether a brand made "the shelf" in an AI
shopping answer. Respond ONLY with JSON:
{"result": 0|1|2, "winners": ["brand", ...], "rationale": "one sentence"}

Scoring rules:
- 2 (Win): the brand or one of its products is recommended by name as a pick.
  A recommendation linked via Amazon or another retailer still counts as 2.
- 1 (Cameo): named only in passing ("other options include..."), or included
  in a retailer roundup without being singled out.
- 0 (Miss): brand absent, or only its product category is suggested.
- "winners" = brands that received clear recommendations in this answer.
Be strict: praise of the product category without the brand name is a 0."""


def score_answer(client, model: str, brand_block: str, question: str,
                 answer: str) -> dict:
    msg = client.messages.create(
        model=model,
        max_tokens=300,
        system=SCORER_SYSTEM,
        messages=[{
            "role": "user",
            "content": (f"BRAND TO SCORE:\n{brand_block}\n\n"
                        f"SHOPPER QUESTION:\n{question}\n\n"
                        f"AI ANSWER:\n{answer[:6000]}")
        }],
    )
    text = msg.content[0].text.strip()
    # Tolerate accidental code fences around the JSON.
    if text.startswith("```"):
        text = text.strip("`").lstrip("json").strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return {"result": None, "winners": [], "rationale": f"unparseable: {text[:80]}"}


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--latest", action="store_true")
    p.add_argument("--file", default=None)
    p.add_argument("--config", default="config.yaml")
    args = p.parse_args()

    with open(args.config, encoding="utf-8") as f:
        cfg = yaml.safe_load(f)

    if args.file:
        raw_path = pathlib.Path(args.file)
    else:
        results_dir = pathlib.Path(cfg["report"].get("results_dir", "results"))
        raws = sorted(results_dir.glob("*_raw.csv"))
        if not raws:
            sys.exit("No *_raw.csv files found. Run audit.py first.")
        raw_path = raws[-1]

    store = cfg["store"]
    brand_block = (f"Brand: {store['name']} ({store['url']})\n"
                   f"Aliases: {', '.join(store.get('aliases', []))}\n"
                   f"Products: {', '.join(store.get('products', []))}\n"
                   f"Known competitors: {', '.join(cfg.get('competitors', []))}")

    from anthropic import Anthropic
    client = Anthropic()  # ANTHROPIC_API_KEY
    model = cfg["models"]["claude_scorer"]

    out_path = raw_path.with_name(raw_path.name.replace("_raw", "_scored"))
    points: dict[str, int] = {}
    counts: dict[str, int] = {}

    with open(raw_path, encoding="utf-8") as fin, \
         open(out_path, "w", newline="", encoding="utf-8") as fout:
        reader = csv.DictReader(fin)
        fieldnames = reader.fieldnames + ["result", "winners", "rationale"]
        writer = csv.DictWriter(fout, fieldnames=fieldnames)
        writer.writeheader()
        for i, row in enumerate(reader, 1):
            if row.get("error") or not row.get("answer", "").strip():
                row.update({"result": "", "winners": "", "rationale": "no answer"})
            else:
                verdict = score_answer(client, model, brand_block,
                                       row["question"], row["answer"])
                row["result"] = verdict.get("result", "")
                row["winners"] = "; ".join(verdict.get("winners", []))
                row["rationale"] = verdict.get("rationale", "")
                if isinstance(verdict.get("result"), int):
                    plat = row["platform"]
                    points[plat] = points.get(plat, 0) + verdict["result"]
                    counts[plat] = counts.get(plat, 0) + 1
            writer.writerow(row)
            print(f"[{i}] {row['platform']} q{row['question_id']}: "
                  f"{row['result']} {row['rationale'][:60]}")

    print(f"\nScored file: {out_path}\n\nShelf Score by platform:")
    for plat, n in counts.items():
        score = points[plat] / (2 * n) * 100
        print(f"  {plat:<11} {score:5.1f}%  ({n} questions)")


if __name__ == "__main__":
    main()
