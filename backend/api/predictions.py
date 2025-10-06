from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
import json

from services.prediction_service import PredictionService
from services.weather_service import WeatherService
from services.satellite_service import SatelliteService
from core.database import get_db, Session

router = APIRouter()


class LocationRequest(BaseModel):
    latitude: float = Field(..., ge=-90, le=90, description="Latitude coordinate")
    longitude: float = Field(..., ge=-180, le=180, description="Longitude coordinate")


class PredictionRequest(LocationRequest):
    prediction_type: str = Field(..., pattern="^(wildfire|flood)$", description="Type of prediction")
    include_weather: bool = Field(default=True, description="Include weather data in prediction")
    include_satellite: bool = Field(default=True, description="Include satellite data in prediction")


class PredictionResponse(BaseModel):
    prediction_type: str
    location: Dict[str, float]
    risk_score: float = Field(..., ge=0, le=1, description="Risk score between 0 and 1")
    confidence: float = Field(..., ge=0, le=1, description="Model confidence")
    risk_level: str = Field(..., description="Human-readable risk level")
    factors: Dict[str, Any]
    timestamp: datetime
    model_version: str


class BulkPredictionRequest(BaseModel):
    locations: List[LocationRequest]
    prediction_type: str = Field(..., pattern="^(wildfire|flood)$")
    include_weather: bool = Field(default=True)
    include_satellite: bool = Field(default=True)


@router.post("/predict", response_model=PredictionResponse)
async def predict_disaster_risk(
    request: PredictionRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    Predict wildfire or flood risk for a specific location using ML models.
    """
    try:
        prediction_service = PredictionService(db)
        
        result = await prediction_service.predict(
            latitude=request.latitude,
            longitude=request.longitude,
            prediction_type=request.prediction_type,
            include_weather=request.include_weather,
            include_satellite=request.include_satellite
        )
        
        # Log prediction in background
        background_tasks.add_task(
            prediction_service.log_prediction,
            request.latitude,
            request.longitude,
            request.prediction_type,
            result
        )
        
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction failed: {str(e)}")


@router.post("/predict/bulk", response_model=List[PredictionResponse])
async def predict_bulk_locations(
    request: BulkPredictionRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    Predict disaster risk for multiple locations simultaneously.
    """
    try:
        prediction_service = PredictionService(db)
        results = []
        
        for location in request.locations:
            result = await prediction_service.predict(
                latitude=location.latitude,
                longitude=location.longitude,
                prediction_type=request.prediction_type,
                include_weather=request.include_weather,
                include_satellite=request.include_satellite
            )
            results.append(result)
            
            # Log prediction in background
            background_tasks.add_task(
                prediction_service.log_prediction,
                location.latitude,
                location.longitude,
                request.prediction_type,
                result
            )
        
        return results
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Bulk prediction failed: {str(e)}")


@router.get("/history/{prediction_type}")
async def get_prediction_history(
    prediction_type: str,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """
    Get historical predictions for analysis and monitoring.
    """
    if prediction_type not in ["wildfire", "flood"]:
        raise HTTPException(status_code=400, detail="Invalid prediction type")
    
    try:
        prediction_service = PredictionService(db)
        history = await prediction_service.get_prediction_history(prediction_type, limit)
        return {"history": history, "count": len(history)}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve history: {str(e)}")


@router.get("/risk-map/{prediction_type}")
async def generate_risk_map(
    prediction_type: str,
    bounds: str,  # "lat1,lon1,lat2,lon2"
    resolution: int = 10,
    db: Session = Depends(get_db)
):
    """
    Generate a risk map for a given area with specified resolution.
    """
    if prediction_type not in ["wildfire", "flood"]:
        raise HTTPException(status_code=400, detail="Invalid prediction type")
    
    try:
        # Parse bounds
        coords = [float(x) for x in bounds.split(",")]
        if len(coords) != 4:
            raise ValueError("Bounds must be in format: lat1,lon1,lat2,lon2")
        
        lat1, lon1, lat2, lon2 = coords
        
        prediction_service = PredictionService(db)
        risk_map = await prediction_service.generate_risk_map(
            prediction_type=prediction_type,
            bounds=(lat1, lon1, lat2, lon2),
            resolution=resolution
        )
        
        return risk_map
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=f"Invalid bounds format: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Risk map generation failed: {str(e)}")


@router.get("/models/status")
async def get_model_status():
    """
    Get current status and information about loaded ML models.
    """
    try:
        prediction_service = PredictionService(None)
        status = await prediction_service.get_model_status()
        return status
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get model status: {str(e)}")


@router.post("/models/retrain/{prediction_type}")
async def trigger_model_retraining(
    prediction_type: str,
    background_tasks: BackgroundTasks
):
    """
    Trigger model retraining with latest data (admin only).
    """
    if prediction_type not in ["wildfire", "flood"]:
        raise HTTPException(status_code=400, detail="Invalid prediction type")
    
    try:
        prediction_service = PredictionService(None)
        
        # Start retraining in background
        background_tasks.add_task(
            prediction_service.retrain_model,
            prediction_type
        )
        
        return {
            "message": f"Model retraining started for {prediction_type}",
            "status": "processing"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to start retraining: {str(e)}")