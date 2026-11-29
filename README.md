# MediOptima — local competition MVP
Python 3.10+. Run `python -m pip install -r requirements.txt`, then `python -m uvicorn main:app --host 127.0.0.1 --port 8000` from this directory. Open http://127.0.0.1:8000. API docs: /docs.

Demo: open Decision Engine, run default scenario, change demand or disable redistribution, save/export. Default results: capacity 170 vs 204, initial stock gap 300, transfer 300, purchase 0, estimated net avoided expenditure R43,500. All operational data is fictional. Regional benchmarking reads the five supplied CSVs and does not infer facility inventory from them.

This local MVP uses FastAPI, SQLite scenario persistence and vanilla HTML/CSS/JS instead of React/shadcn/MySQL to avoid build dependencies. Geist loads from Google Fonts when online, with Arial fallback. No authentication, production deployment, inventory CRUD, validated ML, or real procurement execution. The engine is a simplified single-item deterministic planner; donor inventory and consumption are scenario assumptions, incoming stock is assumed at day zero, and daily consumption is uniform. Savings are withheld if supply requirements are unmet. Not clinically validated. Do not expose publicly or enter identifiable patient data.

Run tests: `python -m unittest test_engine.py`.
