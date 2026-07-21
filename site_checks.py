"""Play 4 + Stage 3 automation: technical plumbing and kingmaker presence.

Usage:
  python site_checks.py --robots         # bot access in robots.txt
  python site_checks.py --schema         # schema.org Product JSON-LD on pages
  python site_checks.py --kingmakers     # brand presence on top sources
  python site_checks.py --all

Read-only: only GET requests, no writes anywhere.
"""

from __future__ import annotations

import argparse
import json
import re
import urllib.parse

import requests
import yaml

UA = "Mozilla/5.0 (compatible; ShelfTracker/0.1; +manual audit tool)"
BOTS = ["OAI-SearchBot", "PerplexityBot", "GPTBot"]


def fetch(url: str) -> str:
    r = requests.get(url, headers={"User-Agent": UA}, timeout=30)
    r.raise_for_status()
    return r.text


def check_robots(store_url: str) -> None:
    base = urllib.parse.urlparse(store_url)
    robots_url = f"{base.scheme}://{base.netloc}/robots.txt"
    print(f"\n== robots.txt ({robots_url}) ==")
    try:
        body = fetch(robots_url)
    except Exception as e:
        print(f"  could not fetch: {e}")
        return
    for bot in BOTS:
        if re.search(rf"user-agent:\s*{re.escape(bot)}", body, re.I):
            block = re.split(r"user-agent:", body, flags=re.I)
            verdict = "explicit rules present — read them manually"
            print(f"  {bot}: {verdict}")
        else:
            print(f"  {bot}: no specific rules (falls under '*' defaults) — "
                  f"usually fine")
    if re.search(r"user-agent:\s*\*\s*[\r\n]+\s*disallow:\s*/\s*$",
                 body, re.I | re.M):
        print("  WARNING: blanket 'Disallow: /' found — everything is blocked.")


def check_schema(product_urls: list[str]) -> None:
    print("\n== schema.org Product JSON-LD ==")
    for url in product_urls:
        try:
            html = fetch(url)
        except Exception as e:
            print(f"  {url}: fetch failed ({e})")
            continue
        blocks = re.findall(
            r'<script[^>]*type=["\']application/ld\+json["\'][^>]*>(.*?)</script>',
            html, re.S | re.I)
        found = []
        for b in blocks:
            try:
                data = json.loads(b)
            except json.JSONDecodeError:
                continue
            items = data if isinstance(data, list) else [data]
            for item in items:
                if isinstance(item, dict) and "Product" in str(item.get("@type", "")):
                    offers = item.get("offers", {})
                    found.append({
                        "name": item.get("name", "?"),
                        "price": (offers or {}).get("price", "missing"),
                        "availability": (offers or {}).get("availability", "missing"),
                        "gtin": item.get("gtin13") or item.get("gtin") or "missing",
                    })
        if found:
            for f_ in found:
                print(f"  {url}\n    Product: {f_['name']} | price: {f_['price']} "
                      f"| availability: {f_['availability']} | gtin: {f_['gtin']}")
        else:
            print(f"  {url}: NO Product JSON-LD found — fix this "
                  f"(verify with Google's Rich Results Test)")


def check_kingmakers(kingmakers: list[str], brand_terms: list[str]) -> None:
    print("\n== kingmaker presence ==")
    for url in kingmakers:
        try:
            html = fetch(url).lower()
        except Exception as e:
            print(f"  {url}: fetch failed ({e}) — check by hand")
            continue
        hits = [t for t in brand_terms if t.lower() in html]
        if hits:
            print(f"  {url}: PRESENT (matched: {', '.join(hits)})")
        else:
            print(f"  {url}: ABSENT — candidate for the off-site reputation play")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--robots", action="store_true")
    p.add_argument("--schema", action="store_true")
    p.add_argument("--kingmakers", action="store_true")
    p.add_argument("--all", action="store_true")
    p.add_argument("--config", default="config.yaml")
    args = p.parse_args()

    with open(args.config, encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    store = cfg["store"]

    if args.robots or args.all:
        check_robots(store["url"])
    if args.schema or args.all:
        check_schema(cfg.get("site_checks", {}).get("product_urls", []))
    if args.kingmakers or args.all:
        terms = [store["name"], *store.get("aliases", []),
                 *store.get("products", [])]
        check_kingmakers(cfg.get("site_checks", {}).get("kingmakers", []), terms)


if __name__ == "__main__":
    main()
