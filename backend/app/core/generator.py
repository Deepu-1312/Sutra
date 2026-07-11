"""
generator.py — Seeded Synthetic Karnataka Crime Data Generator
===============================================================
Produces ~60k incidents across Karnataka with realistic patterns and
deliberately planted signals for demo + validation.

Planted signals (ground truth → planted_signals.json):
1. Organized ring: ~8 co-accused, one kingpin, shared accounts/MO
2. Near-repeat burglary wave: ~400m / 7d cluster in one ward
3. Two emerging hotspots: chain-snatching surge + intensifying cybercrime
4. One anomalous incident: outlier combination of MO, location, timing

All RNG is seeded (SEED=42) for demo determinism (Rule F7).
"""
from __future__ import annotations
import json
import math
import random
import uuid
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

import numpy as np

from app.config import SEED, TOTAL_INCIDENTS, DEMO_ASSETS_DIR
from app.core.schema import (
    KARNATAKA_DISTRICTS, MO_TAGS, CRIME_TYPOLOGY, IPC_TO_BNS,
)

# ── Seeded RNG ─────────────────────────────────────────────────
_rng = random.Random(SEED)
_np_rng = np.random.default_rng(SEED)

# ── Constants ──────────────────────────────────────────────────
CRIME_HEADS = list(CRIME_TYPOLOGY.keys())
PROPERTY_CRIMES = [c for c, t in CRIME_TYPOLOGY.items() if t == "property"]
VIOLENT_CRIMES = [c for c, t in CRIME_TYPOLOGY.items() if t == "violent"]
CYBER_CRIMES = [c for c, t in CRIME_TYPOLOGY.items() if t == "cyber"]

# Diurnal weights (hour → relative probability)
DIURNAL = {
    "property": [0.3]*6 + [0.5]*2 + [0.4]*4 + [0.6]*2 + [0.8]*2 + [1.0]*4 + [1.5]*2 + [1.2]*2,
    "violent":  [0.8]*2 + [0.3]*4 + [0.4]*2 + [0.5]*4 + [0.6]*2 + [0.7]*2 + [1.0]*4 + [1.5]*2 + [1.2]*2,
    "cyber":    [0.2]*6 + [0.5]*2 + [1.0]*4 + [1.2]*2 + [1.0]*2 + [0.8]*2 + [0.6]*4 + [0.4]*2,
    "default":  [0.5]*6 + [0.7]*4 + [1.0]*4 + [0.9]*4 + [1.2]*4 + [0.8]*2,
}

# Time range: 1 year of data
START_DATE = datetime(2025, 7, 1)
END_DATE = datetime(2026, 6, 30)
TOTAL_DAYS = (END_DATE - START_DATE).days

# IPC sections per crime head (simplified)
CRIME_IPC: dict[str, str] = {
    "chain_snatching": "379", "burglary": "380", "house_break_night": "380",
    "house_break_day": "380", "vehicle_theft": "379", "robbery": "392",
    "dacoity": "395", "murder": "302", "attempt_murder": "307",
    "assault": "354", "kidnapping": "363", "cybercrime": "420",
    "online_fraud": "420", "cheating": "420", "cbt": "406",
    "drug_trafficking": "21A NDPS", "eve_teasing": "354",
    "dowry_death": "304B", "domestic_violence": "498A",
}


def _jitter(center: tuple[float, float], radius_km: float = 2.0) -> tuple[float, float]:
    """Add random jitter around a center point within radius_km."""
    angle = _rng.uniform(0, 2 * math.pi)
    r = _rng.uniform(0, radius_km) / 111.0  # rough deg conversion
    return (center[0] + r * math.cos(angle), center[1] + r * math.sin(angle))


def _pick_hour(typology: str) -> int:
    weights = DIURNAL.get(typology, DIURNAL["default"])
    return _rng.choices(range(24), weights=weights, k=1)[0]


def _pick_datetime() -> datetime:
    """Pick a random datetime with weekend boost."""
    day_offset = _rng.randint(0, TOTAL_DAYS - 1)
    dt = START_DATE + timedelta(days=day_offset)
    # Weekend boost
    if dt.weekday() >= 5 and _rng.random() < 0.3:
        day_offset = _rng.randint(0, TOTAL_DAYS - 1)
        dt = START_DATE + timedelta(days=day_offset)
    return dt


def _gen_fir(idx: int, ps_code: str) -> str:
    return f"{idx:05d}/2026-{ps_code[:3].upper()}"


def _gen_accused_id() -> str:
    return f"ACC-{uuid.uuid4().hex[:8].upper()}"


def _gen_account_id() -> str:
    return f"ACCT-{uuid.uuid4().hex[:10].upper()}"


# ── Main Generator ─────────────────────────────────────────────

def generate_all() -> dict[str, list[dict]]:
    """
    Generate all synthetic data tables. Returns dict with keys:
    incidents, accused, victims, financial_accounts, transactions, pois, planted_signals.
    """
    incidents: list[dict] = []
    accused_list: list[dict] = []
    victims_list: list[dict] = []
    accounts_list: list[dict] = []
    txns_list: list[dict] = []
    pois_list: list[dict] = []

    # Pre-generate accused pool
    accused_pool: list[str] = [_gen_accused_id() for _ in range(3000)]
    account_pool: list[str] = [_gen_account_id() for _ in range(500)]

    # ── Planted Signal 1: Organized Ring ──────────────────────
    ring_members = accused_pool[:8]
    kingpin = ring_members[0]
    ring_accounts = account_pool[:4]
    ring_mo = ["chain_snatch_2wheeler", "knife_threat"]

    # Create accused records for ring
    for i, acc_id in enumerate(ring_members):
        accused_list.append({
            "accused_id": acc_id,
            "name": f"Ring Member {i+1}",
            "age": _rng.randint(22, 45),
            "gender": "M",
            "criminal_history": json.dumps([]),
            "rowdy_sheeter": i == 0,  # kingpin is rowdy
            "linked_accounts": json.dumps(ring_accounts[:2] if i < 4 else [ring_accounts[_rng.randint(0,3)]]),
        })

    # Ring incidents: 25 FIRs in Bengaluru, co-accused subsets always include kingpin
    ring_firs = []
    for ri in range(25):
        subset = [kingpin] + _rng.sample(ring_members[1:], k=_rng.randint(2, 4))
        ps = KARNATAKA_DISTRICTS["Bengaluru City"]["stations"][_rng.randint(0, 3)]
        lat, lon = _jitter(ps["center"], 1.5)
        dt = START_DATE + timedelta(days=_rng.randint(60, 300))
        hour = _rng.randint(18, 23)
        dt = dt.replace(hour=hour, minute=_rng.randint(0, 59))
        fir = f"RING-{ri:03d}/2026-{ps['name'][:3].upper()}"
        ring_firs.append(fir)
        incidents.append({
            "fir_no": fir,
            "crime_head": "chain_snatching",
            "ipc_sections": "379",
            "bns_sections": "BNS 303",
            "datetime_occurrence": dt.isoformat(),
            "datetime_reported": (dt + timedelta(hours=_rng.randint(1, 12))).isoformat(),
            "district": "Bengaluru City",
            "ps_jurisdiction": ps["name"],
            "beat_no": _rng.randint(1, ps["beats"]),
            "lat": round(lat, 6),
            "lon": round(lon, 6),
            "mo_tags": json.dumps(_rng.sample(ring_mo, k=_rng.randint(1, 2))),
            "investigation_status": "under_investigation",
            "property_value": _rng.uniform(20000, 200000),
            "victim_count": 1,
            "accused_ids": json.dumps(subset),
            "description": "Planted: organized ring incident",
        })

    # ── Planted Signal 2: Near-Repeat Burglary Wave ───────────
    # ~30 burglaries within ~400m and 7 days in Koramangala
    wave_center = (12.935, 77.625)  # Koramangala
    wave_start = START_DATE + timedelta(days=200)
    nr_firs = []
    for wi in range(30):
        lat, lon = _jitter(wave_center, 0.4)
        dt = wave_start + timedelta(days=_rng.randint(0, 7), hours=_rng.randint(0, 5))
        fir = f"WAVE-{wi:03d}/2026-KOR"
        nr_firs.append(fir)
        incidents.append({
            "fir_no": fir,
            "crime_head": "burglary",
            "ipc_sections": "380",
            "bns_sections": "BNS 305",
            "datetime_occurrence": dt.isoformat(),
            "datetime_reported": (dt + timedelta(hours=_rng.randint(2, 8))).isoformat(),
            "district": "Bengaluru City",
            "ps_jurisdiction": "Koramangala PS",
            "beat_no": _rng.choice([3, 4, 5]),
            "lat": round(lat, 6),
            "lon": round(lon, 6),
            "mo_tags": json.dumps(["house_break_night"]),
            "investigation_status": "under_investigation",
            "property_value": _rng.uniform(50000, 500000),
            "victim_count": 1,
            "accused_ids": json.dumps([_rng.choice(accused_pool[50:100])]),
            "description": "Planted: near-repeat burglary wave",
        })

    # ── Planted Signal 3a: Emerging Hotspot — Chain Snatching ─
    # Surge in Jayanagar Beat 4 over last 8 weeks (increasing weekly)
    eh1_firs = []
    eh1_center = (12.925, 77.584)  # Jayanagar
    for week in range(8):
        count = 3 + week * 3  # escalating
        for ci in range(count):
            lat, lon = _jitter(eh1_center, 0.3)
            dt = END_DATE - timedelta(weeks=8-week, days=_rng.randint(0, 6))
            dt = dt.replace(hour=_rng.randint(17, 22), minute=_rng.randint(0, 59))
            fir = f"EH1-W{week}I{ci:02d}/2026-JAY"
            eh1_firs.append(fir)
            incidents.append({
                "fir_no": fir,
                "crime_head": "chain_snatching",
                "ipc_sections": "379",
                "bns_sections": "BNS 303",
                "datetime_occurrence": dt.isoformat(),
                "datetime_reported": (dt + timedelta(hours=1)).isoformat(),
                "district": "Bengaluru City",
                "ps_jurisdiction": "Jayanagar PS",
                "beat_no": 4,
                "lat": round(lat, 6),
                "lon": round(lon, 6),
                "mo_tags": json.dumps(["chain_snatch_2wheeler"]),
                "investigation_status": "under_investigation",
                "property_value": _rng.uniform(30000, 150000),
                "victim_count": 1,
                "accused_ids": json.dumps([]),
                "description": "Planted: emerging hotspot chain-snatching surge",
            })

    # ── Planted Signal 3b: Emerging Hotspot — Cybercrime ──────
    eh2_firs = []
    eh2_center = (12.970, 77.750)  # Whitefield
    for week in range(8):
        count = 2 + week * 2
        for ci in range(count):
            lat, lon = _jitter(eh2_center, 0.5)
            dt = END_DATE - timedelta(weeks=8-week, days=_rng.randint(0, 6))
            dt = dt.replace(hour=_rng.randint(9, 17), minute=_rng.randint(0, 59))
            fir = f"EH2-W{week}I{ci:02d}/2026-WHT"
            eh2_firs.append(fir)
            incidents.append({
                "fir_no": fir,
                "crime_head": "cybercrime",
                "ipc_sections": "420",
                "bns_sections": "BNS 318",
                "datetime_occurrence": dt.isoformat(),
                "datetime_reported": (dt + timedelta(hours=_rng.randint(1, 24))).isoformat(),
                "district": "Bengaluru City",
                "ps_jurisdiction": "Whitefield PS",
                "beat_no": _rng.choice([1, 2, 3]),
                "lat": round(lat, 6),
                "lon": round(lon, 6),
                "mo_tags": json.dumps(["online_phishing", "sim_swap_fraud"]),
                "investigation_status": "under_investigation",
                "property_value": _rng.uniform(100000, 2000000),
                "victim_count": 1,
                "accused_ids": json.dumps([]),
                "description": "Planted: emerging cybercrime hotspot",
            })

    # ── Planted Signal 4: Anomalous Incident ──────────────────
    anomaly_fir = "ANOM-001/2026-KLB"
    incidents.append({
        "fir_no": anomaly_fir,
        "crime_head": "robbery",
        "ipc_sections": "392",
        "bns_sections": "BNS 309",
        "datetime_occurrence": (START_DATE + timedelta(days=180)).replace(hour=3, minute=15).isoformat(),
        "datetime_reported": (START_DATE + timedelta(days=180, hours=6)).isoformat(),
        "district": "Kalaburagi",
        "ps_jurisdiction": "Kalaburagi PS",
        "beat_no": 1,
        "lat": 17.3297,
        "lon": 76.8343,
        "mo_tags": json.dumps(["firearm_used", "impersonation", "gang_entry"]),
        "investigation_status": "under_investigation",
        "property_value": 5000000,
        "victim_count": 3,
        "accused_ids": json.dumps([accused_pool[200]]),
        "description": "Planted: anomalous incident — rare MO combo, high value, unusual time/location",
    })

    # ── Background Incidents (~60k) ───────────────────────────
    fir_counter = 1000
    planted_count = len(incidents)
    target = TOTAL_INCIDENTS - planted_count

    for district_name, dinfo in KARNATAKA_DISTRICTS.items():
        dist_count = int(target * dinfo["weight"])
        stations = dinfo["stations"]
        for _ in range(dist_count):
            ps = _rng.choice(stations)
            crime = _rng.choice(CRIME_HEADS)
            typology = CRIME_TYPOLOGY.get(crime, "property")
            dt = _pick_datetime()
            hour = _pick_hour(typology)
            dt = dt.replace(hour=hour, minute=_rng.randint(0, 59))
            lat, lon = _jitter(ps["center"], 2.0)

            ipc = CRIME_IPC.get(crime, "379")
            bns = IPC_TO_BNS.get(ipc, "")
            mo = _rng.sample(MO_TAGS, k=_rng.randint(1, 3))
            n_accused = _rng.choices([0, 1, 2], weights=[0.3, 0.5, 0.2])[0]
            acc_ids = _rng.sample(accused_pool[100:], k=min(n_accused, len(accused_pool[100:])))

            fir_counter += 1
            incidents.append({
                "fir_no": _gen_fir(fir_counter, ps["name"]),
                "crime_head": crime,
                "ipc_sections": ipc,
                "bns_sections": bns,
                "datetime_occurrence": dt.isoformat(),
                "datetime_reported": (dt + timedelta(hours=_rng.randint(1, 48))).isoformat(),
                "district": district_name,
                "ps_jurisdiction": ps["name"],
                "beat_no": _rng.randint(1, ps["beats"]),
                "lat": round(lat, 6),
                "lon": round(lon, 6),
                "mo_tags": json.dumps(mo),
                "investigation_status": _rng.choice(["under_investigation", "charge_sheeted", "closed", "referred"]),
                "property_value": round(_rng.uniform(0, 500000), 2) if typology in ("property", "economic", "cyber") else 0,
                "victim_count": _rng.randint(1, 3),
                "accused_ids": json.dumps(acc_ids),
                "description": "",
            })

    # ── Accused (remaining pool with random records) ──────────
    for acc_id in accused_pool[8:500]:  # first 8 are ring members
        accused_list.append({
            "accused_id": acc_id,
            "name": f"Person-{acc_id[-6:]}",
            "age": _rng.randint(18, 60),
            "gender": _rng.choice(["M", "M", "M", "F"]),
            "criminal_history": json.dumps([]),
            "rowdy_sheeter": _rng.random() < 0.05,
            "linked_accounts": json.dumps([_rng.choice(account_pool)] if _rng.random() < 0.3 else []),
        })

    # ── Victims ───────────────────────────────────────────────
    for vi, inc in enumerate(incidents[:2000]):
        victims_list.append({
            "victim_id": f"VIC-{vi:06d}",
            "fir_no": inc["fir_no"],
            "age": _rng.randint(15, 75),
            "gender": _rng.choice(["M", "F"]),
            "socio_economic_band": _rng.choice(["low", "middle", "high"]),
        })

    # ── Financial Accounts + Transactions ─────────────────────
    for acc_id in account_pool[:100]:
        accounts_list.append({
            "account_id": acc_id,
            "owner_id": _rng.choice(accused_pool[:200]),
            "bank_name": _rng.choice(["SBI", "Canara Bank", "HDFC", "ICICI", "Axis"]),
        })

    # Ring financial trail: fan-out from kingpin account
    for ti in range(40):
        src = ring_accounts[0] if ti < 20 else ring_accounts[_rng.randint(0, 1)]
        dst = ring_accounts[_rng.randint(1, 3)] if ti < 20 else _rng.choice(account_pool[10:30])
        txns_list.append({
            "txn_id": f"TXN-RING-{ti:04d}",
            "src_account": src,
            "dst_account": dst,
            "amount": round(_rng.uniform(5000, 200000), 2),
            "ts": (START_DATE + timedelta(days=_rng.randint(60, 300))).isoformat(),
        })

    # Background transactions
    for ti in range(200):
        txns_list.append({
            "txn_id": f"TXN-BG-{ti:04d}",
            "src_account": _rng.choice(account_pool[:100]),
            "dst_account": _rng.choice(account_pool[:100]),
            "amount": round(_rng.uniform(500, 50000), 2),
            "ts": (START_DATE + timedelta(days=_rng.randint(0, TOTAL_DAYS))).isoformat(),
        })

    # ── POIs (for RTM — environmental features) ──────────────
    poi_types = ["ATM", "liquor_outlet", "bus_stop", "market", "vacant_land"]
    poi_counter = 0
    for district_name, dinfo in KARNATAKA_DISTRICTS.items():
        for ps in dinfo["stations"]:
            for _ in range(_rng.randint(8, 25)):
                lat, lon = _jitter(ps["center"], 2.5)
                poi_counter += 1
                pois_list.append({
                    "poi_id": f"POI-{poi_counter:05d}",
                    "poi_type": _rng.choice(poi_types),
                    "lat": round(lat, 6),
                    "lon": round(lon, 6),
                    "city": district_name,
                    "name": f"{_rng.choice(poi_types)}-{poi_counter}",
                })

    # ── Planted Signals Ground Truth ──────────────────────────
    planted = {
        "organized_ring": {
            "members": ring_members,
            "kingpin": kingpin,
            "accounts": ring_accounts,
            "fir_nos": ring_firs,
            "mo": ring_mo,
            "description": "8 co-accused, kingpin=ring_members[0], shared accounts, chain snatching MO",
        },
        "near_repeat_burglary_wave": {
            "center": list(wave_center),
            "radius_m": 400,
            "time_window_days": 7,
            "fir_nos": nr_firs,
            "ps": "Koramangala PS",
            "description": "30 burglaries within 400m and 7 days in Koramangala",
        },
        "emerging_hotspot_chain_snatching": {
            "center": list(eh1_center),
            "ps": "Jayanagar PS",
            "beat": 4,
            "fir_nos": eh1_firs,
            "trend": "intensifying",
            "description": "Chain snatching surge escalating over 8 weeks in Jayanagar Beat 4",
        },
        "emerging_hotspot_cybercrime": {
            "center": list(eh2_center),
            "ps": "Whitefield PS",
            "fir_nos": eh2_firs,
            "trend": "intensifying",
            "description": "Cybercrime hotspot intensifying over 8 weeks in Whitefield",
        },
        "anomalous_incident": {
            "fir_no": anomaly_fir,
            "description": "High-value robbery with rare MO combo (firearm+impersonation+gang) at 3AM in Kalaburagi",
        },
    }

    return {
        "incidents": incidents,
        "accused": accused_list,
        "victims": victims_list,
        "financial_accounts": accounts_list,
        "transactions": txns_list,
        "pois": pois_list,
        "planted_signals": planted,
    }


def seed_database(db) -> dict[str, int]:
    """Generate all data and insert into DuckDB via fast pandas bulk insert. Returns row counts."""
    import pandas as pd

    data = generate_all()
    counts = {}

    for table in ["incidents", "accused", "victims", "financial_accounts", "transactions", "pois"]:
        rows = data[table]
        if not rows:
            counts[table] = 0
            continue
        df = pd.DataFrame(rows)
        # DuckDB can insert directly from a DataFrame
        db.execute(f"INSERT INTO {table} SELECT * FROM df")
        counts[table] = len(rows)

    # Write planted_signals.json
    Path(DEMO_ASSETS_DIR).mkdir(parents=True, exist_ok=True)
    with open(DEMO_ASSETS_DIR / "planted_signals.json", "w") as f:
        json.dump(data["planted_signals"], f, indent=2)

    counts["planted_signals"] = len(data["planted_signals"])
    return counts

