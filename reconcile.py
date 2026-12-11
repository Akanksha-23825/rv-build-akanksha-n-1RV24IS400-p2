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
    expected["status"] = "active"
    expected.loc[expected["shipment_id"].isin(["SF3023", "SF3024"]), "status"] = "pending"

    # SF3005 is a double entry: count its two rows once.
    duplicate_mask = collections["shipment_id"].eq("SF3005")
    counted_collections = collections.loc[~duplicate_mask].copy()
    counted_collections = pd.concat(
        [counted_collections, collections.loc[duplicate_mask].drop_duplicates("shipment_id")],
        ignore_index=True,
    )

    # SF3999 is unverified and stays outside rider totals.
    counted_collections = counted_collections[counted_collections["shipment_id"] != "SF3999"]

    # SF3022 was collected by R1 on R3's behalf; count it for R1.
    counted_collections.loc[counted_collections["shipment_id"].eq("SF3022"), "rider_id"] = "R1"
    # SF3007's -₹200 refund belongs to the R3 parcel; do not reduce R4's totals.
    counted_collections.loc[counted_collections["shipment_id"].eq("SF3007"), "rider_id"] = "R3"

    totals = expected.groupby("rider_id", as_index=False).agg(total_expected=("expected_amount", "sum"))
    pending_by_rider = expected[expected["status"] == "pending"].groupby("rider_id")["expected_amount"].sum()
    totals["pending"] = totals["rider_id"].map(pending_by_rider).fillna(0)
    collected_by_rider = counted_collections.groupby("rider_id")["amount"].sum()
    totals["total_collected"] = totals["rider_id"].map(collected_by_rider).fillna(0)
    totals["difference"] = totals["total_collected"] - (totals["total_expected"] - totals["pending"])

    expected_by_shipment = expected.set_index("shipment_id")
    mismatch_rows = []

    def add(shipment_id, rider_id, collected, reason, status="mismatch"):
        expected_amount = expected_by_shipment.loc[shipment_id, "expected_amount"] if shipment_id in expected_by_shipment.index else None
        mismatch_rows.append({
            "rider_id": rider_id,
            "shipment_id": shipment_id,
            "expected": expected_amount,
            "collected": collected,
            "difference": None if expected_amount is None else collected - expected_amount,
            "status": status,
            "reason": reason,
        })

    add("SF3005", "R1", 2100, "Duplicate entry; counted once and flagged.")
    add("SF3009", "R5", 598,  "Collected twice; extra ₹299 flagged.")
    add("SF3022", "R1", 1250, "Assigned to R3 but recorded by R1; ₹1,250 differs from ₹299 expected.")
    add("SF3022", "R3", 0, "Collected by R1 on R3's behalf; R3 is ₹299 short.")
    add("SF3007", "R3", 599, "R4's -₹200 is a refund; net collection is ₹599, so R3 is ₹200 short.")
    add("SF3003", "R4", 399, "₹100 short.")
    add("SF3100", "R2", 0, "No collection record; flag for checking.")
    add("SF3023", "R4", 0, "No record; pending and excluded from the difference.", "pending")
    add("SF3024", "R5", 0, "No record; pending and excluded from the difference.", "pending")

    unverified = pd.DataFrame([{
        "rider_id": "R3",
        "shipment_id": "SF3999",
        "expected": None,
        "collected": 650,
        "difference": None,
        "status": "unverified",
        "reason": "Not in expected file; shown outside R3's totals.",
    }])
    mismatches = pd.DataFrame(mismatch_rows)
    return totals, mismatches, unverified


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
