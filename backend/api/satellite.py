from fastapi import APIRouter, HTTPException, Depends, Query, UploadFile, File
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
import json

from services.satellite_service import SatelliteService
from core.database import get_db, Session

router = APIRouter()


class SatelliteImageRequest(BaseModel):
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    zoom_level: int = Field(default=10, ge=1, le=20)


class SatelliteImageResponse(BaseModel):
    location: Dict[str, float]
    image_url: str
    acquisition_date: datetime
    satellite_name: str
    cloud_cover: float
    resolution: str
    bands: List[str]


class VegetationIndexResponse(BaseModel):
    location: Dict[str, float]
    ndvi: float
    evi: float
    savi: float
    timestamp: datetime
    interpretation: str


class LandCoverResponse(BaseModel):
    location: Dict[str, float]
    land_cover_type: str
    confidence: float
    vegetation_density: float
    water_presence: float
    urban_density: float
    timestamp: datetime


@router.get("/image", response_model=SatelliteImageResponse)
async def get_satellite_image(
    latitude: float = Query(..., ge=-90, le=90),
    longitude: float = Query(..., ge=-180, le=180),
    zoom_level: int = Query(default=10, ge=1, le=20),
    satellite: str = Query(default="landsat", regex="^(landsat|sentinel|modis)$"),
    db: Session = Depends(get_db)
):
    """
    Get the latest satellite image for a specific location.
    """
    try:
        satellite_service = SatelliteService(db)
        image_data = await satellite_service.get_satellite_image(
            latitude, longitude, zoom_level, satellite
        )
        return image_data
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch satellite image: {str(e)}")


@router.get("/vegetation-index", response_model=VegetationIndexResponse)
async def get_vegetation_indices(
    latitude: float = Query(..., ge=-90, le=90),
    longitude: float = Query(..., ge=-180, le=180),
    db: Session = Depends(get_db)
):
    """
    Calculate vegetation indices (NDVI, EVI, SAVI) for the specified location.
    """
    try:
        satellite_service = SatelliteService(db)
        vegetation_data = await satellite_service.calculate_vegetation_indices(latitude, longitude)
        return vegetation_data
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to calculate vegetation indices: {str(e)}")


@router.get("/land-cover", response_model=LandCoverResponse)
async def get_land_cover_analysis(
    latitude: float = Query(..., ge=-90, le=90),
    longitude: float = Query(..., ge=-180, le=180),
    db: Session = Depends(get_db)
):
    """
    Analyze land cover and surface characteristics.
    """
    try:
        satellite_service = SatelliteService(db)
        land_cover_data = await satellite_service.analyze_land_cover(latitude, longitude)
        return land_cover_data
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to analyze land cover: {str(e)}")


@router.get("/fire-detection")
async def detect_active_fires(
    latitude: float = Query(..., ge=-90, le=90),
    longitude: float = Query(..., ge=-180, le=180),
    radius_km: float = Query(default=50, ge=1, le=500),
    db: Session = Depends(get_db)
):
    """
    Detect active fires using thermal satellite data.
    """
    try:
        satellite_service = SatelliteService(db)
        fire_data = await satellite_service.detect_active_fires(latitude, longitude, radius_km)
        return fire_data
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to detect fires: {str(e)}")


@router.get("/water-bodies")
async def detect_water_bodies(
    latitude: float = Query(..., ge=-90, le=90),
    longitude: float = Query(..., ge=-180, le=180),
    radius_km: float = Query(default=25, ge=1, le=200),
    db: Session = Depends(get_db)
):
    """
    Detect and analyze water bodies for flood risk assessment.
    """
    try:
        satellite_service = SatelliteService(db)
        water_data = await satellite_service.detect_water_bodies(latitude, longitude, radius_km)
        return water_data
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to detect water bodies: {str(e)}")


@router.get("/time-series")
async def get_satellite_time_series(
    latitude: float = Query(..., ge=-90, le=90),
    longitude: float = Query(..., ge=-180, le=180),
    start_date: str = Query(..., description="Start date in YYYY-MM-DD format"),
    end_date: str = Query(..., description="End date in YYYY-MM-DD format"),
    satellite: str = Query(default="landsat", regex="^(landsat|sentinel|modis)$"),
    db: Session = Depends(get_db)
):
    """
    Get time series of satellite data for change detection analysis.
    """
    try:
        # Parse dates
        start_dt = datetime.strptime(start_date, "%Y-%m-%d")
        end_dt = datetime.strptime(end_date, "%Y-%m-%d")
        
        if end_dt < start_dt:
            raise ValueError("End date must be after start date")
        
        satellite_service = SatelliteService(db)
        time_series_data = await satellite_service.get_satellite_time_series(
            latitude, longitude, start_dt, end_dt, satellite
        )
        return time_series_data
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch time series: {str(e)}")


@router.post("/analyze-image")
async def analyze_uploaded_image(
    file: UploadFile = File(...),
    analysis_type: str = Query(..., regex="^(fire|flood|vegetation|land-cover)$"),
    db: Session = Depends(get_db)
):
    """
    Analyze an uploaded satellite/aerial image.
    """
    try:
        if not file.content_type.startswith('image/'):
            raise HTTPException(status_code=400, detail="File must be an image")
        
        satellite_service = SatelliteService(db)
        analysis_result = await satellite_service.analyze_uploaded_image(file, analysis_type)
        return analysis_result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to analyze image: {str(e)}")


@router.get("/change-detection")
async def detect_landscape_changes(
    latitude: float = Query(..., ge=-90, le=90),
    longitude: float = Query(..., ge=-180, le=180),
    date1: str = Query(..., description="First date in YYYY-MM-DD format"),
    date2: str = Query(..., description="Second date in YYYY-MM-DD format"),
    change_type: str = Query(default="all", regex="^(all|deforestation|urbanization|water-change)$"),
    db: Session = Depends(get_db)
):
    """
    Detect landscape changes between two time periods.
    """
    try:
        # Parse dates
        dt1 = datetime.strptime(date1, "%Y-%m-%d")
        dt2 = datetime.strptime(date2, "%Y-%m-%d")
        
        satellite_service = SatelliteService(db)
        change_data = await satellite_service.detect_landscape_changes(
            latitude, longitude, dt1, dt2, change_type
        )
        return change_data
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to detect changes: {str(e)}")


@router.get("/elevation")
async def get_elevation_data(
    latitude: float = Query(..., ge=-90, le=90),
    longitude: float = Query(..., ge=-180, le=180),
    radius_km: float = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """
    Get elevation and topographic data for the specified area.
    """
    try:
        satellite_service = SatelliteService(db)
        elevation_data = await satellite_service.get_elevation_data(latitude, longitude, radius_km)
        return elevation_data
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch elevation data: {str(e)}")


@router.get("/quality-assessment")
async def assess_image_quality(
    latitude: float = Query(..., ge=-90, le=90),
    longitude: float = Query(..., ge=-180, le=180),
    satellite: str = Query(default="landsat", regex="^(landsat|sentinel|modis)$"),
    db: Session = Depends(get_db)
):
    """
    Assess the quality of available satellite imagery for the location.
    """
    try:
        satellite_service = SatelliteService(db)
        quality_data = await satellite_service.assess_image_quality(latitude, longitude, satellite)
        return quality_data
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to assess image quality: {str(e)}")