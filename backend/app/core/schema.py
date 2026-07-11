"""
schema.py — CCTNS-Style Data Schema + Mapping Configuration
============================================================
The canonical schema for SUTRA, born speaking police vocabulary.
Also contains a mapping layer so a real KSP Excel maps on by editing
the COLUMN_MAP dictionary.

Hierarchy (first-class, drives drill-down AND deployment):
  State → District → Police Station (PS) → Beat

References:
  - CCTNS (Crime and Criminal Tracking Network & Systems) field names
  - IPC (Indian Penal Code) → BNS (Bharatiya Nyaya Sanhita) transition mapping
"""
from __future__ import annotations

# ── Canonical Table Schemas (DuckDB DDL) ──────────────────────

INCIDENTS_DDL = """
CREATE TABLE IF NOT EXISTS incidents (
    fir_no          VARCHAR PRIMARY KEY,   -- e.g. '0421/2026-JAY'
    crime_head      VARCHAR NOT NULL,       -- e.g. 'chain_snatching', 'burglary'
    ipc_sections    VARCHAR,                -- IPC section(s), comma-sep
    bns_sections    VARCHAR,                -- BNS equivalent(s)
    datetime_occurrence TIMESTAMP NOT NULL,
    datetime_reported   TIMESTAMP,
    district        VARCHAR NOT NULL,
    ps_jurisdiction VARCHAR NOT NULL,       -- Police Station name
    beat_no         INTEGER,
    lat             DOUBLE NOT NULL,
    lon             DOUBLE NOT NULL,
    mo_tags         VARCHAR,                -- JSON array string of MO tags
    investigation_status VARCHAR DEFAULT 'under_investigation',
    property_value  DOUBLE DEFAULT 0,
    victim_count    INTEGER DEFAULT 1,
    accused_ids     VARCHAR,                -- JSON array of accused_id refs
    description     VARCHAR
);
"""

ACCUSED_DDL = """
CREATE TABLE IF NOT EXISTS accused (
    accused_id      VARCHAR PRIMARY KEY,
    name            VARCHAR,
    age             INTEGER,
    gender          VARCHAR,                -- 'M' / 'F' / 'Other'
    criminal_history VARCHAR,               -- JSON array of past fir_no refs
    rowdy_sheeter   BOOLEAN DEFAULT FALSE,
    linked_accounts VARCHAR                 -- JSON array of account_id refs
);
"""

VICTIMS_DDL = """
CREATE TABLE IF NOT EXISTS victims (
    victim_id       VARCHAR PRIMARY KEY,
    fir_no          VARCHAR,
    age             INTEGER,
    gender          VARCHAR,
    socio_economic_band VARCHAR              -- 'low' / 'middle' / 'high'
);
"""

FINANCIAL_DDL = """
CREATE TABLE IF NOT EXISTS financial_accounts (
    account_id      VARCHAR PRIMARY KEY,
    owner_id        VARCHAR,                 -- accused_id or external
    bank_name       VARCHAR
);
"""

TRANSACTIONS_DDL = """
CREATE TABLE IF NOT EXISTS transactions (
    txn_id          VARCHAR PRIMARY KEY,
    src_account     VARCHAR NOT NULL,
    dst_account     VARCHAR NOT NULL,
    amount          DOUBLE NOT NULL,
    ts              TIMESTAMP NOT NULL
);
"""

POIS_DDL = """
CREATE TABLE IF NOT EXISTS pois (
    poi_id          VARCHAR PRIMARY KEY,
    poi_type        VARCHAR NOT NULL,        -- ATM, liquor_outlet, bus_stop, market, vacant_land
    lat             DOUBLE NOT NULL,
    lon             DOUBLE NOT NULL,
    city            VARCHAR,
    name            VARCHAR
);
"""

AUDIT_LOG_DDL = """
CREATE SEQUENCE IF NOT EXISTS audit_seq START 1;
CREATE TABLE IF NOT EXISTS audit_log (
    log_id          INTEGER DEFAULT nextval('audit_seq') PRIMARY KEY,
    ts              TIMESTAMP NOT NULL,
    user_id         VARCHAR,
    role            VARCHAR,
    action          VARCHAR NOT NULL,
    detail          VARCHAR,
    prev_hash       VARCHAR,
    row_hash        VARCHAR NOT NULL
);
"""

ALL_DDL = [
    INCIDENTS_DDL, ACCUSED_DDL, VICTIMS_DDL,
    FINANCIAL_DDL, TRANSACTIONS_DDL, POIS_DDL, AUDIT_LOG_DDL,
]

# ── Column Mapping (edit THIS to map a real KSP Excel) ────────
# Keys = canonical field names;  Values = likely column headers
# in a raw KSP / CCTNS Excel export.  ingestor.py uses this to
# fuzzy-match and rename columns on ingestion.

COLUMN_MAP: dict[str, list[str]] = {
    "fir_no":              ["FIR No", "FIR Number", "FIR_NO", "Case No"],
    "crime_head":          ["Crime Head", "Offence", "Crime Type", "Crime_Head"],
    "ipc_sections":        ["IPC Section", "IPC", "Section", "IPC_Section"],
    "bns_sections":        ["BNS Section", "BNS", "BNS_Section"],
    "datetime_occurrence": ["Date of Occurrence", "Occurrence Date", "Date_Occurrence", "Date Time"],
    "datetime_reported":   ["Date Reported", "Reported Date", "Date_Reported", "FIR Date"],
    "district":            ["District", "Dist", "District Name"],
    "ps_jurisdiction":     ["Police Station", "PS", "Station", "PS Name", "PS_Name"],
    "beat_no":             ["Beat", "Beat No", "Beat_No", "Beat Number"],
    "lat":                 ["Latitude", "Lat", "lat"],
    "lon":                 ["Longitude", "Lon", "Long", "lon", "lng"],
    "mo_tags":             ["MO", "Modus Operandi", "MO_Tags"],
    "investigation_status":["Status", "Investigation Status", "Case Status"],
    "property_value":      ["Property Value", "Loss Value", "Value", "Stolen Value"],
}

# ── IPC → BNS Transition Map (common sections) ───────────────
IPC_TO_BNS: dict[str, str] = {
    "302": "BNS 101",   # Murder
    "307": "BNS 109",   # Attempt to Murder
    "376": "BNS 63",    # Rape
    "379": "BNS 303",   # Theft
    "380": "BNS 305",   # Theft in dwelling
    "392": "BNS 309",   # Robbery
    "395": "BNS 310",   # Dacoity
    "420": "BNS 318",   # Cheating
    "406": "BNS 316",   # Criminal Breach of Trust
    "354": "BNS 74",    # Assault on woman
    "498A": "BNS 85",   # Cruelty by husband
    "304B": "BNS 80",   # Dowry death
    "506": "BNS 351",   # Criminal Intimidation
    "34":  "BNS 3(5)",  # Common intention
    "120B": "BNS 61",   # Criminal Conspiracy
}

# ── Crime Head → Typology ─────────────────────────────────────
CRIME_TYPOLOGY: dict[str, str] = {
    "chain_snatching":     "property",
    "burglary":            "property",
    "house_break_night":   "property",
    "house_break_day":     "property",
    "vehicle_theft":       "property",
    "robbery":             "violent",
    "dacoity":             "violent",
    "murder":              "violent",
    "attempt_murder":      "violent",
    "assault":             "violent",
    "kidnapping":          "violent",
    "cybercrime":          "cyber",
    "online_fraud":        "cyber",
    "cheating":            "economic",
    "cbt":                 "economic",
    "drug_trafficking":    "narcotics",
    "eve_teasing":         "crimes_against_women",
    "dowry_death":         "crimes_against_women",
    "domestic_violence":   "crimes_against_women",
}

# ── Karnataka Geography (used by generator + drill-down) ──────
KARNATAKA_DISTRICTS: dict[str, dict] = {
    "Bengaluru City": {
        "center": (12.9716, 77.5946),
        "stations": [
            {"name": "Jayanagar PS", "beats": 12, "center": (12.9250, 77.5838)},
            {"name": "Koramangala PS", "beats": 10, "center": (12.9352, 77.6245)},
            {"name": "Whitefield PS", "beats": 8, "center": (12.9698, 77.7500)},
            {"name": "Yeshwanthpur PS", "beats": 8, "center": (13.0220, 77.5440)},
            {"name": "HSR Layout PS", "beats": 8, "center": (12.9116, 77.6389)},
            {"name": "Indiranagar PS", "beats": 8, "center": (12.9784, 77.6408)},
            {"name": "Majestic PS", "beats": 10, "center": (12.9767, 77.5713)},
            {"name": "Yelahanka PS", "beats": 6, "center": (13.1005, 77.5963)},
            {"name": "Electronic City PS", "beats": 6, "center": (12.8399, 77.6770)},
            {"name": "Marathahalli PS", "beats": 8, "center": (12.9591, 77.6974)},
        ],
        "weight": 0.35,  # fraction of total incidents
    },
    "Mysuru": {
        "center": (12.2958, 76.6394),
        "stations": [
            {"name": "Devaraja PS", "beats": 8, "center": (12.3051, 76.6551)},
            {"name": "Nazarbad PS", "beats": 6, "center": (12.3100, 76.6400)},
            {"name": "Jayalakshmipuram PS", "beats": 6, "center": (12.3150, 76.6300)},
            {"name": "Kuvempunagar PS", "beats": 6, "center": (12.2800, 76.6200)},
        ],
        "weight": 0.15,
    },
    "Mangaluru": {
        "center": (12.9141, 74.8560),
        "stations": [
            {"name": "Mangaluru North PS", "beats": 6, "center": (12.9200, 74.8500)},
            {"name": "Mangaluru South PS", "beats": 6, "center": (12.8700, 74.8400)},
            {"name": "Surathkal PS", "beats": 6, "center": (12.9900, 74.7900)},
            {"name": "Bajpe PS", "beats": 4, "center": (12.9100, 74.8800)},
        ],
        "weight": 0.15,
    },
    "Hubballi-Dharwad": {
        "center": (15.3647, 75.1240),
        "stations": [
            {"name": "Hubballi PS", "beats": 8, "center": (15.3647, 75.1240)},
            {"name": "Dharwad PS", "beats": 6, "center": (15.4589, 75.0078)},
            {"name": "Gokul Road PS", "beats": 6, "center": (15.3700, 75.1100)},
        ],
        "weight": 0.15,
    },
    "Kalaburagi": {
        "center": (17.3297, 76.8343),
        "stations": [
            {"name": "Kalaburagi PS", "beats": 8, "center": (17.3297, 76.8343)},
            {"name": "Shahabad PS", "beats": 4, "center": (17.3200, 76.9400)},
            {"name": "Aland PS", "beats": 4, "center": (17.5600, 76.5700)},
        ],
        "weight": 0.10,
    },
    "Belagavi": {
        "center": (15.8497, 74.4977),
        "stations": [
            {"name": "Belagavi PS", "beats": 8, "center": (15.8497, 74.4977)},
            {"name": "Camp PS", "beats": 6, "center": (15.8600, 74.5100)},
        ],
        "weight": 0.05,
    },
    "Davangere": {
        "center": (14.4644, 75.9218),
        "stations": [
            {"name": "Davangere PS", "beats": 6, "center": (14.4644, 75.9218)},
            {"name": "Harihar PS", "beats": 4, "center": (14.5100, 75.8100)},
        ],
        "weight": 0.05,
    },
}

# ── MO Tags (MO Bureau–style) ────────────────────────────────
MO_TAGS = [
    "house_break_night", "house_break_day", "chain_snatch_2wheeler",
    "chain_snatch_foot", "pick_pocket", "vehicle_lift_2wheeler",
    "vehicle_lift_4wheeler", "atm_skimming", "online_phishing",
    "sim_swap_fraud", "knife_threat", "firearm_used",
    "gang_entry", "lone_wolf", "drug_peddling",
    "cyber_extortion", "impersonation", "land_grab",
]
