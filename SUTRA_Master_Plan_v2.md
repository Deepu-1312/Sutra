# SUTRA — Master Plan v2 (Final Foundation Document)
### KSP Datathon 2026 · Challenge 2: AI-Driven Crime Analytics & Visualization Platform
**SUTRA** = *State Unified Threat & Relationship Analytics* ("sutra" = thread — fitting for link analysis)

> This is the single source of truth. It merges the original architecture, all mentor corrections (esda-only stats, H3 hexes, PAI validation, environment-only RTM, demo determinism), and the five foundation-stage structural changes (police-vocabulary data model, action envelope, ingestion-as-headline, Deployment Advisor, declared-features fairness). Build from this document only.

---

# PART A — STRATEGY

## A1. Winning Thesis
Judges = senior police officers (score **operational realism**) + SCRB/technical officers (score **does it kill our Excel-silo pain**) + data scientists (score **rigor**). We win by giving each judge type their own reason to score us high:

| Judge | What convinces them | Where it lives in SUTRA |
|---|---|---|
| Police officer | Beat-level actions, police vocabulary, deployment plans | Action envelope, Deployment Advisor, CCTNS-style fields |
| SCRB officer | Messy Excel → clean state view in seconds | Ingestion module + data-quality report screen |
| Data scientist | Named methods + validated numbers | esda Gi*/LISA, Knox, Hawkes, RTM+SHAP, Louvain, **PAI** |

## A2. The Moat (non-negotiable differentiators)
1. **Statistically rigorous hotspots** — Getis-Ord Gi* + Local Moran's I (LISA) from `esda`. Never a naive heatmap, never hand-rolled.
2. **Emerging Hotspot Analysis** — space-time cube + Mann-Kendall → hexes classified *new / intensifying / persistent / diminishing / sporadic*, rendered as pulsing red-zone alerts.
3. **Near-repeat + forecast** — Knox space-time test + custom Hawkes/ETAS self-exciting model → 7-day forward risk surface.
4. **Risk Terrain Modeling (RTM)** — environment-only features (ATMs, liquor outlets, bus stops, markets, vacant land) + SHAP. Explains *why here*; dodges the feedback-loop bias critique **by design**.
5. **Social Network Analysis** — betweenness = kingpin, eigenvector = influence, Louvain = organized-group detection.
6. **Validation numbers** — PAI + hit-rate on a temporal holdout. "X% of next-week crimes fell in our top-5% predicted beats."
7. **Insight → Action everywhere** — every module ends in a recommended police action, not a chart.
8. **Explainability + governance** — evidence trails, declared-feature fairness panel, hash-chained (tamper-evident) audit log, human-in-the-loop framing.
9. **Ask SUTRA** — Gemini function-calling bar (English + Kannada text, voice optional), context-aware follow-ups, PDF export.

## A3. Priority Ladder (scope discipline)
**Core (must be demo-solid, in order):**
1. Planted-signal synthetic data + messy-Excel ingestion showcase
2. Gi*/LISA + Emerging Hotspot alerts
3. Network + Louvain (the case-cracking moment)
4. Knox/Hawkes forecast + RTM/SHAP + **PAI validation**
5. Deployment Advisor (beat-level patrol plan)
6. Ask SUTRA bar (with deterministic fallback)

**Polish tier (only after core is solid):** financial trail, anomaly detection, full 4-role RBAC + PII masking, sociological overlays, voice/Kannada speech, case summaries & similar-case retrieval.

## A4. Pre-Build Checklist (answer BEFORE Phase 1)
- [ ] Does the datathon provide a real/sample KSP dataset? → If yes, clone its schema exactly in `schema.py` and inject planted signals INTO it.
- [ ] Is there a mandatory submission format (deck template / video / repo rules)? Previous KSP editions had one — check the dashboard now, not at hour 46.
- [ ] Does deploying on Catalyst by Zoho (event partner) earn favor? Verify in rules; if yes, prep that deploy path.

---

# PART B — ARCHITECTURE

## B1. System Diagram
```mermaid
graph TD
    subgraph Client [Frontend — React + Vite + TS + Tailwind]
        Shell[App Shell + Role Dashboards]
        Map[MapLibre GL + deck.gl — H3 hexes, Gi* significance, forecast surface]
        Graph[Cytoscape.js — network, communities, money trails]
        Charts[Apache ECharts — trends, space-time, SHAP factors]
        Ask[Ask SUTRA bar — text/voice, EN+KN, PDF export]
        DQ[Data-Quality Report Screen]
        Fair[Fairness Panel + Audit Log Viewer]
    end

    subgraph Server [Backend — FastAPI]
        Router[API Router — standard response envelope]
        Auth[JWT Auth + Roles]
        Audit[Hash-Chained Audit Logger]
        Agent[Gemini Tool-Calling Agent + deterministic fallback]
    end

    subgraph Engine [Analytical Engine]
        ST[Hotspots: esda Gi* + LISA on H3]
        EH[Emerging: space-time cube + Mann-Kendall]
        NR[Near-Repeat: Knox test]
        FC[Forecast: custom Hawkes/ETAS]
        RTM[RTM env-only + SHAP]
        SNA[NetworkX + Louvain]
        DEP[Deployment Advisor — beat allocation]
        VAL[Validation: PAI + hit-rate on temporal split]
        FIN[Financial trail (polish)]
        ANO[Anomaly: Isolation Forest (polish)]
    end

    subgraph Data [Data Layer]
        DB[(DuckDB — repository interface → PostGIS-ready)]
        GEN[Synthetic Generator — planted signals, seeded]
        ING[Messy Excel/CSV Ingestor + quality report]
        SCH[schema.py — CCTNS-style schema-mapping config]
    end

    Client -->|REST| Server
    Server --> Engine
    Server --> Agent
    Agent -->|routes to| Engine
    Engine --> DB
    GEN --> DB
    ING --> DB
    SCH --- ING
    SCH --- GEN
```

## B2. The Standard Response Envelope (foundation change — every analytical endpoint)
```json
{
  "result":  { "...module-specific payload (hexes, graph, scores)..." },
  "evidence": ["FIR-2026-BLR-04412", "FIR-2026-BLR-04471", "feature: ATM density (SHAP +0.31)"],
  "recommended_action": {
    "text": "Reinforce Beat 7, Jayanagar PS, 19:00–23:00 for next 7 days; notify SHO.",
    "target": {"district": "Bengaluru City", "station": "Jayanagar PS", "beat": 7},
    "basis": "Top-decile Hawkes forecast cells intersect Beat 7; PAI-validated model."
  },
  "meta": {"method": "Getis-Ord Gi* (esda)", "confidence": "z=3.1, p<0.01", "advisory": true}
}
```
Because this envelope exists from day one: every module automatically closes the insight→action loop, Ask SUTRA narrates actions for free, and the evidence trail is structural, not bolted on.

## B3. Data Model — Police-Vocabulary First (foundation change)
Schema is born speaking CCTNS/police language. `schema.py` holds the canonical schema + a mapping layer so a real KSP Excel maps on by editing one file.

**Hierarchy (first-class, drives drill-down AND deployment):** State → District → Police Station (PS) → **Beat**.

**Incident (FIR-centric):** `fir_no` (e.g. `0421/2026` + PS code), `crime_head` & `ipc_bns_sections` (with IPC→BNS transition mapping), `datetime_occurrence`, `datetime_reported`, `district`, `ps_jurisdiction`, `beat_no`, `lat`, `lon`, `mo_tags[]` (MO-Bureau style: e.g. `house_break_night`, `chain_snatch_2wheeler`), `investigation_status`, `property_value`.
**Accused:** `accused_id`, demographics (age/gender only — see fairness), `criminal_history[]`, `rowdy_sheeter_flag`, `linked_account_ids[]`.
**Victim:** `victim_id`, demographics, socio-economic band.
**Financial:** `account_id`, `transactions[]` (src, dst, amount, ts).
**POIs (for RTM):** type ∈ {ATM, liquor_outlet, bus_stop, market, vacant_land}, lat/lon, city.

**UI language rule:** user-facing labels use police vocabulary (FIR, PS, beat, SHO, MO, rowdy-sheeter); statistical terms (z-score, Gi*, SHAP) live in a "Methodology" layer/tooltip. Judges must see their world, not ours.

## B4. Tech Stack
| Layer | Choice | Notes |
|---|---|---|
| Frontend | React 18 + Vite + TS + Tailwind | |
| Maps | MapLibre GL + deck.gl (H3HexagonLayer) | Diverging Gi* significance scale — never raw heatmap |
| Graph | Cytoscape.js | node size=centrality, color=Louvain community |
| Charts | Apache ECharts | trends, space-time, SHAP bars |
| Animation | framer-motion | pulsing red-zone alerts |
| Backend | FastAPI + Pydantic v2 + PyJWT | async, typed |
| DB | DuckDB behind a repository interface | pitch: swaps to PostgreSQL+PostGIS for production |
| Spatial stats | **esda + libpysal** (Gi*, LISA), h3-py, shapely, pyproj | **Rule: never hand-roll the statistics.** GDAL is the real install risk, not these — read boundaries as plain GeoJSON, pin versions |
| Trend/forecast | pymannkendall/statsmodels; **custom Hawkes/ETAS** | custom > `tick` (finicky installs) |
| ML/XAI | scikit-learn, **shap** | RTM = penalized logistic or GBM |
| Network | networkx + python-louvain | |
| LLM | Gemini API (function calling) | native to Antigravity; EN + Kannada text |
| Voice/lang | Web Speech API optional; **Bhashini stubbed = "Bhashini-ready"** | never stake a demo moment on Kannada ASR |
| PDF | jsPDF (client-side chat export) | |
| Deploy | Docker + compose; Catalyst by Zoho / Cloud Run path noted | one-command startup |

## B5. Folder Structure
```
SUTRA/
├── backend/
│   ├── app/
│   │   ├── main.py, config.py
│   │   ├── api/
│   │   │   ├── auth.py, incidents.py
│   │   │   ├── spatial.py          # Gi* + LISA (esda)
│   │   │   ├── emerging.py         # space-time cube + Mann-Kendall
│   │   │   ├── forecasting.py      # Knox + Hawkes
│   │   │   ├── risk_terrain.py     # RTM env-only + SHAP
│   │   │   ├── network.py          # SNA + Louvain
│   │   │   ├── deployment.py       # ★ Deployment Advisor
│   │   │   ├── validation.py       # ★ PAI + hit-rate
│   │   │   ├── financial.py, offender.py   # polish tier
│   │   │   └── chat.py             # Gemini agent + fallback router
│   │   ├── core/
│   │   │   ├── database.py         # DuckDB repository interface
│   │   │   ├── schema.py           # ★ CCTNS-style schema + mapping config
│   │   │   ├── generator.py        # synthetic data + planted signals (seeded)
│   │   │   ├── ingestor.py         # messy Excel pipeline + quality report
│   │   │   ├── envelope.py         # ★ standard response envelope
│   │   │   └── logger.py           # hash-chained audit log
│   │   ├── models/                 # pydantic schemas
│   │   └── services/gemini.py, bhashini.py (stub)
│   ├── tests/, requirements.txt, Dockerfile
│   └── demo_assets/
│       ├── messy_ksp_sample.xlsx   # ★ crafted messy Excel (demo opener)
│       └── planted_signals.json    # ground truth for validation & demo
├── frontend/
│   ├── public/data/                # Karnataka GeoJSON boundaries
│   └── src/
│       ├── components/ MapView, NetworkGraph, ChatBar, AnalyticsPanel,
│       │               DataQualityReport, DeploymentPlan, FairnessPanel, AuditLog
│       ├── pages/ Login, Investigator, Analyst, Supervisor, Policymaker
│       ├── services/ api.ts, voice.ts
│       └── context/ AuthContext.tsx
├── docker-compose.yml
└── README.md                        # names every method vs naive baseline + headline metrics
```

---

# PART C — ANALYTICAL MODULES (spec)

**C1. Ingestion Showcase (headline module, not plumbing).** `ingestor.py` cleans a deliberately messy Excel — merged cells, inconsistent IPC codes, transliterated Kannada names, missing coordinates, duplicates — normalizes to `schema.py`, geocodes (lat/lon or PS→centroid), and emits a **Data-Quality Report screen**: rows ingested / fixed / geocoded / deduped / flagged. `demo_assets/messy_ksp_sample.xlsx` is a checked-in crafted file. *This is the demo's opening punch for the SCRB judge.*

**C2. Hotspots.** Aggregate to **H3 res 8–9 hexes, scoped per district/city** (never one statewide fine grid). Weights via `libpysal` (Queen/KNN on hex centroids). `esda.getisord.G_Local` → z-scores (|z|>1.96 significant, >2.58 strong); `esda.moran.Moran_Local` → HH/LL/HL/LH. Drill-down District→PS→Beat.

**C3. Emerging Hotspots.** Space-time cube (hex × weekly bins) → Gi* per bin → Mann-Kendall per hex → classes *new/intensifying/persistent/diminishing/sporadic*. Alert feed sorted by intensification; intensifying/new hexes pulse red. Alert text in police language: "Chain-snatching **intensifying** in Beat 4, Jayanagar PS — +140% vs 8-week average. Recommended: notify SHO, reinforce evening beat."

**C4. Near-Repeat + Forecast.** **Knox test** (Monte-Carlo, report significant space/time bands + p-value). **Custom Hawkes/ETAS** → 7-day forward risk surface per hex for property crime. Always labeled *advisory, not deterministic*.

**C5. Risk Terrain Modeling.** Features per hex = distance/density to POI types ONLY. **Hard rule: zero past-crime features** (grep-enforced). Penalized logistic or GBM → risk surface; SHAP top factors per hex ("risk driven by ATM density + late-night liquor outlets"). This is the ethics showpiece: it answers "why here" from environment, immune to the arrest-feedback-loop critique.

**C6. Criminal Network.** Nodes = accused/victims/locations/accounts/FIRs; edges = co-accused/same-MO/shared-location/money-transfer. Degree + **betweenness** (kingpin) + eigenvector; **Louvain** → candidate organized groups. UI: expand-on-click, community coloring, "Detect Organized Groups" action. Repeat-offender profile links one person across jurisdictions with MO history.

**C7. ★ Deployment Advisor (Phase 4.5 — insight→operations).** Converts top-decile forecast hexes into a **beat-wise patrol allocation table**: beat, PS, recommended hours (from diurnal pattern of that crime head), expected coverage % of predicted risk. Output = the thing a Supervisor prints on Monday morning. (The 2024 KSP edition explicitly asked for deployment-plan suggestion — this desire persists.)

**C8. ★ Validation.** Temporal split (train earlier weeks, test held-out week). Report **PAI** and **hit-rate** for hotspot + forecast surfaces, shown in a UI panel AND as README headline: "X% of next-week crimes fell in our top-5% predicted beats (PAI=Y)." Also verify all 4 planted signals are auto-detected — planted signals are the test harness, not just demo fuel.

**C9. Offender Risk Scoring (declared features).** Score = explainable function of criminal history + MO recurrence + network centrality. Feature list lives in a **visible config** rendered verbatim on the Fairness Panel — never caste/religion/community/demographics. Every score shows contributing factors.

**C10. Ask SUTRA.** Gemini function-calling with an explicit tool registry (~8 tools): `get_hotspots`, `get_emerging_alerts`, `get_network(entity)`, `detect_groups`, `get_forecast`, `explain_risk(hex)`, `get_deployment_plan`, `rank_offenders`, `similar_cases(fir)`. Gemini picks tool → we execute → Gemini narrates result + evidence + recommended action. **Reliability:** deterministic keyword→tool fallback if Gemini misroutes/fails; canned demo query set hard-wired as a safety net. English + **Kannada text** (demo this path); voice optional and never demo-critical. Context-aware follow-ups; jsPDF chat export.

**C11. Governance.** Hash-chained audit log (every query/action; each row hashes the previous → "tamper-evident"). Fairness Panel = declared feature configs + data-coverage map (so under-reporting isn't mistaken for safety) + "human decides" banner on every prediction. Role-scoped PII masking (polish tier).

**Polish tier:** C12 Financial trail (fan-in/fan-out, cycles, money-path visual). C13 Anomaly (Isolation Forest → planted anomaly). C14 Sociological overlays framed by Routine Activity / Crime Pattern Theory. C15 Case summaries + similar-case retrieval (vector similarity on MO+entities).

---

# PART D — BUILD PHASES (each ends with a hard "Done when")

**Phase 1 — Foundation + Data.** FastAPI skeleton, DuckDB repository, `schema.py` (CCTNS-style + mapping), **envelope.py**, hash-chained audit logger, JWT stub. Seeded generator: ~60k incidents across Bengaluru/Mysuru/Mangaluru/Hubballi-Dharwad/Kalaburagi with diurnal/weekend/seasonal patterns, beats, MO tags, accounts. **Planted signals** (ground truth → `planted_signals.json`): organized ring (~8 co-accused, one kingpin, shared accounts/MO), near-repeat burglary wave (~400m/7d in one ward), two emerging hotspots (chain-snatching surge; intensifying cybercrime), one anomalous incident. Craft `messy_ksp_sample.xlsx`. Frontend shell + login + Karnataka map with incidents + audit panel.
*Done when:* one command launches all; map shows incidents; messy Excel ingests with a quality report; planted_signals.json exists; audit rows hash-chain.

**Phase 2 — Spatial core.** C2 + C3 with esda; deck.gl significance map; LISA view; drill-down; pulsing alert feed with action text.
*Done when:* both planted emerging hotspots top the alert feed automatically; Gi* map visibly ≠ raw density.

**Phase 3 — Network.** C6 full.
*Done when:* planted ring = one Louvain community; planted kingpin = top betweenness node; visible in graph in 2 clicks.

**Phase 4 — Predict + Explain + Validate.** C4, C5, C8, C9.
*Done when:* near-repeat wave → forward risk surface; RTM SHAP works with zero crime features (grep-verified); validation panel shows PAI + hit-rate on a real temporal split.

**Phase 4.5 — Deployment Advisor.** C7.
*Done when:* forecast → printable beat-wise allocation table with hours and coverage %.

**Phase 5 — Ask SUTRA.** C10 full, with fallback + canned set.
*Done when:* all canned demo questions (incl. ≥1 Kannada text question) return correct visual + narrated evidence + action, with external voice services OFF; chat exports to PDF.

**Phase 6 — Polish (stop when time runs out, in this order):** Fairness Panel → full RBAC + PII masking → financial trail → anomaly → sociological overlays → case summaries → deploy (Docker finalized, Catalyst/Cloud Run path) → README with methods-vs-baseline table + headline metrics.

---

# PART E — DEMO SCRIPT (~4 min; build the product to make THIS land)

1. **The pain (0:30).** State map, empty. "1100+ stations report in fragmented Excel." Drag in `messy_ksp_sample.xlsx` → Data-Quality Report → clean mapped state view in seconds. *(SCRB judge hooked.)*
2. **The alert (0:45).** A red zone **pulses**: "SUTRA flagged chain-snatching *intensifying* in Beat 4, Jayanagar — Emerging Hotspot Analysis with a Mann-Kendall trend test, not a guess." Drill District→PS→Beat.
3. **★ Signature moment (0:45).** Type in **Kannada**: "are these three FIRs connected?" → network blooms → Louvain ring highlights → kingpin node pulses → SUTRA narrates the evidence trail. *(Cinema + rigor in one beat. Rehearse until flawless; script exact words.)*
4. **Why here (0:30).** "Why is this area risky?" → RTM + SHAP: "ATM density + late-night liquor outlets" — environment, not arrest history. *(Preempts the bias question before it's asked.)*
5. **What next (0:45).** 7-day Hawkes forecast → **Deployment Advisor** beat-allocation table. "X% of next week's crimes fell in our top-5% predicted beats — PAI validated on a holdout." Human-decides banner visible.
6. **Accountability (0:30).** Export the conversation to PDF; flash the hash-chained audit log and Fairness Panel. "Court-ready. Auditable. Advisory by design."

**Rehearsed answers (word-for-word, before demo day):**
- *"Isn't predictive policing biased?"* → "It has a documented feedback-loop problem — SUTRA avoids it by design: RTM predicts from environment, never past arrests; offender scoring uses behavior and network position, never community/caste/religion — and the feature list is rendered on-screen; every output is advisory with a logged human decision."
- *"Will this integrate with our systems?"* → "Schema-mapping config with CCTNS-compatible fields — a real export maps on by editing one file; DuckDB swaps to PostGIS; Bhashini-ready for languages. Pilot plan: one district, 3 months, SCRB analyst training."

**Headline metrics to place in deck + README (this exact style):**
- "X% of next-week crimes fell in our top-5% predicted beats (PAI = Y)."
- "Detected an organized ring with zero prior linkage in the records."
- "Ingested a 50k-row messy Excel in under N seconds."
Never claim "predicts crime with 90% accuracy" — only the PAI framing.

---

# PART F — GLOBAL RULES FOR THE BUILDING LLM (pin verbatim)

1. Gi*/LISA come from `esda` + `libpysal` only. Never reimplement the statistics — our credibility dies with a wrong z-score.
2. GDAL/Fiona is the real install risk. Solve IO with plain GeoJSON + shapely + pinned versions — never by hand-coding stats.
3. No predictive feature is "done" without a validation number on a temporal holdout (PAI/hit-rate).
4. RTM: environmental features only. Zero past-crime predictors, ever.
5. Respect the priority ladder (A3). Polish tier waits until the core six are demo-solid.
6. Spatial unit = H3 res 8–9, scoped per district/city. Never a statewide fine grid.
7. Demo determinism: seeded RNG, planted signals as the test harness, deterministic fallback for Ask SUTRA, no demo moment depends on a flaky external service.
8. Every analytical endpoint returns the standard envelope: `{result, evidence, recommended_action, meta}`.
9. UI speaks police (FIR, PS, beat, SHO, MO, rowdy-sheeter); statistics live in methodology tooltips.
10. Before coding each phase: output a 5-line plan + file list for approval, then build.

# PART G — FINAL PRE-SUBMISSION CHECKLIST
- [ ] Re-read submission rules (format/template/video) — mandatory formats disqualify strong teams every year.
- [ ] Grep: no hand-rolled z-scores; no crime features in RTM.
- [ ] All 4 planted signals auto-detected by the right modules.
- [ ] Validation panel + README show PAI/hit-rate.
- [ ] Canned Ask-SUTRA queries pass with external voice OFF; ≥1 Kannada text query works.
- [ ] Deployment Advisor produces a beat table from the live forecast.
- [ ] Audit log hash-chains; Fairness Panel renders declared feature configs.
- [ ] One-command startup on a clean machine; demo rehearsed end-to-end ≥3 times on the actual demo laptop.
- [ ] README: every method named vs its naive baseline + the three headline metrics.
