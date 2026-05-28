#!/usr/bin/env python3
"""List enabled conversion actions."""

import argparse
import sys

from google.ads.googleads.errors import GoogleAdsException
from google_ads_common import add_common_args, customer_id, get_client, print_table, search


def main():
    parser = argparse.ArgumentParser(description="List conversion actions.")
    add_common_args(parser)
    args = parser.parse_args()
    client = get_client()
    cid = customer_id(args.customer_id)
    query = """
        SELECT
          conversion_action.id,
          conversion_action.name,
          conversion_action.status,
          conversion_action.type,
          conversion_action.category,
          conversion_action.counting_type,
          conversion_action.primary_for_goal,
          conversion_action.resource_name
        FROM conversion_action
        WHERE conversion_action.status != 'REMOVED'
        ORDER BY conversion_action.name
    """
    rows = []
    for row in search(client, cid, query):
        action = row.conversion_action
        rows.append([action.id, action.name[:46], action.status.name, action.type.name,
                     action.category.name, action.counting_type.name,
                     "yes" if action.primary_for_goal else "no", action.resource_name])
    print_table(["ID", "Name", "Status", "Type", "Category", "Counting", "Primary", "Resource"], rows)


if __name__ == "__main__":
    try:
        main()
    except GoogleAdsException as ex:
        print(f'Request failed with status "{ex.error.code().name}":', file=sys.stderr)
        for error in ex.failure.errors:
            print(f"  Error: {error.message}", file=sys.stderr)
        sys.exit(1)
