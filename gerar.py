#!/usr/bin/env python3
"""
SolyLluvia — Gera termos.json para o dashboard de negativação.

Uso:
    python3 gerar.py                      # ontem
    python3 gerar.py --date 2026-05-26    # data específica
    python3 gerar.py --from 2026-05-01 --to 2026-05-26  # período
"""

import argparse
import json
import os
import sys
from datetime import datetime, timedelta

THIS_DIR      = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR      = os.path.abspath(os.path.join(THIS_DIR, "..", "..", ".."))
SKILL_SCRIPTS = os.path.join(ROOT_DIR, ".claude", "skills", "google-ads-ratos", "scripts")

CUSTOMER_ID = "1205314362"
MCC_ID      = "2234944239"


def fetch_terms(date_from, date_to):
    os.environ["GOOGLE_ADS_LOGIN_CUSTOMER_ID"] = MCC_ID
    sys.path.insert(0, SKILL_SCRIPTS)
    from lib import run_query  # noqa

    query = f"""
        SELECT
            search_term_view.search_term,
            search_term_view.status,
            campaign.name,
            ad_group.name,
            metrics.impressions,
            metrics.clicks,
            metrics.cost_micros,
            metrics.conversions,
            metrics.ctr
        FROM search_term_view
        WHERE segments.date BETWEEN '{date_from}' AND '{date_to}'
          AND metrics.impressions > 0
        ORDER BY metrics.cost_micros DESC
    """
    print(f"[gerar] {CUSTOMER_ID} | {date_from} → {date_to}...", file=sys.stderr)
    rows = run_query(CUSTOMER_ID, query)
    print(f"[gerar] {len(rows)} termos encontrados.", file=sys.stderr)
    return rows


def process(rows):
    terms = []
    for row in rows:
        stv = row.get("search_term_view", {})
        m   = row.get("metrics", {})
        cm  = m.get("cost_micros", 0)
        cost = float(cm) / 1_000_000 if cm else 0.0
        terms.append({
            "t": stv.get("search_term", ""),
            "s": stv.get("status", "NONE"),
            "c": row.get("campaign", {}).get("name", ""),
            "g": row.get("ad_group",  {}).get("name", ""),
            "i": int(float(m.get("impressions",  0) or 0)),
            "k": int(float(m.get("clicks",       0) or 0)),
            "e": round(cost, 2),
            "v": round(float(m.get("conversions", 0) or 0), 2),
            "r": round(float(m.get("ctr",         0) or 0) * 100, 2),
        })
    return terms


def campaign_stats(terms):
    stats = {}
    for t in terms:
        c = t["c"]
        if c not in stats:
            stats[c] = {"name": c, "terms": 0, "cost": 0.0, "clicks": 0, "conv": 0.0}
        stats[c]["terms"]  += 1
        stats[c]["cost"]    = round(stats[c]["cost"]  + t["e"], 2)
        stats[c]["clicks"] += t["k"]
        stats[c]["conv"]    = round(stats[c]["conv"]  + t["v"], 2)
    return list(stats.values())


def main():
    parser = argparse.ArgumentParser(description="Gera termos.json para o dashboard SolyLluvia")
    parser.add_argument("--date", help="Dia único (YYYY-MM-DD). Default: ontem.")
    parser.add_argument("--from", dest="date_from", help="Data inicial (YYYY-MM-DD)")
    parser.add_argument("--to",   dest="date_to",   help="Data final (YYYY-MM-DD)")
    args = parser.parse_args()

    yesterday = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")

    if args.date:
        date_from = date_to = args.date
    elif args.date_from and args.date_to:
        date_from, date_to = args.date_from, args.date_to
    else:
        date_from = date_to = yesterday

    rows  = fetch_terms(date_from, date_to)
    terms = process(rows)

    data = {
        "meta": {
            "date_from":    date_from,
            "date_to":      date_to,
            "generated":    datetime.now().isoformat(timespec="seconds"),
            "total_terms":  len(terms),
            "total_cost":   round(sum(t["e"] for t in terms), 2),
            "total_clicks": sum(t["k"] for t in terms),
            "total_conv":   round(sum(t["v"] for t in terms), 2),
            "campaigns":    campaign_stats(terms),
        },
        "terms": terms,
    }

    out = os.path.join(THIS_DIR, "termos.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))

    kb = os.path.getsize(out) // 1024
    print(f"[gerar] termos.json: {kb} KB | {len(terms)} termos | €{data['meta']['total_cost']:.2f}", file=sys.stderr)


if __name__ == "__main__":
    main()
