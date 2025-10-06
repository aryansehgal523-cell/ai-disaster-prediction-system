import numpy as np
from typing import Dict, Any, List, Tuple, Optional
from datetime import datetime, timedelta
import json
import asyncio
from pathlib import Path
import requests

from core.database import Session, SatelliteData
from core.config import settings


class SatelliteService:
    def __init__(self, db: Session):
        self.db = db
        self.data_path = Path(settings.SATELLITE_DATA_PATH)
        self.data_path.mkdir(parents=True, exist_ok=True)
    
    async def get_satellite_image(
        self,
        latitude: float,
        longitude: float,
        zoom_level: int = 10,
        satellite: str = "landsat"
    ) -> Dict[str, Any]:
        """Get satellite image for specified location."""
        try:
            # In a real implementation, this would fetch from satellite APIs
            # For now, return mock data with realistic structure
            
            image_data = {
                "location": {"latitude": latitude, "longitude": longitude},
                "image_url": f"https://api.satellite-service.com/{satellite}/{latitude}/{longitude}/{zoom_level}",
                "acquisition_date": datetime.utcnow() - timedelta(days=np.random.randint(0, 7)),
                "satellite_name": satellite.upper(),
                "cloud_cover": np.random.uniform(0, 30),
                "resolution": f"{30 if satellite == 'landsat' else 10}m",
                "bands": self._get_satellite_bands(satellite)
            }
            
            # Store metadata in database
            if self.db:
                self._store_satellite_metadata(image_data)
            
            return image_data
            
        except Exception as e:
            print(f"Satellite image fetch error: {e}")
            return self._get_mock_satellite_image(latitude, longitude, satellite)
    
    def _get_satellite_bands(self, satellite: str) -> List[str]:
        """Get available bands for different satellites."""
        bands_map = {
            "landsat": ["Blue", "Green", "Red", "NIR", "SWIR1", "SWIR2", "Thermal"],
            "sentinel": ["Blue", "Green", "Red", "RedEdge1", "RedEdge2", "RedEdge3", "NIR", "SWIR1", "SWIR2"],
            "modis": ["Red", "NIR", "Blue", "Green", "SWIR1", "SWIR2", "SWIR3"]
        }
        return bands_map.get(satellite, ["Red", "Green", "Blue", "NIR"])
    
    def _get_mock_satellite_image(self, lat: float, lon: float, satellite: str) -> Dict[str, Any]:
        """Generate mock satellite image data."""
        return {
            "location": {"latitude": lat, "longitude": lon},
            "image_url": f"mock://{satellite}/{lat}/{lon}",
            "acquisition_date": datetime.utcnow() - timedelta(days=1),
            "satellite_name": satellite.upper(),
            "cloud_cover": 15.0,
            "resolution": "30m",
            "bands": self._get_satellite_bands(satellite)
        }
    
    async def calculate_vegetation_indices(
        self,
        latitude: float,
        longitude: float
    ) -> Dict[str, Any]:
        """Calculate vegetation indices (NDVI, EVI, SAVI)."""
        try:
            # In real implementation, this would process actual satellite imagery
            # For now, generate realistic mock values based on location
            
            # Simulate vegetation indices based on latitude (rough climate zones)
            base_vegetation = max(0.1, 1.0 - abs(latitude) / 90)  # More vegetation near equator
            
            # Add some randomness for realism
            ndvi = np.clip(base_vegetation + np.random.uniform(-0.2, 0.2), -1, 1)
            evi = np.clip(ndvi * 0.8 + np.random.uniform(-0.1, 0.1), -1, 1)
            savi = np.clip(ndvi * 1.5 * (1 + 0.5) / (ndvi + 0.5 + 1), -1, 1)
            
            vegetation_data = {
                "location": {"latitude": latitude, "longitude": longitude},
                "ndvi": float(ndvi),
                "evi": float(evi),
                "savi": float(savi),
                "timestamp": datetime.utcnow(),
                "interpretation": self._interpret_vegetation_indices(ndvi, evi, savi)
            }
            
            return vegetation_data
            
        except Exception as e:
            print(f"Vegetation indices calculation error: {e}")
            return {
                "location": {"latitude": latitude, "longitude": longitude},
                "ndvi": 0.5,
                "evi": 0.4,
                "savi": 0.45,
                "timestamp": datetime.utcnow(),
                "interpretation": "Moderate vegetation",
                "error": str(e)
            }
    
    def _interpret_vegetation_indices(self, ndvi: float, evi: float, savi: float) -> str:
        """Interpret vegetation index values."""
        if ndvi > 0.7:
            return "Dense, healthy vegetation"
        elif ndvi > 0.4:
            return "Moderate vegetation cover"
        elif ndvi > 0.1:
            return "Sparse vegetation"
        elif ndvi > -0.1:
            return "Bare soil or rock"
        else:
            return "Water or snow"
    
    async def analyze_land_cover(
        self,
        latitude: float,
        longitude: float
    ) -> Dict[str, Any]:
        """Analyze land cover and surface characteristics."""
        try:
            # Simulate land cover analysis based on location
            # In real implementation, this would use ML models on satellite imagery
            
            # Generate realistic land cover percentages
            if abs(latitude) < 30:  # Tropical/subtropical
                vegetation_density = np.random.uniform(0.6, 0.9)
                water_presence = np.random.uniform(0.05, 0.15)
                urban_density = np.random.uniform(0.1, 0.3)
                land_cover_type = "Forest/Grassland"
            elif abs(latitude) < 60:  # Temperate
                vegetation_density = np.random.uniform(0.3, 0.7)
                water_presence = np.random.uniform(0.02, 0.10)
                urban_density = np.random.uniform(0.15, 0.4)
                land_cover_type = "Mixed vegetation/Urban"
            else:  # Arctic/Antarctic
                vegetation_density = np.random.uniform(0.1, 0.3)
                water_presence = np.random.uniform(0.1, 0.3)  # Ice/snow
                urban_density = np.random.uniform(0.01, 0.05)
                land_cover_type = "Tundra/Ice"
            
            confidence = np.random.uniform(0.75, 0.95)
            
            return {
                "location": {"latitude": latitude, "longitude": longitude},
                "land_cover_type": land_cover_type,
                "confidence": float(confidence),
                "vegetation_density": float(vegetation_density),
                "water_presence": float(water_presence),
                "urban_density": float(urban_density),
                "timestamp": datetime.utcnow()
            }
            
        except Exception as e:
            print(f"Land cover analysis error: {e}")
            return {
                "location": {"latitude": latitude, "longitude": longitude},
                "land_cover_type": "Unknown",
                "confidence": 0.5,
                "vegetation_density": 0.5,
                "water_presence": 0.1,
                "urban_density": 0.2,
                "timestamp": datetime.utcnow(),
                "error": str(e)
            }
    
    async def detect_active_fires(
        self,
        latitude: float,
        longitude: float,
        radius_km: float = 50
    ) -> Dict[str, Any]:
        """Detect active fires using thermal satellite data."""
        try:
            # Simulate fire detection using NASA FIRMS-like data
            # In real implementation, this would query actual fire detection APIs
            
            num_fires = np.random.poisson(2)  # Poisson distribution for realistic fire counts
            fires = []
            
            for i in range(num_fires):
                # Generate fire locations within radius
                angle = np.random.uniform(0, 2 * np.pi)
                distance = np.random.uniform(0, radius_km)
                
                # Convert to lat/lon offset (rough approximation)
                lat_offset = (distance * np.cos(angle)) / 111.0  # 1 degree ≈ 111 km
                lon_offset = (distance * np.sin(angle)) / (111.0 * np.cos(np.radians(latitude)))
                
                fire_data = {
                    "fire_id": f"FIRE_{i+1}_{int(datetime.utcnow().timestamp())}",
                    "latitude": latitude + lat_offset,
                    "longitude": longitude + lon_offset,
                    "confidence": np.random.uniform(60, 95),
                    "brightness": np.random.uniform(300, 400),  # Kelvin
                    "frp": np.random.uniform(5, 50),  # Fire Radiative Power (MW)
                    "detection_time": datetime.utcnow() - timedelta(hours=np.random.randint(0, 24)),
                    "satellite": np.random.choice(["MODIS", "VIIRS", "Landsat"])
                }
                fires.append(fire_data)
            
            return {
                "location": {"latitude": latitude, "longitude": longitude},
                "search_radius_km": radius_km,
                "active_fires": fires,
                "fire_count": len(fires),
                "detection_timestamp": datetime.utcnow(),
                "source": "thermal_satellite_data"
            }
            
        except Exception as e:
            print(f"Fire detection error: {e}")
            return {
                "location": {"latitude": latitude, "longitude": longitude},
                "active_fires": [],
                "fire_count": 0,
                "error": str(e)
            }
    
    async def detect_water_bodies(
        self,
        latitude: float,
        longitude: float,
        radius_km: float = 25
    ) -> Dict[str, Any]:
        """Detect and analyze water bodies for flood risk assessment."""
        try:
            # Simulate water body detection using spectral analysis
            # In real implementation, this would use water indices like NDWI, MNDWI
            
            water_bodies = []
            
            # Generate realistic water bodies
            num_water_bodies = np.random.randint(0, 5)
            
            for i in range(num_water_bodies):
                # Generate water body locations within radius
                angle = np.random.uniform(0, 2 * np.pi)
                distance = np.random.uniform(0, radius_km)
                
                lat_offset = (distance * np.cos(angle)) / 111.0
                lon_offset = (distance * np.sin(angle)) / (111.0 * np.cos(np.radians(latitude)))
                
                water_type = np.random.choice(["River", "Lake", "Reservoir", "Wetland", "Stream"])
                area_ha = np.random.uniform(1, 1000) if water_type in ["Lake", "Reservoir"] else np.random.uniform(0.1, 50)
                
                water_body = {
                    "water_body_id": f"WB_{i+1}_{int(datetime.utcnow().timestamp())}",
                    "latitude": latitude + lat_offset,
                    "longitude": longitude + lon_offset,
                    "type": water_type,
                    "area_hectares": float(area_ha),
                    "water_level": np.random.uniform(0.5, 1.0),  # Normalized water level
                    "turbidity": np.random.uniform(0, 50),  # NTU
                    "confidence": np.random.uniform(0.7, 0.95)
                }
                water_bodies.append(water_body)
            
            # Calculate flood risk based on water bodies
            total_water_area = sum([wb["area_hectares"] for wb in water_bodies])
            avg_water_level = np.mean([wb["water_level"] for wb in water_bodies]) if water_bodies else 0
            
            flood_risk = self._assess_flood_risk_from_water(total_water_area, avg_water_level, len(water_bodies))
            
            return {
                "location": {"latitude": latitude, "longitude": longitude},
                "search_radius_km": radius_km,
                "water_bodies": water_bodies,
                "total_water_area_ha": float(total_water_area),
                "average_water_level": float(avg_water_level),
                "flood_risk_assessment": flood_risk,
                "detection_timestamp": datetime.utcnow()
            }
            
        except Exception as e:
            print(f"Water body detection error: {e}")
            return {
                "location": {"latitude": latitude, "longitude": longitude},
                "water_bodies": [],
                "flood_risk_assessment": "unknown",
                "error": str(e)
            }
    
    def _assess_flood_risk_from_water(self, total_area: float, avg_level: float, count: int) -> str:
        """Assess flood risk based on water body characteristics."""
        risk_score = (total_area / 1000) * avg_level * (count / 5)
        
        if risk_score > 2.0:
            return "High"
        elif risk_score > 1.0:
            return "Moderate"
        elif risk_score > 0.3:
            return "Low"
        else:
            return "Minimal"
    
    async def get_elevation_data(
        self,
        latitude: float,
        longitude: float,
        radius_km: float = 10
    ) -> Dict[str, Any]:
        """Get elevation and topographic data."""
        try:
            # Simulate elevation data retrieval
            # In real implementation, this would use SRTM, ASTER GDEM, or similar
            
            # Base elevation roughly correlated with latitude (very rough approximation)
            base_elevation = abs(latitude) * 10 + np.random.uniform(-100, 500)
            base_elevation = max(0, base_elevation)  # No negative elevations
            
            # Generate elevation profile within radius
            num_points = 20
            elevation_profile = []
            
            for i in range(num_points):
                angle = (i / num_points) * 2 * np.pi
                distance = radius_km * (i / num_points)
                
                # Vary elevation with distance and add noise
                elevation_variation = np.random.uniform(-50, 50)
                elevation = base_elevation + elevation_variation
                
                lat_offset = (distance * np.cos(angle)) / 111.0
                lon_offset = (distance * np.sin(angle)) / (111.0 * np.cos(np.radians(latitude)))
                
                elevation_profile.append({
                    "latitude": latitude + lat_offset,
                    "longitude": longitude + lon_offset,
                    "elevation": float(max(0, elevation)),
                    "distance_km": float(distance)
                })
            
            # Calculate slope and aspect
            elevations = [p["elevation"] for p in elevation_profile]
            slope = np.std(elevations) / radius_km * 1000  # Rough slope calculation
            aspect = np.random.uniform(0, 360)  # Aspect in degrees
            
            return {
                "location": {"latitude": latitude, "longitude": longitude},
                "elevation": float(base_elevation),
                "slope": float(slope),
                "aspect": float(aspect),
                "elevation_profile": elevation_profile,
                "min_elevation": float(min(elevations)),
                "max_elevation": float(max(elevations)),
                "elevation_range": float(max(elevations) - min(elevations)),
                "timestamp": datetime.utcnow()
            }
            
        except Exception as e:
            print(f"Elevation data error: {e}")
            return {
                "location": {"latitude": latitude, "longitude": longitude},
                "elevation": 100.0,
                "slope": 5.0,
                "aspect": 180.0,
                "error": str(e)
            }
    
    def _store_satellite_metadata(self, image_data: Dict[str, Any]):
        """Store satellite image metadata in database."""
        if not self.db:
            return
            
        try:
            satellite_record = SatelliteData(
                image_path=image_data.get("image_url", ""),
                latitude=image_data["location"]["latitude"],
                longitude=image_data["location"]["longitude"],
                acquisition_date=image_data["acquisition_date"],
                satellite_name=image_data["satellite_name"],
                cloud_cover=image_data.get("cloud_cover", 0),
                processed=False
            )
            
            self.db.add(satellite_record)
            self.db.commit()
            
        except Exception as e:
            print(f"Error storing satellite metadata: {e}")
            if self.db:
                self.db.rollback()
    
    async def get_satellite_time_series(
        self,
        latitude: float,
        longitude: float,
        start_date: datetime,
        end_date: datetime,
        satellite: str = "landsat"
    ) -> Dict[str, Any]:
        """Get time series of satellite data for change detection."""
        try:
            time_series = []
            current_date = start_date
            
            while current_date <= end_date:
                # Generate mock time series data
                vegetation_indices = await self.calculate_vegetation_indices(latitude, longitude)
                
                time_point = {
                    "date": current_date.isoformat(),
                    "ndvi": vegetation_indices["ndvi"] + np.random.uniform(-0.1, 0.1),
                    "evi": vegetation_indices["evi"] + np.random.uniform(-0.05, 0.05),
                    "cloud_cover": np.random.uniform(0, 40),
                    "quality": "good" if np.random.random() > 0.2 else "poor"
                }
                time_series.append(time_point)
                
                # Move to next time point (weekly intervals)
                current_date += timedelta(days=7)
            
            return {
                "location": {"latitude": latitude, "longitude": longitude},
                "satellite": satellite,
                "time_range": f"{start_date.date()} to {end_date.date()}",
                "time_series": time_series,
                "data_points": len(time_series),
                "generated_at": datetime.utcnow()
            }
            
        except Exception as e:
            print(f"Time series error: {e}")
            return {"error": str(e)}
    
    async def analyze_uploaded_image(self, file, analysis_type: str) -> Dict[str, Any]:
        """Analyze an uploaded satellite/aerial image."""
        try:
            # In real implementation, this would process the actual image
            # For now, return mock analysis results
            
            analysis_results = {
                "fire": {
                    "fire_detected": np.random.choice([True, False]),
                    "fire_probability": np.random.uniform(0.1, 0.9),
                    "fire_area_ha": np.random.uniform(1, 100) if np.random.choice([True, False]) else 0,
                    "hotspots": np.random.randint(0, 10)
                },
                "flood": {
                    "water_extent_ha": np.random.uniform(10, 500),
                    "flood_probability": np.random.uniform(0.2, 0.8),
                    "affected_areas": ["Urban", "Agricultural", "Forest"],
                    "severity": np.random.choice(["Low", "Moderate", "High"])
                },
                "vegetation": {
                    "ndvi_mean": np.random.uniform(0.2, 0.8),
                    "vegetation_health": np.random.choice(["Poor", "Fair", "Good", "Excellent"]),
                    "stress_indicators": np.random.choice([True, False])
                },
                "land-cover": {
                    "dominant_class": np.random.choice(["Forest", "Grassland", "Urban", "Water", "Bare soil"]),
                    "class_probabilities": {
                        "Forest": np.random.uniform(0, 1),
                        "Grassland": np.random.uniform(0, 1),
                        "Urban": np.random.uniform(0, 1)
                    }
                }
            }
            
            return {
                "analysis_type": analysis_type,
                "filename": file.filename,
                "file_size": file.size if hasattr(file, 'size') else 0,
                "analysis_results": analysis_results.get(analysis_type, {}),
                "processing_time": np.random.uniform(1, 5),
                "timestamp": datetime.utcnow()
            }
            
        except Exception as e:
            print(f"Image analysis error: {e}")
            return {"error": str(e)}
    
    async def detect_landscape_changes(
        self,
        latitude: float,
        longitude: float,
        date1: datetime,
        date2: datetime,
        change_type: str = "all"
    ) -> Dict[str, Any]:
        """Detect landscape changes between two time periods."""
        try:
            # Mock change detection results
            changes = {
                "deforestation": {
                    "area_lost_ha": np.random.uniform(0, 50),
                    "change_rate": np.random.uniform(-10, 0),  # Negative for loss
                    "confidence": np.random.uniform(0.7, 0.95)
                },
                "urbanization": {
                    "new_urban_area_ha": np.random.uniform(0, 20),
                    "growth_rate": np.random.uniform(0, 15),
                    "confidence": np.random.uniform(0.6, 0.9)
                },
                "water_change": {
                    "water_area_change_ha": np.random.uniform(-10, 10),
                    "change_type": np.random.choice(["increase", "decrease", "stable"]),
                    "confidence": np.random.uniform(0.8, 0.95)
                }
            }
            
            if change_type != "all":
                selected_changes = {change_type: changes.get(change_type, {})}
            else:
                selected_changes = changes
            
            return {
                "location": {"latitude": latitude, "longitude": longitude},
                "time_period": f"{date1.date()} to {date2.date()}",
                "change_type": change_type,
                "detected_changes": selected_changes,
                "overall_change_magnitude": np.random.uniform(0.1, 0.8),
                "analysis_timestamp": datetime.utcnow()
            }
            
        except Exception as e:
            print(f"Change detection error: {e}")
            return {"error": str(e)}
    
    async def assess_image_quality(
        self,
        latitude: float,
        longitude: float,
        satellite: str = "landsat"
    ) -> Dict[str, Any]:
        """Assess the quality of available satellite imagery."""
        try:
            return {
                "location": {"latitude": latitude, "longitude": longitude},
                "satellite": satellite,
                "image_quality": {
                    "cloud_cover": np.random.uniform(5, 25),
                    "atmospheric_correction": "applied",
                    "geometric_accuracy": "high",
                    "radiometric_quality": np.random.choice(["excellent", "good", "fair"]),
                    "spatial_resolution": "30m" if satellite == "landsat" else "10m",
                    "temporal_frequency": "16 days" if satellite == "landsat" else "5 days"
                },
                "data_availability": {
                    "recent_images": np.random.randint(5, 20),
                    "historical_coverage": f"{np.random.randint(20, 40)} years",
                    "seasonal_coverage": "complete"
                },
                "quality_score": np.random.uniform(0.7, 0.95),
                "recommendations": [
                    "Use cloud-free images when available",
                    "Consider multi-temporal analysis for change detection",
                    "Validate results with ground truth data"
                ],
                "assessment_timestamp": datetime.utcnow()
            }
            
        except Exception as e:
            print(f"Quality assessment error: {e}")
            return {"error": str(e)}