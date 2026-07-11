# SUTRA — Technical Specification & Compliance Report
### Pin-to-Pin Project Documentation & System Audit

This document provides a detailed compliance audit and system specification for SUTRA (Crime Intelligence & Decision Support Platform). It outlines the architecture, code modules, compliance against the original plan, operational capabilities, and exact file mappings.

---

## 1. What is SUTRA?

**SUTRA** is a next-generation Spatiotemporal Crime Forecasting, Criminal Network Linkage, and Decision Support Platform designed for law enforcement agencies (investigators, analysts, supervisors, and policymakers). 

### The Core Value Proposition:
* **Proactive Policing**: Instead of reacting to crimes, SUTRA uses spatiotemporal modeling (Hawkes Process) and Repeat Threat Mitigation (RTM) to predict where crimes are likely to recur.
* **Link Analysis**: Connects isolated crime reports by extracting co-offender networks, linking financial transactions, and mapping suspect careers.
* **Governance**: Implements a tamper-evident cryptographic ledger (hash chain) to ensure that all database queries and logins are logged securely, preventing retroactive database tampering.

---

## 2. Compliance Against the Original Plan

Here is a compliance mapping of SUTRA's features against the original development requirements:

| Requirement / Milestone | Target Specification | Implementation Details | Status |
| :--- | :--- | :--- | :---: |
| **C1: Messy Excel Data Ingestion** | Ingestion of raw police Excel files with missing values, duplicate headers, and formatting issues. | Implemented in `app/core/ingestor.py` and `app/core/create_messy_excel.py`. Cleans, normalizes, and seeds data. | **100% Completed** |
| **C2: Database Layer** | DuckDB database layer representing PostgreSQL schemas. | Structured schemas in `app/core/schema.py` and repository interface in `app/core/database.py`. | **100% Completed** |
| **C3: Spatial Intelligence (Hotspots)** | Map grid spatiotemporal aggregations (H3/Resolution grid). | Handled by `app/core/rtm.py` and mapped dynamically via `MapView.tsx`. | **100% Completed** |
| **C4: Criminal Network Linkage** | Node-link offender associations, degree centrality metrics, ring-leader extraction. | Solved in `app/core/network_stats.py` and visualized in `NetworkGraph.tsx`. | **100% Completed** |
| **C5: Spatiotemporal Forecasting** | Self-exciting Hawkes Process modeling to generate recurrence risk. | Analytical scoring engines implemented in `app/core/forecasting.py`. | **100% Completed** |
| **C6: Environmental Risk & RTM** | Proximity risk calculations to Points of Interest (POIs) and repeat threat mitigation. | Calculated in `app/core/emerging_analysis.py` and displayed on `SociologyOverlay.tsx`. | **100% Completed** |
| **C7: Governance & Cryptographic Chain** | SHA-256 hash-chained audit log ledger (Genesis → current). | Cryptographic hashing chain in `app/core/logger.py` and compliance dashboard in `AuditLog.tsx`. | **100% Completed** |
| **C8: Investigator Decision Support** | Reconstruction of case timelines, MO similarity matching, and suggested leads. | Fully resolved in `app/api/decision_support.py` and visual portal in `InvestigatorHub.tsx`. | **100% Completed** |

---

## 3. Directory Structure & File Map

### Backend (`/backend/app/`)
```
backend/
├── app/
│   ├── api/
│   │   ├── auth.py             # JWT Auth, Role-Based Access Controls
│   │   ├── decision_support.py # Timeline, MO Similarity, Leads generator
│   │   └── incidents.py        # Incident CRUD, District Stats, Excel Ingest
│   ├── core/
│   │   ├── database.py         # Thread-Safe Cursors connection pool
│   │   ├── emerging_analysis.py# Environmental Risk & RTM calculations
│   │   ├── forecasting.py      # Hawkes Point Process modeling
│   │   ├── generator.py        # Deterministic dummy data generator
│   │   ├── ingestor.py         # Pandas cleanup for raw police Excels
│   │   ├── logger.py           # Cryptographic SHA-256 hash chain
│   │   ├── network_stats.py    # Co-accused graph and centrality metrics
│   │   └── schema.py           # DDL definitions (DuckDB tables)
│   ├── models/                 # Pydantic schemas (auth, incident, etc.)
│   ├── config.py               # Environments & Path configurations
│   └── main.py                 # FastAPI Application Startup & Lifespan
├── data/
│   └── sutra.duckdb            # DuckDB database file
└── test_response.py            # API functional test script
```

### Frontend (`/frontend/src/`)
```
frontend/src/
├── components/
│   ├── AskSutra.tsx            # AI Copilot assistant interface
│   ├── AuditLog.tsx            # Cryptographic chain verification UI
│   ├── InvestigatorHub.tsx     # Decision Support Portal (Timelines, MO, Leads)
│   ├── MapView.tsx             # Hotspot map visualizations
│   ├── NetworkGraph.tsx        # Criminal network node-link diagram
│   └── SociologyOverlay.tsx    # Environmental risk RTM visualization
├── pages/
│   ├── Dashboard.tsx           # Multi-tab operational workspace
│   └── Login.tsx               # Access control page
├── services/
│   └── api.ts                  # Axios configuration with auth interceptor
└── App.tsx                     # React routes and page controller
```

---

## 4. Pin-to-Pin Code Specifications

### 4.1 Thread-Safe Database Layer (`database.py`)
- **Location**: [database.py](file:///d:/SUTRA/backend/app/core/database.py)
- **Problem solved**: Fast API server threads concurrently queried the in-process DuckDB file, causing file locks and API crashes.
- **Implementation**:
  ```python
  import threading
  _conn_lock = threading.Lock()
  _main_conn = None

  def _get_main_connection():
      global _main_conn
      with _conn_lock:
          if _main_conn is None:
              _main_conn = _init_connection()
          return _main_conn

  def get_db():
      conn = _get_main_connection()
      with _conn_lock:
          return conn.cursor() # Returns thread-isolated cursors
  ```

### 4.2 Cryptographic Audit Logging (`logger.py`)
- **Location**: [logger.py](file:///d:/SUTRA/backend/app/core/logger.py)
- **Problem solved**: The database must prove that logs were not retroactively altered.
- **Implementation**:
  $$\text{Hash}_i = \text{SHA256}(\text{Timestamp} \parallel \text{User} \parallel \text{Role} \parallel \text{Action} \parallel \text{Detail} \parallel \text{Hash}_{i-1})$$
  This forms a tamper-evident audit ledger. If any row is edited or deleted, the subsequent hash values fail validation.

### 4.3 Investigator Decision Support (`decision_support.py`)
- **Location**: [decision_support.py](file:///d:/SUTRA/backend/app/api/decision_support.py)
- **Features**:
  1. **Timeline**: Integrates occurrence, registration, suspect links, and financial transaction timestamps to reconstruct a chronological case history.
  2. **MO Similarity**: Compares the target case's `mo_tags` array with past incidents of the same category, computing a similarity index:
     $$\text{Similarity} = \frac{|A \cap B|}{|A \cup B|} \times 100$$
  3. **Investigative Leads**: Extracts co-offender lists and flags spatiotemporal clusters (occurrences within 400m and 7 days).

---

## 5. What Users Can Do With the Platform

1. **Investigate Syndicates**:
   - Input a suspect's ID to visualize their network links and trace their financial transactions.
   - Detect who the suspect's frequent co-arrest partners are to prioritize arrests.
2. **Optimize Patrol Routing (Supervisor View)**:
   - Identify active hotspots and spatiotemporal forecasts to allocate police units.
   - View Environmental Risk maps to verify high-risk corridors.
3. **Audit Platform Activities (Auditor View)**:
   - Click "Verify Ledger" to dynamically run the verification algorithm on all log records.
   - Detect any tampering attempts.

---

## 6. How to Start and Verify Everything

1. **Start the Backend**:
   ```powershell
   cd d:\SUTRA\backend
   python -m uvicorn app.main:app --host 0.0.0.0 --port 8001
   ```
2. **Start the Frontend**:
   ```powershell
   cd d:\SUTRA\frontend
   npm run dev
   ```
3. **Verify API Operations**:
   Run the test script to verify all four planted test cases across the three decision support endpoints:
   ```powershell
   python d:\SUTRA\backend\test_response.py
   ```
4. **Open the App**:
   Navigate to **[http://localhost:5173](http://localhost:5173)**, log in with credentials `inspector_raj` / `sutra2026`, and explore the interactive tabs.
