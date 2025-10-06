import React, { useState } from 'react';
import { useForm } from 'react-hook-form';
import { yupResolver } from '@hookform/resolvers/yup';
import * as yup from 'yup';
import { MapPinIcon, FireIcon, BeakerIcon } from '@heroicons/react/24/outline';
import { PredictionRequest } from '../services/api';
import { motion } from 'framer-motion';

const schema = yup.object().shape({
  latitude: yup
    .number()
    .required('Latitude is required')
    .min(-90, 'Latitude must be between -90 and 90')
    .max(90, 'Latitude must be between -90 and 90'),
  longitude: yup
    .number()
    .required('Longitude is required')
    .min(-180, 'Longitude must be between -180 and 180')
    .max(180, 'Longitude must be between -180 and 180'),
  prediction_type: yup
    .string()
    .required('Prediction type is required')
    .oneOf(['wildfire', 'flood'], 'Invalid prediction type'),
});

interface PredictionFormProps {
  onSubmit: (data: PredictionRequest) => void;
  loading?: boolean;
}

export const PredictionForm: React.FC<PredictionFormProps> = ({ onSubmit, loading = false }) => {
  const [includeWeather, setIncludeWeather] = useState(true);
  const [includeSatellite, setIncludeSatellite] = useState(true);

  const {
    register,
    handleSubmit,
    formState: { errors },
    setValue,
    watch
  } = useForm<PredictionRequest>({
    resolver: yupResolver(schema),
    defaultValues: {
      prediction_type: 'wildfire',
      include_weather: true,
      include_satellite: true
    }
  });

  const predictionType = watch('prediction_type');

  const handleFormSubmit = (data: PredictionRequest) => {
    onSubmit({
      ...data,
      include_weather: includeWeather,
      include_satellite: includeSatellite
    });
  };

  const getCurrentLocation = () => {
    if (navigator.geolocation) {
      navigator.geolocation.getCurrentPosition(
        (position) => {
          setValue('latitude', position.coords.latitude);
          setValue('longitude', position.coords.longitude);
        },
        (error) => {
          console.error('Error getting location:', error);
          alert('Unable to get your location. Please enter coordinates manually.');
        }
      );
    } else {
      alert('Geolocation is not supported by this browser.');
    }
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5 }}
      className="bg-white rounded-xl shadow-lg p-6 border border-gray-200"
    >
      <div className="flex items-center mb-6">
        <BeakerIcon className="h-6 w-6 text-blue-600 mr-2" />
        <h2 className="text-2xl font-bold text-gray-800">Disaster Risk Prediction</h2>
      </div>

      <form onSubmit={handleSubmit(handleFormSubmit)} className="space-y-6">
        {/* Prediction Type Selection */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-3">
            Prediction Type
          </label>
          <div className="grid grid-cols-2 gap-4">
            <motion.label
              whileHover={{ scale: 1.02 }}
              whileTap={{ scale: 0.98 }}
              className={`relative flex cursor-pointer rounded-lg border p-4 focus:outline-none ${
                predictionType === 'wildfire'
                  ? 'border-red-500 bg-red-50'
                  : 'border-gray-300 bg-white hover:bg-gray-50'
              }`}
            >
              <input
                {...register('prediction_type')}
                type="radio"
                value="wildfire"
                className="sr-only"
              />
              <div className="flex items-center">
                <FireIcon className="h-8 w-8 text-red-500 mr-3" />
                <div>
                  <div className="text-sm font-medium text-gray-900">Wildfire Risk</div>
                  <div className="text-sm text-gray-500">Forest fire prediction</div>
                </div>
              </div>
            </motion.label>

            <motion.label
              whileHover={{ scale: 1.02 }}
              whileTap={{ scale: 0.98 }}
              className={`relative flex cursor-pointer rounded-lg border p-4 focus:outline-none ${
                predictionType === 'flood'
                  ? 'border-blue-500 bg-blue-50'
                  : 'border-gray-300 bg-white hover:bg-gray-50'
              }`}
            >
              <input
                {...register('prediction_type')}
                type="radio"
                value="flood"
                className="sr-only"
              />
              <div className="flex items-center">
                <div className="h-8 w-8 text-blue-500 mr-3">🌊</div>
                <div>
                  <div className="text-sm font-medium text-gray-900">Flood Risk</div>
                  <div className="text-sm text-gray-500">Flooding prediction</div>
                </div>
              </div>
            </motion.label>
          </div>
          {errors.prediction_type && (
            <p className="mt-1 text-sm text-red-600">{errors.prediction_type.message}</p>
          )}
        </div>

        {/* Location Input */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <label htmlFor="latitude" className="block text-sm font-medium text-gray-700 mb-2">
              Latitude
            </label>
            <input
              {...register('latitude')}
              type="number"
              step="any"
              placeholder="e.g., 37.7749"
              className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
            />
            {errors.latitude && (
              <p className="mt-1 text-sm text-red-600">{errors.latitude.message}</p>
            )}
          </div>

          <div>
            <label htmlFor="longitude" className="block text-sm font-medium text-gray-700 mb-2">
              Longitude
            </label>
            <input
              {...register('longitude')}
              type="number"
              step="any"
              placeholder="e.g., -122.4194"
              className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
            />
            {errors.longitude && (
              <p className="mt-1 text-sm text-red-600">{errors.longitude.message}</p>
            )}
          </div>
        </div>

        {/* Get Current Location Button */}
        <button
          type="button"
          onClick={getCurrentLocation}
          className="flex items-center px-4 py-2 text-sm font-medium text-blue-600 bg-blue-50 border border-blue-200 rounded-md hover:bg-blue-100 focus:outline-none focus:ring-2 focus:ring-blue-500"
        >
          <MapPinIcon className="h-4 w-4 mr-2" />
          Use Current Location
        </button>

        {/* Data Source Options */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-3">
            Data Sources
          </label>
          <div className="space-y-2">
            <label className="flex items-center">
              <input
                type="checkbox"
                checked={includeWeather}
                onChange={(e) => setIncludeWeather(e.target.checked)}
                className="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded"
              />
              <span className="ml-2 text-sm text-gray-700">
                Include Weather Data (temperature, humidity, wind, etc.)
              </span>
            </label>
            <label className="flex items-center">
              <input
                type="checkbox"
                checked={includeSatellite}
                onChange={(e) => setIncludeSatellite(e.target.checked)}
                className="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded"
              />
              <span className="ml-2 text-sm text-gray-700">
                Include Satellite Data (NDVI, thermal, moisture, etc.)
              </span>
            </label>
          </div>
        </div>

        {/* Submit Button */}
        <motion.button
          whileHover={{ scale: 1.02 }}
          whileTap={{ scale: 0.98 }}
          type="submit"
          disabled={loading}
          className={`w-full flex justify-center py-3 px-4 border border-transparent rounded-md shadow-sm text-sm font-medium text-white focus:outline-none focus:ring-2 focus:ring-offset-2 ${
            loading
              ? 'bg-gray-400 cursor-not-allowed'
              : predictionType === 'wildfire'
              ? 'bg-red-600 hover:bg-red-700 focus:ring-red-500'
              : 'bg-blue-600 hover:bg-blue-700 focus:ring-blue-500'
          }`}
        >
          {loading ? (
            <div className="flex items-center">
              <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
              Analyzing...
            </div>
          ) : (
            `Predict ${predictionType === 'wildfire' ? 'Wildfire' : 'Flood'} Risk`
          )}
        </motion.button>
      </form>
    </motion.div>
  );
};
