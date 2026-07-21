"""Stage 5 automation: compare the two newest scored runs, have Claude write
the weekly summary, save a markdown report.

Usage:
  python weekly_report.py
  python weekly_report.py --notes "Shipped rewrite of bifold page on Tue"

Output: reports/YYYY-MM-DD_report.md
With only one scored run available, produces a baseline report instead.
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import pathlib
import sys
from collections import defaultdict

import yaml

REPORTER_SYSTEM = """You write a weekly "AI shelf" report for an online store
owner tracking how often AI assistants recommend their products.
Data notes: result 2 = Win (recommended by name), 1 = Cameo (passing mention),
0 = Miss (absent). Answers wobble between runs — single-question flips are
noise; shifts across clusters (platform, flavor, product) are signal.

Write concise markdown with sections:
1. Headline — one sentence: better, worse, or flat.
2. Shelf Score table — this week vs last, per platform.
3. What moved — cluster-level changes only, with plausible causes if the
   owner's shipped-actions notes explain them.
4. Cameo→Win watchlist — questions where the store is a Cameo and what
   separates it from the Wins there.
5. Next week — max 3 actions.
6. Flag plainly if several weeks show no movement (diagnosis likely wrong).
No filler, no praise, no hedging boilerplate."""


def load_scored(path: pathlib.Path) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        return [r for r in csv.DictReader(f) if r.get("result") not in ("", None)]


def shelf_scores(rows: list[dict]) -> dict[str, float]:
    pts, n = defaultdict(int), defaultdict(int)
    for r in rows:
        try:
            pts[r["platform"]] += int(r["result"])
            n[r["platform"]] += 1
        except ValueError:
            continue
    return {p: pts[p] / (2 * n[p]) * 100 for p in n}


def summarize_rows(rows: list[dict]) -> str:
    """Compact per-question lines to keep the Claude context small."""
    out = []
    for r in rows:
        out.append(f"q{r['question_id']}|{r['platform']}|{r.get('flavor','')}|"
                   f"{r.get('product','')}|result={r['result']}|"
                   f"winners={r.get('winners','')}")
    return "\n".join(out)


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--notes", default="none provided",
                   help="actions shipped since last run")
    p.add_argument("--config", default="config.yaml")
    args = p.parse_args()

    with open(args.config, encoding="utf-8") as f:
        cfg = yaml.safe_load(f)

    results_dir = pathlib.Path(cfg["report"].get("results_dir", "results"))
    scored = sorted(results_dir.glob("*_scored.csv"))
    if not scored:
        sys.exit("No scored runs found. Run audit.py then score.py first.")

    current = load_scored(scored[-1])
    previous = load_scored(scored[-2]) if len(scored) > 1 else []
    cur_scores = shelf_scores(current)
    prev_scores = shelf_scores(previous) if previous else {}

    score_lines = [
        f"{plat}: {cur_scores[plat]:.1f}%"
        + (f" (was {prev_scores[plat]:.1f}%)" if plat in prev_scores else " (baseline)")
        for plat in cur_scores
    ]

    prompt = (
        f"SHELF SCORES\n" + "\n".join(score_lines) + "\n\n"
        f"OWNER'S SHIPPED-ACTIONS NOTES\n{args.notes}\n\n"
        f"THIS WEEK'S ROWS\n{summarize_rows(current)}\n\n"
        + (f"LAST RUN'S ROWS\n{summarize_rows(previous)}" if previous
           else "LAST RUN: none — this is the baseline week; write a baseline "
                "report (skip the comparison sections).")
    )

    from anthropic import Anthropic
    client = Anthropic()
    msg = client.messages.create(
        model=cfg["models"]["claude_reporter"],
        max_tokens=1500,
        system=REPORTER_SYSTEM,
        messages=[{"role": "user", "content": prompt}],
    )
    report_md = msg.content[0].text

    out_dir = pathlib.Path(cfg["report"].get("output_dir", "reports"))
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"{dt.date.today().isoformat()}_report.md"
    out_path.write_text(report_md, encoding="utf-8")
    print(report_md)
    print(f"\nSaved: {out_path}")
    print("Reminder: pull chatgpt.com / perplexity.ai referral numbers from "
          "Shopify or GA4 and note conversion — that's the money column.")


if __name__ == "__main__":
    main()
