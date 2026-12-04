import csv
import logging
from dataclasses import dataclass
from pathlib import Path

import httpx

logger = logging.getLogger(__name__)

GEOCODE_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"


@dataclass
class DailyForecast:
    date: str
    temp_max: float
    temp_min: float
    precipitation_mm: float


@dataclass
class ForecastSummary:
    city: str
    days_count: int
    avg_max_temp: float
    min_temp: float
    max_temp: float
    total_precip_mm: float
    comfort_label: str


def load_sample_forecast() -> tuple[str, list[DailyForecast]]:
    logger.info("Loading built-in offline sample forecast dataset")
    data = [
        DailyForecast("2026-12-04", 9.5, 2.1, 0.0),
        DailyForecast("2026-12-05", 7.2, 1.0, 4.8),
        DailyForecast("2026-12-06", 11.4, 3.5, 0.2),
        DailyForecast("2026-12-07", 14.0, 5.2, 0.0),
        DailyForecast("2026-12-08", 5.8, -0.5, 8.1),
    ]
    logger.debug("Loaded %d sample forecast entries", len(data))
    return "Saint-Etienne (sample)", data


def fetch_forecast(city: str, days: int = 5) -> tuple[str, list[DailyForecast]]:
    if not city.strip():
        logger.error("Rejected empty city query")
        raise ValueError("City name must not be empty.")
    if not 1 <= days <= 16:
        logger.error("Rejected out-of-range forecast horizon: days=%d", days)
        raise ValueError("Days must be between 1 and 16.")

    logger.info("Requesting %d-day forecast for city='%s'", days, city)
    with httpx.Client(timeout=10.0) as client:
        geo_resp = client.get(GEOCODE_URL, params={"name": city, "count": 1})
        geo_resp.raise_for_status()
        results = geo_resp.json().get("results") or []
        if not results:
            logger.warning("Geocoding returned zero results for city='%s'", city)
            raise ValueError(f"No matching city found for '{city}'.")

        place = results[0]
        logger.debug(
            "Geocoded '%s' to lat=%s, lon=%s",
            place["name"],
            place["latitude"],
            place["longitude"],
        )
        fc_resp = client.get(
            FORECAST_URL,
            params={
                "latitude": place["latitude"],
                "longitude": place["longitude"],
                "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum",
                "forecast_days": days,
                "timezone": "auto",
            },
        )
        fc_resp.raise_for_status()
        daily = fc_resp.json().get("daily", {})

    dates = daily.get("time", [])
    max_temps = daily.get("temperature_2m_max", [])
    min_temps = daily.get("temperature_2m_min", [])
    precips = daily.get("precipitation_sum", [])

    forecasts: list[DailyForecast] = []
    for dt, tmax, tmin, pr in zip(dates, max_temps, min_temps, precips, strict=True):
        forecasts.append(DailyForecast(dt, float(tmax), float(tmin), float(pr)))

    resolved_name = f"{place['name']}, {place.get('country_code', '')}".strip(", ")
    logger.info("Fetched %d forecast days for %s", len(forecasts), resolved_name)
    return resolved_name, forecasts


def summarize_forecast(city: str, forecasts: list[DailyForecast]) -> ForecastSummary:
    if not forecasts:
        logger.error("Cannot summarize empty forecast list for city='%s'", city)
        raise ValueError("Forecast list cannot be empty.")

    total_max = 0.0
    total_precip = 0.0
    lowest = forecasts[0].temp_min
    highest = forecasts[0].temp_max

    for day in forecasts:
        logger.debug(
            "Processing %s: max=%.1fC min=%.1fC precip=%.1fmm",
            day.date,
            day.temp_max,
            day.temp_min,
            day.precipitation_mm,
        )
        total_max += day.temp_max
        total_precip += day.precipitation_mm
        if day.temp_min < lowest:
            lowest = day.temp_min
        if day.temp_max > highest:
            highest = day.temp_max
        if day.temp_min <= -15.0 or day.precipitation_mm >= 50.0:
            logger.warning(
                "Extreme weather threshold reached on %s in %s", day.date, city
            )

    avg_max = round(total_max / len(forecasts), 2)
    if avg_max < 8.0:
        comfort = "Cold"
    elif avg_max <= 22.0:
        comfort = "Mild"
    else:
        comfort = "Warm"

    logger.info(
        "Computed summary for %s: avg_max=%.2fC, comfort=%s", city, avg_max, comfort
    )
    return ForecastSummary(
        city=city,
        days_count=len(forecasts),
        avg_max_temp=avg_max,
        min_temp=lowest,
        max_temp=highest,
        total_precip_mm=round(total_precip, 2),
        comfort_label=comfort,
    )


def export_csv(forecasts: list[DailyForecast], output_path: Path) -> Path:
    if not forecasts:
        logger.error("Refused CSV export because forecast list is empty")
        raise ValueError("Cannot export an empty forecast list.")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["date", "temp_max_c", "temp_min_c", "precipitation_mm"])
        for item in forecasts:
            writer.writerow(
                [item.date, item.temp_max, item.temp_min, item.precipitation_mm]
            )
    logger.info("Exported %d rows to %s", len(forecasts), output_path)
    return output_path
