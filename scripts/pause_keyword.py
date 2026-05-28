#!/usr/bin/env python3
"""Pause a keyword criterion by resource name. Dry-run unless --apply is provided."""

import argparse
import sys

from google.ads.googleads.errors import GoogleAdsException
from google_ads_common import add_common_args, customer_id, get_client


def main():
    parser = argparse.ArgumentParser(description="Pause a keyword criterion.")
    add_common_args(parser)
    parser.add_argument("--resource_name", required=True)
    parser.add_argument("--apply", action="store_true", help="Actually mutate Google Ads. Defaults to dry-run.")
    args = parser.parse_args()

    print(f"Prepared pause operation for: {args.resource_name}")
    if not args.apply:
        print("Dry-run only. Re-run with --apply to pause the keyword.")
        return

    client = get_client()
    cid = customer_id(args.customer_id)
    operation = client.get_type("AdGroupCriterionOperation")
    criterion = operation.update
    criterion.resource_name = args.resource_name
    criterion.status = client.enums.AdGroupCriterionStatusEnum.PAUSED
    operation.update_mask.paths.append("status")
    response = client.get_service("AdGroupCriterionService").mutate_ad_group_criteria(
        customer_id=cid, operations=[operation]
    )
    print(f"Paused keyword: {response.results[0].resource_name}")


if __name__ == "__main__":
    try:
        main()
    except GoogleAdsException as ex:
        print(f'Request failed with status "{ex.error.code().name}":', file=sys.stderr)
        for error in ex.failure.errors:
            print(f"  Error: {error.message}", file=sys.stderr)
        sys.exit(1)
