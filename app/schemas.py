from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class WeatherRecordOut(BaseModel):
    """Registro climático retornado pela API."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    city: str = Field(description="Nome da cidade")
    country: str = Field(description="Código ISO do país (ex.: BR)")
    temperature: float = Field(description="Temperatura em °C")
    feels_like: float = Field(description="Sensação térmica em °C")
    humidity: int = Field(description="Umidade relativa em %")
    pressure: int = Field(description="Pressão atmosférica em hPa")
    description: str = Field(description="Descrição do clima (ex.: céu limpo)")
    wind_speed: float = Field(description="Velocidade do vento em m/s")
    measured_at: datetime = Field(description="Horário da medição pelo OpenWeather")
    collected_at: datetime = Field(description="Horário em que o registro foi gravado")
