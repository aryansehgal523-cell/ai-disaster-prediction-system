import React from 'react';
import { motion } from 'framer-motion';
import { 
  ExclamationTriangleIcon, 
  CheckCircleIcon, 
  InformationCircleIcon,
  FireIcon,
  ClockIcon,
  CpuChipIcon
} from '@heroicons/react/24/outline';
import { PredictionResponse } from '../services/api';
import { format } from 'date-fns';

interface PredictionResultsProps {
  prediction: PredictionResponse;
}

export const PredictionResults: React.FC<PredictionResultsProps> = ({ prediction }) => {
  const getRiskLevelColor = (riskLevel: string) => {
    switch (riskLevel.toLowerCase()) {
      case 'very high':
      case 'extreme':
        return 'text-red-700 bg-red-100 border-red-200';
      case 'high':
        return 'text-orange-700 bg-orange-100 border-orange-200';
      case 'moderate':
      case 'medium':
        return 'text-yellow-700 bg-yellow-100 border-yellow-200';
      case 'low':
        return 'text-green-700 bg-green-100 border-green-200';
      case 'very low':
        return 'text-blue-700 bg-blue-100 border-blue-200';
      default:
        return 'text-gray-700 bg-gray-100 border-gray-200';
    }
  };

  const getRiskIcon = (riskLevel: string) => {
    switch (riskLevel.toLowerCase()) {
      case 'very high':
      case 'extreme':
      case 'high':
        return <ExclamationTriangleIcon className="h-5 w-5" />;
      case 'moderate':
      case 'medium':
        return <InformationCircleIcon className="h-5 w-5" />;
      case 'low':
      case 'very low':
        return <CheckCircleIcon className="h-5 w-5" />;
      default:
        return <InformationCircleIcon className="h-5 w-5" />;
    }
  };

  const formatFactors = (factors: Record<string, any>) => {
    const entries = Object.entries(factors);
    return entries.map(([key, value]) => {
      let displayValue = value;
      if (typeof value === 'number') {
        displayValue = value.toFixed(3);
      } else if (typeof value === 'boolean') {
        displayValue = value ? 'Yes' : 'No';
      }
      
      return {
        key: key.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase()),
        value: displayValue
      };
    });
  };

  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.95 }}
      animate={{ opacity: 1, scale: 1 }}
      transition={{ duration: 0.5 }}
      className="bg-white rounded-xl shadow-lg border border-gray-200 overflow-hidden"
    >
      {/* Header */}
      <div className={`px-6 py-4 border-b border-gray-200 ${
        prediction.prediction_type === 'wildfire' ? 'bg-red-50' : 'bg-blue-50'
      }`}>
        <div className="flex items-center justify-between">
          <div className="flex items-center">
            {prediction.prediction_type === 'wildfire' ? (
              <FireIcon className="h-6 w-6 text-red-600 mr-2" />
            ) : (
              <div className="h-6 w-6 text-blue-600 mr-2">🌊</div>
            )}
            <h3 className="text-lg font-semibold text-gray-800">
              {prediction.prediction_type === 'wildfire' ? 'Wildfire' : 'Flood'} Risk Prediction
            </h3>
          </div>
          <div className="text-sm text-gray-500 flex items-center">
            <ClockIcon className="h-4 w-4 mr-1" />
            {format(new Date(prediction.timestamp), 'MMM dd, yyyy HH:mm')}
          </div>
        </div>
      </div>

      {/* Main Results */}
      <div className="p-6">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-6">
          {/* Risk Score */}
          <div className="text-center">
            <div className="relative inline-flex items-center justify-center w-24 h-24 mb-3">
              <svg className="w-24 h-24 transform -rotate-90">
                <circle
                  cx="12"
                  cy="12"
                  r="10"
                  stroke="#e5e7eb"
                  strokeWidth="2"
                  fill="transparent"
                  className="w-full h-full"
                />
                <circle
                  cx="12"
                  cy="12"
                  r="10"
                  stroke={prediction.risk_score > 0.7 ? '#dc2626' : prediction.risk_score > 0.4 ? '#f59e0b' : '#10b981'}
                  strokeWidth="2"
                  fill="transparent"
                  strokeDasharray={`${2 * Math.PI * 10}`}
                  strokeDashoffset={`${2 * Math.PI * 10 * (1 - prediction.risk_score)}`}
                  className="w-full h-full transition-all duration-1000 ease-out"
                />
              </svg>
              <div className="absolute inset-0 flex items-center justify-center">
                <span className="text-xl font-bold text-gray-800">
                  {Math.round(prediction.risk_score * 100)}%
                </span>
              </div>
            </div>
            <p className="text-sm font-medium text-gray-600">Risk Score</p>
          </div>

          {/* Risk Level */}
          <div className="text-center">
            <div className={`inline-flex items-center px-4 py-2 rounded-full text-sm font-medium border ${getRiskLevelColor(prediction.risk_level)}`}>
              {getRiskIcon(prediction.risk_level)}
              <span className="ml-2">{prediction.risk_level}</span>
            </div>
            <p className="text-sm text-gray-600 mt-2">Risk Level</p>
          </div>

          {/* Confidence */}
          <div className="text-center">
            <div className="text-2xl font-bold text-gray-800 mb-1">
              {Math.round(prediction.confidence * 100)}%
            </div>
            <p className="text-sm font-medium text-gray-600">Model Confidence</p>
          </div>
        </div>

        {/* Location */}
        <div className="mb-6">
          <h4 className="text-sm font-semibold text-gray-700 mb-2">Location</h4>
          <div className="bg-gray-50 rounded-lg p-3">
            <p className="text-sm text-gray-600">
              Latitude: <span className="font-medium">{prediction.location.latitude.toFixed(6)}</span>
              {', '}
              Longitude: <span className="font-medium">{prediction.location.longitude.toFixed(6)}</span>
            </p>
          </div>
        </div>

        {/* Contributing Factors */}
        <div className="mb-6">
          <h4 className="text-sm font-semibold text-gray-700 mb-3">Contributing Factors</h4>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
            {formatFactors(prediction.factors).map((factor, index) => (
              <div key={index} className="bg-gray-50 rounded-lg p-3">
                <div className="flex justify-between items-center">
                  <span className="text-sm text-gray-600">{factor.key}</span>
                  <span className="text-sm font-medium text-gray-800">{factor.value}</span>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Model Information */}
        <div className="border-t border-gray-200 pt-4">
          <div className="flex items-center justify-between text-sm text-gray-500">
            <div className="flex items-center">
              <CpuChipIcon className="h-4 w-4 mr-1" />
              <span>Model Version: {prediction.model_version}</span>
            </div>
            <div>
              Prediction Type: {prediction.prediction_type}
            </div>
          </div>
        </div>
      </div>
    </motion.div>
  );
};
