"""
create_messy_excel.py — Generate the demo's crafted messy Excel
================================================================
Creates messy_ksp_sample.xlsx with deliberately planted messiness:
merged-style inconsistencies, bad IPC codes, transliterated names,
missing coords, duplicate rows. Run once to create the demo asset.

Usage: python -m app.core.create_messy_excel
"""
from __future__ import annotations
import random
import pandas as pd
from pathlib import Path
from datetime import datetime, timedelta

OUTPUT = Path(__file__).resolve().parent.parent.parent / "demo_assets" / "messy_ksp_sample.xlsx"


def create():
    random.seed(99)
    rows = []

    stations = ["Jayanagar", "Koramangala PS", "Whitefield", "HSR Layout PS", "Yeshwanthpur"]
    crimes = ["Chain Snatching", "CHAIN SNATCHING", "chain snatching", "Burglary",
              "House Breaking (Night)", "Robbery", "Cyber Crime", "Online Fraud",
              "Murder", "Vehicle Theft", "cheating"]
    ipc_messy = ["Sec. 379", "379", "Section 380", "392", "302", "420", "Sec.354",
                 "498A", "IPC 379", "unknown"]

    for i in range(200):
        dt = datetime(2026, 1, 1) + timedelta(days=random.randint(0, 180))
        rows.append({
            "FIR No": f"{i+1:04d}/2026" if random.random() > 0.1 else "",  # 10% missing
            "Crime Head": random.choice(crimes),
            "IPC Section": random.choice(ipc_messy),
            "Date of Occurrence": dt.strftime("%d-%m-%Y") if random.random() > 0.15 else dt.strftime("%Y/%m/%d"),
            "District": random.choice(["Bengaluru City", "BENGALURU", "Bengaluru", "bengaluru city"]),
            "Police Station": random.choice(stations),
            "Beat No": random.randint(1, 12) if random.random() > 0.2 else "",
            "Latitude": round(12.9 + random.uniform(-0.1, 0.1), 6) if random.random() > 0.3 else "",
            "Longitude": round(77.6 + random.uniform(-0.1, 0.1), 6) if random.random() > 0.3 else "",
            "MO": random.choice(["chain_snatch_2wheeler", "", "House Break Night", "knife used"]),
            "Status": random.choice(["UI", "Under Investigation", "Chargesheeted", "Closed", ""]),
            "Property Value": random.choice([random.randint(1000, 500000), "", "NA", "nil"]),
        })

    # Add exact duplicates
    for _ in range(15):
        rows.append(random.choice(rows[:50]))

    df = pd.DataFrame(rows)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_excel(str(OUTPUT), index=False, engine="openpyxl")
    print(f"✅ Created messy Excel: {OUTPUT} ({len(df)} rows)")


if __name__ == "__main__":
    create()
