# SUTRA — Architecture & Implementation Plan
## KSP Datathon 2026 · Challenge 2: AI-Driven Crime Analytics & Visualization Platform

This document outlines the architecture, data strategy, analytical techniques, and folder structure for SUTRA (*State Unified Threat & Relationship Analytics*). 

---

## 1. High-Level Architecture Diagram
```mermaid
graph TD
    subgraph Client [Frontend - React + Vite + TS]
        UI[UI Panels & Sidebar]
        Map[MapLibre GL + deck.gl - Gi* Significance & Hexagons]
        Graph[Cytoscape.js - Link Analysis & Community Detection]
        Charts[Apache ECharts - Space-Time & Demographics]
        AskSutra[Ask SUTRA conversational bar + Voice / Bhashini API]
    end

    subgraph Server [Backend - FastAPI]
        API[FastAPI Router]
        Auth[JWT Authentication & Audit Logger]
        Engine[Analytical Engine]
        LLM[Gemini API + Tool Calling Agent]
    end

    subgraph Analytics [Analytical Engine Modules]
        ST[Spatiotemporal: Gi* & LISA]
        EH[Emerging Hotspot: Space-Time Cube & Mann-Kendall]
        Pred[Near-Repeat & Hawkes Forecast]
        RTM[Risk Terrain Modeling + SHAP Explainability]
        SNA[Social Network Analysis & Louvain Detection]
        Fin[Financial Trail Analysis]
        Off[Offender Risk Scoring & Anomaly Detection]
        Support[Investigator Decision Support]
    end

    subgraph Data [Data Layer]
        DB[(DuckDB + Spatial Extension)]
        Sync[Synthetic Data Generator]
        Pipe[Excel/CSV Ingestion Pipeline]
    end

    Client -->|REST & WebSockets| Server
    Server --> Analytics
    Server --> LLM
    Analytics --> DB
    Pipe --> DB
    Sync --> DB
```

---

## 2. Technical Stack & Dependencies

### Frontend
- **Framework:** React 18, Vite, TypeScript, TailwindCSS v3 (standard configuration).
- **Mapping:** `maplibre-gl` (lightweight, open-source Mapbox fork) and `@deck.gl/react` (for High-Performance Hexagon and Grid layers, as well as customized significance overlays).
- **Network Graphs:** `cytoscape` (for high customizability and stable layout algorithms) or `react-force-graph` for 2D/3D canvas rendering.
- **Charts:** `echarts-for-react` (Apache ECharts) for interactive time-series, radar charts, and space-time charts.
- **Animations:** `framer-motion` for pulsing alert feeds and sleek transitions.
- **Conversational Layer:** Web Speech API for voice synthesis/recognition (English/Kannada) with optional hooks for Bhashini API integration.
- **Report Generation:** `jspdf` for local conversation PDF export.

### Backend
- **Framework:** FastAPI (Python 3.10+), Pydantic v2, PyJWT for authentication.
- **Spatial Analytics:** `geopandas`, `libpysal`, `esda` (for Getis-Ord Gi* and Local Moran's I), `scikit-learn` (for Isolation Forest anomalies and RTM models).
- **Network Science:** `networkx`, `python-louvain` (Louvain community detection).
- **Time Series & Hawkes Processes:** `statsmodels` (for Mann-Kendall trend tests) and a custom self-exciting point-process (ETAS/Hawkes) simulator since tick/hawkes installs can be finicky on some platforms.
- **Explainability:** `shap` for feature attribution on RTM models.
- **Database:** `duckdb` (with spatial/sqlite extensions if needed, but primarily queried via Python SQL + Pandas integration).
- **Conversational AI:** `google-generativeai` SDK (Gemini API for function routing, explanation generation).

---

## 3. Detailed Folder Structure

```
SUTRA/
│
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                # FastAPI entrypoint
│   │   ├── config.py              # Configuration & Environment Variables
│   │   │
│   │   ├── api/                   # API Endpoints
│   │   │   ├── __init__.py
│   │   │   ├── auth.py            # JWT Auth & User Roles
│   │   │   ├── incidents.py       # Ingestion & basic queries
│   │   │   ├── spatial.py         # Spatiotemporal hotspots (Gi*, LISA)
│   │   │   ├── emerging.py        # Emerging hotspot analysis
│   │   │   ├── forecasting.py     # Near-repeat & Hawkes prediction
│   │   │   ├── risk_terrain.py    # Risk Terrain Modeling & SHAP
│   │   │   ├── network.py         # Link analysis & Community detection
│   │   │   ├── financial.py       # Money trail analysis
│   │   │   ├── offender.py        # Risk scoring & Anomaly detection
│   │   │   └── chat.py            # Gemini integration & voice support
│   │   │
│   │   ├── core/                  # Core logic & utilities
│   │   │   ├── __init__.py
│   │   │   ├── database.py        # DuckDB connector & repository interface
│   │   │   ├── generator.py       # Synthetic Karnataka crime data generator
│   │   │   ├── ingestor.py        # Excel/CSV cleaning & normalization pipeline
│   │   │   └── logger.py          # Immutable Audit Logger
│   │   │
│   │   ├── models/                # Pydantic schemas
│   │   │   ├── __init__.py
│   │   │   ├── auth.py
│   │   │   ├── incident.py
│   │   │   ├── analysis.py
│   │   │   └── chat.py
│   │   │
│   │   └── services/              # Third-party services
│   │       ├── __init__.py
│   │       ├── gemini.py          # Gemini AI agent & tool call logic
│   │       └── bhashini.py        # Bhashini translation (mocked/stubbed)
│   │
│   ├── requirements.txt           # Backend python dependencies
│   ├── Dockerfile
│   └── tests/                     # Unit & integration tests
│
├── frontend/
│   ├── public/
│   │   └── data/                  # GeoJSON boundaries (Karnataka)
│   ├── src/
│   │   ├── assets/                # Images & static resources
│   │   ├── components/            # Reusable UI Components
│   │   │   ├── MapView.tsx        # MapLibre GL + deck.gl
│   │   │   ├── NetworkGraph.tsx   # Cytoscape / force graph
│   │   │   ├── AuditLog.tsx       # Immutable audit panel
│   │   │   ├── ChatBar.tsx        # Voice-enabled conversational AI
│   │   │   ├── AnalyticsPanel.tsx # RTM/SHAP charts, ECharts
│   │   │   └── Common/            # Buttons, Modal, Input
│   │   ├── context/               # Auth & Global States
│   │   │   └── AuthContext.tsx
│   │   ├── pages/                 # Role-based dashboards
│   │   │   ├── Login.tsx
│   │   │   ├── Investigator.tsx
│   │   │   ├── Analyst.tsx
│   │   │   ├── Supervisor.tsx
│   │   │   └── Policymaker.tsx
│   │   ├── services/              # API Client calls
│   │   │   ├── api.ts
│   │   │   └── voice.ts
│   │   ├── utils/
│   │   │   └── helpers.ts
│   │   ├── App.tsx
│   │   ├── main.tsx
│   │   ├── index.css
│   │   └── tailwind.config.js
│   │
│   ├── package.json
│   ├── vite.config.ts
│   └── tsconfig.json
│
├── docker-compose.yml             # Orchestration for frontend & backend
├── README.md                      # Pitch, setup instructions, & methods
└── SUTRA_Antigravity_Build_Prompt.md
```

---

## 4. Implementation Details by Phase

### Phase 1: Setup, Synthetic Data, & Skeleton
1. **Initialize Backend**: Set up FastAPI with router stubs, authentication (JWT with Investigator, Analyst, Supervisor, Policymaker roles), and audit logging.
2. **DuckDB Database & Data Generator**: 
   - Write `backend/app/core/generator.py` to create ~50k-100k synthetic crimes in Karnataka (coordinates around Bangalore, Mysore, Mangalore, Hubli-Dharwad, Gulbarga).
   - Generate temporal trends (diurnal/seasonal), demographics, MO, and linked financial accounts.
   - **Planted signals**:
     - *Organized Ring*: A group of co-accused (one central node/kingpin) sharing bank accounts and MO tags.
     - *Near-repeat Burglary Wave*: Burglary incidents occurring within 500 meters and 7 days of each other in a specific ward.
     - *Two Emerging Hotspots*: A sudden surge of chain snatching in a specific grid cell, and an intensifying cybercrime hotspot.
     - *Anomalous Incident*: A high-value theft with a unique, outlier combination of MO, location, and timing.
3. **Initialize Frontend**: Create Vite + TS + Tailwind app. Build routing, login screen, audit panel, and basic layout with standard MapLibre GL instance.

### Phase 2: Spatiotemporal Core (Getis-Ord Gi* & LISA)
1. **Grid calculation**: Implement spatial grid mapping (500m cells or dynamic clusters).
2. **Spatial Statistics Backend**: Write spatial analyzer using `libpysal` or a manual vector math module for `Getis-Ord Gi*` and `Local Moran's I` to ensure no native binary library installation issues arise during build.
3. **Frontend deck.gl Overlay**: Render hexagon density layer and custom deck.gl layers representing statistically significant hotspots (Z-score > 1.96).

### Phase 3: Network & Money Trail
1. **Graph Construction**: Map suspects, locations, accounts, and FIRs as nodes and links using NetworkX.
2. **Centrality & Louvain**: Compute degree, betweenness, and eigenvector centrality. Detect communities using Louvain.
3. **Interactive Graph UI**: Render using Cytoscape.js. Allow clicking nodes to expand neighbors and highlight money trail cycles.

### Phase 4: Predict & Explain (RTM, SHAP & Knox)
1. **Near-Repeat Knox Test**: Implement space-time Knox test matrix and compute critical time/distance values. Fit a Hawkes process prediction surface.
2. **Risk Terrain Modeling (RTM)**: Set up mock/synthetic environmental POIs (ATM locations, liquor stores, bus stops). Build a Logistic Regression or Random Forest model and compute **SHAP** values for explainable risks.

### Phase 5: Ask SUTRA Conversational Layer
1. **Gemini Agent**: Integrate Gemini API. Write structured system prompts and function definitions (function-calling) so natural language questions route to spatial, network, RTM, or risk scoring endpoints.
2. **Kannada & Voice**: Support TTS and ASR. Provide PDF export of the chat.

### Phase 6: Polish, Auditing, & Deployment
1. **Bias Panel**: Provide a visual fairness audit showing variables used (avoiding protected classes) and data completeness gaps.
2. **Audit Logging**: Render the immutable logs. Make sure all actions are logged.
3. **Docker orchestration**: Write `Dockerfile` and `docker-compose.yml` for unified single-command execution.
