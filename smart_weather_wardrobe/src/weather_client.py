"""Weather API client built with the requests package."""

from __future__ import annotations

from dataclasses import dataclass

import requests


@dataclass(frozen=True)
class CityLocation:
    """Geographic information returned by the geocoding service."""

    name: str
    country: str
    latitude: float
    longitude: float


@dataclass(frozen=True)
class WeatherData:
    """Current weather details used by the recommendation engine."""

    city: str
    country: str
    temperature_c: float
    humidity_percent: int
    precipitation_mm: float
    wind_speed_kmh: float
    weather_code: int


class WeatherClient:
    """Fetches current weather data from the Open-Meteo public API."""

    GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
    FORECAST_URL = "https://api.open-meteo.com/v1/forecast"

    def __init__(self, timeout_seconds: int = 10) -> None:
        self.timeout_seconds = timeout_seconds

    def search_city(self, city_name: str) -> CityLocation:
        """Return the best matching city for the given name."""
        normalized_city = city_name.strip()
        if not normalized_city:
            raise ValueError("Please enter a city name.")

        response = requests.get(
            self.GEOCODING_URL,
            params={"name": normalized_city, "count": 1, "language": "en", "format": "json"},
            timeout=self.timeout_seconds,
        )
        response.raise_for_status()
        payload = response.json()

        results = payload.get("results") or []
        if not results:
            raise ValueError(f"Could not find weather data for '{city_name}'.")

        first_result = results[0]
        return CityLocation(
            name=first_result["name"],
            country=first_result.get("country", "Unknown"),
            latitude=float(first_result["latitude"]),
            longitude=float(first_result["longitude"]),
        )

    def get_current_weather(self, city_name: str) -> WeatherData:
        """Resolve a city name and return its current weather."""
        location = self.search_city(city_name)
        response = requests.get(
            self.FORECAST_URL,
            params={
                "latitude": location.latitude,
                "longitude": location.longitude,
                "current": (
                    "temperature_2m,relative_humidity_2m,precipitation,"
                    "weather_code,wind_speed_10m"
                ),
                "timezone": "auto",
            },
            timeout=self.timeout_seconds,
        )
        response.raise_for_status()
        payload = response.json()
        current = payload.get("current") or {}

        required_fields = [
            "temperature_2m",
            "relative_humidity_2m",
            "precipitation",
            "weather_code",
            "wind_speed_10m",
        ]
        missing_fields = [field for field in required_fields if field not in current]
        if missing_fields:
            raise ValueError(f"Weather service returned incomplete data: {missing_fields}")

        return WeatherData(
            city=location.name,
            country=location.country,
            temperature_c=float(current["temperature_2m"]),
            humidity_percent=int(current["relative_humidity_2m"]),
            precipitation_mm=float(current["precipitation"]),
            wind_speed_kmh=float(current["wind_speed_10m"]),
            weather_code=int(current["weather_code"]),
        )
