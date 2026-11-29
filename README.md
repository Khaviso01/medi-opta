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
