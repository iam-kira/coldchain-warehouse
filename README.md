# coldchain-warehouse

**Airflow-orchestrated dbt warehouse** for cold-chain telemetry: an Airflow DAG runs a
dbt pipeline (**seed → run → test**) that turns raw freezer readings into daily
per-device rollups and a breach table attributed to the owning customer — with **dbt
tests** gating the build.

Runs **locally on DuckDB with no account**; the same models and tests target
**Snowflake** by swapping one profile.

## Pipeline
```
seeds (raw_readings, raw_devices)
     │  dbt
     ▼
staging:  stg_readings · stg_devices          (views, typed + tested)
     ▼
marts:    daily_device_temps · device_breaches (tables)
     ▲
Airflow DAG `coldchain_warehouse`:  dbt seed → dbt run → dbt test
```

## Run it locally (DuckDB, no account)
```bash
pip install "dbt-duckdb>=1.9,<2.0"
cd dbt
DBT_PROFILES_DIR=. dbt seed
DBT_PROFILES_DIR=. dbt run
DBT_PROFILES_DIR=. dbt test
```
Inspect the result:
```bash
duckdb coldchain.duckdb "select * from device_breaches"
```

## Run the Airflow DAG
```bash
pip install "apache-airflow>=2.10,<3.0"
AIRFLOW__CORE__DAGS_FOLDER="$PWD/dags" AIRFLOW__CORE__LOAD_EXAMPLES=False airflow standalone
```
Open http://localhost:8080 and trigger `coldchain_warehouse`.

## Switch to Snowflake
The models are plain SQL — no DuckDB-only features — so moving to Snowflake is a profile
change, not a rewrite:
1. Start a free Snowflake trial; create a database `COLDCHAIN` and a warehouse.
2. In `dbt/profiles.yml`, uncomment the `snowflake` output and set `target: snowflake`.
3. Export `SNOWFLAKE_ACCOUNT` / `SNOWFLAKE_USER` / `SNOWFLAKE_PASSWORD`, then rerun the same
   `dbt seed/run/test`.

## The tests (why this is more than SQL)
- `not_null` + `unique` on keys (`device_id`, `seq`)
- `relationships` — every reading's `device_id` exists in `stg_devices` (referential integrity)
- the DAG's `dbt test` step **fails the pipeline** on any violation — data quality as a gate

## Reading order
1. `dbt/seeds/` — the raw inputs
2. `dbt/models/staging/` + `schema.yml` — typing + the key tests
3. `dbt/models/marts/daily_device_temps.sql` — the core rollup (**start here for the logic**)
4. `dags/coldchain_warehouse.py` — how Airflow orchestrates it

## CI
`.github/workflows/ci.yml` runs `dbt seed/run/test` on DuckDB on every push, and
syntax-checks the DAG.
