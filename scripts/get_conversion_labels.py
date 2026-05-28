#!/usr/bin/env python3
"""Fetch webpage conversion tag snippets."""

import argparse
import sys

from google.ads.googleads.errors import GoogleAdsException
from google_ads_common import add_common_args, customer_id, get_client, search


def main():
    parser = argparse.ArgumentParser(description="Get conversion tag snippets.")
    add_common_args(parser)
    parser.add_argument("--name_contains", help="Optional conversion action name filter.")
    args = parser.parse_args()
    client = get_client()
    cid = customer_id(args.customer_id)
    where = "WHERE conversion_action.status = 'ENABLED' AND conversion_action.type = 'WEBPAGE'"
    if args.name_contains:
        safe = args.name_contains.replace("'", "\\'")
        where += f" AND conversion_action.name LIKE '%{safe}%'"
    query = f"""
        SELECT conversion_action.name, conversion_action.id, conversion_action.type, conversion_action.tag_snippets
        FROM conversion_action
        {where}
        ORDER BY conversion_action.name
    """
    for row in search(client, cid, query):
        print(f"\n{'=' * 72}")
        print(f"Name: {row.conversion_action.name}")
        print(f"ID:   {row.conversion_action.id}")
        for snippet in row.conversion_action.tag_snippets:
            print(f"Type: {snippet.type_.name}")
            print(snippet.event_snippet)


if __name__ == "__main__":
    try:
        main()
    except GoogleAdsException as ex:
        print(f'Request failed with status "{ex.error.code().name}":', file=sys.stderr)
        for error in ex.failure.errors:
            print(f"  Error: {error.message}", file=sys.stderr)
        sys.exit(1)
