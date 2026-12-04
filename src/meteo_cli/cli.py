import argparse
import sys
from pathlib import Path

from rich.console import Console
from rich.table import Table

from meteo_cli.analyzer import (
    export_csv,
    fetch_forecast,
    load_sample_forecast,
    summarize_forecast,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="meteo-cli",
        description="Analyze multi-day weather forecasts.",
    )
    parser.add_argument("city", nargs="?", default="Saint-Etienne", help="City name")
    parser.add_argument("--days", type=int, default=5, help="Forecast days (1-16)")
    parser.add_argument(
        "--sample",
        action="store_true",
        help="Use offline sample data instead of calling Open-Meteo",
    )
    parser.add_argument("--csv", type=Path, help="Optional CSV export path")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    console = Console()

    try:
        if args.sample:
            city_name, forecasts = load_sample_forecast()
        else:
            city_name, forecasts = fetch_forecast(args.city, days=args.days)
        summary = summarize_forecast(city_name, forecasts)
    except Exception as exc:
        console.print(f"[red]Error:[/red] {exc}")
        return 1

    table = Table(title=f"Forecast for {summary.city}")
    table.add_column("Date")
    table.add_column("Max (C)", justify="right")
    table.add_column("Min (C)", justify="right")
    table.add_column("Precip (mm)", justify="right")
    for item in forecasts:
        table.add_row(
            item.date,
            f"{item.temp_max:.1f}",
            f"{item.temp_min:.1f}",
            f"{item.precipitation_mm:.1f}",
        )
    console.print(table)
    console.print(
        f"Avg max: {summary.avg_max_temp} C | "
        f"Range: {summary.min_temp}..{summary.max_temp} C | "
        f"Comfort: {summary.comfort_label}"
    )

    if args.csv:
        saved = export_csv(forecasts, args.csv)
        console.print(f"Saved CSV to {saved}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
