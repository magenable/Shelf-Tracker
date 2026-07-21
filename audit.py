"""Stage 2 automation: run the Question Set through the platform APIs.

Usage:
  python audit.py --scope hot20                       # weekly default
  python audit.py --scope full --platforms chatgpt    # monthly full pass
  python audit.py --scope hot20 --limit 5             # smoke test

Output: results/YYYY-MM-DD_raw.csv
  columns: date, question_id, product, flavor, question, platform,
           answer, sources (|| separated), error
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import pathlib
import sys
import time

import yaml

from providers import ask


def load_config(path: str = "config.yaml") -> dict:
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)


def load_questions(path: str, scope: str, limit: int | None) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    if scope == "hot20":
        rows = [r for r in rows if r.get("hot20", "").strip() == "1"]
    if limit:
        rows = rows[:limit]
    if not rows:
        sys.exit(f"No questions matched scope '{scope}' in {path}.")
    return rows


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--scope", choices=["hot20", "full"], default="hot20")
    p.add_argument("--platforms", default=None,
                   help="comma-separated subset, e.g. chatgpt,perplexity")
    p.add_argument("--questions", default="questions.csv")
    p.add_argument("--config", default="config.yaml")
    p.add_argument("--limit", type=int, default=None, help="smoke-test cap")
    args = p.parse_args()

    cfg = load_config(args.config)
    platforms = (args.platforms.split(",") if args.platforms
                 else cfg["audit"]["platforms"])
    questions = load_questions(args.questions, args.scope, args.limit)
    delay = float(cfg["audit"].get("delay_seconds", 2))
    retries = int(cfg["audit"].get("max_retries", 3))
    models = cfg["models"]
    model_for = {"chatgpt": models["openai"],
                 "perplexity": models["perplexity"],
                 "gemini": models["gemini"]}

    out_dir = pathlib.Path(cfg["report"].get("results_dir", "results"))
    out_dir.mkdir(parents=True, exist_ok=True)
    today = dt.date.today().isoformat()
    out_path = out_dir / f"{today}_raw.csv"

    total = len(questions) * len(platforms)
    print(f"Audit: {len(questions)} questions x {platforms} = {total} calls")

    done = 0
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["date", "question_id", "product", "flavor", "question",
                    "platform", "answer", "sources", "error"])
        for q in questions:
            for platform in platforms:
                res = ask(platform, q["id"], q["question"],
                          model_for[platform], retries, delay)
                w.writerow([today, q["id"], q.get("product", ""),
                            q.get("flavor", ""), q["question"], platform,
                            res.answer, "||".join(res.sources), res.error])
                f.flush()
                done += 1
                status = "ERR " + res.error[:60] if res.error else "ok"
                print(f"[{done}/{total}] {platform} q{q['id']}: {status}")
                time.sleep(delay)

    print(f"\nRaw results written to {out_path}")
    print("Next: python score.py --latest")


if __name__ == "__main__":
    main()
