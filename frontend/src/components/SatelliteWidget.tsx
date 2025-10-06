import React from 'react';
import { useQuery } from '@tanstack/react-query';
import { motion } from 'framer-motion';
import { satelliteApi } from '../services/api';
import { 
  GlobeAltIcon, 
  FireIcon,
  BeakerIcon,
  ExclamationTriangleIcon
} from '@heroicons/react/24/outline';

interface SatelliteWidgetProps {
  latitude: number;
  longitude: number;
}

export const SatelliteWidget: React.FC<SatelliteWidgetProps> = ({ latitude, longitude }) => {
  const { data: satellite, isLoading, error } = useQuery({
    queryKey: ['satellite', latitude, longitude],
    queryFn: () => satelliteApi.getData(latitude, longitude),
    enabled: !!(latitude && longitude),
    staleTime: 15 * 60 * 1000, // 15 minutes
    refetchInterval: 30 * 60 * 1000, // 30 minutes
  });

  if (isLoading) {
    return (
      <div className="bg-white rounded-xl shadow-lg border border-gray-200 p-4">
        <div className="animate-pulse">
          <div className="flex items-center mb-3">
            <div className="h-5 w-5 bg-gray-300 rounded mr-2"></div>
            <div className="h-4 w-28 bg-gray-300 rounded"></div>
          </div>
          <div className="space-y-2">
            <div className="h-3 w-full bg-gray-300 rounded"></div>
            <div className="h-3 w-3/4 bg-gray-300 rounded"></div>
            <div className="h-3 w-1/2 bg-gray-300 rounded"></div>
          </div>
        </div>
      </div>
    );
  }

  if (error || !satellite) {
    return (
      <div className="bg-white rounded-xl shadow-lg border border-gray-200 p-4">
        <div className="flex items-center text-red-600 mb-2">
          <GlobeAltIcon className="h-5 w-5 mr-2" />
          <h3 className="font-semibold">Satellite Data</h3>
        </div>
        <p className="text-sm text-gray-500">Unable to load satellite data</p>
      </div>
    );
  }

  const getNDVIColor = (ndvi: number) => {
    if (ndvi < 0.2) return 'text-red-600 bg-red-100';
    if (ndvi < 0.4) return 'text-orange-600 bg-orange-100';
    if (ndvi < 0.6) return 'text-yellow-600 bg-yellow-100';
    return 'text-green-600 bg-green-100';
  };

  const getNDVILabel = (ndvi: number) => {
    if (ndvi < 0.2) return 'Sparse';
    if (ndvi < 0.4) return 'Low';
    if (ndvi < 0.6) return 'Moderate';
    return 'Dense';
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className="bg-white rounded-xl shadow-lg border border-gray-200 p-4"
    >
      <div className="flex items-center mb-3">
        <GlobeAltIcon className="h-5 w-5 text-green-600 mr-2" />
        <h3 className="font-semibold text-gray-800">Satellite Analysis</h3>
      </div>

      <div className="space-y-3">
        {/* NDVI Indicator */}
        <div>
          <div className="flex items-center justify-between mb-1">
            <span className="text-sm text-gray-600">Vegetation (NDVI)</span>
            <div className={`px-2 py-1 rounded-full text-xs font-medium ${getNDVIColor(satellite.ndvi)}`}>
              {getNDVILabel(satellite.ndvi)}
            </div>
          </div>
          <div className="w-full bg-gray-200 rounded-full h-2">
            <div 
              className={`h-2 rounded-full transition-all duration-500 ${
                satellite.ndvi < 0.2 ? 'bg-red-500' :
                satellite.ndvi < 0.4 ? 'bg-orange-500' :
                satellite.ndvi < 0.6 ? 'bg-yellow-500' : 'bg-green-500'
              }`}
              style={{ width: `${Math.max(satellite.ndvi * 100, 5)}%` }}
            ></div>
          </div>
          <div className="text-xs text-gray-500 mt-1">
            Value: {satellite.ndvi.toFixed(3)}
          </div>
        </div>

        {/* Satellite Metrics */}
        <div className="grid grid-cols-2 gap-3 text-xs">
          <div className="flex justify-between">
            <span className="text-gray-500">Temperature:</span>
            <span className="font-medium">{satellite.temperature.toFixed(1)}°C</span>
          </div>
          <div className="flex justify-between">
            <span className="text-gray-500">Moisture:</span>
            <span className="font-medium">{(satellite.moisture * 100).toFixed(1)}%</span>
          </div>
          <div className="flex justify-between">
            <span className="text-gray-500">Water:</span>
            <span className="font-medium">{(satellite.water_presence * 100).toFixed(1)}%</span>
          </div>
          <div className="flex justify-between">
            <span className="text-gray-500">Cloud Cover:</span>
            <span className="font-medium">{(satellite.cloud_cover * 100).toFixed(1)}%</span>
          </div>
        </div>

        {/* Fire Hotspots Alert */}
        {satellite.fire_hotspots > 0 && (
          <div className="flex items-center p-2 bg-red-50 border border-red-200 rounded-lg">
            <FireIcon className="h-4 w-4 text-red-600 mr-2" />
            <div className="text-xs">
              <div className="font-medium text-red-800">
                {satellite.fire_hotspots} Fire Hotspot{satellite.fire_hotspots !== 1 ? 's' : ''} Detected
              </div>
              <div className="text-red-600">High wildfire risk in area</div>
            </div>
          </div>
        )}

        {/* Risk Assessment */}
        <div className="pt-2 border-t border-gray-200">
          <div className="flex items-center text-xs text-gray-500 mb-2">
            <BeakerIcon className="h-3 w-3 mr-1" />
            Risk Assessment
          </div>
          <div className="space-y-1">
            {/* Wildfire Risk Factors */}
            <div className={`px-2 py-1 rounded text-xs text-center ${
              satellite.ndvi < 0.3 && satellite.temperature > 30 ? 
              'bg-red-100 text-red-800' : 
              satellite.ndvi < 0.5 && satellite.moisture < 0.3 ? 
              'bg-orange-100 text-orange-800' : 
              'bg-green-100 text-green-800'
            }`}>
              Wildfire Risk: {
                satellite.ndvi < 0.3 && satellite.temperature > 30 ? 'High' :
                satellite.ndvi < 0.5 && satellite.moisture < 0.3 ? 'Moderate' :
                'Low'
              }
            </div>
            
            {/* Flood Risk Factors */}
            <div className={`px-2 py-1 rounded text-xs text-center ${
              satellite.water_presence > 0.7 ? 
              'bg-blue-100 text-blue-800' : 
              satellite.moisture > 0.8 && satellite.cloud_cover > 0.7 ? 
              'bg-yellow-100 text-yellow-800' : 
              'bg-green-100 text-green-800'
            }`}>
              Flood Risk: {
                satellite.water_presence > 0.7 ? 'High' :
                satellite.moisture > 0.8 && satellite.cloud_cover > 0.7 ? 'Moderate' :
                'Low'
              }
            </div>
          </div>
        </div>

        {/* Data Timestamp */}
        <div className="text-xs text-gray-400 text-center pt-2 border-t border-gray-100">
          Updated: {new Date(satellite.timestamp).toLocaleString()}
        </div>
      </div>
    </motion.div>
  );
};
