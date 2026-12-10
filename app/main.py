from typing import List
from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from .database import Base, engine, get_db
from .models import WeatherRecord
from .schemas import WeatherRecordOut

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Weather Data API",
    description="API REST para consulta de registros climáticos extraídos da OpenWeather.",
    version="1.0.0",
)


@app.get("/health", tags=["Health"])
def health():
    return {"status": "ok"}


@app.get("/weather", response_model=List[WeatherRecordOut], tags=["Weather"])
def list_weather(
    city: str | None = Query(None, description="Filtrar por cidade"),
    limit: int = Query(50, ge=1, le=500, description="Número máximo de registros"),
    db: Session = Depends(get_db),
):
    query = db.query(WeatherRecord)
    if city:
        query = query.filter(WeatherRecord.city.ilike(f"%{city}%"))
    return query.order_by(WeatherRecord.collected_at.desc()).limit(limit).all()


@app.get("/weather/{record_id}", response_model=WeatherRecordOut, tags=["Weather"])
def get_weather(record_id: int, db: Session = Depends(get_db)):
    record = db.query(WeatherRecord).filter(WeatherRecord.id == record_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="Registro não encontrado")
    return record