import React, { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { useQuery } from '@tanstack/react-query';
import toast from 'react-hot-toast';
import { PredictionForm } from './PredictionForm';
import { PredictionResults } from './PredictionResults';
import { ModelStatus } from './ModelStatus';
import { WeatherWidget } from './WeatherWidget';
import { SatelliteWidget } from './SatelliteWidget';
import { PredictionRequest, PredictionResponse, predictionApi } from '../services/api';

export const Dashboard: React.FC = () => {
  const [currentPrediction, setCurrentPrediction] = useState<PredictionResponse | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [selectedLocation, setSelectedLocation] = useState<{ latitude: number; longitude: number } | null>(null);

  // Query for model status
  const { data: modelStatus, isError } = useQuery({
    queryKey: ['modelStatus'],
    queryFn: predictionApi.getModelStatus,
    refetchInterval: 30000, // Refetch every 30 seconds
  });

  const handlePrediction = async (data: PredictionRequest) => {
    setIsLoading(true);
    try {
      const result = await predictionApi.predict(data);
      setCurrentPrediction(result);
      setSelectedLocation({ latitude: data.latitude, longitude: data.longitude });
      toast.success(`${data.prediction_type === 'wildfire' ? 'Wildfire' : 'Flood'} risk analysis completed!`);
    } catch (error: any) {
      console.error('Prediction failed:', error);
      toast.error(
        error.response?.data?.detail || 
        'Prediction failed. Please check your connection and try again.'
      );
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-blue-50">
      {/* Header */}
      <header className="bg-white shadow-sm border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center py-6">
            <div className="flex items-center">
              <div className="flex items-center space-x-3">
                <div className="h-10 w-10 bg-gradient-to-r from-blue-600 to-red-600 rounded-lg flex items-center justify-center">
                  <span className="text-white font-bold text-lg">⚡</span>
                </div>
                <div>
                  <h1 className="text-2xl font-bold text-gray-900">
                    Disaster Prediction System
                  </h1>
                  <p className="text-sm text-gray-500">
                    AI-powered wildfire and flood risk assessment
                  </p>
                </div>
              </div>
            </div>
            
            {/* Model Status Indicator */}
            <div className="flex items-center space-x-2">
              <div className={`h-3 w-3 rounded-full ${
                isError ? 'bg-red-500' : 'bg-green-500'
              }`}></div>
              <span className="text-sm text-gray-600">
                {isError ? 'Service Unavailable' : 'Models Active'}
              </span>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Model Status Section */}
        {modelStatus && typeof modelStatus === 'object' && 'wildfire_model' in modelStatus && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="mb-8"
          >
            <ModelStatus status={modelStatus as any} />
          </motion.div>
        )}

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Left Column - Prediction Form */}
          <div className="lg:col-span-1">
            <PredictionForm onSubmit={handlePrediction} loading={isLoading} />
            
            {/* Additional Widgets */}
            {selectedLocation && (
              <div className="mt-6 space-y-6">
                <WeatherWidget 
                  latitude={selectedLocation.latitude} 
                  longitude={selectedLocation.longitude} 
                />
                <SatelliteWidget 
                  latitude={selectedLocation.latitude} 
                  longitude={selectedLocation.longitude} 
                />
              </div>
            )}
          </div>

          {/* Right Column - Results */}
          <div className="lg:col-span-2">
            <AnimatePresence mode="wait">
              {currentPrediction ? (
                <PredictionResults key={currentPrediction.timestamp} prediction={currentPrediction} />
              ) : (
                <motion.div
                  key="placeholder"
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                  exit={{ opacity: 0 }}
                  className="bg-white rounded-xl shadow-lg border border-gray-200 p-8"
                >
                  <div className="text-center">
                    <div className="h-24 w-24 bg-gray-100 rounded-full flex items-center justify-center mx-auto mb-4">
                      <span className="text-4xl">📊</span>
                    </div>
                    <h3 className="text-xl font-semibold text-gray-800 mb-2">
                      Ready for Prediction
                    </h3>
                    <p className="text-gray-600 mb-6">
                      Enter a location and select prediction type to analyze wildfire or flood risk using our advanced ML models.
                    </p>
                    <div className="grid grid-cols-2 gap-4 text-sm text-gray-500">
                      <div className="flex items-center justify-center p-3 bg-red-50 rounded-lg">
                        <span className="mr-2">🔥</span>
                        Wildfire Detection
                      </div>
                      <div className="flex items-center justify-center p-3 bg-blue-50 rounded-lg">
                        <span className="mr-2">🌊</span>
                        Flood Assessment
                      </div>
                    </div>
                  </div>
                </motion.div>
              )}
            </AnimatePresence>
          </div>
        </div>

        {/* Features Section */}
        <motion.div
          initial={{ opacity: 0, y: 40 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.3 }}
          className="mt-16"
        >
          <div className="text-center mb-12">
            <h2 className="text-3xl font-bold text-gray-800 mb-4">
              Advanced AI Capabilities
            </h2>
            <p className="text-lg text-gray-600 max-w-2xl mx-auto">
              Our system combines multiple data sources and state-of-the-art machine learning models 
              for accurate disaster risk prediction.
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
            <motion.div
              whileHover={{ y: -5 }}
              className="bg-white rounded-xl shadow-lg p-6 border border-gray-200"
            >
              <div className="h-12 w-12 bg-red-100 rounded-lg flex items-center justify-center mb-4">
                <span className="text-2xl">🔥</span>
              </div>
              <h3 className="text-xl font-semibold text-gray-800 mb-2">
                Wildfire Prediction
              </h3>
              <p className="text-gray-600 mb-4">
                Multi-modal AI combining satellite imagery, weather data, and terrain analysis 
                for accurate wildfire risk assessment.
              </p>
              <ul className="text-sm text-gray-500 space-y-1">
                <li>• Satellite thermal analysis</li>
                <li>• Weather pattern recognition</li>
                <li>• Vegetation density mapping</li>
                <li>• Historical fire data</li>
              </ul>
            </motion.div>

            <motion.div
              whileHover={{ y: -5 }}
              className="bg-white rounded-xl shadow-lg p-6 border border-gray-200"
            >
              <div className="h-12 w-12 bg-blue-100 rounded-lg flex items-center justify-center mb-4">
                <span className="text-2xl">🌊</span>
              </div>
              <h3 className="text-xl font-semibold text-gray-800 mb-2">
                Flood Assessment
              </h3>
              <p className="text-gray-600 mb-4">
                Comprehensive flood risk evaluation using hydrological modeling 
                and real-time precipitation data.
              </p>
              <ul className="text-sm text-gray-500 space-y-1">
                <li>• Rainfall pattern analysis</li>
                <li>• Terrain elevation mapping</li>
                <li>• Water body monitoring</li>
                <li>• Drainage system analysis</li>
              </ul>
            </motion.div>

            <motion.div
              whileHover={{ y: -5 }}
              className="bg-white rounded-xl shadow-lg p-6 border border-gray-200"
            >
              <div className="h-12 w-12 bg-green-100 rounded-lg flex items-center justify-center mb-4">
                <span className="text-2xl">📡</span>
              </div>
              <h3 className="text-xl font-semibold text-gray-800 mb-2">
                Real-time Monitoring
              </h3>
              <p className="text-gray-600 mb-4">
                Continuous data integration from multiple sources for 
                up-to-date risk assessment and early warning.
              </p>
              <ul className="text-sm text-gray-500 space-y-1">
                <li>• Live satellite feeds</li>
                <li>• Weather API integration</li>
                <li>• Automated alerts</li>
                <li>• Historical trend analysis</li>
              </ul>
            </motion.div>
          </div>
        </motion.div>
      </main>
    </div>
  );
};
