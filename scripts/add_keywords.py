#!/usr/bin/env python3
"""Add keywords to an ad group. Dry-run unless --apply is provided."""

import argparse
import sys

from google.ads.googleads.errors import GoogleAdsException
from google_ads_common import add_common_args, customer_id, get_client


def main():
    parser = argparse.ArgumentParser(description="Add keywords to an ad group.")
    add_common_args(parser)
    parser.add_argument("--ad_group_id", required=True)
    parser.add_argument("--match_type", default="PHRASE", choices=["BROAD", "PHRASE", "EXACT"])
    parser.add_argument("--apply", action="store_true", help="Actually mutate Google Ads. Defaults to dry-run.")
    parser.add_argument("keywords", nargs="+")
    args = parser.parse_args()

    client = get_client()
    cid = customer_id(args.customer_id)
    operations = []
    for keyword in args.keywords:
        operation = client.get_type("AdGroupCriterionOperation")
        criterion = operation.create
        criterion.ad_group = client.get_service("AdGroupService").ad_group_path(cid, args.ad_group_id)
        criterion.status = client.enums.AdGroupCriterionStatusEnum.ENABLED
        criterion.keyword.text = keyword
        criterion.keyword.match_type = client.enums.KeywordMatchTypeEnum[args.match_type]
        operations.append(operation)
        print(f"Prepared keyword: {keyword} ({args.match_type})")

    if not args.apply:
        print("Dry-run only. Re-run with --apply to add keywords.")
        return

    response = client.get_service("AdGroupCriterionService").mutate_ad_group_criteria(
        customer_id=cid, operations=operations
    )
    for result in response.results:
        print(f"Added keyword: {result.resource_name}")


if __name__ == "__main__":
    try:
        main()
    except GoogleAdsException as ex:
        print(f'Request failed with status "{ex.error.code().name}":', file=sys.stderr)
        for error in ex.failure.errors:
            print(f"  Error: {error.message}", file=sys.stderr)
        sys.exit(1)
