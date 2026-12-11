import logging
import os
from datetime import UTC, datetime

import requests
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from .database import SessionLocal
from .models import WeatherRecord

logger = logging.getLogger(__name__)

OPENWEATHER_URL = "https://api.openweathermap.org/data/2.5/weather"
REQUEST_TIMEOUT = 10  # segundos


class OpenWeatherError(Exception):
    """Erro ao consultar a API do OpenWeather."""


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
    try:
        response = requests.get(OPENWEATHER_URL, params=params, timeout=REQUEST_TIMEOUT)
    except requests.RequestException as exc:
        raise OpenWeatherError(
            f"Falha de conexão com o OpenWeather ({type(exc).__name__})."
        ) from None

    if not response.ok:
        raise OpenWeatherError(
            f"OpenWeather respondeu com status {response.status_code}."
        )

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
        measured_at=datetime.fromtimestamp(data["dt"], tz=UTC),
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


def collect(cities: list[str]) -> int:

    saved = 0
    with SessionLocal() as db:
        for city in cities:
            try:
                record = save_weather(db, fetch_weather(city))
            except (OpenWeatherError, KeyError) as exc:
                logger.error("Falha ao coletar %r: %s", city, exc)
                continue
            except SQLAlchemyError:
                db.rollback()
                logger.exception("Erro ao gravar %r no banco.", city)
                continue

            logger.info(
                "Registro %d salvo: %s (%s), %.1f °C",
                record.id,
                record.city,
                record.country,
                record.temperature,
            )
            saved += 1
    return saved
