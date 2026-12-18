# Architecture and trade-offs

## Shape

```text
frontend/src React + Vite browser app
       │ same-origin JSON /api
       ▼
backend/server.py Python standard-library HTTP server
       │ parameterized SQL
       ▼
SQLite ── employees, dated salary_changes
```

The browser loads a 25-row page at a time. The API does filtering, sorting, current-salary selection, and grouping in SQLite so the 10,000-row dataset is not copied into browser memory. Salary rows are append-only through this app: a new effective-dated record preserves the previous record. A correlated query selects the most recent record effective on or before today. Dashboard totals are grouped by currency.

## Choices

- **SQLite and Python standard library:** no database service or Python packages are needed to run the demo; SQLite handles this seeded workload and gives real relational constraints. A production rollout with concurrent editors, identity policies, or larger workloads should move to a managed database and an established application framework.
- **React and Vite:** React satisfies the UI constraint, while Vite keeps the frontend small and produces static files served by the same Python process.
- **One employee role for the demo:** the assessment supplies an HR manager persona, not an access policy or identity provider. The demo has no authentication and must use synthetic data only until access controls and hosting are configured.
- **Currency separation:** amounts use ISO currency codes and aggregate only within a currency. No foreign-exchange source or valuation date was specified.
- **Synthetic deterministic seed:** names, email addresses, organization data, and salary values are generated locally from a fixed random seed. No real employee details are present.

## Data model

- `employees`: stable ID and employee code, name, unique email, country, department, and employment status.
- `salary_changes`: employee, positive annual gross amount, currency, effective date, and entry timestamp. The employee/effective-date pair is unique to make current-salary selection deterministic.

## Risks and next steps

Before use with real employee data: add authentication and authorization, secure deployment and database backups, audit actor identity and change reason, define retention and regional privacy controls, review salary access logging, and migrate from SQLite if concurrent writes or availability requirements warrant it. Confirm whether salary means base pay and whether effective dates may be backdated. Add an FX integration only with an approved source and valuation policy.
