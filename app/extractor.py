import os
import requests
from sqlalchemy.orm import Session
from .models import WeatherRecord

OPENWEATHER_URL = "https://api.openweathermap.org/data/2.5/weather"


def fetch_weather(city: str) -> dict:
    api_key = os.getenv("OPENWEATHER_API_KEY")
    if not api_key:
        raise RuntimeError("OPENWEATHER_API_KEY não configurada no .env")

    params = {
        "q": city,
        "appid": api_key,
        "units": "metric",
        "lang": "pt_br",
    }
    response = requests.get(OPENWEATHER_URL, params=params, timeout=10)
    response.raise_for_status()
    return response.json()


def save_weather(db: Session, data: dict) -> WeatherRecord:
    record = WeatherRecord(
        city=data["name"],
        country=data["sys"]["country"],
        temperature=data["main"]["temp"],
        feels_like=data["main"]["feels_like"],
        humidity=data["main"]["humidity"],
        pressure=data["main"]["pressure"],
        description=data["weather"][0]["description"],
        wind_speed=data["wind"]["speed"],
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record