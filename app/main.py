"""API REST de consulta e coleta de dados climáticos da OpenWeather."""

import logging
import os
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, Query
from sqlalchemy.orm import Session

from .database import Base, engine, get_db
from .extractor import collect
from .models import WeatherRecord
from .schemas import WeatherRecordOut

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Executado ao iniciar a API: cria as tabelas, se ainda não existirem."""
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="Weather Data API",
    description="Coleta dados climáticos da OpenWeather e os disponibiliza via REST.",
    version="1.0.0",
    lifespan=lifespan,
)


def get_cities() -> list[str]:
    """Lê as cidades da variável de ambiente CITY (separadas por vírgula)."""
    return [c.strip() for c in os.getenv("CITY", "").split(",") if c.strip()]


@app.get("/health", tags=["Health"])
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/weather/collect", tags=["Weather"])
def collect_weather() -> dict[str, int]:
    """Coleta o clima atual das cidades configuradas em CITY e grava no banco."""
    cities = get_cities()
    if not cities:
        raise HTTPException(
            status_code=500, detail="Variável de ambiente CITY não configurada."
        )
    saved = collect(cities)
    return {"requested": len(cities), "saved": saved}


@app.get("/weather", response_model=list[WeatherRecordOut], tags=["Weather"])
def list_weather(
    city: str | None = Query(None, description="Filtrar por cidade"),
    limit: int = Query(50, ge=1, le=500, description="Número máximo de registros"),
    db: Session = Depends(get_db),
):
    """Lista os registros mais recentes, opcionalmente filtrados por cidade."""
    query = db.query(WeatherRecord)
    if city:
        query = query.filter(WeatherRecord.city.ilike(f"%{city}%"))
    return query.order_by(WeatherRecord.measured_at.desc()).limit(limit).all()


@app.get("/weather/{record_id}", response_model=WeatherRecordOut, tags=["Weather"])
def get_weather(record_id: int, db: Session = Depends(get_db)):
    """Retorna um registro pelo ID."""
    record = db.get(WeatherRecord, record_id)
    if not record:
        raise HTTPException(status_code=404, detail="Registro não encontrado")
    return record
