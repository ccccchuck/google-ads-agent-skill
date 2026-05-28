#!/usr/bin/env python3
"""Set mobile bid modifiers for one or more campaigns. Dry-run unless --apply is provided."""

import argparse
import sys

from google.ads.googleads.errors import GoogleAdsException
from google_ads_common import add_common_args, customer_id, get_client, search


def main():
    parser = argparse.ArgumentParser(description="Set mobile bid modifier.")
    add_common_args(parser)
    parser.add_argument("--campaign_ids", required=True, help="Comma-separated campaign IDs.")
    parser.add_argument("--modifier", type=float, required=True, help="Example: 0.5 for -50%, 1.2 for +20%.")
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()

    client = get_client()
    cid = customer_id(args.customer_id)
    ids = [x.strip() for x in args.campaign_ids.split(",") if x.strip()]
    campaign_ids = ", ".join(ids)
    query = f"""
        SELECT campaign.id, campaign.name, campaign_criterion.resource_name, campaign_criterion.device.type
        FROM campaign_criterion
        WHERE campaign.id IN ({campaign_ids})
          AND campaign_criterion.type = DEVICE
    """

    service = client.get_service("CampaignCriterionService")
    existing_mobile = {}
    campaign_names = {}
    for row in search(client, cid, query):
        campaign_names[str(row.campaign.id)] = row.campaign.name
        if row.campaign_criterion.device.type.name == "MOBILE":
            existing_mobile[str(row.campaign.id)] = row.campaign_criterion.resource_name

    operations = []
    for campaign_id_value in ids:
        operation = client.get_type("CampaignCriterionOperation")
        if campaign_id_value in existing_mobile:
            criterion = operation.update
            criterion.resource_name = existing_mobile[campaign_id_value]
            criterion.bid_modifier = args.modifier
            operation.update_mask.paths.append("bid_modifier")
            action = "update"
        else:
            criterion = operation.create
            criterion.campaign = client.get_service("CampaignService").campaign_path(cid, campaign_id_value)
            criterion.device.type_ = client.enums.DeviceEnum.MOBILE
            criterion.bid_modifier = args.modifier
            action = "create"
        operations.append(operation)
        print(f"Prepared {action} mobile modifier={args.modifier} for campaign {campaign_id_value} {campaign_names.get(campaign_id_value, '')}")

    if not args.apply:
        print("Dry-run only. Re-run with --apply to mutate Google Ads.")
        return
    response = service.mutate_campaign_criteria(customer_id=cid, operations=operations)
    for result in response.results:
        print(f"Updated: {result.resource_name}")


if __name__ == "__main__":
    try:
        main()
    except GoogleAdsException as ex:
        print(f'Request failed with status "{ex.error.code().name}":', file=sys.stderr)
        for error in ex.failure.errors:
            print(f"  Error: {error.message}", file=sys.stderr)
        sys.exit(1)
