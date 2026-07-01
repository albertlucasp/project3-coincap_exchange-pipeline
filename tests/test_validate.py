import csv
from pathlib import Path

import pytest

from coincap_rebuild.config import SOURCE_CONTRACT
from coincap_rebuild.validate import DataQualityError, validate_coincap_exchanges


def valid_processed_row(exchange_id: str = "binance") -> dict[str, str]:
    return {
        "exchange_id": exchange_id,
        "name": "Binance",
        "rank": "1",
        "percent_total_volume": "42.5",
        "volume_usd": "123456.78",
        "trading_pairs": "987",
        "socket": "True",
        "exchange_url": "https://www.binance.com",
        "updated": "1782713700106",
    }


def write_processed_csv(path: Path, rows: list[dict[str, str]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=SOURCE_CONTRACT.processed_columns)
        writer.writeheader()
        writer.writerows(rows)


def test_validate_coincap_exchanges_accepts_valid_processed_csv(tmp_path: Path) -> None:
    csv_path = tmp_path / "coincap_exchanges.csv"
    write_processed_csv(csv_path, [valid_processed_row()])

    validate_coincap_exchanges(csv_path)


def test_validate_coincap_exchanges_rejects_duplicate_exchange_id(
    tmp_path: Path,
) -> None:
    csv_path = tmp_path / "coincap_exchanges.csv"
    write_processed_csv(
        csv_path,
        [
            valid_processed_row("binance"),
            valid_processed_row("binance"),
        ],
    )

    with pytest.raises(DataQualityError, match="duplicate key"):
        validate_coincap_exchanges(csv_path)


def test_validate_coincap_exchanges_rejects_negative_volume(tmp_path: Path) -> None:
    csv_path = tmp_path / "coincap_exchanges.csv"
    row = valid_processed_row()
    row["volume_usd"] = "-1"
    write_processed_csv(csv_path, [row])

    with pytest.raises(DataQualityError, match="volume_usd"):
        validate_coincap_exchanges(csv_path)


def test_validate_coincap_exchanges_rejects_invalid_url(tmp_path: Path) -> None:
    csv_path = tmp_path / "coincap_exchanges.csv"
    row = valid_processed_row()
    row["exchange_url"] = "not-a-url"
    write_processed_csv(csv_path, [row])

    with pytest.raises(DataQualityError, match="valid HTTP URL"):
        validate_coincap_exchanges(csv_path)
