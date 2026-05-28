#!/usr/bin/env python3
"""Fetch campaign performance from Google Ads."""

import argparse
import json
import sys

from google.ads.googleads.errors import GoogleAdsException
from google_ads_common import (
    VALID_DATE_RANGES,
    add_common_args,
    customer_id,
    format_pct,
    get_client,
    micros_to_currency,
    print_table,
    search,
    write_csv,
    write_json,
)


def main():
    parser = argparse.ArgumentParser(description="Fetch campaign performance.")
    add_common_args(parser)
    parser.add_argument("--date_range", default="LAST_7_DAYS", choices=VALID_DATE_RANGES)
    parser.add_argument("--limit", type=int, default=100)
    parser.add_argument("--format", default="table", choices=["table", "json", "csv"])
    args = parser.parse_args()

    client = get_client()
    cid = customer_id(args.customer_id)
    query = f"""
        SELECT
          campaign.id,
          campaign.name,
          campaign.status,
          campaign.advertising_channel_type,
          metrics.impressions,
          metrics.clicks,
          metrics.ctr,
          metrics.conversions,
          metrics.cost_micros,
          metrics.average_cpc,
          metrics.cost_per_conversion
        FROM campaign
        WHERE segments.date DURING {args.date_range}
          AND campaign.status != 'REMOVED'
        ORDER BY metrics.cost_micros DESC
        LIMIT {min(args.limit, 10000)}
    """

    rows = []
    for row in search(client, cid, query):
        cost = micros_to_currency(row.metrics.cost_micros)
        conversions = float(row.metrics.conversions)
        rows.append({
            "campaign_id": row.campaign.id,
            "campaign": row.campaign.name,
            "status": row.campaign.status.name,
            "channel": row.campaign.advertising_channel_type.name,
            "impressions": row.metrics.impressions,
            "clicks": row.metrics.clicks,
            "ctr": round(row.metrics.ctr * 100, 2),
            "conversions": round(conversions, 2),
            "cost": cost,
            "avg_cpc": micros_to_currency(row.metrics.average_cpc),
            "cpa": round(cost / conversions, 2) if conversions else None,
        })

    if args.format == "json":
        path = write_json("campaigns.json", rows)
        print(json.dumps(rows, indent=2, ensure_ascii=False))
        print(f"\nSaved: {path}")
    elif args.format == "csv":
        headers = list(rows[0].keys()) if rows else []
        path = write_csv("campaigns.csv", headers, ([r[h] for h in headers] for r in rows))
        print(f"Saved: {path}")
    else:
        table_rows = [[r["campaign_id"], r["campaign"][:38], r["status"], r["clicks"], r["impressions"],
                       f'{r["ctr"]:.2f}%', r["conversions"], r["cost"], r["avg_cpc"], r["cpa"] or "-"]
                      for r in rows]
        print_table(["ID", "Campaign", "Status", "Clicks", "Impr", "CTR", "Conv", "Cost", "CPC", "CPA"], table_rows)


if __name__ == "__main__":
    try:
        main()
    except GoogleAdsException as ex:
        print(f'Request failed with status "{ex.error.code().name}":', file=sys.stderr)
        for error in ex.failure.errors:
            print(f"  Error: {error.message}", file=sys.stderr)
        sys.exit(1)
