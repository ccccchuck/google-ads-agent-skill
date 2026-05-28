#!/usr/bin/env python3
"""Audit performance by hour of day and day of week."""

import argparse
import sys
from collections import defaultdict

from google.ads.googleads.errors import GoogleAdsException
from google_ads_common import VALID_DATE_RANGES, add_common_args, customer_id, get_client, micros_to_currency, print_table, search


def main():
    parser = argparse.ArgumentParser(description="Audit time segment performance.")
    add_common_args(parser)
    parser.add_argument("--date_range", default="LAST_30_DAYS", choices=VALID_DATE_RANGES)
    args = parser.parse_args()

    client = get_client()
    cid = customer_id(args.customer_id)

    hour_query = f"""
        SELECT segments.hour, metrics.clicks, metrics.conversions, metrics.cost_micros
        FROM campaign
        WHERE campaign.status != 'REMOVED'
          AND segments.date DURING {args.date_range}
    """
    hour_data = defaultdict(lambda: {"clicks": 0, "conv": 0.0, "cost": 0.0})
    for row in search(client, cid, hour_query):
        hour_data[row.segments.hour]["clicks"] += row.metrics.clicks
        hour_data[row.segments.hour]["conv"] += float(row.metrics.conversions)
        hour_data[row.segments.hour]["cost"] += micros_to_currency(row.metrics.cost_micros)

    day_query = f"""
        SELECT segments.day_of_week, metrics.clicks, metrics.conversions, metrics.cost_micros
        FROM campaign
        WHERE campaign.status != 'REMOVED'
          AND segments.date DURING {args.date_range}
    """
    day_data = defaultdict(lambda: {"clicks": 0, "conv": 0.0, "cost": 0.0})
    for row in search(client, cid, day_query):
        day_data[row.segments.day_of_week.name]["clicks"] += row.metrics.clicks
        day_data[row.segments.day_of_week.name]["conv"] += float(row.metrics.conversions)
        day_data[row.segments.day_of_week.name]["cost"] += micros_to_currency(row.metrics.cost_micros)

    print("By hour")
    print_table(["Hour", "Clicks", "Conv", "Cost", "CPA"], [
        [f"{hour:02d}:00", d["clicks"], round(d["conv"], 2), round(d["cost"], 2), round(d["cost"] / d["conv"], 2) if d["conv"] else "-"]
        for hour, d in sorted(hour_data.items())
    ])
    print("\nBy day of week")
    order = ["MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY", "FRIDAY", "SATURDAY", "SUNDAY"]
    print_table(["Day", "Clicks", "Conv", "Cost", "CPA"], [
        [day, day_data[day]["clicks"], round(day_data[day]["conv"], 2), round(day_data[day]["cost"], 2),
         round(day_data[day]["cost"] / day_data[day]["conv"], 2) if day_data[day]["conv"] else "-"]
        for day in order if day in day_data
    ])


if __name__ == "__main__":
    try:
        main()
    except GoogleAdsException as ex:
        print(f'Request failed with status "{ex.error.code().name}":', file=sys.stderr)
        for error in ex.failure.errors:
            print(f"  Error: {error.message}", file=sys.stderr)
        sys.exit(1)
