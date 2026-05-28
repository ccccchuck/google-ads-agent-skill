#!/usr/bin/env python3
"""Shared helpers for the public Google Ads skill."""

from __future__ import annotations

import csv
import json
import os
import sys
from pathlib import Path
from typing import Iterable

try:
    from google.ads.googleads.client import GoogleAdsClient
except ImportError:
    print("Missing dependency: google-ads")
    print("Install with: python3 -m pip install -r requirements.txt")
    sys.exit(1)


SKILL_ROOT = Path(__file__).resolve().parents[1]


def _load_env_file(path: Path) -> None:
    if not path.exists():
        return
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


_load_env_file(SKILL_ROOT / ".env")
_load_env_file(Path.cwd() / ".env")


VALID_DATE_RANGES = [
    "TODAY",
    "YESTERDAY",
    "LAST_7_DAYS",
    "LAST_14_DAYS",
    "LAST_30_DAYS",
    "LAST_90_DAYS",
    "THIS_MONTH",
    "LAST_MONTH",
]


def config_path() -> str:
    path = os.environ.get("GOOGLE_ADS_CONFIG")
    if not path:
        path = str(SKILL_ROOT / "google-ads.yaml")
    if not Path(path).exists():
        print("Missing Google Ads config file.")
        print("Set GOOGLE_ADS_CONFIG=/absolute/path/to/google-ads.yaml")
        print("or place google-ads.yaml in the skill directory.")
        sys.exit(1)
    return path


def customer_id(cli_customer_id: str | None = None) -> str:
    value = cli_customer_id or os.environ.get("GOOGLE_ADS_CUSTOMER_ID")
    if not value:
        print("Missing Google Ads customer ID.")
        print("Pass --customer_id CUSTOMER_ID or set GOOGLE_ADS_CUSTOMER_ID=CUSTOMER_ID")
        sys.exit(1)
    return value.replace("-", "").strip()


def get_client() -> GoogleAdsClient:
    return GoogleAdsClient.load_from_storage(config_path())


def output_dir() -> Path:
    path = Path(os.environ.get("GOOGLE_ADS_OUTPUT_DIR", Path.cwd() / "google-ads-output")).resolve()
    path.mkdir(parents=True, exist_ok=True)
    return path


def output_path(filename: str) -> Path:
    return output_dir() / filename


def load_product_profile(path: str | None = None) -> dict:
    profile_path = path or os.environ.get("GOOGLE_ADS_PRODUCT_PROFILE")
    if not profile_path:
        return {}
    p = Path(profile_path)
    if not p.exists():
        print(f"Product profile not found: {p}")
        sys.exit(1)
    return json.loads(p.read_text(encoding="utf-8"))


def print_table(headers: list[str], rows: list[list[object]]) -> None:
    widths = []
    for i, header in enumerate(headers):
        max_width = len(str(header))
        for row in rows:
            if i < len(row):
                max_width = max(max_width, len(str(row[i])))
        widths.append(min(max_width + 2, 60))
    print("".join(str(h).ljust(widths[i]) for i, h in enumerate(headers)))
    print("-" * sum(widths))
    for row in rows:
        print("".join(str(cell).ljust(widths[i]) for i, cell in enumerate(row[: len(widths)])))


def micros_to_currency(value: int | float) -> float:
    return round(float(value) / 1_000_000, 2)


def format_pct(value: float) -> str:
    return f"{value * 100:.2f}%"


def write_json(filename: str, data: object) -> Path:
    path = output_path(filename)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    return path


def write_csv(filename: str, headers: list[str], rows: Iterable[Iterable[object]]) -> Path:
    path = output_path(filename)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        writer.writerows(rows)
    return path


def add_common_args(parser, include_profile: bool = False) -> None:
    parser.add_argument("--customer_id", help="Google Ads customer ID. Defaults to GOOGLE_ADS_CUSTOMER_ID.")
    if include_profile:
        parser.add_argument("--product_profile", help="Optional product profile JSON for analysis context.")


def search(client, customer_id_value: str, query: str):
    request = client.get_type("SearchGoogleAdsRequest")
    request.customer_id = customer_id_value
    request.query = query
    return client.get_service("GoogleAdsService").search(request=request)
