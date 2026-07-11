# SUTRA — Antigravity Master Build Prompt
### KSP Datathon 2026 · Challenge 2: AI-Driven Crime Analytics & Visualization Platform

> Paste everything below the line into Antigravity as the initial mission. It is written as a spec for an agentic coder: architecture, the criminological "moat" methods, phased plan, and acceptance criteria. Replace names/keys where noted. Change the product name if you like — **SUTRA** = *State Unified Threat & Relationship Analytics* (sutra = "thread," fitting for link analysis).

---

## 0. MISSION & WINNING THESIS

You are building **SUTRA**, a state-grade Crime Intelligence & Analytics platform for the Karnataka State Police State Crime Records Bureau (SCRB), for a national datathon we intend to **win**.

The judging panel includes senior police officers, data scientists, and likely criminologists. Generic dashboards lose. **We win on analytical rigor + explainability + a demo that visibly cracks a case.** Every analytical feature must be grounded in a named, defensible method from spatial criminology or network science — never "we ran a random forest." The platform must be beautiful, fast, and tell a *story*, not just plot dots.

**Non-negotiable differentiators (build these, they are the moat):**
1. Statistically rigorous hotspots (Getis-Ord Gi*, Local Moran's I / LISA) — not naive heatmaps.
2. **Emerging Hotspot Analysis** over a space-time cube → auto-classify each area as *new / intensifying / persistent / diminishing / sporadic*. This directly powers "Emerging Trend Alerts."
3. **Near-repeat / space-time forecasting** (Knox test + a self-exciting point-process model) → "these grid cells are elevated for the next 7 days." This is the real basis of predictive policing.
4. **Risk Terrain Modeling (RTM)** — model *why here* from environmental features (bars, ATMs, bus stops, markets, vacant land), not just past crime. This is explainable and dodges the predictive-policing "feedback-loop bias" critique judges will raise.
5. **Social Network Analysis** with real centrality semantics (betweenness = broker/kingpin, eigenvector = influence) + Louvain community detection = organized-group / gang identification.
6. **Explainable AI everywhere** (SHAP + plain-language "why") and a visible **Fairness/Bias audit panel**. Human-in-the-loop framing on every prediction.
7. A thin **natural-language "Ask SUTRA" bar** (English + Kannada + voice) that turns a question into the right map/graph/answer. This is the sizzle layer on top of the analytics.

## 1. USERS & ROLES (role-based access — Framework point 10)
Implement JWT auth with 4 roles, each with a tailored default dashboard and an **immutable audit log** (who queried what, when):
- **Investigator** — case-centric: similar past cases, network of a suspect, leads.
- **Analyst** — hotspots, trends, RTM, forecasts.
- **Supervisor** — district drill-down, resource-deployment view, clearance rates.
- **Policymaker** — socio-economic correlation, strategic trends, no PII.

Every AI answer must show an **evidence trail** (which records/features drove it). Every write/query hits the audit table.

## 2. TECH STACK
- **Frontend:** React + Vite + TypeScript + Tailwind. Maps: **MapLibre GL + deck.gl** (HexagonLayer/GridLayer for density, custom layers for Gi* significance). Network graph: **Cytoscape.js** (or react-force-graph). Charts: **Apache ECharts** (best for space-time + geo). Space-time cube view. Framer Motion for the "red-zone pulsing" emerging-alert animation.
- **Backend:** **FastAPI** (Python). Clean REST endpoints per analytical module. Pydantic models. Async.
- **Data:** **DuckDB + spatial extension** for zero-setup speed in the demo; write the data layer as a repository interface so it maps cleanly to **PostgreSQL + PostGIS** for "production" (say this in the pitch). GeoJSON for Karnataka district/station boundaries.
- **Spatial analytics (the moat):** **GeoPandas, libpysal, esda** (Getis-Ord Gi*, Moran_Local), **scikit-learn** (DBSCAN/ST-DBSCAN), **NetworkX + python-louvain / cdlib**, **statsmodels/Prophet** for temporal, **SHAP** for explainability. Near-repeat: implement the **Knox test**; self-exciting model via `tick` (Hawkes/ETAS) or a documented custom ETAS.
- **Conversational layer:** **Gemini API** (function-calling / tool-use) — Gemini is native to Antigravity and favored here. Kannada handled natively by Gemini; add **Bhashini** (Govt of India language stack) as the Indian-language ASR/TTS option for voice — this is a strong India-specific flex. Web Speech API as fallback. Conversation → PDF export (reportlab or client-side jsPDF).
- **Deploy target:** containerize (Docker); prep a **Zoho Catalyst / Cloud Run** deploy path and mention it.

## 3. DATA STRATEGY (assume real data is messy/late)
Assume the provided KSP dataset is Excel-based, incomplete, and inconsistent. Build:
- **(a) An Excel/CSV ingestion pipeline** that cleans, geocodes (lat/long or station→centroid), normalizes crime categories (IPC/BNS → typology), and dedupes. Show a "data quality report" (nulls, fixed rows) — this alone impresses SCRB, whose pain is silos + Excel.
- **(b) A realistic SYNTHETIC Karnataka crime data generator** so every feature is demo-ready before real data lands. Generate ~50–100k incidents across real Karnataka districts/cities (Bengaluru, Mysuru, Mangaluru, Hubballi-Dharwad, Kalaburagi…), with: FIR id, crime type, timestamp (with realistic seasonal + diurnal + weekend patterns), lat/long clustered around real urban centers, accused & victim demographics (age, gender, socio-economic band), MO tags, linked financial account ids, and **deliberately planted signals**: one repeat-offender network, one near-repeat burglary wave, two emerging hotspots, one anomalous incident. The demo must reliably surface these.

## 4. ANALYTICAL ENGINE — build each as its own FastAPI module + UI panel

**4.1 Spatiotemporal Hotspots**
- Grid the state (e.g., 500m/1km cells or H3 hexes). Compute **Getis-Ord Gi\*** → significant hot/cold spots with z-scores; **Local Moran's I (LISA)** → HH/LL/HL/LH cluster map. Overlay time-of-day. District → station drill-down. This replaces "just a heatmap" — show the significance, not raw density.

**4.2 Emerging Hotspot Analysis (Trend Alerts)**
- Build a space-time cube (grid × time-bins). Run Gi* per bin + **Mann-Kendall** trend test → classify each cell: *new, consecutive, intensifying, persistent, diminishing, sporadic, oscillating, historical*. Render intensifying/new cells with **pulsing red-zone** animation + an alert feed: "Chain-snatching intensifying in [ward], +140% vs 8-week avg."

**4.3 Near-Repeat & Forecast**
- **Knox test** for space-time interaction (report space/time bands + significance). Fit a **self-exciting point process** (Hawkes/ETAS) → 7-day forward risk surface for property crime. Present as "predicted elevated cells" with a confidence band and an explicit **"advisory, not deterministic"** disclaimer.

**4.4 Risk Terrain Modeling**
- Build environmental risk features per cell (distance to bars/ATMs/bus stops/markets/vacant land — synthesize these POIs). Fit an explainable model (penalized logistic / gradient boosting) → risk surface. **SHAP** shows the top risk factors per area: "risk here driven by ATM density + late-night liquor outlets." This is your ethics-and-explainability showpiece.

**4.5 Criminal Network & Link Analysis**
- Build a graph: nodes = accused, victims, locations, financial accounts, FIRs; edges = co-accused, same-MO, shared-location, money-transfer. Compute **degree / betweenness / eigenvector centrality**; run **Louvain community detection** → flag dense communities as candidate organized groups. Interactive Cytoscape graph with node sizing by centrality, community coloring, MO overlays, and "expand neighborhood" on click. Repeat-offender profiles linking one person across incidents/jurisdictions.

**4.6 Financial Trail Analysis**
- On the same graph, trace money paths between accounts; flag suspicious structures (fan-out/fan-in, cycles) and rank suspicious transaction chains. Show the money trail visually.

**4.7 Sociological Insights**
- Overlay crime with demographic + socio-economic + urbanization indicators. Correlation views framed by **Routine Activity Theory** and **Crime Pattern Theory** (name them in the UI copy). "Where + who + why" storytelling, not just bars.

**4.8 Offender Risk Scoring & Anomaly Detection**
- Risk score = explainable function of *criminal history + MO recurrence + network centrality* (NOT protected demographics — state this). Every score shows its contributing factors. Anomaly detection (Isolation Forest / LOF) flags incidents deviating from local behavioral norms for investigator attention.

**4.9 Investigator Decision Support**
- Case summary auto-generation, investigation timeline, **similar-past-cases** retrieval (vector similarity on MO + entities), and suggested leads (network neighbors, near-repeat cells).

## 5. CONVERSATIONAL "ASK SUTRA" LAYER
A single query bar (text + mic) that uses **Gemini function-calling** to route a natural-language question to the correct analytical endpoint and render the result, then narrate it with an evidence trail. Must support **English and Kannada**, **voice in/out**, **context-aware follow-ups** (no re-stating context), and **export the conversation to a local PDF**. Examples it must handle:
- "Show me chain-snatching hotspots in Bengaluru South this month" → 4.1/4.2 map.
- "Who connects these three FIRs?" → 4.5 subgraph.
- "ಈ ಪ್ರದೇಶದಲ್ಲಿ ಅಪರಾಧ ಏಕೆ ಹೆಚ್ಚಿದೆ?" (why is crime rising here?) → 4.4 SHAP explanation in Kannada.
- "Which offenders should we prioritize?" → 4.8 ranked list with reasons.

## 6. EXPLAINABILITY, ETHICS & GOVERNANCE (a scoring differentiator — do not skip)
- Every prediction: plain-language "why," SHAP where applicable, and a **"human decides" banner**.
- A **Fairness/Bias panel**: show that predictions are place/behavior-based (RTM, history) not demographic; surface data-coverage gaps so users don't mistake under-reporting for safety.
- Full **audit log** + role-scoped PII masking. Frame the whole thing as *decision support for officers*, never autonomous enforcement.

## 7. BUILD ORDER (phased — ship a working slice each phase)
- **Phase 1 — Skeleton:** repo, FastAPI + DuckDB, React shell with map + a placeholder panel, auth/roles stub, synthetic data generator producing the planted signals. *Done when:* map renders synthetic incidents by district.
- **Phase 2 — Spatial core:** 4.1 Gi*/LISA + 4.2 Emerging Hotspots with pulsing alerts + district→station drill-down. *Done when:* the two planted emerging hotspots auto-appear in the alert feed.
- **Phase 3 — Network + money:** 4.5 + 4.6 graph with centrality + Louvain. *Done when:* the planted offender ring is detected as one community with a clear kingpin node.
- **Phase 4 — Predict + explain:** 4.3 near-repeat/forecast + 4.4 RTM + SHAP + 4.8 risk scoring + anomaly. *Done when:* the near-repeat burglary wave produces a forward risk surface and RTM gives per-area SHAP reasons.
- **Phase 5 — Ask SUTRA:** Gemini function-calling bar, Kannada, voice, follow-ups, PDF export. *Done when:* the 4 example questions above all work end-to-end.
- **Phase 6 — Polish:** sociology overlays, decision-support summaries, fairness panel, audit log UI, deploy, seed the demo dataset, load-test for smoothness.

## 8. DEMO SCRIPT (build the product to make THIS narrative land in 4 minutes)
1. Open on the state map. "SCRB today lives in Excel silos." One click → SUTRA ingests a messy Excel and produces a clean, mapped, analyzable state view. (Data-pain hook.)
2. A **red zone pulses**: "SUTRA flagged chain-snatching *intensifying* in this ward — Emerging Hotspot Analysis, not a guess." Drill to the station.
3. Ask by voice, in Kannada: "Why here?" → RTM + SHAP answers in plain language. (Explainability wow.)
4. "Are these connected?" → network graph detects the organized ring + kingpin + money trail. (The case-cracking moment.)
5. "What happens next?" → near-repeat 7-day forecast for patrol deployment, with the human-in-the-loop + fairness banner. (Responsible + proactive close.)
6. Export the whole conversation to PDF. "Court-ready, auditable, accountable."

## 9. CODE QUALITY
Typed, modular, documented. Each analytical method in its own testable module with a docstring citing the technique. A README that names every method and why it beats naive baselines — judges read it. Seed data + one-command startup (`docker compose up`).

**Start with Phase 1 now. Before writing code, output a short architecture plan and the file/folder structure for my approval, then proceed.**
