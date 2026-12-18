# ACME Salary Management

A synthetic-data salary management assessment app for an HR manager. It provides a React dashboard, searchable and filterable employee directory, dated salary history, and employee creation. Currency summaries remain separate. The repository separates `frontend/` (React, Vite, and UI components) from `backend/` (Python API, domain rules, seed script, and tests).

## Requirements

- Python 3.10 or later
- Node.js 20 or later and npm

## Run locally

```powershell
npm --prefix frontend install
npm --prefix frontend run build
python -m backend.server
```

Open [http://localhost:8000](http://localhost:8000). On first start the app creates `backend/salary_management.db` and seeds 10,000 synthetic employees. You can also initialize the database explicitly with `python -m backend.seed`. To reset the demo database, stop the server, remove that file, and start again. Set `SALARY_DB_PATH` to store it elsewhere. For frontend development, use two terminals: `python -m backend.server` and `npm --prefix frontend run dev`, then open the Vite URL shown in the terminal.

## Tests

```powershell
python -m unittest discover -s backend/tests -v
```

Tests use temporary SQLite databases and require no third-party Python packages.

## Deployment and demo

The included `Dockerfile` builds the React assets and runs the API; `render.yaml` describes a Render web service and persistent database disk. Deploy it from a connected Git repository using Render's Blueprint flow. Hosting, DNS, and account access are not configured in this repository. Do not deploy real salary information without authentication, authorization, and an organizational privacy/security review.

Follow [`docs/DEMO_SCRIPT.md`](docs/DEMO_SCRIPT.md) for a concise video walkthrough. [`REQUIREMENTS.md`](REQUIREMENTS.md) records the scope, and [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) captures architecture decisions and follow-up risks.
