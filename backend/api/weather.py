from fastapi import APIRouter, HTTPException, Depends, Query
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta

from services.weather_service import WeatherService
from core.database import get_db, Session

router = APIRouter()


class WeatherRequest(BaseModel):
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)


class CurrentWeatherResponse(BaseModel):
    location: Dict[str, float]
    temperature: float
    humidity: float
    wind_speed: float
    wind_direction: float
    precipitation: float
    pressure: float
    weather_description: str
    timestamp: datetime
    source: str


class WeatherForecastResponse(BaseModel):
    location: Dict[str, float]
    forecast: List[Dict[str, Any]]
    source: str
    generated_at: datetime


class WeatherHistoryResponse(BaseModel):
    location: Dict[str, float]
    historical_data: List[Dict[str, Any]]
    period: str
    source: str


@router.get("/current", response_model=CurrentWeatherResponse)
async def get_current_weather(
    latitude: float = Query(..., ge=-90, le=90),
    longitude: float = Query(..., ge=-180, le=180),
    db: Session = Depends(get_db)
):
    """
    Get current weather conditions for a specific location.
    """
    try:
        weather_service = WeatherService(db)
        weather_data = await weather_service.get_current_weather(latitude, longitude)
        return weather_data
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch weather data: {str(e)}")


@router.get("/forecast", response_model=WeatherForecastResponse)
async def get_weather_forecast(
    latitude: float = Query(..., ge=-90, le=90),
    longitude: float = Query(..., ge=-180, le=180),
    days: int = Query(default=5, ge=1, le=14),
    db: Session = Depends(get_db)
):
    """
    Get weather forecast for a specific location.
    """
    try:
        weather_service = WeatherService(db)
        forecast_data = await weather_service.get_weather_forecast(latitude, longitude, days)
        return forecast_data
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch forecast: {str(e)}")


@router.get("/history", response_model=WeatherHistoryResponse)
async def get_weather_history(
    latitude: float = Query(..., ge=-90, le=90),
    longitude: float = Query(..., ge=-180, le=180),
    start_date: str = Query(..., description="Start date in YYYY-MM-DD format"),
    end_date: str = Query(..., description="End date in YYYY-MM-DD format"),
    db: Session = Depends(get_db)
):
    """
    Get historical weather data for a specific location and time period.
    """
    try:
        # Parse dates
        start_dt = datetime.strptime(start_date, "%Y-%m-%d")
        end_dt = datetime.strptime(end_date, "%Y-%m-%d")
        
        if end_dt < start_dt:
            raise ValueError("End date must be after start date")
        
        if (end_dt - start_dt).days > 365:
            raise ValueError("Maximum time range is 365 days")
        
        weather_service = WeatherService(db)
        history_data = await weather_service.get_weather_history(
            latitude, longitude, start_dt, end_dt
        )
        return history_data
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch weather history: {str(e)}")


@router.get("/extremes")
async def get_weather_extremes(
    latitude: float = Query(..., ge=-90, le=90),
    longitude: float = Query(..., ge=-180, le=180),
    radius_km: float = Query(default=50, ge=1, le=500),
    db: Session = Depends(get_db)
):
    """
    Get extreme weather conditions in the area (high winds, extreme temperatures, etc.).
    """
    try:
        weather_service = WeatherService(db)
        extremes = await weather_service.get_weather_extremes(latitude, longitude, radius_km)
        return extremes
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch weather extremes: {str(e)}")


@router.get("/fire-weather-index")
async def get_fire_weather_index(
    latitude: float = Query(..., ge=-90, le=90),
    longitude: float = Query(..., ge=-180, le=180),
    db: Session = Depends(get_db)
):
    """
    Calculate Fire Weather Index (FWI) for wildfire risk assessment.
    """
    try:
        weather_service = WeatherService(db)
        fwi_data = await weather_service.calculate_fire_weather_index(latitude, longitude)
        return fwi_data
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to calculate FWI: {str(e)}")


@router.get("/precipitation-forecast")
async def get_precipitation_forecast(
    latitude: float = Query(..., ge=-90, le=90),
    longitude: float = Query(..., ge=-180, le=180),
    hours: int = Query(default=48, ge=1, le=168),
    db: Session = Depends(get_db)
):
    """
    Get detailed precipitation forecast for flood risk assessment.
    """
    try:
        weather_service = WeatherService(db)
        precipitation_data = await weather_service.get_precipitation_forecast(
            latitude, longitude, hours
        )
        return precipitation_data
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch precipitation forecast: {str(e)}")


@router.post("/batch")
async def get_batch_weather_data(
    locations: List[WeatherRequest],
    include_forecast: bool = Query(default=True),
    db: Session = Depends(get_db)
):
    """
    Get weather data for multiple locations simultaneously.
    """
    try:
        if len(locations) > 50:
            raise HTTPException(status_code=400, detail="Maximum 50 locations allowed")
        
        weather_service = WeatherService(db)
        batch_data = await weather_service.get_batch_weather_data(
            [(loc.latitude, loc.longitude) for loc in locations],
            include_forecast
        )
        return batch_data
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch batch weather data: {str(e)}")


@router.get("/alerts")
async def get_weather_alerts(
    latitude: float = Query(..., ge=-90, le=90),
    longitude: float = Query(..., ge=-180, le=180),
    radius_km: float = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db)
):
    """
    Get active weather alerts and warnings in the specified area.
    """
    try:
        weather_service = WeatherService(db)
        alerts = await weather_service.get_weather_alerts(latitude, longitude, radius_km)
        return alerts
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch weather alerts: {str(e)}")


@router.get("/statistics")
async def get_weather_statistics(
    latitude: float = Query(..., ge=-90, le=90),
    longitude: float = Query(..., ge=-180, le=180),
    period_days: int = Query(default=30, ge=7, le=365),
    db: Session = Depends(get_db)
):
    """
    Get weather statistics for the specified location and period.
    """
    try:
        weather_service = WeatherService(db)
        statistics = await weather_service.get_weather_statistics(
            latitude, longitude, period_days
        )
        return statistics
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch weather statistics: {str(e)}")