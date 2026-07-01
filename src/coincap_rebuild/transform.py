import csv
import json
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any

from coincap_rebuild.config import (
    PROCESSED_EXCHANGES_PATH,
    SOURCE_CONTRACT,
    SourceContract,
)


class DataContractError(ValueError):
    """Raised when source or processed data violates our expected contract."""


def find_latest_raw_file(raw_dir: Path) -> Path:
    """Find the latest raw JSON snapshot for a dataset."""
    files = sorted(raw_dir.glob("*.json"))
    if not files:
        raise FileNotFoundError(f"No raw JSON files found in {raw_dir}")
    return files[-1]


def read_json(path: Path) -> dict[str, Any]:
    """Read a JSON file into a Python dictionary."""
    with path.open("r", encoding="utf-8") as file:
        payload = json.load(file)

    if not isinstance(payload, dict):
        raise DataContractError("Raw payload must be a JSON object")

    return payload


def extract_records(
    payload: dict[str, Any],
    contract: SourceContract = SOURCE_CONTRACT,
) -> list[dict[str, Any]]:
    """Extract the list of source records from a raw API payload."""
    if contract.payload_key not in payload:
        raise DataContractError(
            f"Raw payload is missing top-level key: {contract.payload_key}"
        )

    records = payload[contract.payload_key]
    if not isinstance(records, list):
        raise DataContractError(
            f"Raw payload key {contract.payload_key} must contain a list"
        )

    if not records:
        raise DataContractError("Raw payload contains zero records")

    for index, record in enumerate(records):
        if not isinstance(record, dict):
            raise DataContractError(f"Record {index} must be a JSON object")

    return records


def validate_raw_columns(
    records: list[dict[str, Any]],
    contract: SourceContract = SOURCE_CONTRACT,
) -> None:
    """Check that each raw record has the source fields we depend on."""
    expected_columns = set(contract.raw_columns)

    for index, record in enumerate(records):
        missing_columns = expected_columns - set(record)
        if missing_columns:
            missing = ", ".join(sorted(missing_columns))
            raise DataContractError(
                f"Record {index} is missing raw columns: {missing}"
            )


def require_text(value: Any, column_name: str) -> str:
    """Return a stripped string or fail if the value is empty."""
    if value is None:
        raise DataContractError(f"{column_name} cannot be null")

    text = str(value).strip()
    if not text:
        raise DataContractError(f"{column_name} cannot be empty")

    return text


def parse_int(value: Any, column_name: str) -> int:
    """Parse an integer field and fail loudly for invalid values."""
    try:
        return int(value)
    except (TypeError, ValueError) as exc:
        raise DataContractError(
            f"{column_name} must be an integer, got {value!r}"
        ) from exc


def parse_decimal_string(value: Any, column_name: str) -> str:
    """Validate a decimal-like value and keep it as a CSV-safe string."""
    try:
        decimal_value = Decimal(str(value))
    except (InvalidOperation, TypeError) as exc:
        raise DataContractError(
            f"{column_name} must be decimal-like, got {value!r}"
        ) from exc

    if decimal_value < 0:
        raise DataContractError(f"{column_name} cannot be negative")

    return str(value)


def parse_bool(value: Any, column_name: str) -> bool:
    """Validate a JSON boolean field."""
    if not isinstance(value, bool):
        raise DataContractError(
            f"{column_name} must be a boolean, got {value!r}"
        )
    return value


def normalize_record(record: dict[str, Any]) -> dict[str, Any]:
    """Convert one raw CoinCap record into our processed schema."""
    return {
        "exchange_id": require_text(record["exchangeId"], "exchangeId"),
        "name": require_text(record["name"], "name"),
        "rank": parse_int(record["rank"], "rank"),
        "percent_total_volume": parse_decimal_string(
            record["percentTotalVolume"],
            "percentTotalVolume",
        ),
        "volume_usd": parse_decimal_string(record["volumeUsd"], "volumeUsd"),
        "trading_pairs": parse_int(record["tradingPairs"], "tradingPairs"),
        "socket": parse_bool(record["socket"], "socket"),
        "exchange_url": require_text(record["exchangeUrl"], "exchangeUrl"),
        "updated": parse_int(record["updated"], "updated"),
    }


def write_csv(
    rows: list[dict[str, Any]],
    output_path: Path = PROCESSED_EXCHANGES_PATH,
    contract: SourceContract = SOURCE_CONTRACT,
) -> Path:
    """Write processed exchange rows to a CSV file."""
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=contract.processed_columns)
        writer.writeheader()
        writer.writerows(rows)

    return output_path


def transform_coincap_exchanges(raw_path: Path | None = None) -> Path:
    """Transform latest raw CoinCap JSON into a processed CSV file."""
    if raw_path is None:
        raw_path = find_latest_raw_file(SOURCE_CONTRACT.raw_dir)

    payload = read_json(raw_path)
    raw_records = extract_records(payload)
    validate_raw_columns(raw_records)

    processed_rows = [normalize_record(record) for record in raw_records]

    output_path = write_csv(processed_rows)
    print(
        f"Transformed {len(processed_rows)} records from {raw_path} "
        f"to {output_path}"
    )

    return output_path


if __name__ == "__main__":
    transform_coincap_exchanges()
