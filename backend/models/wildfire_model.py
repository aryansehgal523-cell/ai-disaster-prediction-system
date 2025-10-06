import torch
import torch.nn as nn
import torch.nn.functional as F
import numpy as np
from typing import Tuple, Optional, Dict, Any
from datetime import datetime


class MultiModalAttention(nn.Module):
    """Attention mechanism for combining satellite imagery and weather features."""
    
    def __init__(self, feature_dim: int, hidden_dim: int = 64):
        super().__init__()
        self.feature_dim = feature_dim
        self.hidden_dim = hidden_dim
        
        self.query = nn.Linear(feature_dim, hidden_dim)
        self.key = nn.Linear(feature_dim, hidden_dim)
        self.value = nn.Linear(feature_dim, hidden_dim)
        self.output = nn.Linear(hidden_dim, feature_dim)
        
    def forward(self, weather_features: torch.Tensor, satellite_features: torch.Tensor) -> torch.Tensor:
        # Compute attention weights
        q = self.query(weather_features)
        k = self.key(satellite_features)
        v = self.value(satellite_features)
        
        attention_weights = torch.softmax(torch.matmul(q, k.transpose(-2, -1)) / np.sqrt(self.hidden_dim), dim=-1)
        attended_features = torch.matmul(attention_weights, v)
        
        return self.output(attended_features)


class WildfirePredictor(nn.Module):
    """
    Advanced wildfire risk prediction model combining:
    - Weather conditions (temperature, humidity, wind, precipitation)
    - Satellite-derived vegetation indices (NDVI, EVI, SAVI)
    - Topographic features (elevation, slope, aspect)
    - Fire Weather Index components
    """
    
    def __init__(self, input_dim: int = 10, hidden_dims: list = [128, 64, 32]):
        super().__init__()
        
        self.input_dim = input_dim
        self.hidden_dims = hidden_dims
        
        # Weather feature processing
        self.weather_encoder = nn.Sequential(
            nn.Linear(6, 32),  # temp, humidity, wind_speed, precipitation, pressure, fwi
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(32, 16)
        )
        
        # Satellite feature processing
        self.satellite_encoder = nn.Sequential(
            nn.Linear(6, 32),  # ndvi, evi, vegetation_density, elevation, slope, aspect
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(32, 16)
        )
        
        # Multi-modal attention
        self.attention = MultiModalAttention(16)
        
        # Main prediction network
        layers = []
        prev_dim = 32  # 16 (weather) + 16 (satellite)
        
        for hidden_dim in hidden_dims:
            layers.extend([
                nn.Linear(prev_dim, hidden_dim),
                nn.ReLU(),
                nn.BatchNorm1d(hidden_dim),
                nn.Dropout(0.3)
            ])
            prev_dim = hidden_dim
        
        # Output layers
        layers.extend([
            nn.Linear(prev_dim, 16),
            nn.ReLU(),
            nn.Linear(16, 2)  # risk_score, confidence
        ])
        
        self.predictor = nn.Sequential(*layers)
        
        # Initialize weights
        self._initialize_weights()
    
    def _initialize_weights(self):
        """Initialize network weights using Xavier initialization."""
        for module in self.modules():
            if isinstance(module, nn.Linear):
                nn.init.xavier_uniform_(module.weight)
                if module.bias is not None:
                    nn.init.constant_(module.bias, 0)
    
    def forward(self, x: torch.Tensor) -> Tuple[torch.Tensor, torch.Tensor]:
        """
        Forward pass through the wildfire prediction model.
        
        Args:
            x: Input tensor with shape (batch_size, 10)
               Features: [temp, humidity, wind_speed, precipitation, ndvi, evi, 
                         vegetation_density, elevation, slope, fire_weather_index]
        
        Returns:
            Tuple of (risk_score, confidence) tensors
        """
        batch_size = x.shape[0]
        
        # Split input features
        weather_features = x[:, [0, 1, 2, 3, 5, 9]]  # temp, humidity, wind, precip, pressure, fwi
        satellite_features = x[:, [4, 5, 6, 7, 8, 9]]  # ndvi, evi, veg_density, elevation, slope, aspect
        
        # Encode features
        weather_encoded = self.weather_encoder(weather_features)
        satellite_encoded = self.satellite_encoder(satellite_features)
        
        # Apply attention mechanism
        attended_satellite = self.attention(weather_encoded, satellite_encoded)
        
        # Combine features
        combined_features = torch.cat([weather_encoded, attended_satellite], dim=1)
        
        # Generate predictions
        output = self.predictor(combined_features)
        
        # Split output into risk score and confidence
        risk_score = torch.sigmoid(output[:, 0])  # Sigmoid for [0,1] range
        confidence = torch.sigmoid(output[:, 1])  # Sigmoid for [0,1] range
        
        return risk_score, confidence
    
    def predict_wildfire_risk(
        self,
        features: torch.Tensor,
        temperature_threshold: float = 30.0,
        wind_threshold: float = 15.0,
        humidity_threshold: float = 30.0
    ) -> Tuple[torch.Tensor, torch.Tensor]:
        """
        Predict wildfire risk with enhanced logic for extreme conditions.
        
        Args:
            features: Input feature tensor
            temperature_threshold: High temperature threshold (°C)
            wind_threshold: High wind speed threshold (m/s)
            humidity_threshold: Low humidity threshold (%)
        
        Returns:
            Tuple of (risk_score, confidence) tensors
        """
        self.eval()
        
        with torch.no_grad():
            base_risk, base_confidence = self.forward(features)
            
            # Extract weather conditions for risk adjustment
            temp = features[:, 0]
            humidity = features[:, 1]
            wind_speed = features[:, 2]
            precipitation = features[:, 3]
            ndvi = features[:, 4]
            
            # Risk amplification factors for extreme conditions
            risk_multiplier = torch.ones_like(base_risk)
            
            # High temperature increases risk
            high_temp_mask = temp > temperature_threshold
            risk_multiplier[high_temp_mask] *= 1.3
            
            # High wind speed increases risk
            high_wind_mask = wind_speed > wind_threshold
            risk_multiplier[high_wind_mask] *= 1.4
            
            # Low humidity increases risk
            low_humidity_mask = humidity < humidity_threshold
            risk_multiplier[low_humidity_mask] *= 1.2
            
            # No recent precipitation increases risk
            no_rain_mask = precipitation < 0.1
            risk_multiplier[no_rain_mask] *= 1.1
            
            # Low vegetation (dry fuel) increases risk
            low_veg_mask = ndvi < 0.3
            risk_multiplier[low_veg_mask] *= 1.15
            
            # Apply multiplier and clamp to [0, 1]
            adjusted_risk = torch.clamp(base_risk * risk_multiplier, 0, 1)
            
            # Adjust confidence based on extreme conditions
            extreme_conditions = (high_temp_mask | high_wind_mask | low_humidity_mask).float()
            adjusted_confidence = base_confidence * (0.9 + 0.1 * extreme_conditions)
            
            return adjusted_risk, torch.clamp(adjusted_confidence, 0, 1)
    
    def get_feature_importance(self, features: torch.Tensor) -> Dict[str, float]:
        """
        Calculate feature importance using gradient-based attribution.
        
        Args:
            features: Input feature tensor
            
        Returns:
            Dictionary mapping feature names to importance scores
        """
        self.eval()
        features.requires_grad_(True)
        
        risk_score, _ = self.forward(features)
        loss = risk_score.sum()
        
        # Compute gradients
        loss.backward()
        gradients = features.grad.abs().mean(dim=0).cpu().numpy()
        
        feature_names = [
            'temperature', 'humidity', 'wind_speed', 'precipitation', 
            'ndvi', 'evi', 'vegetation_density', 'elevation', 'slope', 'fire_weather_index'
        ]
        
        # Normalize importance scores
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
                'hidden_dims': self.hidden_dims
            },
            'save_timestamp': datetime.utcnow().isoformat(),
            'metadata': metadata or {}
        }
        torch.save(save_dict, path)
    
    @classmethod
    def load_model(cls, path: str) -> 'WildfirePredictor':
        """Load model from saved checkpoint."""
        checkpoint = torch.load(path, map_location='cpu')
        config = checkpoint['model_config']
        
        model = cls(
            input_dim=config['input_dim'],
            hidden_dims=config['hidden_dims']
        )
        model.load_state_dict(checkpoint['model_state_dict'])
        
        return model


class WildfireEnsemble:
    """
    Ensemble of multiple wildfire prediction models for improved accuracy.
    """
    
    def __init__(self, models: list = None):
        self.models = models or []
        self.weights = None
    
    def add_model(self, model: WildfirePredictor, weight: float = 1.0):
        """Add a model to the ensemble."""
        self.models.append((model, weight))
        self._update_weights()
    
    def _update_weights(self):
        """Normalize ensemble weights."""
        if self.models:
            total_weight = sum(weight for _, weight in self.models)
            self.weights = [weight / total_weight for _, weight in self.models]
    
    def predict(self, features: torch.Tensor) -> Tuple[torch.Tensor, torch.Tensor]:
        """Make ensemble prediction."""
        if not self.models:
            raise ValueError("No models in ensemble")
        
        risk_predictions = []
        confidence_predictions = []
        
        for (model, _), weight in zip(self.models, self.weights):
            risk, conf = model.predict_wildfire_risk(features)
            risk_predictions.append(risk * weight)
            confidence_predictions.append(conf * weight)
        
        # Weighted average of predictions
        ensemble_risk = torch.stack(risk_predictions).sum(dim=0)
        ensemble_confidence = torch.stack(confidence_predictions).sum(dim=0)
        
        return ensemble_risk, ensemble_confidence