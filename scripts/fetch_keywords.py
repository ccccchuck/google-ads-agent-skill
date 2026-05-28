#!/usr/bin/env python3
"""Fetch keyword performance from Google Ads."""

import argparse
import json
import sys

from google.ads.googleads.errors import GoogleAdsException
from google_ads_common import (
    VALID_DATE_RANGES,
    add_common_args,
    customer_id,
    get_client,
    micros_to_currency,
    print_table,
    search,
    write_csv,
    write_json,
)


def main():
    parser = argparse.ArgumentParser(description="Fetch keyword performance.")
    add_common_args(parser)
    parser.add_argument("--date_range", default="LAST_30_DAYS", choices=VALID_DATE_RANGES)
    parser.add_argument("--limit", type=int, default=100)
    parser.add_argument("--min_clicks", type=int, default=0)
    parser.add_argument("--format", default="table", choices=["table", "json", "csv"])
    args = parser.parse_args()

    client = get_client()
    cid = customer_id(args.customer_id)
    query = f"""
        SELECT
          campaign.id,
          campaign.name,
          ad_group.id,
          ad_group.name,
          ad_group_criterion.resource_name,
          ad_group_criterion.status,
          ad_group_criterion.keyword.text,
          ad_group_criterion.keyword.match_type,
          ad_group_criterion.effective_cpc_bid_micros,
          metrics.impressions,
          metrics.clicks,
          metrics.ctr,
          metrics.conversions,
          metrics.cost_micros,
          metrics.average_cpc
        FROM keyword_view
        WHERE segments.date DURING {args.date_range}
          AND ad_group_criterion.status != 'REMOVED'
          AND metrics.clicks >= {max(args.min_clicks, 0)}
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
            "ad_group_id": row.ad_group.id,
            "ad_group": row.ad_group.name,
            "keyword": row.ad_group_criterion.keyword.text,
            "match_type": row.ad_group_criterion.keyword.match_type.name,
            "status": row.ad_group_criterion.status.name,
            "resource_name": row.ad_group_criterion.resource_name,
            "bid": micros_to_currency(row.ad_group_criterion.effective_cpc_bid_micros),
            "impressions": row.metrics.impressions,
            "clicks": row.metrics.clicks,
            "ctr": round(row.metrics.ctr * 100, 2),
            "conversions": round(conversions, 2),
            "cost": cost,
            "avg_cpc": micros_to_currency(row.metrics.average_cpc),
            "cpa": round(cost / conversions, 2) if conversions else None,
        })

    if args.format == "json":
        path = write_json("keywords.json", rows)
        print(json.dumps(rows, indent=2, ensure_ascii=False))
        print(f"\nSaved: {path}")
    elif args.format == "csv":
        headers = list(rows[0].keys()) if rows else []
        path = write_csv("keywords.csv", headers, ([r[h] for h in headers] for r in rows))
        print(f"Saved: {path}")
    else:
        table_rows = [[r["keyword"][:34], r["match_type"], r["campaign"][:26], r["clicks"],
                       r["impressions"], f'{r["ctr"]:.2f}%', r["conversions"], r["cost"],
                       r["cpa"] or "-"] for r in rows]
        print_table(["Keyword", "Match", "Campaign", "Clicks", "Impr", "CTR", "Conv", "Cost", "CPA"], table_rows)


if __name__ == "__main__":
    try:
        main()
    except GoogleAdsException as ex:
        print(f'Request failed with status "{ex.error.code().name}":', file=sys.stderr)
        for error in ex.failure.errors:
            print(f"  Error: {error.message}", file=sys.stderr)
        sys.exit(1)
