import csv
from pathlib import Path

import duckdb

from coincap_rebuild.config import (
    PROCESSED_EXCHANGES_PATH,
    TOP_EXCHANGES_BY_VOLUME_PATH,
)


def sql_string(value: Path) -> str:
    """Return a safe SQL string literal for a local file path."""
    return "'" + str(value).replace("'", "''") + "'"


def build_top_exchanges_by_volume(
    input_path: Path = PROCESSED_EXCHANGES_PATH,
    output_path: Path = TOP_EXCHANGES_BY_VOLUME_PATH,
    limit: int = 10,
) -> Path:
    """Query the processed CSV and save the top exchanges by USD volume."""
    if not input_path.exists():
        raise FileNotFoundError(f"Processed CSV does not exist: {input_path}")

    if limit <= 0:
        raise ValueError("limit must be greater than zero")

    output_path.parent.mkdir(parents=True, exist_ok=True)

    result = duckdb.sql(
        f"""
        select
            exchange_id,
            name,
            rank,
            cast(volume_usd as double) as volume_usd,
            trading_pairs,
            exchange_url
        from read_csv_auto({sql_string(input_path)})
        order by volume_usd desc
        limit {int(limit)}
        """
    )

    rows = result.fetchall()
    columns = [column[0] for column in result.description]

    with output_path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(columns)
        writer.writerows(rows)

    print(f"Wrote top {limit} exchanges by volume to {output_path}")
    return output_path


if __name__ == "__main__":
    build_top_exchanges_by_volume()
