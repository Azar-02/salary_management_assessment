# Salary Management - requirements

## Goal

Give ACME's HR manager a dependable place to maintain and explore compensation for 10,000 employees across countries, replacing spreadsheet-based workflows for this assessment.

## Users and scope

The first release is an internal HR workspace with one assumed user role: HR manager. It includes an employee directory with search and filters; employee creation; employee profile and current salary; salary updates with effective dates and a readable history; and a dashboard with headcount and salary summaries by country, department, and currency. Seed data must contain 10,000 reproducible employees. Currency amounts remain in their recorded currency; totals across currencies are never combined without an explicit exchange-rate source. The interface must make currency and effective date visible, validate salary inputs, and handle empty or failed requests clearly.

## Deliberate exclusions

- Payroll execution, payslips, tax, benefits, bonuses, and accounting integrations: these require jurisdiction-specific rules and systems beyond salary administration.
- FX conversion and a single global payroll total: no approved exchange-rate source or valuation date is provided, so converted totals would be misleading.
- Employee self-service, approval workflows, SSO, and fine-grained permissions: the brief defines only an HR manager persona; production access controls need organizational policy and identity integration.
- Bulk spreadsheet import/export and full audit/compliance controls: useful follow-up work, but they need explicit mapping, retention, and security requirements. Salary changes will still retain a basic dated history in this demo.
- Production hosting with real employee information: deployment requires an approved environment, secrets, and privacy/security review. Demo data will be synthetic.

## Quality bar and acceptance

The solution includes a backend, React UI, relational persistence, deterministic seed script for exactly 10,000 employees, and automated tests for salary validation, history, filtering, employee creation, and summary calculations. A fresh local setup must be documented. The dashboard and directory must remain usable with the full seed dataset. Include requirements, architecture/trade-off notes, and a short demo script; maintain incremental Git commits. Deployment and a recorded video are final delivery steps once a hosting target and recording environment are available.

## Assumptions to revisit

Salary means annual base salary before tax. Each employee has one current base salary, with prior values retained by effective date. Amounts use ISO currency codes and are grouped rather than converted. The seeded organization structure and names are fictional.
