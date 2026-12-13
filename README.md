# WarehouseFlow | Warehouse Data Engineering Pipeline

![Python](https://img.shields.io/badge/Python-ETL-3776AB?logo=python&logoColor=white) ![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Database-4169E1?logo=postgresql&logoColor=white) ![SQL](https://img.shields.io/badge/SQL-Data%20Modelling-0D9488) ![Project](https://img.shields.io/badge/Project-Portfolio-64748B)

An end-to-end Python and PostgreSQL data engineering project that simulates warehouse order reconciliation between a Warehouse Management System (WMS) and a Warehouse Control System (WCS).

## Business problem

Warehouse systems can disagree on order quantities, statuses or even the existence of an order. WarehouseFlow demonstrates how an ETL pipeline can validate incoming records, reconcile two systems, preserve historical results and identify unresolved discrepancies for investigation.

This is an independent portfolio project using simulated data, not a production DHL integration.

## Architecture

![WarehouseFlow architecture](docs/architecture.svg)

The alert generator can be executed separately. Pipeline orchestration is handled by `src/main.py`; email delivery is outside the project scope.

## Demonstrated results

| Metric | Observed test result |
|---|---:|
| WMS records per execution | 1,000 |
| Reconciliation results per execution | 1,010 |
| Matched orders (shown run) | 950 |
| Discrepancies (shown run) | 60 |
| Match rate | 94.06% |
| WMS record acceptance rate | 100% |
| Historical records across five runs | 5,050 |
| Recorded execution times across five runs | 0.585–0.985 seconds |

These are local test observations, not production benchmarks or guarantees of validation accuracy.

| Reconciliation category | Count in shown run |
|---|---:|
| MATCHED | 950 |
| QUANTITY_MISMATCH | 20 |
| MISSING_IN_WCS | 20 |
| STATUS_MISMATCH | 10 |
| MISSING_IN_WMS | 10 |

## Engineering features

- Modular Python ETL: extraction, validation, transformation and loading.
- WMS/WCS reconciliation and exception classification.
- PostgreSQL relational modelling with primary and foreign keys and integrity constraints.
- Historical reconciliation snapshots linked to pipeline executions through `run_id`.
- SQL views for discrepancy lifecycle, ageing and prioritisation.
- Priority escalation and duplicate alert prevention, exercised with synthetic test records.
- Pipeline audit records, execution metrics, logging and exception handling.

## Technology stack

Python, Pandas, PostgreSQL, SQL, Git and VS Code.

## Repository structure

```text
warehouse-data-pipeline/
├── docs/                     # Architecture diagram
├── sql/                      # Database tables and views
├── src/                      # ETL, reconciliation, audit and alerts
├── tests/                    # Reconciliation tests
├── .gitignore
├── requirements.txt
└── README.md
```

## Local setup

Prerequisites: Python, PostgreSQL, Git and a local database named `warehouse_db` (or the database configured in the application).

```powershell
 git clone <YOUR_REPOSITORY_URL>
 cd warehouse-data-pipeline
 python -m venv .venv
 .\.venv\Scripts\Activate.ps1
 python -m pip install -r requirements.txt
```

Review `src/config.py` and `src/database.py` to configure the local database connection. Use environment variables for credentials and never commit real passwords. If an `.env.example` is provided, copy it to `.env` and supply local values.

Execute the SQL scripts in `sql/` in dependency order: base tables, reconciliation and audit tables, history table, dependent views, then the alert table (adjust the order to match actual SQL dependencies). Generate the simulated inputs using the existing generator scripts if required by the configuration.

```powershell
python src/generate_data.py
python src/generate_wcs_data.py
python src/main.py
python src/alerts.py
```

## Data model

`pipeline_audit` stores one row per pipeline execution. `reconciliation_history` stores order-level reconciliation observations, with a foreign key from `run_id` to `pipeline_audit.run_id`. The intended history grain is one order per pipeline run. `discrepancy_alerts` stores generated alerts by order, episode and priority.

The existing model is relational; a dimensional star schema and cloud deployment are outside the completed scope.

## Validation and monitoring

```sql
SELECT reconciliation_status, COUNT(*) AS total_records
FROM public.reconciliation_history
GROUP BY reconciliation_status;
```

```sql
SELECT run_id, order_id, COUNT(*) AS record_count
FROM public.reconciliation_history
GROUP BY run_id, order_id
HAVING COUNT(*) > 1;
```

The second query returned no duplicate order/run combinations in the demonstrated dataset. An orphan-history check also returned no rows. Alert testing demonstrated escalation from HIGH to CRITICAL and no duplicate alerts for the same order, episode and priority in the tested state.

Run the existing tests from the repository root using the test runner supported by the test file, for example `python -m pytest -q` if pytest is installed. Test-suite pass counts are not claimed here.

## Scope and limitations

Local batch processing with simulated inputs. No production system connection, email delivery, cloud deployment or external workflow scheduler is claimed. Setup instructions should be checked against the actual local configuration before publishing.
