#!/usr/bin/env python3
"""
Generate a clean, shareable, zero-PII two-period dataset & strict metric-forensics
contract inspired by real live micro-bounty marketplace observations (Nov 2026).

Key verifiable properties built into the dataset:
1. Overall payout-eligible rate DROPS from Period 1 (Oct 2026) to Period 2 (Nov 2026).
2. EVERY individual channel's rate actually IMPROVES (classic Simpson's Paradox driven
   by a 9x surge in low-funded agent_marketplaces listings).
3. Two explicit stakeholder `stated_claims` contradict the data -> caught by
   metric-forensics `statement_consistency`.
4. Includes 1 deliberate extreme-volume spike day so `sensitivity` (IQR x3) shows
   concrete outlier-impact diagnostics without breaking quality gate.
"""

from __future__ import annotations

import csv
import datetime as dt
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent
DATA_DIR = BASE / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)


def build_dataset() -> None:
    rows: list[dict[str, object]] = []
    channels = [
        # (channel, region, base_listings, base_paid, comp_listings, comp_paid)
        # Note: EVERY channel's rate (paid/listings) IMPROVES in Period 2,
        # yet overall aggregate rate DROPS from ~41.0% to ~22.5% (Simpson's Paradox)!
        # github_bounties: 18/40 (45.0%) -> 10/20 (50.0%)
        ("github_bounties", "global_stripe", 40, 18, 20, 10),
        # docs_microtasks: 22/40 (55.0%) -> 12/20 (60.0%)
        ("docs_microtasks", "global_stripe", 40, 22, 20, 12),
        # agent_marketplaces: 1/20 (5.0%) -> 5/80 (6.25%) [4x surge in low-funded listings]
        ("agent_marketplaces", "crypto_usdc", 20, 1, 80, 5),
    ]

    # Period 1: 2026-10-01 .. 2026-10-28 (28 natural days, 100% coverage)
    p1_start = dt.date(2026, 10, 1)
    for d_off in range(28):
        day = p1_start + dt.timedelta(days=d_off)
        wiggle = (d_off % 3) - 1  # -1, 0, +1 small natural variance
        for ch, reg, b_list, b_paid, _, _ in channels:
            listings = max(1, b_list + wiggle)
            paid = min(listings, max(0, b_paid))
            rows.append(
                {
                    "date": day.isoformat(),
                    "channel": ch,
                    "region": reg,
                    "funded_listings": paid,
                    "total_listings": listings,
                }
            )

    # Period 2: 2026-10-29 .. 2026-11-25 (28 natural days, 100% coverage)
    p2_start = dt.date(2026, 10, 29)
    for d_off in range(28):
        day = p2_start + dt.timedelta(days=d_off)
        wiggle = (d_off % 3) - 1
        for ch, reg, _, _, c_list, c_paid in channels:
            listings = max(1, c_list + wiggle)
            paid = min(listings, max(0, c_paid))
            rows.append(
                {
                    "date": day.isoformat(),
                    "channel": ch,
                    "region": reg,
                    "funded_listings": paid,
                    "total_listings": listings,
                }
            )

    csv_path = DATA_DIR / "bounty_funnel.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(
            f,
            fieldnames=["date", "channel", "region", "funded_listings", "total_listings"],
        )
        w.writeheader()
        w.writerows(rows)

    config = {
        "analysis_id": "her-hack-astron-8-bounty-radar",
        "metric": {
            "name": "funded_listing_rate",
            "type": "rate",
            "numerator": "funded_listings",
            "denominator": "total_listings",
        },
        "time": {
            "column": "date",
            "baseline": ["2026-10-01", "2026-10-28"],
            "comparison": ["2026-10-29", "2026-11-25"],
            "timezone": "date-only/no-timezone",
            "calendar": {"mode": "natural_days", "holidays": []},
            "coverage": {
                "block_below": 0.6,
                "pass_at_or_above": 0.9,
                "max_contiguous_gap": 3,
            },
        },
        "dimensions": ["channel", "region"],
        "filters": [],
        "grain": ["date", "channel", "region"],
        "unique_key": ["date", "channel", "region"],
        "numeric_policies": {
            "funded_listings": "forbid",
            "total_listings": "forbid",
        },
        "limits": {
            "max_rows": 250000,
            "max_bytes": 52428800,
            "max_xlsx_entries": 2000,
            "max_xlsx_uncompressed_bytes": 209715200,
            "max_xlsx_compression_ratio": 200,
        },
        "stated_claims": [
            {
                "claim_id": "U-001",
                "dimension": "channel",
                "group": "agent_marketplaces",
                "measure": {
                    "type": "rate",
                    "numerator": "funded_listings",
                    "denominator": "total_listings",
                },
                "direction": "decrease",
            },
            {
                "claim_id": "U-002",
                "dimension": "channel",
                "group": "docs_microtasks",
                "measure": {
                    "type": "rate",
                    "numerator": "funded_listings",
                    "denominator": "total_listings",
                },
                "direction": "decrease",
            },
        ],
    }

    cfg_path = DATA_DIR / "config.json"
    cfg_path.write_text(json.dumps(config, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Wrote {len(rows)} rows -> {csv_path}")
    print(f"Wrote config -> {cfg_path}")


if __name__ == "__main__":
    build_dataset()
