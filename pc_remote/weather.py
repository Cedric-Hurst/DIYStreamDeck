import requests
import os

try:
    # Load .env into environment if available
    from config import load_env  # type: ignore
    load_env()
except Exception:
    pass

WEATHER_API_KEY = os.getenv("WEATHER_API_KEY", "")
WEATHER_LAT = os.getenv("WEATHER_LAT", "35.30693309748013")
WEATHER_LON = os.getenv("WEATHER_LON", "-78.60985389418458")
WEATHER_UNITS = os.getenv("WEATHER_UNITS", "imperial")

def update_weather(label):
    try:
        url = f"https://api.openweathermap.org/data/2.5/weather?lat={WEATHER_LAT}&lon={WEATHER_LON}&appid={WEATHER_API_KEY}&units={WEATHER_UNITS}"
        res = requests.get(url)
        data = res.json()
        if data["cod"] != 200:
            raise Exception(data.get("message", "Weather API error"))
        temp = round(data["main"]["temp"])
        desc = data["weather"][0]["main"]
        label.config(text=f"{temp}°F - {desc}")
    except Exception:
        label.config(text="❌ Weather error")
