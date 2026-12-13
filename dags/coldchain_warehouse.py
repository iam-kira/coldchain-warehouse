"""Airflow DAG: build the cold-chain warehouse with dbt (seed -> run -> test).

Thin orchestration over the dbt project in ../dbt. Each task is a dbt command; the
`dbt test` step gates the run, so a data-quality failure fails the DAG. Point an
Airflow at this file's folder as its DAGs folder (see README).
"""
from __future__ import annotations

from datetime import datetime
from pathlib import Path

from airflow import DAG
from airflow.operators.bash import BashOperator

DBT_DIR = Path(__file__).resolve().parent.parent / "dbt"
# dbt reads profiles.yml from the project dir here (kept beside the models).
DBT_ENV = "DBT_PROFILES_DIR=."

with DAG(
    dag_id="coldchain_warehouse",
    description="Seed, build and test the cold-chain dbt warehouse",
    schedule="@daily",
    start_date=datetime(2026, 12, 1),
    catchup=False,
    tags=["coldchain", "dbt"],
) as dag:
    seed = BashOperator(
        task_id="dbt_seed",
        bash_command=f"cd '{DBT_DIR}' && {DBT_ENV} dbt seed",
    )
    run = BashOperator(
        task_id="dbt_run",
        bash_command=f"cd '{DBT_DIR}' && {DBT_ENV} dbt run",
    )
    test = BashOperator(
        task_id="dbt_test",
        bash_command=f"cd '{DBT_DIR}' && {DBT_ENV} dbt test",
    )

    seed >> run >> test
