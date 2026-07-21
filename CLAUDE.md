# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

Shelf Tracker automates the repetitive stages of the AI Shelf Playbook (`ai-shelf-playbook.md`) — a workflow for measuring and improving how often a store's products get recommended by ChatGPT, Perplexity, and Gemini. It's a small set of standalone Python scripts, no framework, no package structure — five files at the repo root that pass CSVs to each other.

**Status: framework only, unexecuted.** Before running for real: verify the provider API parameter names against current docs (see "Known drift points" below — they drift), install deps, set keys, and do a small `--limit 5` test batch first.

## Setup and commands

```
pip install -r requirements.txt
cp config.example.yaml config.yaml        # then fill in store/products/kingmakers
cp questions.example.csv questions.csv    # columns: id,product,flavor,question,hot20
```

Required env vars: `OPENAI_API_KEY`, `PERPLEXITY_API_KEY`, `GEMINI_API_KEY`, `ANTHROPIC_API_KEY`.

Pipeline, run in order:

```
python audit.py --scope hot20                       # weekly: Hot 20, all platforms -> results/YYYY-MM-DD_raw.csv
python audit.py --scope full --platforms chatgpt     # monthly: all 100, one platform
python audit.py --scope hot20 --limit 5              # smoke test before a real run
python score.py --latest                             # score newest raw file -> results/YYYY-MM-DD_scored.csv
python site_checks.py --all                          # robots.txt + schema.org + kingmaker presence (read-only, GET only)
python weekly_report.py                              # diff last two scored runs -> reports/YYYY-MM-DD_report.md
python weekly_report.py --notes "shipped X on Tue"   # feed shipped actions into the report narrative
./run_weekly.sh                                       # audit hot20 -> score -> report, for cron
```

There is no test suite, linter, or build step in this repo. `.github/workflows/weekly.yml` runs the same three-step pipeline on a Monday cron and commits `results/` + `reports/` back to the repo — treat it as the reference for the expected invocation order and env vars when changing script CLIs.

## Architecture

Linear CSV-in/CSV-out pipeline; each stage is a separate script and files on disk are the interface (no shared DB, no in-memory handoff between scripts):

```
questions.csv ──> audit.py ──> providers.py (OpenAI / Perplexity / Gemini APIs)
                     │
                     ▼
         results/YYYY-MM-DD_raw.csv   (answer text + cited URLs, || separated)
                     │
                     ▼
                 score.py ──> Claude API ──> results/YYYY-MM-DD_scored.csv
                     │
                     ▼
             weekly_report.py ──> reports/YYYY-MM-DD_report.md
```

- **`providers.py`** — one adapter function per platform (`ask_openai`, `ask_perplexity`, `ask_gemini`), all normalized to a single `AnswerResult` dataclass and dispatched through `ask()`. `ask()` never raises: it retries with backoff and on exhaustion returns an `AnswerResult` with `error` set, so one flaky call can't kill a 100+ call batch. This isolation is deliberate — each provider's API shape drifts independently, so a breaking change should only ever touch one function here.
- **`audit.py`** — Stage 2. Reads `questions.csv`, filters by `--scope` (`hot20` = rows with `hot20=1`, `full` = all), calls `providers.ask()` per question × platform, writes one row per call to `results/YYYY-MM-DD_raw.csv`, flushing after every row (so a killed run leaves partial, still-usable output).
- **`score.py`** — Stage 2 scoring. Sends each raw answer to Claude with a strict system prompt (`SCORER_SYSTEM`) that returns `{"result": 0|1|2, "winners": [...], "rationale": "..."}` — 2=Win (recommended by name), 1=Cameo (passing mention), 0=Miss. Appends `result`/`winners`/`rationale` columns, writes `*_scored.csv`, and prints the Shelf Score (`points / (2 × n)`) per platform.
- **`site_checks.py`** — Stage 3/4 automation, fully read-only (GET requests only, no writes). `--robots` checks `robots.txt` for `OAI-SearchBot`/`PerplexityBot`/`GPTBot` access; `--schema` looks for `schema.org` `Product` JSON-LD on product pages; `--kingmakers` greps configured high-authority URLs for brand/product terms.
- **`weekly_report.py`** — Stage 5. Loads the two most-recent `*_scored.csv` files, computes Shelf Score deltas per platform, and has Claude (`REPORTER_SYSTEM` prompt) write a markdown report (headline, score table, what moved, Cameo→Win watchlist, next week's actions). With only one scored run, it produces a baseline report instead of a diff.
- **`config.yaml`** (gitignored, copy from `config.example.yaml`) — single source of truth for store identity/aliases/products/competitors (used by `score.py` to recognize brand mentions), per-platform model pins, audit pacing (`delay_seconds`, `max_retries`), and `site_checks` targets (product URLs, kingmaker URLs). API keys are never stored here — always env vars.
- **`questions.csv`** (gitignored, copy from `questions.example.csv`) — the Stage 1 output from a one-off Claude chat (see `ai-shelf-playbook.md` Stage 1 prompt); not generated by any script in this repo.

## Known drift points (check before trusting a run)

Provider APIs shift underneath this repo; `providers.py` isolates each to one function, but the specific fields flagged inline are worth re-verifying against current docs before a real run:

- **OpenAI**: web search tool type name (`web_search` vs `web_search_preview`) and the `url_citation` annotation shape in the Responses API (`providers.py:43`).
- **Perplexity**: citation field is `citations` or `search_results` depending on model (`providers.py:75`).
- **Gemini**: `google_search` tool config and `grounding_metadata.grounding_chunks` shape in the `google-genai` SDK (`providers.py:99`) — an empty sources list from Gemini is normal, not a bug.
- **Model names** in `config.yaml` under `models:` — pin to whatever is current and cheap; nothing auto-updates these.

## Scoring semantics (load-bearing across score.py, weekly_report.py, and any new script)

- Result codes: `2` = Win (named recommendation, even if the link routes through a retailer like Amazon), `1` = Cameo (passing mention or unsingled-out retailer roundup), `0` = Miss (absent, or only the product category is suggested — brand praise without the brand name is a 0).
- Shelf Score = `points ÷ (2 × questions scored)` as a percentage, computed per platform, never pooled across platforms.
- Single-question flips between runs are treated as noise throughout (`weekly_report.py`'s system prompt explicitly instructs Claude to look for cluster-level shifts, not per-question wobble) — preserve that framing in any report/scoring logic you touch.
