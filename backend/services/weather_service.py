import aiohttp
import numpy as np
from typing import Dict, Any, List, Tuple, Optional
from datetime import datetime, timedelta
import asyncio

from core.database import Session, WeatherData
from core.config import settings


class WeatherService:
    def __init__(self, db: Session):
        self.db = db
        self.api_key = settings.OPENWEATHER_API_KEY
        self.base_url = "https://api.openweathermap.org/data/2.5"
    
    async def get_current_weather(self, latitude: float, longitude: float) -> Dict[str, Any]:
        """Get current weather conditions from OpenWeatherMap API."""
        try:
            url = f"{self.base_url}/weather"
            params = {
                "lat": latitude,
                "lon": longitude,
                "appid": self.api_key or "demo_key",
                "units": "metric"
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        return self._parse_current_weather(data, latitude, longitude)
                    else:
                        # Return mock data if API fails
                        return self._get_mock_current_weather(latitude, longitude)
                        
        except Exception as e:
            print(f"Weather API error: {e}")
            return self._get_mock_current_weather(latitude, longitude)
    
    def _parse_current_weather(self, data: Dict[str, Any], lat: float, lon: float) -> Dict[str, Any]:
        """Parse OpenWeatherMap API response."""
        try:
            main = data.get("main", {})
            wind = data.get("wind", {})
            weather = data.get("weather", [{}])[0]
            
            parsed = {
                "location": {"latitude": lat, "longitude": lon},
                "temperature": main.get("temp", 0),
                "humidity": main.get("humidity", 0),
                "wind_speed": wind.get("speed", 0),
                "wind_direction": wind.get("deg", 0),
                "precipitation": data.get("rain", {}).get("1h", 0),
                "pressure": main.get("pressure", 1013),
                "weather_description": weather.get("description", "unknown"),
                "timestamp": datetime.utcnow(),
                "source": "openweathermap"
            }
            
            # Store in database
            if self.db:
                self._store_weather_data(parsed)
            
            return parsed
            
        except Exception as e:
            print(f"Error parsing weather data: {e}")
            return self._get_mock_current_weather(lat, lon)
    
    def _get_mock_current_weather(self, lat: float, lon: float) -> Dict[str, Any]:
        """Generate mock weather data for development/testing."""
        # Generate realistic mock data based on location and season
        base_temp = 20 + (lat / 90) * 15  # Rough temperature based on latitude
        
        return {
            "location": {"latitude": lat, "longitude": lon},
            "temperature": base_temp + np.random.uniform(-5, 5),
            "humidity": np.random.uniform(30, 80),
            "wind_speed": np.random.uniform(0, 15),
            "wind_direction": np.random.uniform(0, 360),
            "precipitation": np.random.uniform(0, 5),
            "pressure": np.random.uniform(1000, 1025),
            "weather_description": "clear sky",
            "timestamp": datetime.utcnow(),
            "source": "mock"
        }
    
    async def get_weather_forecast(
        self,
        latitude: float,
        longitude: float,
        days: int = 5
    ) -> Dict[str, Any]:
        """Get weather forecast for specified days."""
        try:
            url = f"{self.base_url}/forecast"
            params = {
                "lat": latitude,
                "lon": longitude,
                "appid": self.api_key or "demo_key",
                "units": "metric",
                "cnt": min(days * 8, 40)  # API returns 3-hour intervals
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        return self._parse_forecast_data(data, latitude, longitude)
                    else:
                        return self._get_mock_forecast(latitude, longitude, days)
                        
        except Exception as e:
            print(f"Forecast API error: {e}")
            return self._get_mock_forecast(latitude, longitude, days)
    
    def _parse_forecast_data(self, data: Dict[str, Any], lat: float, lon: float) -> Dict[str, Any]:
        """Parse forecast API response."""
        forecast_list = []
        
        for item in data.get("list", []):
            main = item.get("main", {})
            wind = item.get("wind", {})
            weather = item.get("weather", [{}])[0]
            
            forecast_item = {
                "datetime": datetime.fromtimestamp(item.get("dt", 0)),
                "temperature": main.get("temp", 0),
                "humidity": main.get("humidity", 0),
                "wind_speed": wind.get("speed", 0),
                "precipitation": item.get("rain", {}).get("3h", 0),
                "pressure": main.get("pressure", 1013),
                "description": weather.get("description", "unknown")
            }
            forecast_list.append(forecast_item)
        
        return {
            "location": {"latitude": lat, "longitude": lon},
            "forecast": forecast_list,
            "source": "openweathermap",
            "generated_at": datetime.utcnow()
        }
    
    def _get_mock_forecast(self, lat: float, lon: float, days: int) -> Dict[str, Any]:
        """Generate mock forecast data."""
        forecast_list = []
        base_temp = 20 + (lat / 90) * 15
        
        for i in range(days * 8):  # 3-hour intervals
            forecast_item = {
                "datetime": datetime.utcnow() + timedelta(hours=i * 3),
                "temperature": base_temp + np.random.uniform(-3, 3),
                "humidity": np.random.uniform(40, 70),
                "wind_speed": np.random.uniform(2, 10),
                "precipitation": np.random.uniform(0, 2),
                "pressure": np.random.uniform(1008, 1020),
                "description": "partly cloudy"
            }
            forecast_list.append(forecast_item)
        
        return {
            "location": {"latitude": lat, "longitude": lon},
            "forecast": forecast_list,
            "source": "mock",
            "generated_at": datetime.utcnow()
        }
    
    async def calculate_fire_weather_index(
        self,
        latitude: float,
        longitude: float
    ) -> Dict[str, Any]:
        """Calculate Fire Weather Index (FWI) for wildfire risk assessment."""
        try:
            # Get current weather
            weather = await self.get_current_weather(latitude, longitude)
            
            # FWI calculation components
            temp = weather.get("temperature", 20)
            humidity = weather.get("humidity", 50)
            wind_speed = weather.get("wind_speed", 5)
            precipitation = weather.get("precipitation", 0)
            
            # Simplified FWI calculation (real implementation would be more complex)
            # Fine Fuel Moisture Code (FFMC)
            ffmc = max(0, 101 - humidity)
            
            # Duff Moisture Code (DMC) - simplified
            dmc = max(0, (temp - 5) * 2 - precipitation * 10)
            
            # Drought Code (DC) - simplified
            dc = max(0, temp * 3 - precipitation * 5)
            
            # Initial Spread Index (ISI)
            isi = ffmc * wind_speed * 0.1
            
            # Buildup Index (BUI)
            bui = max(0, (dmc + dc) * 0.1)
            
            # Fire Weather Index
            fwi = isi * bui * 0.1
            
            # Normalize to 0-100 scale
            fwi_normalized = min(100, max(0, fwi))
            
            return {
                "location": {"latitude": latitude, "longitude": longitude},
                "fwi": fwi_normalized,
                "components": {
                    "ffmc": ffmc,
                    "dmc": dmc,
                    "dc": dc,
                    "isi": isi,
                    "bui": bui
                },
                "conditions": {
                    "temperature": temp,
                    "humidity": humidity,
                    "wind_speed": wind_speed,
                    "precipitation": precipitation
                },
                "risk_level": self._fwi_to_risk_level(fwi_normalized),
                "timestamp": datetime.utcnow()
            }
            
        except Exception as e:
            print(f"FWI calculation error: {e}")
            return {
                "location": {"latitude": latitude, "longitude": longitude},
                "fwi": 25.0,
                "risk_level": "Moderate",
                "timestamp": datetime.utcnow(),
                "error": str(e)
            }
    
    def _fwi_to_risk_level(self, fwi: float) -> str:
        """Convert FWI value to risk level."""
        if fwi >= 50:
            return "Extreme"
        elif fwi >= 30:
            return "Very High"
        elif fwi >= 20:
            return "High"
        elif fwi >= 10:
            return "Moderate"
        else:
            return "Low"
    
    async def get_precipitation_forecast(
        self,
        latitude: float,
        longitude: float,
        hours: int = 48
    ) -> Dict[str, Any]:
        """Get detailed precipitation forecast for flood assessment."""
        try:
            forecast_data = await self.get_weather_forecast(latitude, longitude, hours // 24 + 1)
            
            precipitation_forecast = []
            total_precipitation = 0
            
            for item in forecast_data.get("forecast", [])[:hours // 3]:
                precip = item.get("precipitation", 0)
                precipitation_forecast.append({
                    "datetime": item["datetime"],
                    "precipitation": precip,
                    "intensity": self._classify_precipitation_intensity(precip)
                })
                total_precipitation += precip
            
            return {
                "location": {"latitude": latitude, "longitude": longitude},
                "forecast_hours": hours,
                "precipitation_forecast": precipitation_forecast,
                "total_precipitation": total_precipitation,
                "max_hourly": max([p["precipitation"] for p in precipitation_forecast] or [0]),
                "flood_risk": self._assess_flood_risk_from_precipitation(total_precipitation),
                "generated_at": datetime.utcnow()
            }
            
        except Exception as e:
            print(f"Precipitation forecast error: {e}")
            return {
                "location": {"latitude": latitude, "longitude": longitude},
                "error": str(e),
                "generated_at": datetime.utcnow()
            }
    
    def _classify_precipitation_intensity(self, precip_mm: float) -> str:
        """Classify precipitation intensity."""
        if precip_mm >= 10:
            return "heavy"
        elif precip_mm >= 2.5:
            return "moderate"
        elif precip_mm >= 0.1:
            return "light"
        else:
            return "none"
    
    def _assess_flood_risk_from_precipitation(self, total_precip: float) -> str:
        """Assess flood risk based on total precipitation."""
        if total_precip >= 100:
            return "severe"
        elif total_precip >= 50:
            return "high"
        elif total_precip >= 25:
            return "moderate"
        elif total_precip >= 10:
            return "low"
        else:
            return "minimal"
    
    def _store_weather_data(self, weather_data: Dict[str, Any]):
        """Store weather data in database."""
        if not self.db:
            return
            
        try:
            weather_record = WeatherData(
                latitude=weather_data["location"]["latitude"],
                longitude=weather_data["location"]["longitude"],
                temperature=weather_data.get("temperature"),
                humidity=weather_data.get("humidity"),
                wind_speed=weather_data.get("wind_speed"),
                wind_direction=weather_data.get("wind_direction"),
                precipitation=weather_data.get("precipitation"),
                pressure=weather_data.get("pressure"),
                timestamp=weather_data["timestamp"],
                source=weather_data["source"]
            )
            
            self.db.add(weather_record)
            self.db.commit()
            
        except Exception as e:
            print(f"Error storing weather data: {e}")
            if self.db:
                self.db.rollback()
    
    async def get_weather_history(
        self,
        latitude: float,
        longitude: float,
        start_date: datetime,
        end_date: datetime
    ) -> Dict[str, Any]:
        """Get historical weather data."""
        if not self.db:
            return {"error": "Database not available"}
        
        try:
            # Query historical data from database
            records = self.db.query(WeatherData).filter(
                WeatherData.latitude.between(latitude - 0.1, latitude + 0.1),
                WeatherData.longitude.between(longitude - 0.1, longitude + 0.1),
                WeatherData.timestamp.between(start_date, end_date)
            ).order_by(WeatherData.timestamp).all()
            
            historical_data = []
            for record in records:
                historical_data.append({
                    "datetime": record.timestamp,
                    "temperature": record.temperature,
                    "humidity": record.humidity,
                    "wind_speed": record.wind_speed,
                    "precipitation": record.precipitation,
                    "pressure": record.pressure
                })
            
            return {
                "location": {"latitude": latitude, "longitude": longitude},
                "historical_data": historical_data,
                "period": f"{start_date.date()} to {end_date.date()}",
                "source": "database"
            }
            
        except Exception as e:
            print(f"Error retrieving weather history: {e}")
            return {"error": str(e)}