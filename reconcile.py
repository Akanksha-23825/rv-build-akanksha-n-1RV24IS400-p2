from pathlib import Path

import pandas as pd


BASE_DIR = Path(__file__).resolve().parent
EXPECTED_FILE = BASE_DIR / "p2_expected_cod.csv"
COLLECTIONS_FILE = BASE_DIR / "p2_collections.csv"


def load_data():
    expected = pd.read_csv(EXPECTED_FILE)
    collections = pd.read_csv(COLLECTIONS_FILE, thousands=",")
    expected["expected_amount"] = pd.to_numeric(expected["expected_amount"])
    collections["amount"] = pd.to_numeric(collections["amount"])
    return expected, collections


def reconcile(expected=None, collections=None):
    if expected is None or collections is None:
        expected, collections = load_data()

    expected = expected.copy()
    collections = collections.copy()
    expected_lookup = expected.set_index("shipment_id")

    # Exact duplicate rows count once; different collection times count separately.
    counted_collections = collections.drop_duplicates().copy()
    counted_collections["expected_rider_id"] = counted_collections["shipment_id"].map(expected_lookup["rider_id"])
    counted_collections["is_unverified"] = counted_collections["expected_rider_id"].isna()
    counted_collections["is_refund"] = counted_collections["amount"] < 0
    counted_collections.loc[counted_collections["is_refund"], "rider_id"] = counted_collections.loc[
        counted_collections["is_refund"], "expected_rider_id"
    ]
    counted_collections["counted"] = ~counted_collections["is_unverified"]
    counted = counted_collections[counted_collections["counted"]].copy()

    expected["has_collection"] = expected["shipment_id"].isin(counted["shipment_id"])
    expected["status"] = "active"
    expected.loc[(~expected["has_collection"]) & expected["expected_amount"].gt(0), "status"] = "pending"

    totals = expected.groupby("rider_id", as_index=False).agg(total_expected=("expected_amount", "sum"))
    pending_by_rider = expected[expected["status"] == "pending"].groupby("rider_id")["expected_amount"].sum()
    totals["pending"] = totals["rider_id"].map(pending_by_rider).fillna(0)
    totals["total_collected"] = totals["rider_id"].map(counted.groupby("rider_id")["amount"].sum()).fillna(0)
    mode_totals = counted.pivot_table(index="rider_id", columns="mode", values="amount", aggfunc="sum", fill_value=0)
    totals["cash"] = totals["rider_id"].map(mode_totals.get("CASH", pd.Series(dtype=float))).fillna(0)
    totals["upi"] = totals["rider_id"].map(mode_totals.get("UPI", pd.Series(dtype=float))).fillna(0)
    totals["difference"] = totals["total_collected"] - (totals["total_expected"] - totals["pending"])

    original_counts = collections.groupby("shipment_id").size()
    distinct_counts = counted_collections.groupby("shipment_id").size()
    mismatches = []

    def add(shipment_id, rider_id, expected_amount, collected, reason, status="mismatch"):
        mismatches.append({
            "rider_id": rider_id,
            "shipment_id": shipment_id,
            "expected": expected_amount,
            "collected": collected,
            "difference": 0 if status == "pending" else collected - expected_amount,
            "status": status,
            "reason": reason,
        })

    for shipment_id, row in expected.set_index("shipment_id").iterrows():
        shipment_rows = counted[counted["shipment_id"] == shipment_id]
        collected = shipment_rows.loc[shipment_rows["rider_id"] == row["rider_id"], "amount"].sum()
        duplicate = original_counts.get(shipment_id, 0) > distinct_counts.get(shipment_id, 0)
        multiple_collections = len(shipment_rows) > 1
        cross_rider = any(shipment_rows["rider_id"] != row["rider_id"])

        if row["status"] == "pending":
            add(shipment_id, row["rider_id"], row["expected_amount"], 0,
                "No collection record; pending and excluded from the difference.", "pending")
        elif duplicate or cross_rider or collected != row["expected_amount"] or not row["has_collection"]:
            if cross_rider:
                reason = "Collected by another rider; review the rider assignment and amount."
            elif duplicate:
                reason = "Duplicate collection entries; review the extra amount."
            elif not row["has_collection"]:
                reason = "No collection record; flag for checking."
            elif multiple_collections and collected > row["expected_amount"]:
                reason = "Multiple collection records caused the collected amount to exceed expected."
            elif shipment_rows["amount"].lt(0).any():
                reason = "Refund applied; net collection is below expected."
            else:
                reason = "Collected amount does not match expected amount."
            add(shipment_id, row["rider_id"], row["expected_amount"], collected, reason)

    for _, row in counted_collections[counted_collections["counted"]].iterrows():
        if row["rider_id"] != row["expected_rider_id"]:
            add(row["shipment_id"], row["rider_id"], 0, row["amount"],
                "Collected by another rider; review the rider assignment and amount.")

    unverified = counted_collections[counted_collections["is_unverified"]].rename(columns={"amount": "collected"})[
        ["rider_id", "shipment_id", "collected"]
    ].copy()
    unverified["expected"] = None
    unverified["difference"] = None
    unverified["status"] = "unverified"
    unverified["reason"] = "Not in expected file; shown outside rider totals."
    unverified = unverified[["rider_id", "shipment_id", "expected", "collected", "difference", "status", "reason"]]
    return totals, pd.DataFrame(mismatches), unverified


if __name__ == "__main__":
    import sys

    sys.stdout.reconfigure(encoding="utf-8")
    totals, mismatches, unverified = reconcile()
    print("Per-rider totals")
    print(totals.to_string(index=False))
    print("\nMismatches")
    print(mismatches.to_string(index=False))
    print("\nUnverified")
    print(unverified.to_string(index=False))
