#!/usr/bin/env python3
"""List custom conversion goals."""

import argparse
import sys

from google.ads.googleads.errors import GoogleAdsException
from google_ads_common import add_common_args, customer_id, get_client, print_table, search


def main():
    parser = argparse.ArgumentParser(description="List custom conversion goals.")
    add_common_args(parser)
    args = parser.parse_args()
    client = get_client()
    cid = customer_id(args.customer_id)
    query = """
        SELECT
          custom_conversion_goal.id,
          custom_conversion_goal.name,
          custom_conversion_goal.conversion_actions,
          custom_conversion_goal.resource_name
        FROM custom_conversion_goal
        ORDER BY custom_conversion_goal.name
    """
    rows = []
    for row in search(client, cid, query):
        goal = row.custom_conversion_goal
        rows.append([goal.id, goal.name[:48], len(goal.conversion_actions), goal.resource_name])
    print_table(["ID", "Name", "Actions", "Resource"], rows)


if __name__ == "__main__":
    try:
        main()
    except GoogleAdsException as ex:
        print(f'Request failed with status "{ex.error.code().name}":', file=sys.stderr)
        for error in ex.failure.errors:
            print(f"  Error: {error.message}", file=sys.stderr)
        sys.exit(1)
