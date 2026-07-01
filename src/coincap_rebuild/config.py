from pathlib import Path
from dataclasses import dataclass

PROJECT_ROOT = Path(__file__).resolve().parents[2]

COINCAP_API_KEY_ENV_VAR = "COINCAP_API_KEY"
COINCAP_EXCHANGES_URL = "https://rest.coincap.io/v3/exchanges"
REQUEST_TIMEOUT_SECONDS = 30

DATA_DIR = PROJECT_ROOT / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
ANALYTICS_DATA_DIR = DATA_DIR / "analytics"
REPORTS_DIR = PROJECT_ROOT / "reports"

RAW_EXCHANGES_DIR = RAW_DATA_DIR / "coincap_exchanges"
PROCESSED_EXCHANGES_PATH = PROCESSED_DATA_DIR / "coincap_exchanges.csv"
TOP_EXCHANGES_BY_VOLUME_PATH = ANALYTICS_DATA_DIR / "top_exchanges_by_volume.csv"
DASHBOARD_HTML_PATH = REPORTS_DIR / "coincap_dashboard.html"

RAW_EXCHANGE_COLUMNS = (
    "exchangeId",
    "name",
    "rank",
    "percentTotalVolume",
    "volumeUsd",
    "tradingPairs",
    "socket",
    "exchangeUrl",
    "updated",
)

EXCHANGE_COLUMN_RENAMES = {
    "exchangeId": "exchange_id",
    "percentTotalVolume": "percent_total_volume",
    "volumeUsd": "volume_usd",
    "tradingPairs": "trading_pairs",
    "exchangeUrl": "exchange_url",
}

PROCESSED_EXCHANGE_COLUMNS = (
    "exchange_id",
    "name",
    "rank",
    "percent_total_volume",
    "volume_usd",
    "trading_pairs",
    "socket",
    "exchange_url",
    "updated",
)


@dataclass
class SourceContract:
    dataset_name: str
    raw_dir: Path
    payload_key: str
    raw_columns: tuple[str, ...]
    rename_columns: dict[str, str]
    processed_columns: tuple[str, ...]
    primary_key: tuple[str, ...]


SOURCE_CONTRACT = SourceContract(
    dataset_name="coincap_exchanges",
    raw_dir=RAW_EXCHANGES_DIR,
    payload_key="data",
    raw_columns=RAW_EXCHANGE_COLUMNS,
    rename_columns=EXCHANGE_COLUMN_RENAMES,
    processed_columns=PROCESSED_EXCHANGE_COLUMNS,
    primary_key=("exchange_id",),
)
