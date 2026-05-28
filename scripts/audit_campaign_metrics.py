#!/usr/bin/env python3
"""Audit campaign bidding, cost, conversions, and impression share."""

import argparse
import sys

from google.ads.googleads.errors import GoogleAdsException
from google_ads_common import VALID_DATE_RANGES, add_common_args, customer_id, get_client, micros_to_currency, print_table, search


def main():
    parser = argparse.ArgumentParser(description="Audit campaign-level metrics.")
    add_common_args(parser)
    parser.add_argument("--date_range", default="LAST_30_DAYS", choices=VALID_DATE_RANGES)
    args = parser.parse_args()

    client = get_client()
    cid = customer_id(args.customer_id)
    query = f"""
        SELECT
          campaign.id,
          campaign.name,
          campaign.bidding_strategy_type,
          metrics.impressions,
          metrics.clicks,
          metrics.cost_micros,
          metrics.conversions,
          metrics.search_impression_share,
          metrics.search_budget_lost_impression_share,
          metrics.search_rank_lost_impression_share
        FROM campaign
        WHERE campaign.status != 'REMOVED'
          AND segments.date DURING {args.date_range}
        ORDER BY metrics.cost_micros DESC
    """
    rows = []
    for row in search(client, cid, query):
        cost = micros_to_currency(row.metrics.cost_micros)
        conversions = float(row.metrics.conversions)
        rows.append([
            row.campaign.id,
            row.campaign.name[:34],
            row.campaign.bidding_strategy_type.name,
            row.metrics.clicks,
            row.metrics.impressions,
            round(conversions, 2),
            cost,
            round(cost / conversions, 2) if conversions else "-",
            row.metrics.search_impression_share,
            row.metrics.search_budget_lost_impression_share,
            row.metrics.search_rank_lost_impression_share,
        ])
    print_table(["ID", "Campaign", "Bid strategy", "Clicks", "Impr", "Conv", "Cost", "CPA", "IS", "Lost budget", "Lost rank"], rows)


if __name__ == "__main__":
    try:
        main()
    except GoogleAdsException as ex:
        print(f'Request failed with status "{ex.error.code().name}":', file=sys.stderr)
        for error in ex.failure.errors:
            print(f"  Error: {error.message}", file=sys.stderr)
        sys.exit(1)
