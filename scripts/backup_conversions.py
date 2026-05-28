#!/usr/bin/env python3
"""Export conversion action metadata to JSON."""

import argparse
import sys

from google.ads.googleads.errors import GoogleAdsException
from google_ads_common import add_common_args, customer_id, get_client, search, write_json


def main():
    parser = argparse.ArgumentParser(description="Backup conversion action metadata.")
    add_common_args(parser)
    args = parser.parse_args()
    client = get_client()
    cid = customer_id(args.customer_id)
    query = """
        SELECT
          conversion_action.id,
          conversion_action.name,
          conversion_action.category,
          conversion_action.type,
          conversion_action.counting_type,
          conversion_action.primary_for_goal,
          conversion_action.status,
          conversion_action.resource_name
        FROM conversion_action
        WHERE conversion_action.status != 'REMOVED'
        ORDER BY conversion_action.name
    """
    data = []
    for row in search(client, cid, query):
        a = row.conversion_action
        data.append({
            "id": a.id,
            "name": a.name,
            "category": a.category.name,
            "type": a.type.name,
            "counting_type": a.counting_type.name,
            "primary_for_goal": a.primary_for_goal,
            "status": a.status.name,
            "resource_name": a.resource_name,
        })
    path = write_json("conversion_actions_backup.json", data)
    print(f"Saved {len(data)} conversion actions to {path}")


if __name__ == "__main__":
    try:
        main()
    except GoogleAdsException as ex:
        print(f'Request failed with status "{ex.error.code().name}":', file=sys.stderr)
        for error in ex.failure.errors:
            print(f"  Error: {error.message}", file=sys.stderr)
        sys.exit(1)
