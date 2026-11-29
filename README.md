# MediOptima Phase 2 — React frontend migration

The original FastAPI decision engine, SQLite persistence, regional CSV data and legacy frontend are retained. The new frontend uses React, TypeScript, Vite, Tailwind CSS, Lucide, Recharts and locally bundled Geist fonts. Styling is custom shadcn-inspired CSS; official shadcn components are not yet integrated.

## Windows setup

In the project root:

```powershell
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
cd frontend
npm install
npm run build
cd ..
python -m uvicorn main:app --reload
```

Open http://127.0.0.1:8000. Build before starting the backend (restart it after building). Node 20+ recommended. Internet access is required for initial npm installation. If the React build is absent, FastAPI serves the original Phase 1 interface instead.

For frontend development, run the backend in one terminal and `npm run dev` from frontend in another; open the URL printed by Vite. API calls proxy to port 8000.

## Demo
Open Decision Engine, change demand, run analysis, inspect comparisons, save or export the scenario. Saved plans can be reopened. Benchmarking uses the supplied regional data separately. Dark mode and sidebar collapse are available. The default fictional scenario calculates 170 vs 204 estimated capacity and R43,500 potential net avoided expenditure.

## Verification and limitations
`python -m pytest -q`: six existing backend tests passed. npm registry DNS was unavailable in the build environment, so dependencies could not be installed, and TypeScript build/browser testing remain unverified. No compiled React assets or lockfile are included. No official shadcn component migration, authentication, MySQL migration, or multi-item optimisation is claimed. Operational figures are fictional and the single-item engine retains its Phase 1 assumptions. This is not clinically validated software.

## Phase 3: multi-item planning
Run the backend as before, then open http://127.0.0.1:8000/inventory (works without npm). Rebuild React to add its navigation link. This standalone module uses neutral styling and the same backend. It supports editable fictional item inputs, shared budget, donor surplus, timing checks, saved plans and CSV export. Budget allocation follows item order, not global optimisation. Incoming stock is assumed available at day zero. No real stock movements, purchase orders, batch-level tracking or approvals are implemented. Use a new extracted directory; copy your scenarios.db only after backing it up and stopping the old server.

## Phase 4
Open `/forecast` for editable monthly admission counts, rolling-origin MAE comparison of three simple baselines, next-period inventory simulation and regional quarterly indicator forecasting. Default admissions are fictional; regional indicators cannot establish hospital admissions. Use matching 30-day periods when applying forecasts to the default inventory plan. No independent test set or uncertainty interval. Procurement allocation remains Phase 3 item-order logic.

SQLite remains default. Optional MySQL 8: create a database `medioptima` and a dedicated user with CREATE/SELECT/INSERT privileges, then set PowerShell `$env:MEDIOPTIMA_MYSQL_URL = 'mysql+pymysql://USER:PASSWORD@localhost:3306/medioptima'` (URL-encode credentials). Install requirements and restart. Tables are created on first use; existing SQLite plans are not migrated. MySQL integration is not live-tested. Unset the variable to return to SQLite. Never commit credentials.

Run `python -m pytest -v`. Rebuild frontend after replacing files. Standalone forecast page works without React build. Regional data remains CSV-backed.

## Phase 5
Open /optimisation for the equal-unit-weight budget optimiser, comparison, print report and pending-review submission. This is a planning demonstration, not clinical prioritisation or an actual approval system. Incoming stock is assumed available on day zero; timing shortages are reported but not optimised. Review submissions persist locally; authentication and approval transitions are not implemented. Existing modules remain available. Run `python -m pytest -v` (20 tests). Rebuild frontend with `npm install` and `npm run build` in frontend. Optional Docker: `docker build -t medioptima .` then `docker run --rm -p 127.0.0.1:8000:8000 medioptima` (container data is ephemeral unless separately persisted). Docker and frontend builds not verified.

## v1.0 competition release

Run `python -m pip install -r requirements.txt` and `python -m pip install pytest httpx`, then `python -m pytest -v`. Build the frontend from `frontend` with `npm install` and `npm run build`. Start `python -m uvicorn main:app --host 127.0.0.1 --port 8000` from the root. Review submissions at `/reviews`; health endpoint `/healthz` checks process availability, not database readiness.

### Hosting on Render
Push this directory (including Dockerfile and render.yaml) to a GitHub repository. In Render, create a Blueprint from the repository, or create a Docker Web Service with health check `/healthz`. Set MEDIOPTIMA_DEMO_PASSWORD to a strong random password in the hosting dashboard; sign in as `demo` using that password. Use HTTPS only. Never enter patient identifiers or real operational data. This is shared demo access, not role-based clinical authentication. Free hosting may sleep and local SQLite files may disappear on restart or redeploy. For durable storage use a supported paid persistent disk mounted at `/var/data` and set MEDIOPTIMA_DB_PATH=/var/data/scenarios.db, or configure an external MySQL database using MEDIOPTIMA_MYSQL_URL. MySQL connectivity is not verified here. Do not commit secrets or database files. The Docker image builds the React frontend at deployment time. The hosting account and deployment must be authorised by the owner.

### Competition walkthrough
Open `/`, show baseline capacity 170 and conditional scenario capacity 204. Open `/forecast`, run the fictional demand forecast, then `/inventory` to show multi-item needs. Open `/optimisation`, run default and constrained budgets, explain equal-unit weighting and timing limitations, submit a plan, print the report and open `/reviews`. Default fictional allocation costs R1,700 compared with R46,600 purchase-only if all needs are met on time. No real savings or clinical outcomes are claimed.
