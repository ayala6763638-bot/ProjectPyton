"""Outfit recommendation logic for the smart wardrobe assistant."""

from __future__ import annotations

from dataclasses import asdict, dataclass

from .weather_client import WeatherData


@dataclass(frozen=True)
class OutfitRecommendation:
    """A complete clothing recommendation for the user."""

    title: str
    items: list[str]
    accessories: list[str]
    warnings: list[str]
    weather_summary: str

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


class OutfitRecommender:
    """Creates practical outfit recommendations from weather conditions."""

    RAIN_CODES = {51, 53, 55, 56, 57, 61, 63, 65, 66, 67, 80, 81, 82}
    SNOW_CODES = {71, 73, 75, 77, 85, 86}
    STORM_CODES = {95, 96, 99}
    CLOUDY_CODES = {2, 3, 45, 48}

    def recommend(self, weather: WeatherData, activity: str) -> OutfitRecommendation:
        """Build an outfit recommendation for a selected activity."""
        activity = activity.strip().lower()
        items = self._base_layers(weather.temperature_c)
        accessories = self._weather_accessories(weather)
        warnings = self._warnings(weather, activity)
        title = self._title(weather, activity)

        if activity == "sport":
            items.append("breathable sport shirt")
            accessories.append("water bottle")
        elif activity == "work":
            items.append("comfortable smart-casual shoes")
            accessories.append("light bag for daily essentials")
        elif activity == "event":
            items.append("neat outer layer that matches the outfit")
            accessories.append("compact backup layer")

        weather_summary = (
            f"{weather.city}, {weather.country}: {weather.temperature_c:.1f}C, "
            f"humidity {weather.humidity_percent}%, wind {weather.wind_speed_kmh:.1f} km/h"
        )

        return OutfitRecommendation(
            title=title,
            items=items,
            accessories=accessories,
            warnings=warnings,
            weather_summary=weather_summary,
        )

    def _base_layers(self, temperature_c: float) -> list[str]:
        if temperature_c <= 5:
            return ["thermal base layer", "warm sweater", "heavy coat", "long pants"]
        if temperature_c <= 14:
            return ["long-sleeve shirt", "medium jacket", "long pants"]
        if temperature_c <= 22:
            return ["light shirt", "thin cardigan or denim jacket", "comfortable pants"]
        if temperature_c <= 30:
            return ["short-sleeve breathable shirt", "light trousers or skirt"]
        return ["very light shirt", "shorts or airy skirt", "sun-safe breathable fabric"]

    def _weather_accessories(self, weather: WeatherData) -> list[str]:
        accessories: list[str] = []
        if self._is_rainy(weather.weather_code) or weather.precipitation_mm > 0:
            accessories.extend(["umbrella", "water-resistant shoes"])
        if self._is_snowy(weather.weather_code):
            accessories.extend(["gloves", "warm hat", "non-slip shoes"])
        if weather.wind_speed_kmh >= 30:
            accessories.append("windproof jacket")
        if weather.temperature_c >= 28:
            accessories.extend(["sunglasses", "hat", "sunscreen"])
        return accessories or ["no special accessories needed"]

    def _warnings(self, weather: WeatherData, activity: str) -> list[str]:
        warnings: list[str] = []
        if self._is_stormy(weather.weather_code):
            warnings.append("Storm conditions detected: consider avoiding unnecessary travel.")
        if weather.wind_speed_kmh >= 45:
            warnings.append("Strong wind: avoid loose scarves and fragile umbrellas.")
        if weather.temperature_c >= 32 and activity == "sport":
            warnings.append("High heat for sport: prefer indoor training or cooler hours.")
        if weather.temperature_c <= 3:
            warnings.append("Very cold weather: keep hands, head, and neck covered.")
        if weather.humidity_percent >= 85 and weather.temperature_c >= 25:
            warnings.append("High humidity: choose light fabrics and drink water.")
        return warnings or ["No special safety warnings."]

    def _title(self, weather: WeatherData, activity: str) -> str:
        activity_label = {
            "sport": "Sport outfit",
            "work": "Work outfit",
            "event": "Event outfit",
        }.get(activity, "Daily outfit")

        if self._is_stormy(weather.weather_code):
            return f"{activity_label}: protected storm-ready look"
        if self._is_rainy(weather.weather_code):
            return f"{activity_label}: rain-ready look"
        if self._is_snowy(weather.weather_code):
            return f"{activity_label}: warm snow-ready look"
        if weather.weather_code in self.CLOUDY_CODES:
            return f"{activity_label}: comfortable cloudy-day look"
        return f"{activity_label}: weather-smart look"

    def _is_rainy(self, weather_code: int) -> bool:
        return weather_code in self.RAIN_CODES

    def _is_snowy(self, weather_code: int) -> bool:
        return weather_code in self.SNOW_CODES

    def _is_stormy(self, weather_code: int) -> bool:
        return weather_code in self.STORM_CODES
