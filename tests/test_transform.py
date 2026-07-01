import pytest

from coincap_rebuild.transform import (
    DataContractError,
    extract_records,
    normalize_record,
    validate_raw_columns,
)


def sample_raw_record() -> dict:
    return {
        "exchangeId": "binance",
        "name": "Binance",
        "rank": "1",
        "percentTotalVolume": "42.5",
        "volumeUsd": "123456.78",
        "tradingPairs": "987",
        "socket": True,
        "exchangeUrl": "https://www.binance.com",
        "updated": 1782713700106,
    }


def test_extract_records_reads_data_list() -> None:
    payload = {"data": [sample_raw_record()]}

    records = extract_records(payload)

    assert records == [sample_raw_record()]


def test_extract_records_rejects_empty_data() -> None:
    with pytest.raises(DataContractError, match="zero records"):
        extract_records({"data": []})


def test_validate_raw_columns_rejects_missing_required_column() -> None:
    record = sample_raw_record()
    del record["volumeUsd"]

    with pytest.raises(DataContractError, match="volumeUsd"):
        validate_raw_columns([record])


def test_normalize_record_maps_raw_api_fields_to_processed_schema() -> None:
    row = normalize_record(sample_raw_record())

    assert row == {
        "exchange_id": "binance",
        "name": "Binance",
        "rank": 1,
        "percent_total_volume": "42.5",
        "volume_usd": "123456.78",
        "trading_pairs": 987,
        "socket": True,
        "exchange_url": "https://www.binance.com",
        "updated": 1782713700106,
    }
