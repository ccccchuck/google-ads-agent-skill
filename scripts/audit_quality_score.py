#!/usr/bin/env python3
"""Audit keyword quality score components."""

import argparse
import sys

from google.ads.googleads.errors import GoogleAdsException
from google_ads_common import VALID_DATE_RANGES, add_common_args, customer_id, get_client, print_table, search


def main():
    parser = argparse.ArgumentParser(description="Audit keyword quality score.")
    add_common_args(parser)
    parser.add_argument("--date_range", default="LAST_30_DAYS", choices=VALID_DATE_RANGES)
    parser.add_argument("--min_clicks", type=int, default=1)
    parser.add_argument("--limit", type=int, default=50)
    args = parser.parse_args()

    client = get_client()
    cid = customer_id(args.customer_id)
    query = f"""
        SELECT
          campaign.name,
          ad_group.name,
          ad_group_criterion.keyword.text,
          metrics.clicks,
          metrics.impressions,
          ad_group_criterion.quality_info.quality_score,
          ad_group_criterion.quality_info.creative_quality_score,
          ad_group_criterion.quality_info.post_click_quality_score,
          ad_group_criterion.quality_info.search_predicted_ctr
        FROM keyword_view
        WHERE segments.date DURING {args.date_range}
          AND ad_group_criterion.status != 'REMOVED'
          AND metrics.clicks >= {max(args.min_clicks, 0)}
        ORDER BY metrics.clicks DESC
        LIMIT {min(args.limit, 10000)}
    """
    rows = []
    for row in search(client, cid, query):
        q = row.ad_group_criterion.quality_info
        rows.append([
            row.ad_group_criterion.keyword.text[:36],
            row.campaign.name[:26],
            row.metrics.clicks,
            row.metrics.impressions,
            q.quality_score or "-",
            q.creative_quality_score.name,
            q.post_click_quality_score.name,
            q.search_predicted_ctr.name,
        ])
    print_table(["Keyword", "Campaign", "Clicks", "Impr", "QS", "Ad relevance", "Landing page", "Expected CTR"], rows)


if __name__ == "__main__":
    try:
        main()
    except GoogleAdsException as ex:
        print(f'Request failed with status "{ex.error.code().name}":', file=sys.stderr)
        for error in ex.failure.errors:
            print(f"  Error: {error.message}", file=sys.stderr)
        sys.exit(1)
