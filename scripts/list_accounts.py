#!/usr/bin/env python3
"""List accessible Google Ads customer accounts."""

import sys

from google.ads.googleads.errors import GoogleAdsException
from google_ads_common import get_client


def main():
    client = get_client()
    response = client.get_service("CustomerService").list_accessible_customers()
    print("Accessible customer resource names:")
    for name in response.resource_names:
        print(f"  {name}")


if __name__ == "__main__":
    try:
        main()
    except GoogleAdsException as ex:
        print(f"Request failed with status {ex.error.code().name}", file=sys.stderr)
        for error in ex.failure.errors:
            print(f"  Error: {error.message}", file=sys.stderr)
        sys.exit(1)
