#!/usr/bin/env python3
"""Print available Campaign protobuf fields for API exploration."""

from google_ads_common import get_client


def main():
    client = get_client()
    campaign_type = client.get_type("Campaign")
    for field in campaign_type._pb.DESCRIPTOR.fields:
        print(field.name)


if __name__ == "__main__":
    main()
