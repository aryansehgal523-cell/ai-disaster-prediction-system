import React from 'react';
import { useQuery } from '@tanstack/react-query';
import { motion } from 'framer-motion';
import { weatherApi } from '../services/api';
import { 
  CloudIcon, 
  SunIcon, 
  EyeIcon,
  BeakerIcon
} from '@heroicons/react/24/outline';

interface WeatherWidgetProps {
  latitude: number;
  longitude: number;
}

export const WeatherWidget: React.FC<WeatherWidgetProps> = ({ latitude, longitude }) => {
  const { data: weather, isLoading, error } = useQuery({
    queryKey: ['weather', latitude, longitude],
    queryFn: () => weatherApi.getCurrent(latitude, longitude),
    enabled: !!(latitude && longitude),
    staleTime: 5 * 60 * 1000, // 5 minutes
    refetchInterval: 10 * 60 * 1000, // 10 minutes
  });

  if (isLoading) {
    return (
      <div className="bg-white rounded-xl shadow-lg border border-gray-200 p-4">
        <div className="animate-pulse">
          <div className="flex items-center mb-3">
            <div className="h-5 w-5 bg-gray-300 rounded mr-2"></div>
            <div className="h-4 w-24 bg-gray-300 rounded"></div>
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

  if (error || !weather) {
    return (
      <div className="bg-white rounded-xl shadow-lg border border-gray-200 p-4">
        <div className="flex items-center text-red-600 mb-2">
          <CloudIcon className="h-5 w-5 mr-2" />
          <h3 className="font-semibold">Weather Data</h3>
        </div>
        <p className="text-sm text-gray-500">Unable to load weather data</p>
      </div>
    );
  }

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className="bg-white rounded-xl shadow-lg border border-gray-200 p-4"
    >
      <div className="flex items-center mb-3">
        <CloudIcon className="h-5 w-5 text-blue-600 mr-2" />
        <h3 className="font-semibold text-gray-800">Current Weather</h3>
      </div>

      <div className="space-y-3">
        {/* Temperature & Description */}
        <div className="flex items-center justify-between">
          <div>
            <div className="text-2xl font-bold text-gray-800">
              {Math.round(weather.temperature)}°C
            </div>
            <div className="text-sm text-gray-600 capitalize">
              {weather.weather_description}
            </div>
          </div>
          <SunIcon className="h-8 w-8 text-yellow-500" />
        </div>

        {/* Weather Details */}
        <div className="grid grid-cols-2 gap-3 text-xs">
          <div className="flex justify-between">
            <span className="text-gray-500">Humidity:</span>
            <span className="font-medium">{weather.humidity}%</span>
          </div>
          <div className="flex justify-between">
            <span className="text-gray-500">Wind:</span>
            <span className="font-medium">{weather.wind_speed} m/s</span>
          </div>
          <div className="flex justify-between">
            <span className="text-gray-500">Pressure:</span>
            <span className="font-medium">{weather.pressure} hPa</span>
          </div>
          <div className="flex justify-between">
            <span className="text-gray-500">Visibility:</span>
            <span className="font-medium">{weather.visibility} km</span>
          </div>
          {weather.precipitation > 0 && (
            <div className="flex justify-between col-span-2">
              <span className="text-gray-500">Precipitation:</span>
              <span className="font-medium text-blue-600">{weather.precipitation} mm</span>
            </div>
          )}
        </div>

        {/* Risk Factors */}
        <div className="pt-2 border-t border-gray-200">
          <div className="flex items-center text-xs text-gray-500 mb-2">
            <BeakerIcon className="h-3 w-3 mr-1" />
            Risk Factors
          </div>
          <div className="grid grid-cols-2 gap-2 text-xs">
            <div className={`px-2 py-1 rounded text-center ${
              weather.humidity > 70 ? 'bg-blue-100 text-blue-800' : 
              weather.humidity < 30 ? 'bg-red-100 text-red-800' : 
              'bg-green-100 text-green-800'
            }`}>
              Humidity: {weather.humidity > 70 ? 'High' : weather.humidity < 30 ? 'Low' : 'Normal'}
            </div>
            <div className={`px-2 py-1 rounded text-center ${
              weather.wind_speed > 15 ? 'bg-orange-100 text-orange-800' : 
              'bg-green-100 text-green-800'
            }`}>
              Wind: {weather.wind_speed > 15 ? 'High' : 'Normal'}
            </div>
          </div>
        </div>
      </div>
    </motion.div>
  );
};
