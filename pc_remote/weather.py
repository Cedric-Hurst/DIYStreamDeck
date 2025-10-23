import requests
import os

try:
    # Load .env into environment if available
    from config import load_env  # type: ignore
    load_env()
except Exception:
    pass


def update_weather(label):
    try:
        api_key = os.getenv("WEATHER_API_KEY", "")
        lat = os.getenv("WEATHER_LAT", "35.30693309748013")
        lon = os.getenv("WEATHER_LON", "-78.60985389418458")
        units = os.getenv("WEATHER_UNITS", "imperial")
        url = f"https://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&appid={api_key}&units={units}"
        res = requests.get(url)
        data = res.json()
        if data.get("cod") != 200:
            raise Exception(data.get("message", "Weather API error"))
        temp = round(data["main"]["temp"])
        desc = data["weather"][0]["main"]
        unit_symbol = "°C" if units == "metric" else "°F"
        label.config(text=f"{temp}{unit_symbol} - {desc}")
    except Exception:
        label.config(text="Weather error")

