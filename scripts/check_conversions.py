#!/usr/bin/env python3
"""Show conversion breakdown by campaign and conversion action."""

import argparse
import sys

from google.ads.googleads.errors import GoogleAdsException
from google_ads_common import VALID_DATE_RANGES, add_common_args, customer_id, get_client, print_table, search


def main():
    parser = argparse.ArgumentParser(description="Check conversion breakdown.")
    add_common_args(parser)
    parser.add_argument("--date_range", default="LAST_30_DAYS", choices=VALID_DATE_RANGES)
    args = parser.parse_args()
    client = get_client()
    cid = customer_id(args.customer_id)
    query = f"""
        SELECT
          campaign.name,
          segments.conversion_action_name,
          metrics.conversions
        FROM campaign
        WHERE segments.date DURING {args.date_range}
          AND metrics.conversions > 0
        ORDER BY metrics.conversions DESC
    """
    rows = [[row.campaign.name[:42], row.segments.conversion_action_name[:52], round(float(row.metrics.conversions), 2)]
            for row in search(client, cid, query)]
    print_table(["Campaign", "Conversion action", "Conversions"], rows)


if __name__ == "__main__":
    try:
        main()
    except GoogleAdsException as ex:
        print(f'Request failed with status "{ex.error.code().name}":', file=sys.stderr)
        for error in ex.failure.errors:
            print(f"  Error: {error.message}", file=sys.stderr)
        sys.exit(1)
