import json
import os
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from coincap_rebuild.config import (
    COINCAP_API_KEY_ENV_VAR,
    COINCAP_EXCHANGES_URL,
    RAW_EXCHANGES_DIR,
    REQUEST_TIMEOUT_SECONDS,
)


def utc_timestamp() -> str:
    """Return a filesystem-friendly UTC timestamp."""
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def fetch_json(
    url: str = COINCAP_EXCHANGES_URL,
    timeout: int = REQUEST_TIMEOUT_SECONDS,
) -> dict:
    """Fetch JSON data from an HTTP API."""
    headers = {
        "Accept": "application/json",
        "User-Agent": "project3-coincap-rebuild/0.1",
    }

    api_key = os.getenv(COINCAP_API_KEY_ENV_VAR)
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    request = Request(
        url,
        headers=headers,
    )

    try:
        with urlopen(request, timeout=timeout) as response:
            return json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        if exc.code in {401, 403} and not api_key:
            raise RuntimeError(
                "CoinCap API requires an API key. Set the "
                f"{COINCAP_API_KEY_ENV_VAR} environment variable."
            ) from exc
        raise RuntimeError(f"CoinCap API returned HTTP {exc.code}") from exc
    except URLError as exc:
        raise RuntimeError(f"Could not connect to CoinCap API: {exc}") from exc


def save_raw_json(payload: dict, output_dir: Path = RAW_EXCHANGES_DIR) -> Path:
    """Save the source API response as raw JSON."""
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / f"{utc_timestamp()}.json"

    with output_path.open("w", encoding="utf-8") as file:
        json.dump(payload, file, indent=2)
        file.write("\n")

    return output_path


def extract_coincap_exchanges() -> Path:
    """Extract CoinCap exchanges and persist the raw API response."""
    payload = fetch_json()
    output_path = save_raw_json(payload)

    row_count = len(payload.get("data", []))
    print(f"Saved {row_count} exchange records to {output_path}")

    return output_path


if __name__ == "__main__":
    extract_coincap_exchanges()
