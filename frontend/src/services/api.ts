import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

export const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor
api.interceptors.request.use(
  (config) => {
    console.log(`Making ${config.method?.toUpperCase()} request to:`, config.url);
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor
api.interceptors.response.use(
  (response) => {
    return response;
  },
  (error) => {
    console.error('API Error:', error.response?.data || error.message);
    return Promise.reject(error);
  }
);

export interface LocationRequest {
  latitude: number;
  longitude: number;
}

export interface PredictionRequest extends LocationRequest {
  prediction_type: 'wildfire' | 'flood';
  include_weather?: boolean;
  include_satellite?: boolean;
}

export interface PredictionResponse {
  prediction_type: string;
  location: { latitude: number; longitude: number };
  risk_score: number;
  confidence: number;
  risk_level: string;
  factors: Record<string, any>;
  timestamp: string;
  model_version: string;
}

export interface WeatherData {
  temperature: number;
  humidity: number;
  wind_speed: number;
  wind_direction: number;
  pressure: number;
  precipitation: number;
  visibility: number;
  uv_index: number;
  cloud_cover: number;
  weather_description: string;
  timestamp: string;
}

export interface SatelliteData {
  ndvi: number;
  temperature: number;
  moisture: number;
  fire_hotspots: number;
  water_presence: number;
  cloud_cover: number;
  timestamp: string;
}

// API Methods
export const predictionApi = {
  // Predict disaster risk
  predict: async (data: PredictionRequest): Promise<PredictionResponse> => {
    const response = await api.post('/api/v1/predictions/predict', data);
    return response.data;
  },

  // Bulk prediction
  bulkPredict: async (data: {
    locations: LocationRequest[];
    prediction_type: 'wildfire' | 'flood';
    include_weather?: boolean;
    include_satellite?: boolean;
  }): Promise<PredictionResponse[]> => {
    const response = await api.post('/api/v1/predictions/predict/bulk', data);
    return response.data;
  },

  // Get prediction history
  getHistory: async (predictionType: 'wildfire' | 'flood', limit?: number) => {
    const response = await api.get(`/api/v1/predictions/history/${predictionType}`, {
      params: { limit }
    });
    return response.data;
  },

  // Generate risk map
  getRiskMap: async (predictionType: 'wildfire' | 'flood', bounds: string, resolution?: number) => {
    const response = await api.get(`/api/v1/predictions/risk-map/${predictionType}`, {
      params: { bounds, resolution }
    });
    return response.data;
  },

  // Get model status
  getModelStatus: async () => {
    const response = await api.get('/api/v1/predictions/models/status');
    return response.data;
  }
};

export const weatherApi = {
  // Get current weather
  getCurrent: async (latitude: number, longitude: number): Promise<WeatherData> => {
    const response = await api.get('/api/v1/weather/current', {
      params: { latitude, longitude }
    });
    return response.data;
  },

  // Get weather forecast
  getForecast: async (latitude: number, longitude: number, days?: number) => {
    const response = await api.get('/api/v1/weather/forecast', {
      params: { latitude, longitude, days }
    });
    return response.data;
  },

  // Get historical weather
  getHistorical: async (latitude: number, longitude: number, startDate: string, endDate: string) => {
    const response = await api.get('/api/v1/weather/historical', {
      params: { latitude, longitude, start_date: startDate, end_date: endDate }
    });
    return response.data;
  }
};

export const satelliteApi = {
  // Get satellite data
  getData: async (latitude: number, longitude: number, dataType?: string): Promise<SatelliteData> => {
    const response = await api.get('/api/v1/satellite/data', {
      params: { latitude, longitude, data_type: dataType }
    });
    return response.data;
  },

  // Get satellite imagery
  getImagery: async (latitude: number, longitude: number, zoom?: number, layers?: string[]) => {
    const response = await api.get('/api/v1/satellite/imagery', {
      params: { 
        latitude, 
        longitude, 
        zoom, 
        layers: layers?.join(',') 
      }
    });
    return response.data;
  },

  // Get NDVI analysis
  getNDVI: async (latitude: number, longitude: number, startDate?: string, endDate?: string) => {
    const response = await api.get('/api/v1/satellite/ndvi', {
      params: { latitude, longitude, start_date: startDate, end_date: endDate }
    });
    return response.data;
  }
};
