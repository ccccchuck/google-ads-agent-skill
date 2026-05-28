#!/usr/bin/env python3
"""Fetch settings for conversion actions, optionally filtered by name."""

import argparse
import sys

from google.ads.googleads.errors import GoogleAdsException
from google_ads_common import add_common_args, customer_id, get_client, print_table, search


def main():
    parser = argparse.ArgumentParser(description="Get conversion action settings.")
    add_common_args(parser)
    parser.add_argument("--name_contains", help="Optional conversion action name filter.")
    args = parser.parse_args()
    client = get_client()
    cid = customer_id(args.customer_id)
    where = "WHERE conversion_action.status != 'REMOVED'"
    if args.name_contains:
        safe = args.name_contains.replace("'", "\\'")
        where += f" AND conversion_action.name LIKE '%{safe}%'"
    query = f"""
        SELECT
          conversion_action.id,
          conversion_action.name,
          conversion_action.type,
          conversion_action.category,
          conversion_action.counting_type,
          conversion_action.primary_for_goal,
          conversion_action.status
        FROM conversion_action
        {where}
        ORDER BY conversion_action.name
    """
    rows = []
    for row in search(client, cid, query):
        a = row.conversion_action
        rows.append([a.id, a.name[:48], a.status.name, a.type.name, a.category.name,
                     a.counting_type.name, "yes" if a.primary_for_goal else "no"])
    print_table(["ID", "Name", "Status", "Type", "Category", "Counting", "Primary"], rows)


if __name__ == "__main__":
    try:
        main()
    except GoogleAdsException as ex:
        print(f'Request failed with status "{ex.error.code().name}":', file=sys.stderr)
        for error in ex.failure.errors:
            print(f"  Error: {error.message}", file=sys.stderr)
        sys.exit(1)
