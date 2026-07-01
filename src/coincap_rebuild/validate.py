import csv
from decimal import Decimal, InvalidOperation
from pathlib import Path
from urllib.parse import urlparse

from coincap_rebuild.config import PROCESSED_EXCHANGES_PATH, SOURCE_CONTRACT


class DataQualityError(ValueError):
    """Raised when processed data fails a quality check."""


def read_processed_csv(
    path: Path = PROCESSED_EXCHANGES_PATH,
) -> tuple[list[str], list[dict[str, str]]]:
    """Read the processed CSV and return its columns and rows."""
    if not path.exists():
        raise FileNotFoundError(f"Processed CSV does not exist: {path}")

    with path.open("r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        columns = reader.fieldnames or []
        rows = list(reader)

    return columns, rows


def check_columns(
    actual_columns: list[str],
    expected_columns: tuple[str, ...],
) -> None:
    """Check that the CSV has exactly the columns we promised downstream users."""
    if actual_columns != list(expected_columns):
        expected = list(expected_columns)
        raise DataQualityError(f"Column mismatch. Expected {expected}, got {actual_columns}")


def check_not_empty(rows: list[dict[str, str]]) -> None:
    """Check that the dataset has at least one row."""
    if not rows:
        raise DataQualityError("Processed CSV contains zero rows")


def check_required_values(rows: list[dict[str, str]], columns: tuple[str, ...]) -> None:
    """Check that important fields are not blank."""
    for index, row in enumerate(rows, start=1):
        for column in columns:
            value = row.get(column)
            if value is None or value.strip() == "":
                raise DataQualityError(f"Row {index} has empty value for {column}")


def check_unique_key(rows: list[dict[str, str]], key_columns: tuple[str, ...]) -> None:
    """Check that the primary key uniquely identifies each row."""
    seen_keys: set[tuple[str, ...]] = set()

    for index, row in enumerate(rows, start=1):
        key = tuple(row[column] for column in key_columns)
        if key in seen_keys:
            raise DataQualityError(f"Row {index} has duplicate key {key}")
        seen_keys.add(key)


def parse_int(value: str, column: str, row_number: int) -> int:
    """Parse an integer value or raise a clear data quality error."""
    try:
        return int(value)
    except ValueError as exc:
        raise DataQualityError(
            f"Row {row_number} column {column} must be an integer, got {value!r}"
        ) from exc


def parse_decimal(value: str, column: str, row_number: int) -> Decimal:
    """Parse a decimal value or raise a clear data quality error."""
    try:
        return Decimal(value)
    except InvalidOperation as exc:
        raise DataQualityError(
            f"Row {row_number} column {column} must be decimal-like, got {value!r}"
        ) from exc


def check_positive_integer(rows: list[dict[str, str]], column: str) -> None:
    """Check that an integer column is greater than zero."""
    for index, row in enumerate(rows, start=1):
        value = parse_int(row[column], column, index)
        if value <= 0:
            raise DataQualityError(f"Row {index} column {column} must be positive")


def check_non_negative_integer(rows: list[dict[str, str]], column: str) -> None:
    """Check that an integer column is zero or greater."""
    for index, row in enumerate(rows, start=1):
        value = parse_int(row[column], column, index)
        if value < 0:
            raise DataQualityError(
                f"Row {index} column {column} cannot be negative"
            )


def check_non_negative_decimal(rows: list[dict[str, str]], column: str) -> None:
    """Check that a decimal column is zero or greater."""
    for index, row in enumerate(rows, start=1):
        value = parse_decimal(row[column], column, index)
        if value < 0:
            raise DataQualityError(
                f"Row {index} column {column} cannot be negative"
            )


def check_boolean_text(rows: list[dict[str, str]], column: str) -> None:
    """Check that a CSV boolean column contains only true/false text."""
    valid_values = {"True", "False"}

    for index, row in enumerate(rows, start=1):
        if row[column] not in valid_values:
            raise DataQualityError(
                f"Row {index} column {column} must be True or False"
            )


def check_url(rows: list[dict[str, str]], column: str) -> None:
    """Check that URL values have an HTTP scheme and host."""
    for index, row in enumerate(rows, start=1):
        parsed_url = urlparse(row[column])
        if parsed_url.scheme not in {"http", "https"} or not parsed_url.netloc:
            raise DataQualityError(
                f"Row {index} column {column} is not a valid HTTP URL"
            )


def validate_coincap_exchanges(path: Path = PROCESSED_EXCHANGES_PATH) -> None:
    """Run data quality checks on the processed CoinCap exchanges dataset."""
    columns, rows = read_processed_csv(path)

    check_columns(columns, SOURCE_CONTRACT.processed_columns)
    check_not_empty(rows)
    check_required_values(
        rows,
        SOURCE_CONTRACT.primary_key + ("name", "exchange_url"),
    )
    check_unique_key(rows, SOURCE_CONTRACT.primary_key)
    check_positive_integer(rows, "rank")
    check_non_negative_decimal(rows, "percent_total_volume")
    check_non_negative_decimal(rows, "volume_usd")
    check_non_negative_integer(rows, "trading_pairs")
    check_boolean_text(rows, "socket")
    check_url(rows, "exchange_url")

    print(f"Data quality checks passed for {len(rows)} rows in {path}")


if __name__ == "__main__":
    validate_coincap_exchanges()
