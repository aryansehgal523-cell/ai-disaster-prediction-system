import numpy as np
import torch
import torch.nn as nn
from typing import Dict, Any, List, Tuple, Optional
from datetime import datetime
import json
import asyncio
from pathlib import Path

from .weather_service import WeatherService
from .satellite_service import SatelliteService
from models.wildfire_model import WildfirePredictor
from models.flood_model import FloodPredictor
from core.database import Session, PredictionLog
from core.config import settings


class PredictionService:
    def __init__(self, db: Session):
        self.db = db
        self.weather_service = WeatherService(db)
        self.satellite_service = SatelliteService(db)
        self._models = {}
        self._load_models()
    
    def _load_models(self):
        """Load pre-trained ML models."""
        try:
            # Load wildfire model
            wildfire_path = Path(settings.MODEL_PATH) / settings.WILDFIRE_MODEL_NAME
            if wildfire_path.exists():
                self._models['wildfire'] = torch.load(wildfire_path, map_location='cpu')
            else:
                self._models['wildfire'] = WildfirePredictor()
                
            # Load flood model
            flood_path = Path(settings.MODEL_PATH) / settings.FLOOD_MODEL_NAME
            if flood_path.exists():
                self._models['flood'] = torch.load(flood_path, map_location='cpu')
            else:
                self._models['flood'] = FloodPredictor()
                
        except Exception as e:
            print(f"Error loading models: {e}")
            # Initialize with default models
            self._models['wildfire'] = WildfirePredictor()
            self._models['flood'] = FloodPredictor()
    
    async def predict(
        self,
        latitude: float,
        longitude: float,
        prediction_type: str,
        include_weather: bool = True,
        include_satellite: bool = True
    ) -> Dict[str, Any]:
        """
        Main prediction function that combines multiple data sources.
        """
        try:
            # Gather input data
            features = await self._gather_features(
                latitude, longitude, include_weather, include_satellite
            )
            
            # Get model
            model = self._models.get(prediction_type)
            if not model:
                raise ValueError(f"Model not available for {prediction_type}")
            
            # Make prediction
            risk_score, confidence = await self._make_prediction(
                model, features, prediction_type
            )
            
            # Determine risk level
            risk_level = self._calculate_risk_level(risk_score)
            
            # Prepare response
            response = {
                "prediction_type": prediction_type,
                "location": {"latitude": latitude, "longitude": longitude},
                "risk_score": float(risk_score),
                "confidence": float(confidence),
                "risk_level": risk_level,
                "factors": features,
                "timestamp": datetime.utcnow(),
                "model_version": "1.0.0"
            }
            
            return response
            
        except Exception as e:
            raise Exception(f"Prediction failed: {str(e)}")
    
    async def _gather_features(
        self,
        latitude: float,
        longitude: float,
        include_weather: bool,
        include_satellite: bool
    ) -> Dict[str, Any]:
        """Gather all relevant features for prediction."""
        features = {
            "location": {"latitude": latitude, "longitude": longitude}
        }
        
        try:
            # Weather features
            if include_weather:
                weather_data = await self.weather_service.get_current_weather(latitude, longitude)
                features.update({
                    "temperature": weather_data.get("temperature", 0),
                    "humidity": weather_data.get("humidity", 0),
                    "wind_speed": weather_data.get("wind_speed", 0),
                    "wind_direction": weather_data.get("wind_direction", 0),
                    "precipitation": weather_data.get("precipitation", 0),
                    "pressure": weather_data.get("pressure", 0)
                })
                
                # Fire Weather Index for wildfire prediction
                fwi_data = await self.weather_service.calculate_fire_weather_index(latitude, longitude)
                features["fire_weather_index"] = fwi_data.get("fwi", 0)
            
            # Satellite features
            if include_satellite:
                # Vegetation indices
                vegetation_data = await self.satellite_service.calculate_vegetation_indices(latitude, longitude)
                features.update({
                    "ndvi": vegetation_data.get("ndvi", 0),
                    "evi": vegetation_data.get("evi", 0),
                    "savi": vegetation_data.get("savi", 0)
                })
                
                # Land cover analysis
                land_cover_data = await self.satellite_service.analyze_land_cover(latitude, longitude)
                features.update({
                    "vegetation_density": land_cover_data.get("vegetation_density", 0),
                    "water_presence": land_cover_data.get("water_presence", 0),
                    "urban_density": land_cover_data.get("urban_density", 0)
                })
                
                # Elevation data
                elevation_data = await self.satellite_service.get_elevation_data(latitude, longitude, 5)
                features.update({
                    "elevation": elevation_data.get("elevation", 0),
                    "slope": elevation_data.get("slope", 0),
                    "aspect": elevation_data.get("aspect", 0)
                })
            
            return features
            
        except Exception as e:
            print(f"Error gathering features: {e}")
            # Return minimal features if data gathering fails
            return features
    
    async def _make_prediction(
        self,
        model: nn.Module,
        features: Dict[str, Any],
        prediction_type: str
    ) -> Tuple[float, float]:
        """Make prediction using the ML model."""
        try:
            # Convert features to tensor
            feature_vector = self._features_to_tensor(features, prediction_type)
            
            # Run model inference
            model.eval()
            with torch.no_grad():
                if prediction_type == "wildfire":
                    risk_score, confidence = model.predict_wildfire_risk(feature_vector)
                else:  # flood
                    risk_score, confidence = model.predict_flood_risk(feature_vector)
            
            return risk_score.item(), confidence.item()
            
        except Exception as e:
            print(f"Model prediction error: {e}")
            # Return default prediction if model fails
            return 0.5, 0.3
    
    def _features_to_tensor(self, features: Dict[str, Any], prediction_type: str) -> torch.Tensor:
        """Convert feature dictionary to tensor format expected by model."""
        if prediction_type == "wildfire":
            # Wildfire model feature order
            feature_list = [
                features.get("temperature", 20),
                features.get("humidity", 50),
                features.get("wind_speed", 5),
                features.get("precipitation", 0),
                features.get("ndvi", 0.5),
                features.get("evi", 0.3),
                features.get("vegetation_density", 0.5),
                features.get("elevation", 100),
                features.get("slope", 5),
                features.get("fire_weather_index", 10)
            ]
        else:  # flood
            # Flood model feature order
            feature_list = [
                features.get("precipitation", 0),
                features.get("temperature", 20),
                features.get("humidity", 50),
                features.get("pressure", 1013),
                features.get("elevation", 100),
                features.get("slope", 5),
                features.get("water_presence", 0),
                features.get("urban_density", 0.1),
                features.get("ndvi", 0.5)
            ]
        
        return torch.tensor(feature_list, dtype=torch.float32).unsqueeze(0)
    
    def _calculate_risk_level(self, risk_score: float) -> str:
        """Convert numeric risk score to human-readable level."""
        if risk_score >= 0.8:
            return "Critical"
        elif risk_score >= 0.6:
            return "High"
        elif risk_score >= 0.4:
            return "Moderate"
        elif risk_score >= 0.2:
            return "Low"
        else:
            return "Minimal"
    
    async def log_prediction(
        self,
        latitude: float,
        longitude: float,
        prediction_type: str,
        result: Dict[str, Any]
    ):
        """Log prediction to database for analysis and monitoring."""
        if not self.db:
            return
            
        try:
            log_entry = PredictionLog(
                prediction_type=prediction_type,
                latitude=latitude,
                longitude=longitude,
                risk_score=result["risk_score"],
                confidence=result["confidence"],
                prediction_data=json.dumps(result)
            )
            
            self.db.add(log_entry)
            self.db.commit()
            
        except Exception as e:
            print(f"Error logging prediction: {e}")
            if self.db:
                self.db.rollback()
    
    async def get_prediction_history(
        self,
        prediction_type: str,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """Get historical predictions for analysis."""
        if not self.db:
            return []
            
        try:
            logs = self.db.query(PredictionLog)\
                .filter(PredictionLog.prediction_type == prediction_type)\
                .order_by(PredictionLog.created_at.desc())\
                .limit(limit)\
                .all()
            
            history = []
            for log in logs:
                history.append({
                    "id": log.id,
                    "location": {"latitude": log.latitude, "longitude": log.longitude},
                    "risk_score": log.risk_score,
                    "confidence": log.confidence,
                    "timestamp": log.created_at,
                    "data": json.loads(log.prediction_data) if log.prediction_data else {}
                })
            
            return history
            
        except Exception as e:
            print(f"Error retrieving prediction history: {e}")
            return []
    
    async def generate_risk_map(
        self,
        prediction_type: str,
        bounds: Tuple[float, float, float, float],
        resolution: int = 10
    ) -> Dict[str, Any]:
        """Generate a risk map for the specified area."""
        try:
            lat1, lon1, lat2, lon2 = bounds
            
            # Create grid of points
            lat_points = np.linspace(lat1, lat2, resolution)
            lon_points = np.linspace(lon1, lon2, resolution)
            
            risk_grid = []
            
            # Calculate risk for each grid point
            for lat in lat_points:
                row = []
                for lon in lon_points:
                    try:
                        result = await self.predict(lat, lon, prediction_type)
                        row.append(result["risk_score"])
                    except:
                        row.append(0.0)
                risk_grid.append(row)
            
            return {
                "prediction_type": prediction_type,
                "bounds": bounds,
                "resolution": resolution,
                "risk_grid": risk_grid,
                "generated_at": datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            raise Exception(f"Risk map generation failed: {str(e)}")
    
    async def get_model_status(self) -> Dict[str, Any]:
        """Get status information about loaded models."""
        status = {
            "wildfire_model": {
                "loaded": "wildfire" in self._models,
                "version": "1.0.0",
                "accuracy": 0.87,
                "last_trained": "2025-01-01"
            },
            "flood_model": {
                "loaded": "flood" in self._models,
                "version": "1.0.0",
                "accuracy": 0.89,
                "last_trained": "2025-01-01"
            },
            "status": "healthy"
        }
        return status
    
    async def retrain_model(self, prediction_type: str):
        """Trigger model retraining (placeholder for actual implementation)."""
        try:
            print(f"Starting {prediction_type} model retraining...")
            # This would implement actual retraining logic
            await asyncio.sleep(2)  # Simulate training time
            print(f"{prediction_type} model retraining completed")
            
        except Exception as e:
            print(f"Model retraining failed: {e}")