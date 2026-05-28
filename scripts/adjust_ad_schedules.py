#!/usr/bin/env python3
"""Replace campaign ad schedules from a JSON schedule. Dry-run unless --apply is provided."""

import argparse
import json
import sys

from google.ads.googleads.errors import GoogleAdsException
from google_ads_common import add_common_args, customer_id, get_client, search


def main():
    parser = argparse.ArgumentParser(description="Replace ad schedules for campaigns.")
    add_common_args(parser)
    parser.add_argument("--campaign_ids", required=True, help="Comma-separated campaign IDs.")
    parser.add_argument("--schedule_json", required=True, help='JSON list: [{"day":"MONDAY","start":9,"end":17,"modifier":1.0}]')
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()

    schedule = json.loads(args.schedule_json)
    client = get_client()
    cid = customer_id(args.customer_id)
    ids = [x.strip() for x in args.campaign_ids.split(",") if x.strip()]
    ids_sql = ", ".join(ids)

    query_existing = f"""
        SELECT campaign_criterion.resource_name
        FROM campaign_criterion
        WHERE campaign.id IN ({ids_sql})
          AND campaign_criterion.type = AD_SCHEDULE
    """
    operations = []
    for row in search(client, cid, query_existing):
        op = client.get_type("CampaignCriterionOperation")
        op.remove = row.campaign_criterion.resource_name
        operations.append(op)

    for campaign_id_value in ids:
        campaign_resource = client.get_service("CampaignService").campaign_path(cid, campaign_id_value)
        for block in schedule:
            op = client.get_type("CampaignCriterionOperation")
            criterion = op.create
            criterion.campaign = campaign_resource
            ad_schedule = criterion.ad_schedule
            ad_schedule.day_of_week = client.enums.DayOfWeekEnum[block["day"]]
            ad_schedule.start_hour = int(block["start"])
            ad_schedule.start_minute = client.enums.MinuteOfHourEnum.ZERO
            ad_schedule.end_hour = int(block["end"])
            ad_schedule.end_minute = client.enums.MinuteOfHourEnum.ZERO
            modifier = float(block.get("modifier", 1.0))
            if modifier != 1.0:
                criterion.bid_modifier = modifier
            operations.append(op)

    print(f"Prepared {len(operations)} schedule operations for {len(ids)} campaign(s).")
    if not args.apply:
        print("Dry-run only. Re-run with --apply to mutate Google Ads.")
        return
    response = client.get_service("CampaignCriterionService").mutate_campaign_criteria(
        customer_id=cid, operations=operations
    )
    print(f"Applied {len(response.results)} operations.")


if __name__ == "__main__":
    try:
        main()
    except GoogleAdsException as ex:
        print(f'Request failed with status "{ex.error.code().name}":', file=sys.stderr)
        for error in ex.failure.errors:
            print(f"  Error: {error.message}", file=sys.stderr)
        sys.exit(1)
