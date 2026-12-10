from datetime import datetime

from sqlalchemy import DateTime, String, func
from sqlalchemy.orm import Mapped, mapped_column

from .database import Base


class WeatherRecord(Base):
    """Registro do clima de uma cidade em um determinado momento."""

    __tablename__ = "weather_records"

    id: Mapped[int] = mapped_column(primary_key=True)
    city: Mapped[str] = mapped_column(String(120), index=True)
    country: Mapped[str] = mapped_column(String(2), comment="Código ISO do país")
    temperature: Mapped[float] = mapped_column(comment="Temperatura em °C")
    feels_like: Mapped[float] = mapped_column(comment="Sensação térmica em °C")
    humidity: Mapped[int] = mapped_column(comment="Umidade relativa em %")
    pressure: Mapped[int] = mapped_column(comment="Pressão atmosférica em hPa")
    description: Mapped[str] = mapped_column(String(255))
    wind_speed: Mapped[float] = mapped_column(comment="Velocidade do vento em m/s")
    measured_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        comment="Horário da medição (campo dt do OpenWeather)",
    )
    collected_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        comment="Horário em que o registro foi gravado",
    )
