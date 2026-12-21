
import os
import requests

from datetime import datetime, timezone
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("WEATHER_API_KEY")

BASE_URL = "https://api.openweathermap.org/data/2.5/weather"


def get_current_weather(location: str) -> dict:
    """
    Fetch current weather information for a city.

    Args:
        location: City name.

    Returns:
        Dictionary containing weather information.
    """

    if not API_KEY:
        raise ValueError("OpenWeatherMap API key is missing.")

    params = {
        "q": location,
        "appid": API_KEY,
        "units": "metric"
    }

    response = requests.get(
        BASE_URL,
        params=params,
        timeout=15
    )

    response.raise_for_status()

    data = response.json()

    return {
        "location": data["name"],
        "country": data["sys"]["country"],
        "temperature_c": data["main"]["temp"],
        "feels_like_c": data["main"]["feels_like"],
        "humidity_percent": data["main"]["humidity"],
        "weather_description": data["weather"][0]["description"],
        "wind_speed_m_s": data["wind"]["speed"],
        "rainfall_1h_mm": data.get("rain", {}).get("1h"),
        "observed_at_utc": datetime.fromtimestamp(
            data["dt"], tz=timezone.utc
        ).isoformat(),
        "data_source": "OpenWeatherMap"
    }

if __name__ == "__main__":
    response = requests.get(
        BASE_URL,
        params={
            "q": "Pune",
            "appid": API_KEY,
            "units": "metric"
        },
        timeout=15
    )

    print("Status code:", response.status_code)
    print("API response:", response.json())
