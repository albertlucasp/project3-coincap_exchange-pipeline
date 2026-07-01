from __future__ import annotations

import sys
from datetime import datetime, timedelta
from pathlib import Path

from airflow.sdk import dag, task


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from coincap_rebuild.extract import extract_coincap_exchanges  # noqa: E402
from coincap_rebuild.query import build_top_exchanges_by_volume  # noqa: E402
from coincap_rebuild.transform import transform_coincap_exchanges  # noqa: E402
from coincap_rebuild.validate import validate_coincap_exchanges  # noqa: E402
from coincap_rebuild.visualize import visualize_coincap_exchanges  # noqa: E402


@dag(
    dag_id="coincap_rebuild_pipeline",
    description="Extract, transform, validate, query, and visualize CoinCap exchange data.",
    schedule=timedelta(days=1),
    start_date=datetime(2026, 1, 1),
    catchup=False,
    default_args={
        "retries": 1,
        "retry_delay": timedelta(minutes=5),
    },
    tags=["coincap", "data-engineering", "rebuild"],
)
def coincap_rebuild_pipeline():
    @task
    def extract_raw_data() -> str:
        return str(extract_coincap_exchanges())

    @task
    def transform_raw_data(raw_path: str) -> str:
        return str(transform_coincap_exchanges(Path(raw_path)))

    @task
    def validate_processed_data(processed_path: str) -> str:
        validate_coincap_exchanges(Path(processed_path))
        return processed_path

    @task
    def query_analytics_data(processed_path: str) -> str:
        return str(build_top_exchanges_by_volume(input_path=Path(processed_path)))

    @task
    def build_dashboard(analytics_path: str) -> str:
        # The analytics path is passed to make the Airflow dependency explicit.
        _ = analytics_path
        return str(visualize_coincap_exchanges())

    raw_path = extract_raw_data()
    processed_path = transform_raw_data(raw_path)
    validated_path = validate_processed_data(processed_path)
    analytics_path = query_analytics_data(validated_path)
    build_dashboard(analytics_path)


coincap_rebuild_pipeline()
