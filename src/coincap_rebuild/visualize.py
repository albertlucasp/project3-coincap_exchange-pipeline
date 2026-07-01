import csv
from datetime import datetime, timezone
from html import escape
from pathlib import Path

from coincap_rebuild.config import (
    DASHBOARD_HTML_PATH,
    TOP_EXCHANGES_BY_VOLUME_PATH,
)


def read_top_exchanges(path: Path = TOP_EXCHANGES_BY_VOLUME_PATH) -> list[dict[str, str]]:
    """Read the analytics CSV used by the dashboard."""
    if not path.exists():
        raise FileNotFoundError(f"Analytics CSV does not exist: {path}")

    with path.open("r", encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def format_usd(value: str) -> str:
    """Format a numeric USD value for human-readable dashboard display."""
    amount = float(value)
    if amount >= 1_000_000_000:
        return f"${amount / 1_000_000_000:,.2f}B"
    if amount >= 1_000_000:
        return f"${amount / 1_000_000:,.2f}M"
    return f"${amount:,.2f}"


def build_bar_rows(rows: list[dict[str, str]]) -> str:
    """Build HTML rows with simple CSS bars."""
    if not rows:
        raise ValueError("Cannot build dashboard from zero analytics rows")

    max_volume = max(float(row["volume_usd"]) for row in rows)
    html_rows = []

    for row in rows:
        volume = float(row["volume_usd"])
        width = round((volume / max_volume) * 100, 2)
        name = escape(row["name"])
        exchange_id = escape(row["exchange_id"])
        volume_label = escape(format_usd(row["volume_usd"]))
        trading_pairs = escape(row["trading_pairs"])
        exchange_url = escape(row["exchange_url"])

        html_rows.append(
            f"""
            <tr>
              <td class="rank">{escape(row["rank"])}</td>
              <td>
                <a href="{exchange_url}" target="_blank" rel="noreferrer">{name}</a>
                <span>{exchange_id}</span>
              </td>
              <td>
                <div class="bar-track" aria-label="{name} volume {volume_label}">
                  <div class="bar-fill" style="width: {width}%"></div>
                </div>
              </td>
              <td class="numeric">{volume_label}</td>
              <td class="numeric">{trading_pairs}</td>
            </tr>
            """
        )

    return "\n".join(html_rows)


def build_dashboard_html(rows: list[dict[str, str]]) -> str:
    """Build a static HTML dashboard from analytics rows."""
    generated_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    total_volume = sum(float(row["volume_usd"]) for row in rows)
    total_pairs = sum(int(row["trading_pairs"]) for row in rows)
    top_exchange = rows[0]["name"] if rows else "N/A"

    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>CoinCap Exchange Dashboard</title>
  <style>
    :root {{
      color-scheme: light;
      --bg: #f6f8fb;
      --panel: #ffffff;
      --text: #172033;
      --muted: #667085;
      --line: #d9e0ea;
      --accent: #1f7a8c;
      --accent-soft: #d6eef3;
    }}

    body {{
      margin: 0;
      background: var(--bg);
      color: var(--text);
      font-family: Arial, Helvetica, sans-serif;
    }}

    main {{
      max-width: 1120px;
      margin: 0 auto;
      padding: 32px 20px 48px;
    }}

    header {{
      margin-bottom: 24px;
    }}

    h1 {{
      margin: 0 0 8px;
      font-size: 32px;
      font-weight: 700;
    }}

    .timestamp {{
      color: var(--muted);
      font-size: 14px;
    }}

    .metrics {{
      display: grid;
      grid-template-columns: repeat(3, minmax(0, 1fr));
      gap: 12px;
      margin-bottom: 20px;
    }}

    .metric {{
      background: var(--panel);
      border: 1px solid var(--line);
      border-radius: 8px;
      padding: 16px;
    }}

    .metric span {{
      display: block;
      color: var(--muted);
      font-size: 13px;
      margin-bottom: 8px;
    }}

    .metric strong {{
      font-size: 22px;
    }}

    section {{
      background: var(--panel);
      border: 1px solid var(--line);
      border-radius: 8px;
      overflow: hidden;
    }}

    h2 {{
      margin: 0;
      padding: 18px 20px;
      border-bottom: 1px solid var(--line);
      font-size: 20px;
    }}

    table {{
      width: 100%;
      border-collapse: collapse;
    }}

    th,
    td {{
      padding: 14px 16px;
      border-bottom: 1px solid var(--line);
      text-align: left;
      vertical-align: middle;
      font-size: 14px;
    }}

    th {{
      color: var(--muted);
      font-size: 12px;
      text-transform: uppercase;
    }}

    td a {{
      color: var(--text);
      font-weight: 700;
      text-decoration: none;
    }}

    td span {{
      display: block;
      color: var(--muted);
      font-size: 12px;
      margin-top: 4px;
    }}

    .rank {{
      width: 52px;
      color: var(--muted);
      font-weight: 700;
    }}

    .numeric {{
      text-align: right;
      white-space: nowrap;
    }}

    .bar-track {{
      width: 100%;
      height: 12px;
      background: var(--accent-soft);
      border-radius: 999px;
      overflow: hidden;
    }}

    .bar-fill {{
      height: 100%;
      background: var(--accent);
      border-radius: 999px;
    }}

    @media (max-width: 760px) {{
      .metrics {{
        grid-template-columns: 1fr;
      }}

      table {{
        display: block;
        overflow-x: auto;
      }}
    }}
  </style>
</head>
<body>
  <main>
    <header>
      <h1>CoinCap Exchange Dashboard</h1>
      <div class="timestamp">Generated at {generated_at}</div>
    </header>

    <div class="metrics">
      <div class="metric">
        <span>Top exchange</span>
        <strong>{escape(top_exchange)}</strong>
      </div>
      <div class="metric">
        <span>Top 10 volume</span>
        <strong>{escape(format_usd(str(total_volume)))}</strong>
      </div>
      <div class="metric">
        <span>Trading pairs</span>
        <strong>{total_pairs:,}</strong>
      </div>
    </div>

    <section>
      <h2>Top Exchanges by Volume</h2>
      <table>
        <thead>
          <tr>
            <th>Rank</th>
            <th>Exchange</th>
            <th>Volume Share</th>
            <th class="numeric">Volume USD</th>
            <th class="numeric">Pairs</th>
          </tr>
        </thead>
        <tbody>
          {build_bar_rows(rows)}
        </tbody>
      </table>
    </section>
  </main>
</body>
</html>
"""


def write_dashboard(
    rows: list[dict[str, str]],
    output_path: Path = DASHBOARD_HTML_PATH,
) -> Path:
    """Write the dashboard HTML file."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(build_dashboard_html(rows), encoding="utf-8")
    return output_path


def visualize_coincap_exchanges() -> Path:
    """Generate a static HTML dashboard from CoinCap analytics output."""
    rows = read_top_exchanges()
    output_path = write_dashboard(rows)
    print(f"Wrote dashboard to {output_path}")
    return output_path


if __name__ == "__main__":
    visualize_coincap_exchanges()
