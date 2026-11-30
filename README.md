# MediOptima

**Healthcare Resource Intelligence and Optimisation System**

*Turning healthcare data into actionable resource planning decisions.*

MediOptima is a web-based decision-support platform that helps healthcare facilities anticipate patient demand, assess service capacity, identify medical supply shortages and make more informed procurement decisions. It connects forecasting, inventory analysis and budget-constrained resource allocation in a single planning workflow.

**Release:** v1.0 — Competition MVP | **Deployment:** Render (deployed)

## Problem statement

When healthcare facilities plan patient services and supply purchases without a clear picture of demand, they can struggle to accommodate more patients, run out of essential medical supplies, and spend money on stock they already have enough of. The challenge is to use patient and inventory data to plan capacity and purchase supplies based on actual need.


The platform has three core objectives:

- **Increase patient capacity:** identify capacity gaps and evaluate operational scenarios that could accommodate more patients.
- **Improve availability of essential medical supplies:** anticipate shortages, protect safety stock and identify eligible surplus for redistribution.
- **Reduce unnecessary procurement:** purchase only the remaining requirements where feasible and compare the cost of alternative allocation plans.

## Core innovation: Intelligent Resource Decision Engine

The engine moves beyond descriptive dashboards by translating planning inputs into actionable recommendations. It answers: How many patients can we accommodate? Which supplies will be insufficient? Can surplus stock be redistributed? What should be purchased within the available budget?

```mermaid
flowchart TD
    A[Historical admissions and planning inputs] --> B[Demand forecasting]
    B --> C[Projected patient demand]
    C --> D[Capacity assessment]
    C --> E[Medical supply requirements]
    F[Inventory and donor surplus] --> E
    E --> G[Resource optimisation]
    H[Budget and unit costs] --> G
    D --> I[Decision report]
    G --> I
    I --> J[Human review]
```

Recommendations are advisory: MediOptima does not automatically purchase supplies, execute stock transfers or make clinical decisions.

## Key features

| Module | Functionality |
| --- | --- |
| Executive dashboard | Patient demand, capacity gaps, resource indicators and scenario comparisons |
| Capacity planning | Estimate patient throughput using staffed beds, planning period, occupancy and length of stay |
| Predictive intelligence | Compare forecasting baselines using historical admissions and rolling validation; explore regional healthcare indicators |
| Inventory intelligence | Calculate multi-item requirements, usable stock, safety stock, donor surplus and potential timing shortages |
| Procurement planning | Compare proposed purchases with actual planning requirements, costs and budget limits |
| Resource optimisation | Maximise covered supply units and minimise allocation cost under a shared budget; compare with the previous allocation approach |
| Reporting and review | Save and reopen scenarios, export CSV reports, print executive reports and submit plans to a persistent review queue |
| Regional benchmarking | Explore supplied healthcare performance and workforce datasets separately from facility-level planning |

## Analytical methodology

### Capacity planning

Estimated patient capacity = floor(staffed beds × planning days × target occupancy / average length of stay).

The engine compares this estimate with projected demand and evaluates alternative scenarios. Reduced length of stay is a conditional operational assumption, not a recommendation to discharge patients prematurely.

### Demand forecasting

The forecasting module compares last observation, three-period moving average and six-period moving average models. Rolling-origin one-step mean absolute error (MAE) is used to select the best-performing baseline. Forecasted admissions can inform supply planning. Independent test-set accuracy, multi-step accuracy and uncertainty intervals have not been established.

### Inventory and optimisation

Additional supply requirements are calculated from projected consumption plus safety stock, less usable and incoming stock. Donor surplus is estimated after reserving expected donor consumption and safety stock. The optimiser considers eligible transfer and purchase options under a shared budget, prioritising maximum unit coverage and then minimum cost. It uses equal unit weights and constant unit costs; clinical importance is not weighted and delivery timing is evaluated separately.

## Illustrative impact

The default fictional scenario assumes 200 projected patients, 40 staffed beds, a 30-day planning period and an 85% occupancy target.

| Indicator | Baseline / comparator | Alternative scenario |
| --- | ---: | ---: |
| Estimated patient capacity | 170 | 204 |
| Average length of stay assumption | 6 days | 5 days |
| Additional supply units covered | 500 required | 500 allocated |
| Supply allocation expenditure | $2,684.00 purchase-only | $99.00 redistribution |
| Potential net avoided expenditure | — | $2,585.00 |

This represents a conditional 20% increase in estimated capacity and approximately 96.4% lower allocation expenditure in the illustrated comparison. Full unit allocation does not guarantee that every requirement is met on time. All figures are simulated, not observed hospital savings or validated clinical outcomes.

## Data sources

The repository includes the following supplied CSV datasets:

| Dataset | Purpose |
| --- | --- |
| `fact_health_performance.csv` | Regional performance indicators, including ICU occupancy, length of stay and elective waiting times |
| `workforce.csv` | Workforce benchmarking |
| `health_system.csv` | Healthcare system reference data |
| `country.csv` | Country reference data |
| `date.csv` | Reporting period reference data |

Regional indicators are not equivalent to individual hospital admissions or inventory records. Facility-level admissions, inventory, consumption rates, costs and donor stock in the demonstration are fictional, editable planning inputs. Dataset provenance and redistribution permissions should be confirmed before wider distribution.

## Technology stack

| Layer | Technologies |
| --- | --- |
| Frontend | React, TypeScript, Vite, Tailwind CSS, custom CSS, Recharts, Lucide, Geist |
| Additional module interfaces | HTML, CSS, JavaScript |
| Backend | Python, FastAPI, Pydantic, Uvicorn |
| Storage | SQLite by default; optional MySQL via SQLAlchemy and PyMySQL |
| Analytics | Python forecasting baselines and bounded integer resource allocation |
| Testing | pytest, HTTPX |
| Deployment | Docker, Render, GitHub |

## Getting started

Prerequisites: Python 3.12+ (3.12 used in Docker), Node.js 20+ and npm.

From the project root in Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pip install pytest httpx
cd frontend
npm install
npm run build
cd ..
python -m uvicorn main:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000. Keep the server running while using the application. Build the frontend before starting the backend; a legacy interface is available when the React build is absent.

### Application routes

| Route | Description |
| --- | --- |
| `/` | Executive dashboard and Decision Engine |
| `/inventory` | Inventory and procurement |
| `/forecast` | Predictive intelligence |
| `/optimisation` | Resource optimisation |
| `/reviews` | Submitted resource plans |
| `/docs` | Interactive API documentation |
| `/healthz` | Application process health check |

### Testing

```powershell
python -m pytest -v
```

The v1.0 release includes 24 automated backend test cases covering the Decision Engine, inventory, forecasting, optimisation and release/security behaviour. Run the suite after changes; backend tests do not replace browser, deployment or clinical validation.

## Deployment

MediOptima has been deployed to Render using Docker. The frontend and backend are served from a single application domain. The repository includes a Dockerfile and Render configuration.

For a local container build:

```bash
docker build -t medioptima .
docker run --rm -p 127.0.0.1:8000:8000 medioptima
```

Exclude local `node_modules`, virtual environments, secrets and database files from the Docker build context and Git. Install frontend dependencies inside the Linux build container.

| Environment variable | Purpose |
| --- | --- |
| `MEDIOPTIMA_DEMO_PASSWORD` | Optional shared demo password; username is `demo` |
| `MEDIOPTIMA_DB_PATH` | SQLite database file location |
| `MEDIOPTIMA_MYSQL_URL` | Optional MySQL connection URL; overrides SQLite storage |

Set secrets through the hosting dashboard, use HTTPS and configure `/healthz` as the health check. The endpoint checks process availability, not database readiness. Free hosting may sleep and ephemeral SQLite storage may be lost; use durable storage if saved plans must survive redeployment. MySQL connectivity has not been live-verified and existing SQLite records are not automatically migrated.

## Project structure

```text
medioptima/
├── frontend/          # React dashboard and frontend build configuration
├── static/            # Standalone module interfaces and fallback dashboard
├── data/              # Regional healthcare CSV datasets
├── main.py            # FastAPI application and core Decision Engine
├── inventory.py       # Multi-item inventory and procurement calculations
├── forecasting.py     # Demand and regional forecasting
├── optimisation.py    # Budget-constrained resource allocation
├── storage.py         # Database connectivity
├── test_*.py          # Automated backend tests
├── requirements.txt   # Python dependencies
├── Dockerfile         # Container build
├── render.yaml        # Cloud deployment configuration
└── README.md
```

## Limitations and future development

MediOptima is a competition MVP, not a clinically validated or production-certified healthcare system. It should not be used with patient identifiers or confidential operational data. Shared demo authentication is not role-based access control; review submissions are not authenticated approval or rejection workflows. The dashboard uses React, while several modules retain standalone HTML interfaces.

Future development will focus on clinical priority-aware optimisation, delivery-time constraints, stronger forecasting validation, unified React components, role-based approval workflows, durable production storage and pilot evaluation with authorised healthcare partners.

---

**MediOptima — Better resource planning for better healthcare delivery.**

### Currency
All planning amounts are fictional USD-denominated values. Existing numeric amounts are retained without exchange-rate conversion. Previously saved demonstration amounts are interpreted as USD; do not use this change to relabel real ZAR financial records.

### Currency conversion
Original ZAR demonstration prices converted at 0.057607 USD per ZAR (2026-11-30), rounded per unit to US cents before calculation. Existing saved records and browser drafts require explicit migration; do not interpret their old amounts as USD. Benchmark USD data unchanged.

For a backed-up database containing only legacy ZAR records, stop the app and run `python migrate_currency.py --confirm-legacy-zar` before starting the new version. Historical snapshots are converted field by field; new calculations use rounded unit prices. Browser financial drafts are isolated under new USD keys; theme and navigation settings remain.
