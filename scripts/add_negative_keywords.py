#!/usr/bin/env python3
"""Add campaign-level negative keywords. Dry-run unless --apply is provided."""

import argparse
import sys

from google.ads.googleads.errors import GoogleAdsException
from google_ads_common import add_common_args, customer_id, get_client


def main():
    parser = argparse.ArgumentParser(description="Add negative keywords to a campaign.")
    add_common_args(parser)
    parser.add_argument("--campaign_id", required=True)
    parser.add_argument("--match_type", default="BROAD", choices=["BROAD", "PHRASE", "EXACT"])
    parser.add_argument("--apply", action="store_true", help="Actually mutate Google Ads. Defaults to dry-run.")
    parser.add_argument("keywords", nargs="+")
    args = parser.parse_args()

    client = get_client()
    cid = customer_id(args.customer_id)
    operations = []
    for keyword in args.keywords:
        operation = client.get_type("CampaignCriterionOperation")
        criterion = operation.create
        criterion.campaign = client.get_service("CampaignService").campaign_path(cid, args.campaign_id)
        criterion.negative = True
        criterion.keyword.text = keyword
        criterion.keyword.match_type = client.enums.KeywordMatchTypeEnum[args.match_type]
        operations.append(operation)
        print(f"Prepared negative keyword: {keyword} ({args.match_type})")

    if not args.apply:
        print("Dry-run only. Re-run with --apply to add negative keywords.")
        return

    response = client.get_service("CampaignCriterionService").mutate_campaign_criteria(
        customer_id=cid, operations=operations
    )
    for result in response.results:
        print(f"Added negative keyword: {result.resource_name}")


if __name__ == "__main__":
    try:
        main()
    except GoogleAdsException as ex:
        print(f'Request failed with status "{ex.error.code().name}":', file=sys.stderr)
        for error in ex.failure.errors:
            print(f"  Error: {error.message}", file=sys.stderr)
        sys.exit(1)
