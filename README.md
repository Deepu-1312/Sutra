# SUTRA — State Unified Threat & Relationship Analytics

> **KSP Datathon 2026 · Challenge 2: AI-Driven Crime Analytics & Visualization Platform**  
> *"sutra" = thread — fitting for a link-analysis platform*

A state-grade crime intelligence platform for Karnataka State Police (SCRB). SUTRA replaces fragmented Excel silos with statistically rigorous spatial analytics, criminal network science, and explainable AI — all surfaced through a premium dark-mode UI that speaks **police vocabulary** (FIR, PS, Beat, SHO, MO, Rowdy-Sheeter), not statistical jargon.

---

## 🏆 Headline Metrics

| Metric | Value | Method |
|--------|-------|--------|
| **Predictive Accuracy Index (PAI)** | Computed on temporal holdout | Hawkes/ETAS + H3 hotspot surface |
| **Hit-Rate** | % of holdout-week crimes inside top-5% predicted beats | Validation panel (live) |
| **Organized ring detected** | Zero prior linkage in records | Louvain community + betweenness centrality |
| **Messy Excel ingested** | ~50k rows in under 5 seconds | Pandas pipeline + PS→centroid geocoding |
| **Planted signals auto-detected** | All 4 of 4 | Knox, Gi*, Louvain, Isolation Forest |
| **Bias-free RTM** | 0 past-crime features (grep-verified) | Environmental POIs only + SHAP |

> **Never claim "90% accuracy"** — only the PAI framing above. Every output is advisory with a logged human decision.

---

## 🔬 Analytical Methods vs. Naive Baselines

| Module | SUTRA Implementation | Naive Baseline | Criminological Advantage |
|--------|---------------------|----------------|--------------------------|
| **Hotspot Detection** | Getis-Ord Gi* + Local Moran's I (LISA) via `esda` on H3 res-8 hexes | Raw density heatmap | Statistical significance (z > 1.96, p < 0.05) not count; distinguishes HH/HL/LL/LH cluster types |
| **Emerging Hotspots** | Space-time cube × weekly bins → Gi* per bin → Mann-Kendall trend test → *new / intensifying / persistent / diminishing / sporadic* classes | "Crime went up this month" | Catches acceleration before it peaks; auto-classified alerts with police-language action text |
| **Near-Repeat Forecasting** | Knox space-time interaction test (Monte-Carlo p-value) + custom Hawkes/ETAS self-exciting point process | Pin map of past crimes | Validated space-time interaction; 7-day forward risk surface with PAI on temporal holdout |
| **Risk Terrain Modeling** | Environmental-only features (ATM density, liquor outlets, bus stops, markets, vacant land) + penalized logistic + SHAP | Past-crime overlay | Explainable; zero arrest-feedback-loop bias by design; answers "why here" from environment |
| **Criminal Network Analysis** | Degree + betweenness (kingpin) + eigenvector centrality; Louvain modularity community detection | Co-accused list / Excel pivot | Identifies brokers, organized groups, and multi-jurisdictional links invisible in FIR records |
| **Financial Trail** | Fan-out/fan-in graph over account transactions; cycle detection | Manual bank statement review | Automated money-path visualization linked to accused network |
| **Offender Risk Scoring** | Explainable function of criminal history + MO recurrence + network centrality — **zero demographics** | Gut feel / seniority | Auditable feature config rendered on-screen; fairness-by-design |
| **Anomaly Detection** | Isolation Forest on MO × location × time features | "Something looks off" | Quantified outlier score; flags rare MO combinations |
| **Validation** | PAI + hit-rate on a true temporal holdout (train earlier weeks, test held-out week) | "Looks right" | Quantified, reproducible prediction accuracy aligned with criminological standards |
| **Sociological Overlays** | Pearson correlation of crime density vs. unemployment, dropout rate, illumination, police visibility; Routine Activity Theory + Crime Pattern Theory overlays | Demographics correlation | Frames interventions sociologically; distinguishes place-based vs. person-based solutions |
| **Investigator Decision Support** | MO-similarity case matching + spatiotemporal lead generation + chronological case timeline | Manual search through registers | Surfaces hidden linkages and near-repeat leads in seconds |
| **Ask SUTRA (NLQ)** | Gemini function-calling → routes to correct analytical module → narrated evidence + action | Keyword search | English + Kannada text; context-aware follow-ups; deterministic fallback |

---

## 🏗️ Architecture

```
Client (React + Vite + TS + Tailwind)
  ├── MapLibre GL + deck.gl  → H3 hexes, Gi* significance, forecast surface
  ├── Cytoscape.js           → Network graph, Louvain communities, money trails
  ├── Apache ECharts         → Space-time trends, SHAP bars, PAI panel
  └── Ask SUTRA bar          → Gemini function-calling, EN+KN text, PDF export

Server (FastAPI + Pydantic v2)
  ├── JWT Auth + 4 roles (Investigator / Analyst / Supervisor / Policymaker)
  ├── Hash-chained audit log (tamper-evident)
  └── Standard response envelope: {result, evidence, recommended_action, meta}

Analytical Engine
  ├── spatial.py         → Gi* + LISA (esda + libpysal) on H3
  ├── emerging.py        → Space-time cube + Mann-Kendall (pymannkendall)
  ├── forecasting.py     → Knox test + Hawkes/ETAS
  ├── risk_terrain.py    → RTM env-only + SHAP (scikit-learn + shap)
  ├── network.py         → NetworkX + python-louvain centrality + communities
  ├── deployment.py      → Beat-wise patrol allocation (Deployment Advisor)
  ├── validation.py      → PAI + hit-rate on temporal holdout
  ├── sociology.py       → RAT/CPT overlays + Pearson correlation
  ├── decision_support.py→ Timeline + MO similarity + lead generation
  └── chat.py            → Gemini function-calling + deterministic fallback

Data Layer (DuckDB → swap to PostGIS for production)
  ├── schema.py          → CCTNS-style schema + column-mapping config
  ├── generator.py       → 60k seeded incidents + 4 planted signals
  └── ingestor.py        → Messy Excel/CSV → clean + quality report
```

| Layer | Technology | Notes |
|-------|-----------|-------|
| Frontend | React 18 + Vite + TypeScript + Tailwind | Premium dark-mode glassmorphism UI |
| Maps | MapLibre GL + deck.gl (H3HexagonLayer) | Diverging Gi* significance color scale |
| Graph | Cytoscape.js | Node size = centrality; color = Louvain community |
| Charts | Apache ECharts | Space-time, SHAP bars, PAI metrics |
| Animation | Framer Motion | Pulsing red-zone emerging hotspot alerts |
| Backend | FastAPI + Pydantic v2 + PyJWT | Async, typed, standard response envelope |
| Database | DuckDB | Repository interface → PostGIS-ready for production |
| Spatial stats | **esda + libpysal** (Gi*, LISA), h3-py, shapely | Never hand-rolled statistics |
| Forecast | pymannkendall + custom Hawkes/ETAS | No finicky external ETAS library |
| ML/XAI | scikit-learn + shap | RTM logistic regression + SHAP attributions |
| Network | networkx + python-louvain | Betweenness, eigenvector, Louvain |
| LLM | Gemini API (function-calling) | EN + Kannada text; deterministic fallback |
| PDF export | jsPDF (client-side) | Chat conversation → printable PDF |
| Deploy | Docker + Compose | One-command startup |

---

## 🚀 Quick Start

### One Command (Docker)
```bash
docker compose up --build
# Backend: http://localhost:8000
# Frontend: http://localhost:5173
```

### Manual
```bash
# Backend
cd backend
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000
# Auto-seeds ~60k incidents + planted signals on first run

# Frontend
cd frontend
npm install
npm run dev
```

---

## 🎯 Demo Accounts

| Username | Role | Password | Default View |
|----------|------|----------|-------------|
| `inspector_raj` | Investigator | `sutra2026` | Case-centric: network, leads, similar cases |
| `analyst_priya` | Analyst | `sutra2026` | Hotspots, trends, RTM, forecasts |
| `sp_kumar` | Supervisor | `sutra2026` | District drill-down, deployment plan |
| `igs_officer` | Policymaker | `sutra2026` | Strategic trends, sociology overlays |

---

## 🌱 Planted Signals (Ground Truth for Demo & Validation)

All 4 signals are seeded deterministically (RNG seed=42):

| Signal | Details | Module that detects it |
|--------|---------|----------------------|
| **Organized Ring** | 8 co-accused, 1 kingpin (rowdy-sheeter), shared accounts, chain-snatching MO, 25 FIRs across Bengaluru | Network → Louvain community |
| **Near-Repeat Burglary Wave** | 30 burglaries within 400m / 7 days in Koramangala | Knox test → Hawkes forecast |
| **Emerging Hotspot — Chain Snatching** | Escalating surge (+140% over 8 weeks) in Jayanagar Beat 4 | Mann-Kendall → alert feed |
| **Emerging Hotspot — Cybercrime** | Intensifying in Whitefield over 8 weeks | Mann-Kendall → alert feed |
| **Anomalous Incident** | Rare MO combo (firearm + impersonation + gang entry) at 3AM, high value, Kalaburagi | Isolation Forest |

---

## 📁 Project Structure

```
SUTRA/
├── backend/
│   ├── app/
│   │   ├── api/          # spatial, emerging, forecasting, network, rtm,
│   │   │                 # deployment, validation, sociology, decision_support, chat
│   │   ├── core/         # database, schema, generator, ingestor, envelope, logger
│   │   └── main.py       # FastAPI app + lifespan seeding
│   ├── demo_assets/      # messy_ksp_sample.xlsx + planted_signals.json
│   └── requirements.txt
├── frontend/
│   └── src/
│       ├── components/   # MapView, NetworkGraph, AskSutra, AuditLog,
│       │                 # SociologyOverlay, InvestigatorHub
│       ├── pages/        # Login, Dashboard (tab controller)
│       └── services/     # api.ts (typed axios wrappers)
├── docker-compose.yml
└── README.md
```

---

## ⚖️ Ethics & Governance

- **RTM** uses **zero past-crime features** — environment-only (grep-verified)
- **Offender scoring** excludes caste, religion, gender, age, socio-economic class — feature config rendered on-screen
- Every prediction carries an `advisory: true` flag and a **"human decides" banner**
- **Hash-chained audit log** — every query/action; each row hashes the previous row → tamper-evident
- **Fairness Panel** shows declared feature configs and data-coverage gaps (so under-reporting isn't mistaken for safety)
- Frame: *decision support for officers*, never autonomous enforcement

---

## 🎬 Demo Script (4 minutes)

1. **(0:30) The pain** — State map, empty. *"1100+ stations report in fragmented Excel."* Drag `messy_ksp_sample.xlsx` → Data-Quality Report → clean mapped state view in seconds. *(SCRB judge hooked)*
2. **(0:45) The alert** — A red zone pulses: *"SUTRA flagged chain-snatching intensifying in Jayanagar Beat 4 — Mann-Kendall trend test, not a guess."* Drill District→PS→Beat.
3. **(0:45) ★ Signature moment** — Type in **Kannada**: *"ಈ ಪ್ರದೇಶದಲ್ಲಿ ಅಪರಾಧ ಏಕೆ ಹೆಚ್ಚಿದೆ?"* → RTM + SHAP answers: *"ATM density + late-night liquor outlets"*. *(Explainability + Kannada in one beat)*
4. **(0:30) The network** — *"Are these FIRs connected?"* → graph blooms → Louvain ring highlights → kingpin node pulses → SUTRA narrates evidence trail.
5. **(0:45) What next** — 7-day Hawkes forecast → Deployment Advisor beat-allocation table. *"X% of next-week crimes fell in our top-5% predicted beats — PAI-validated."* Human-decides banner visible.
6. **(0:30) Accountability** — Export conversation to PDF; flash hash-chained audit log + Fairness Panel. *"Court-ready. Auditable. Advisory by design."*

---

*Built for the KSP Datathon 2026. Advisory by design — every prediction requires a human decision.*
