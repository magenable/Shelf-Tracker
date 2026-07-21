# Shelf Tracker — the automated companion to the AI Shelf Playbook

[Read the AI Shelf Playbook](ai-shelf-playbook.md)

The manual playbook stays the front door: anyone can run it with a spreadsheet.
This framework is the back office — it automates the repetitive stages via
official APIs so the weekly loop shrinks from ~90 minutes to reading one report.

**Status: framework only. Nothing here has been executed yet.** Before first
run: verify API parameter names against current provider docs (they drift),
install dependencies, add keys, and do one small test batch (`--limit 5`).

---

## What's automated vs. what stays manual

| Playbook stage | Automated by | Stays manual |
|---|---|---|
| 1. Map the demand | — (one-off Claude chat; paste result into `questions.csv`) | Sanity pass on questions |
| 2. Audit the shelf | `audit.py` — asks all three platforms via API; `score.py` — Claude assigns Win/Cameo/Miss + extracts sources | Monthly spot-check in real consumer apps |
| 3. Trace the losses | `site_checks.py --kingmakers` (brand presence on top sources); source clustering inside `weekly_report.py` | The 3b diagnosis judgment |
| 4. Earn the slot | `site_checks.py` (robots.txt, structured data) | Plays 1–3 content approval and all outreach |
| 5. Keep score | `weekly_report.py` + scheduler — deltas, trends, Claude-written summary | Reading the report, deciding next actions |

## Architecture

```
questions.csv ─▶ audit.py ─▶ providers.py (OpenAI / Perplexity / Gemini APIs)
                    │
                    ▼
        results/YYYY-MM-DD_raw.csv  (answer text + cited URLs)
                    │
                    ▼
                score.py ─▶ Claude API ─▶ results/YYYY-MM-DD_scored.csv
                    │
                    ▼
            weekly_report.py ─▶ reports/YYYY-MM-DD_report.md
                    ▲
        (scheduler: GitHub Actions cron / server cron / Cowork scheduled task)
```

## Why APIs and not the consumer apps

- Automating the ChatGPT/Perplexity/Gemini **web UIs** violates their terms and
  breaks constantly. The **APIs** are the sanctioned path.
- API answers are not byte-identical to the consumer apps (different memory,
  sometimes different retrieval). Trends track well, and you get zero
  personalization contamination. Mitigation: once a month, hand-run 10 of the
  Hot 20 in the real apps and compare direction, not wording.

## Setup

1. `pip install -r requirements.txt`
2. Copy `config.example.yaml` → `config.yaml`, fill in brand/products/kingmakers.
3. Export keys: `OPENAI_API_KEY`, `PERPLEXITY_API_KEY`, `GEMINI_API_KEY`,
   `ANTHROPIC_API_KEY`.
4. Export your Stage 1 Question Set to `questions.csv`
   (columns: `id,product,flavor,question,hot20` — hot20 is `1` or `0`).
5. First run, small: `python audit.py --scope hot20 --platforms chatgpt --limit 5`
   then `python score.py --latest` and inspect the CSVs by eye.

## Commands

```
python audit.py --scope hot20                      # weekly: Hot 20, all platforms
python audit.py --scope full --platforms chatgpt   # monthly: all 100
python score.py --latest                           # score the newest raw file
python site_checks.py --all                        # robots.txt + schema + kingmakers
python weekly_report.py                            # compare last two scored runs → report
```

## Scheduling options

- **GitHub Actions** (included): `.github/workflows/weekly.yml` runs Mondays
  06:00 UTC, commits results + report to the repo. Put keys in repo Secrets.
- **Any server/VPS:** `crontab -e` →
  `0 6 * * 1 cd /path/shelf-tracker && ./run_weekly.sh >> cron.log 2>&1`
- **Cowork scheduled task:** point a weekly task at this folder with the
  instruction "run the weekly audit + report and summarize the report to me."

## Cost estimate (order of magnitude — verify against current pricing)

Weekly Hot-20 run: 20 questions × 3 platforms = 60 search-enabled calls, plus
60 cheap Claude scoring calls. Typically low single-digit dollars per week.
Monthly full run on one platform adds ~100 calls. The manual alternative costs
6 hours of a human.

## Known drift points (check before first run)

- OpenAI: web search tool type name (`web_search` vs `web_search_preview`) and
  citation annotation shape in the Responses API.
- Perplexity: citation field (`citations` vs `search_results`) per model.
- Gemini: `google_search` tool config and `grounding_metadata` shape in the
  `google-genai` SDK.
- Model names in `config.yaml` — pin to whatever is current and cheap.

Adapters in `providers.py` isolate each of these to one function.
