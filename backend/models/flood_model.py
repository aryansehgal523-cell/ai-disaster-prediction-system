import torch
import torch.nn as nn
import torch.nn.functional as F
import numpy as np
from typing import Tuple, Optional, Dict, Any, List
from datetime import datetime


class HydrologyModule(nn.Module):
    """
    Specialized module for processing hydrological features relevant to flood prediction.
    """
    
    def __init__(self, input_dim: int = 4, output_dim: int = 16):
        super().__init__()
        
        self.precipitation_processor = nn.Sequential(
            nn.Linear(1, 8),
            nn.ReLU(),
            nn.Linear(8, 4)
        )
        
        self.terrain_processor = nn.Sequential(
            nn.Linear(2, 8),  # elevation, slope
            nn.ReLU(),
            nn.Linear(8, 4)
        )
        
        self.water_processor = nn.Sequential(
            nn.Linear(1, 8),  # water_presence
            nn.ReLU(),
            nn.Linear(8, 4)
        )
        
        self.combiner = nn.Sequential(
            nn.Linear(12, output_dim),  # 4 + 4 + 4
            nn.ReLU(),
            nn.Dropout(0.2)
        )
    
    def forward(self, precipitation: torch.Tensor, elevation: torch.Tensor, 
                slope: torch.Tensor, water_presence: torch.Tensor) -> torch.Tensor:
        """Process hydrological features."""
        
        # Process individual feature groups
        precip_features = self.precipitation_processor(precipitation.unsqueeze(-1))
        terrain_features = self.terrain_processor(torch.stack([elevation, slope], dim=-1))
        water_features = self.water_processor(water_presence.unsqueeze(-1))
        
        # Combine all features
        combined = torch.cat([precip_features, terrain_features, water_features], dim=-1)
        return self.combiner(combined)


class TemporalConvolution(nn.Module):
    """
    Temporal convolution layer for processing time-series meteorological data.
    """
    
    def __init__(self, input_channels: int, output_channels: int, kernel_size: int = 3):
        super().__init__()
        
        self.conv1d = nn.Conv1d(input_channels, output_channels, kernel_size, padding=kernel_size//2)
        self.batch_norm = nn.BatchNorm1d(output_channels)
        self.activation = nn.ReLU()
        self.dropout = nn.Dropout(0.1)
    
    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """Apply temporal convolution."""
        x = self.conv1d(x)
        x = self.batch_norm(x)
        x = self.activation(x)
        return self.dropout(x)


class FloodPredictor(nn.Module):
    """
    Advanced flood risk prediction model incorporating:
    - Meteorological data (precipitation, temperature, humidity, pressure)
    - Topographic features (elevation, slope, watershed characteristics)
    - Land use patterns (urban density, water presence, vegetation)
    - Temporal patterns in weather conditions
    """
    
    def __init__(self, input_dim: int = 9, hidden_dims: list = [128, 64, 32], 
                 use_temporal: bool = False, temporal_window: int = 7):
        super().__init__()
        
        self.input_dim = input_dim
        self.hidden_dims = hidden_dims
        self.use_temporal = use_temporal
        self.temporal_window = temporal_window
        
        # Hydrological feature processing
        self.hydrology_module = HydrologyModule(input_dim=4, output_dim=24)
        
        # Weather feature processing
        self.weather_encoder = nn.Sequential(
            nn.Linear(4, 32),  # precipitation, temp, humidity, pressure
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(32, 16),
            nn.ReLU()
        )
        
        # Land use feature processing
        self.landuse_encoder = nn.Sequential(
            nn.Linear(3, 24),  # urban_density, water_presence, ndvi
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(24, 12),
            nn.ReLU()
        )
        
        # Temporal processing (if enabled)
        if use_temporal:
            self.temporal_conv = nn.Sequential(
                TemporalConvolution(4, 16),  # Weather time series
                TemporalConvolution(16, 8),
                nn.AdaptiveAvgPool1d(1)
            )
            temporal_features = 8
        else:
            temporal_features = 0
        
        # Main prediction network
        total_features = 24 + 16 + 12 + temporal_features  # hydrology + weather + landuse + temporal
        
        layers = []
        prev_dim = total_features
        
        for hidden_dim in hidden_dims:
            layers.extend([
                nn.Linear(prev_dim, hidden_dim),
                nn.ReLU(),
                nn.BatchNorm1d(hidden_dim),
                nn.Dropout(0.3)
            ])
            prev_dim = hidden_dim
        
        # Output layers for flood prediction
        layers.extend([
            nn.Linear(prev_dim, 24),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(24, 8),
            nn.ReLU(),
            nn.Linear(8, 3)  # flood_probability, severity, confidence
        ])
        
        self.predictor = nn.Sequential(*layers)
        
        # Watershed-specific attention mechanism
        self.watershed_attention = nn.MultiheadAttention(embed_dim=32, num_heads=4, batch_first=True)
        
        # Initialize weights
        self._initialize_weights()
    
    def _initialize_weights(self):
        """Initialize network weights using Xavier initialization."""
        for module in self.modules():
            if isinstance(module, (nn.Linear, nn.Conv1d)):
                nn.init.xavier_uniform_(module.weight)
                if module.bias is not None:
                    nn.init.constant_(module.bias, 0)
    
    def forward(self, x: torch.Tensor, temporal_data: Optional[torch.Tensor] = None) -> Tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
        """
        Forward pass through the flood prediction model.
        
        Args:
            x: Input tensor with shape (batch_size, 9)
               Features: [precipitation, temperature, humidity, pressure, elevation, 
                         slope, water_presence, urban_density, ndvi]
            temporal_data: Optional temporal weather data (batch_size, temporal_window, 4)
        
        Returns:
            Tuple of (flood_probability, severity, confidence) tensors
        """
        batch_size = x.shape[0]
        
        # Extract feature groups
        precipitation = x[:, 0]
        temperature = x[:, 1]
        humidity = x[:, 2] 
        pressure = x[:, 3]
        elevation = x[:, 4]
        slope = x[:, 5]
        water_presence = x[:, 6]
        urban_density = x[:, 7]
        ndvi = x[:, 8]
        
        # Process hydrological features
        hydro_features = self.hydrology_module(precipitation, elevation, slope, water_presence)
        
        # Process weather features
        weather_input = torch.stack([precipitation, temperature, humidity, pressure], dim=1)
        weather_features = self.weather_encoder(weather_input)
        
        # Process land use features
        landuse_input = torch.stack([urban_density, water_presence, ndvi], dim=1)
        landuse_features = self.landuse_encoder(landuse_input)
        
        # Combine base features
        combined_features = torch.cat([hydro_features, weather_features, landuse_features], dim=1)
        
        # Add temporal features if available
        if self.use_temporal and temporal_data is not None:
            temporal_features = self.temporal_conv(temporal_data.transpose(1, 2)).squeeze(-1)
            combined_features = torch.cat([combined_features, temporal_features], dim=1)
        
        # Generate predictions
        output = self.predictor(combined_features)
        
        # Split output
        flood_probability = torch.sigmoid(output[:, 0])  # Probability [0,1]
        severity = torch.sigmoid(output[:, 1])          # Severity [0,1]
        confidence = torch.sigmoid(output[:, 2])        # Confidence [0,1]
        
        return flood_probability, severity, confidence
    
    def predict_flood_risk(
        self,
        features: torch.Tensor,
        temporal_data: Optional[torch.Tensor] = None,
        precipitation_threshold: float = 25.0,
        urban_threshold: float = 0.3,
        elevation_threshold: float = 50.0
    ) -> Tuple[torch.Tensor, torch.Tensor]:
        """
        Predict flood risk with enhanced logic for high-risk scenarios.
        
        Args:
            features: Input feature tensor
            temporal_data: Optional temporal weather data
            precipitation_threshold: Heavy precipitation threshold (mm)
            urban_threshold: High urbanization threshold
            elevation_threshold: Low elevation threshold (m)
        
        Returns:
            Tuple of (flood_probability, confidence) tensors
        """
        self.eval()
        
        with torch.no_grad():
            flood_prob, severity, base_confidence = self.forward(features, temporal_data)
            
            # Extract key features for risk assessment
            precipitation = features[:, 0]
            elevation = features[:, 4]
            slope = features[:, 5]
            water_presence = features[:, 6]
            urban_density = features[:, 7]
            
            # Risk amplification factors
            risk_multiplier = torch.ones_like(flood_prob)
            
            # Heavy precipitation significantly increases risk
            heavy_precip_mask = precipitation > precipitation_threshold
            risk_multiplier[heavy_precip_mask] *= 1.5
            
            # Low elevation increases risk
            low_elevation_mask = elevation < elevation_threshold
            risk_multiplier[low_elevation_mask] *= 1.3
            
            # Flat terrain (low slope) increases risk
            flat_terrain_mask = slope < 2.0
            risk_multiplier[flat_terrain_mask] *= 1.2
            
            # High urbanization increases risk (impermeable surfaces)
            high_urban_mask = urban_density > urban_threshold
            risk_multiplier[high_urban_mask] *= 1.25
            
            # Existing water presence increases risk
            water_present_mask = water_presence > 0.1
            risk_multiplier[water_present_mask] *= 1.15
            
            # Combine with severity for final risk score
            final_risk = torch.clamp(flood_prob * severity * risk_multiplier, 0, 1)
            
            # Adjust confidence based on extreme conditions
            extreme_conditions = (heavy_precip_mask | low_elevation_mask | high_urban_mask).float()
            adjusted_confidence = base_confidence * (0.85 + 0.15 * extreme_conditions)
            
            return final_risk, torch.clamp(adjusted_confidence, 0, 1)
    
    def calculate_watershed_risk(
        self,
        watershed_features: List[torch.Tensor],
        downstream_locations: List[Tuple[float, float]]
    ) -> Dict[str, Any]:
        """
        Calculate flood risk for an entire watershed considering upstream conditions.
        
        Args:
            watershed_features: List of feature tensors for different locations in watershed
            downstream_locations: List of (latitude, longitude) tuples for downstream areas
        
        Returns:
            Dictionary with watershed-level flood risk assessment
        """
        self.eval()
        
        with torch.no_grad():
            watershed_risks = []
            watershed_confidences = []
            
            for features in watershed_features:
                risk, confidence = self.predict_flood_risk(features.unsqueeze(0))
                watershed_risks.append(risk.item())
                watershed_confidences.append(confidence.item())
            
            # Calculate cumulative downstream risk
            upstream_risk = np.mean(watershed_risks[:len(watershed_risks)//2])  # Upstream half
            downstream_risk = np.mean(watershed_risks[len(watershed_risks)//2:])  # Downstream half
            
            # Downstream areas are affected by upstream conditions
            cumulative_risk = downstream_risk + (upstream_risk * 0.3)
            cumulative_risk = min(1.0, cumulative_risk)
            
            return {
                'watershed_average_risk': np.mean(watershed_risks),
                'upstream_risk': upstream_risk,
                'downstream_risk': downstream_risk,
                'cumulative_downstream_risk': cumulative_risk,
                'max_risk_location': np.argmax(watershed_risks),
                'overall_confidence': np.mean(watershed_confidences),
                'risk_distribution': watershed_risks,
                'affected_locations': downstream_locations
            }
    
    def get_flood_impact_analysis(
        self,
        features: torch.Tensor,
        population_density: Optional[float] = None,
        economic_value: Optional[float] = None
    ) -> Dict[str, Any]:
        """
        Analyze potential flood impact considering socioeconomic factors.
        
        Args:
            features: Input feature tensor
            population_density: People per km²
            economic_value: Economic value of area ($/km²)
            
        Returns:
            Impact analysis dictionary
        """
        self.eval()
        
        with torch.no_grad():
            flood_prob, confidence = self.predict_flood_risk(features)
            
            # Extract relevant features
            urban_density = features[:, 7].item()
            water_presence = features[:, 6].item()
            
            # Calculate impact categories
            impact_analysis = {
                'flood_probability': flood_prob.item(),
                'confidence': confidence.item(),
                'infrastructure_risk': min(1.0, urban_density * flood_prob.item()),
                'environmental_impact': water_presence * flood_prob.item(),
                'evacuation_priority': flood_prob.item() * (1 + urban_density),
            }
            
            # Add socioeconomic impacts if data available
            if population_density is not None:
                impact_analysis['population_at_risk'] = population_density * urban_density * flood_prob.item()
            
            if economic_value is not None:
                impact_analysis['economic_loss_estimate'] = economic_value * flood_prob.item() * urban_density
            
            # Risk category
            if flood_prob.item() > 0.8:
                impact_analysis['risk_category'] = 'Critical'
                impact_analysis['recommended_actions'] = ['Immediate evacuation', 'Emergency services deployment']
            elif flood_prob.item() > 0.6:
                impact_analysis['risk_category'] = 'High' 
                impact_analysis['recommended_actions'] = ['Issue flood warning', 'Prepare evacuation routes']
            elif flood_prob.item() > 0.4:
                impact_analysis['risk_category'] = 'Moderate'
                impact_analysis['recommended_actions'] = ['Monitor conditions', 'Alert emergency services']
            else:
                impact_analysis['risk_category'] = 'Low'
                impact_analysis['recommended_actions'] = ['Continue monitoring']
            
            return impact_analysis
    
    def get_feature_importance(self, features: torch.Tensor) -> Dict[str, float]:
        """Calculate feature importance for flood prediction."""
        self.eval()
        features.requires_grad_(True)
        
        flood_prob, _, _ = self.forward(features)
        loss = flood_prob.sum()
        
        loss.backward()
        gradients = features.grad.abs().mean(dim=0).cpu().numpy()
        
        feature_names = [
            'precipitation', 'temperature', 'humidity', 'pressure',
            'elevation', 'slope', 'water_presence', 'urban_density', 'ndvi'
        ]
        
        total_importance = gradients.sum()
        importance_dict = {
            name: float(grad / total_importance)
            for name, grad in zip(feature_names, gradients)
        }
        
        return importance_dict
    
    def save_model(self, path: str, metadata: Optional[Dict[str, Any]] = None):
        """Save model with metadata."""
        save_dict = {
            'model_state_dict': self.state_dict(),
            'model_config': {
                'input_dim': self.input_dim,
                'hidden_dims': self.hidden_dims,
                'use_temporal': self.use_temporal,
                'temporal_window': self.temporal_window
            },
            'save_timestamp': datetime.utcnow().isoformat(),
            'metadata': metadata or {}
        }
        torch.save(save_dict, path)
    
    @classmethod
    def load_model(cls, path: str) -> 'FloodPredictor':
        """Load model from saved checkpoint."""
        checkpoint = torch.load(path, map_location='cpu')
        config = checkpoint['model_config']
        
        model = cls(
            input_dim=config['input_dim'],
            hidden_dims=config['hidden_dims'],
            use_temporal=config.get('use_temporal', False),
            temporal_window=config.get('temporal_window', 7)
        )
        model.load_state_dict(checkpoint['model_state_dict'])
        
        return model


class FloodEnsemble:
    """
    Ensemble of multiple flood prediction models for improved accuracy.
    """
    
    def __init__(self, models: list = None):
        self.models = models or []
        self.weights = None
    
    def add_model(self, model: FloodPredictor, weight: float = 1.0):
        """Add a model to the ensemble."""
        self.models.append((model, weight))
        self._update_weights()
    
    def _update_weights(self):
        """Normalize ensemble weights."""
        if self.models:
            total_weight = sum(weight for _, weight in self.models)
            self.weights = [weight / total_weight for _, weight in self.models]
    
    def predict(self, features: torch.Tensor, temporal_data: Optional[torch.Tensor] = None) -> Tuple[torch.Tensor, torch.Tensor]:
        """Make ensemble prediction."""
        if not self.models:
            raise ValueError("No models in ensemble")
        
        risk_predictions = []
        confidence_predictions = []
        
        for (model, _), weight in zip(self.models, self.weights):
            risk, conf = model.predict_flood_risk(features, temporal_data)
            risk_predictions.append(risk * weight)
            confidence_predictions.append(conf * weight)
        
        ensemble_risk = torch.stack(risk_predictions).sum(dim=0)
        ensemble_confidence = torch.stack(confidence_predictions).sum(dim=0)
        
        return ensemble_risk, ensemble_confidence