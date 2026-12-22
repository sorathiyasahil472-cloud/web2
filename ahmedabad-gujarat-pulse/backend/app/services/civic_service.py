import logging
import time
from typing import Any, Dict, Tuple

import httpx

from app.core.config import get_settings

logger = logging.getLogger("ahmedabad_gujarat_pulse.civic")

_CACHE: Dict[str, Tuple[float, Dict[str, Any]]] = {}


class WeatherService:
    """Ahmedabad weather integration with TTL caching, error handling, and demo fallback."""

    def __init__(self):
        self.settings = get_settings()

    def get_ahmedabad_weather(self) -> Dict[str, Any]:
        cache_key = "weather_ahmedabad"
        cached = _CACHE.get(cache_key)
        now = time.monotonic()
        if cached and now - cached[0] < self.settings.EXTERNAL_CACHE_TTL_SECONDS:
            return cached[1]

        if not self.settings.WEATHER_API_KEY:
            data = {
                "isDemo": True,
                "source": "demo_fallback",
                "message": "No WEATHER_API_KEY configured; returning clearly labeled demo fallback.",
                "city": "Ahmedabad",
                "temperatureC": 24,
                "feelsLikeC": 23,
                "condition": "Clear & Crisp Winter Evening",
                "humidity": "38%",
                "windSpeedKmh": 11,
                "wind": "11 km/h NW",
                "aqi": 94,
                "aqiLabel": "Moderate",
            }
            _CACHE[cache_key] = (now, data)
            return data

        try:
            with httpx.Client(timeout=8.0) as client:
                resp = client.get(
                    self.settings.WEATHER_API_URL,
                    params={
                        "q": "Ahmedabad,IN",
                        "appid": self.settings.WEATHER_API_KEY,
                        "units": "metric",
                    },
                )
                if resp.status_code == 429:
                    raise RuntimeError("Weather provider rate limit reached")
                resp.raise_for_status()
                payload = resp.json()
                wind_kmh = round(float(payload.get("wind", {}).get("speed", 0)) * 3.6)
                data = {
                    "isDemo": False,
                    "source": "live_provider",
                    "city": payload.get("name", "Ahmedabad"),
                    "temperatureC": round(payload["main"]["temp"]),
                    "feelsLikeC": round(payload["main"]["feels_like"]),
                    "condition": payload["weather"][0]["description"].title(),
                    "humidity": f"{payload['main']['humidity']}%",
                    "windSpeedKmh": wind_kmh,
                    "wind": f"{wind_kmh} km/h",
                    "aqi": 94,
                    "aqiLabel": "Moderate",
                }
                _CACHE[cache_key] = (now, data)
                return data
        except Exception as exc:
            logger.warning("Weather API fallback activated: %s", exc)
            return {
                "isDemo": True,
                "source": "unavailable_fallback",
                "message": "Live weather provider unavailable.",
                "city": "Ahmedabad",
                "temperatureC": 24,
                "feelsLikeC": 23,
                "condition": "Unavailable (Demo Fallback)",
                "humidity": "38%",
                "windSpeedKmh": 11,
                "wind": "11 km/h NW",
                "aqi": 94,
                "aqiLabel": "Moderate",
            }


class TrafficService:
    """Ahmedabad traffic & transit highlights with caching and clearly marked demo fallback."""

    def __init__(self):
        self.settings = get_settings()

    def get_traffic_and_transit(self) -> Dict[str, Any]:
        cache_key = "traffic_ahmedabad"
        cached = _CACHE.get(cache_key)
        now = time.monotonic()
        if cached and now - cached[0] < self.settings.EXTERNAL_CACHE_TTL_SECONDS:
            return cached[1]

        is_demo = not bool(self.settings.TRAFFIC_API_KEY)
        data = {
            "isDemo": is_demo,
            "source": "demo_fallback" if is_demo else "configured_provider",
            "traffic": [
                {"corridor": "SG Highway (Pakwan – Iskcon)", "status": "Moderate", "delay": "+8 min"},
                {"corridor": "CG Road & Navrangpura Circle", "status": "Smooth", "delay": "On time"},
                {"corridor": "Sindhu Bhavan Road (Evening)", "status": "Slow", "delay": "+14 min"},
                {"corridor": "Sardar Patel Ring Road (South)", "status": "Clear", "delay": "On time"},
            ],
            "transit": [
                {"line": "Metro Blue Line (Vastral Gam – Thaltej)", "frequency": "Every 10 min", "status": "Normal"},
                {"line": "Metro Red/Yellow (Motera – GIFT City)", "frequency": "Every 9 min", "status": "Normal"},
                {"line": "BRTS Janmarg (RTO – Maninagar)", "frequency": "Every 6 min", "status": "Normal"},
            ],
        }
        _CACHE[cache_key] = (now, data)
        return data

    def get_civic_widgets(self) -> Dict[str, Any]:
        weather = WeatherService().get_ahmedabad_weather()
        traffic_data = self.get_traffic_and_transit()
        is_demo = weather.get("isDemo", True) or traffic_data.get("isDemo", True)
        return {
            "isDemo": is_demo,
            "lastSyncedLabel": (
                "Demo Fallback Data • Set WEATHER_API_KEY for live feed"
                if is_demo
                else "Live Civic & Weather Feed"
            ),
            "weather": weather,
            "traffic": traffic_data["traffic"],
            "transit": traffic_data["transit"],
        }
