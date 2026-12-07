"""Fetch current conditions and a short forecast from OpenWeather."""

import argparse
import json
import os
import sys
from pathlib import Path
from typing import Any

import requests


API_BASE = "https://api.openweathermap.org/data/2.5"


def fetch_weather(city: str, api_key: str, session: Any = requests) -> dict[str, Any]:
    """Fetch current weather and the next five three-hour forecast periods."""
    params = {"q": city, "appid": api_key, "units": "metric"}
    current_response = session.get(
        f"{API_BASE}/weather", params=params, timeout=15
    )
    current_response.raise_for_status()
    current = current_response.json()

    forecast_response = session.get(
        f"{API_BASE}/forecast", params=params, timeout=15
    )
    forecast_response.raise_for_status()
    forecast = forecast_response.json()

    if "main" not in current or "list" not in forecast:
        raise ValueError("The weather API returned an unexpected response.")

    return {
        "city": current.get("name", city),
        "country": current.get("sys", {}).get("country", ""),
        "temperature_c": current["main"].get("temp"),
        "feels_like_c": current["main"].get("feels_like"),
        "humidity_percent": current["main"].get("humidity"),
        "conditions": current.get("weather", [{}])[0].get("description", "Unknown"),
        "forecast": [
            {
                "time": entry.get("dt_txt", ""),
                "temperature_c": entry.get("main", {}).get("temp"),
                "conditions": entry.get("weather", [{}])[0].get("description", "Unknown"),
            }
            for entry in forecast["list"][:5]
        ],
    }


def format_weather(data: dict[str, Any], output_format: str) -> str:
    if output_format == "json":
        return json.dumps(data, ensure_ascii=False, indent=2) + "\n"

    place = ", ".join(part for part in (data["city"], data["country"]) if part)
    lines = [
        f"Weather for {place}",
        f"Conditions: {data['conditions']}",
        f"Temperature: {data['temperature_c']} °C (feels like {data['feels_like_c']} °C)",
        f"Humidity: {data['humidity_percent']}%",
        "",
        "Forecast:",
    ]
    lines.extend(
        f"- {entry['time']}: {entry['temperature_c']} °C, {entry['conditions']}"
        for entry in data["forecast"]
    )
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("city", help="City name, for example 'London' or 'Tokyo'")
    parser.add_argument("--format", choices=("text", "json"), default="text")
    parser.add_argument("--output", type=Path, help="Optional path to save the result")
    args = parser.parse_args()

    api_key = os.environ.get("OPENWEATHER_API_KEY")
    if not api_key:
        print("Set the OPENWEATHER_API_KEY environment variable first.", file=sys.stderr)
        return 1

    try:
        data = fetch_weather(args.city, api_key)
        content = format_weather(data, args.format)
        if args.output:
            args.output.write_text(content, encoding="utf-8")
        else:
            print(content, end="")
    except requests.RequestException as error:
        print(f"Weather request failed: {error}", file=sys.stderr)
        return 1
    except (OSError, ValueError) as error:
        print(f"Weather app failed: {error}", file=sys.stderr)
        return 1

    if args.output:
        print(f"Saved weather report to {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
