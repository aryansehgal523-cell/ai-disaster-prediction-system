import React from 'react';
import { motion } from 'framer-motion';
import { 
  CpuChipIcon, 
  CheckCircleIcon, 
  ExclamationCircleIcon,
  ClockIcon
} from '@heroicons/react/24/outline';

interface ModelStatusProps {
  status: {
    wildfire_model: {
      loaded: boolean;
      version: string;
      last_trained: string;
      accuracy: number;
    };
    flood_model: {
      loaded: boolean;
      version: string;
      last_trained: string;
      accuracy: number;
    };
    system_status: string;
    last_updated: string;
  };
}

export const ModelStatus: React.FC<ModelStatusProps> = ({ status }) => {
  const getStatusColor = (loaded: boolean) => {
    return loaded ? 'text-green-600 bg-green-50 border-green-200' : 'text-red-600 bg-red-50 border-red-200';
  };

  const getStatusIcon = (loaded: boolean) => {
    return loaded ? (
      <CheckCircleIcon className="h-5 w-5" />
    ) : (
      <ExclamationCircleIcon className="h-5 w-5" />
    );
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className="bg-white rounded-xl shadow-lg border border-gray-200 p-6"
    >
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center">
          <CpuChipIcon className="h-6 w-6 text-blue-600 mr-2" />
          <h2 className="text-xl font-bold text-gray-800">Model Status</h2>
        </div>
        <div className="text-sm text-gray-500 flex items-center">
          <ClockIcon className="h-4 w-4 mr-1" />
          Last Updated: {new Date(status.last_updated).toLocaleString()}
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Wildfire Model Status */}
        <div className="border border-gray-200 rounded-lg p-4">
          <div className="flex items-center justify-between mb-3">
            <h3 className="text-lg font-semibold text-gray-800 flex items-center">
              <span className="text-2xl mr-2">🔥</span>
              Wildfire Model
            </h3>
            <div className={`flex items-center px-3 py-1 rounded-full text-sm font-medium border ${
              getStatusColor(status.wildfire_model.loaded)
            }`}>
              {getStatusIcon(status.wildfire_model.loaded)}
              <span className="ml-1">
                {status.wildfire_model.loaded ? 'Active' : 'Inactive'}
              </span>
            </div>
          </div>
          
          <div className="space-y-2 text-sm">
            <div className="flex justify-between">
              <span className="text-gray-600">Version:</span>
              <span className="font-medium text-gray-800">{status.wildfire_model.version}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-600">Accuracy:</span>
              <span className="font-medium text-gray-800">
                {(status.wildfire_model.accuracy * 100).toFixed(1)}%
              </span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-600">Last Trained:</span>
              <span className="font-medium text-gray-800">
                {new Date(status.wildfire_model.last_trained).toLocaleDateString()}
              </span>
            </div>
          </div>
        </div>

        {/* Flood Model Status */}
        <div className="border border-gray-200 rounded-lg p-4">
          <div className="flex items-center justify-between mb-3">
            <h3 className="text-lg font-semibold text-gray-800 flex items-center">
              <span className="text-2xl mr-2">🌊</span>
              Flood Model
            </h3>
            <div className={`flex items-center px-3 py-1 rounded-full text-sm font-medium border ${
              getStatusColor(status.flood_model.loaded)
            }`}>
              {getStatusIcon(status.flood_model.loaded)}
              <span className="ml-1">
                {status.flood_model.loaded ? 'Active' : 'Inactive'}
              </span>
            </div>
          </div>
          
          <div className="space-y-2 text-sm">
            <div className="flex justify-between">
              <span className="text-gray-600">Version:</span>
              <span className="font-medium text-gray-800">{status.flood_model.version}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-600">Accuracy:</span>
              <span className="font-medium text-gray-800">
                {(status.flood_model.accuracy * 100).toFixed(1)}%
              </span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-600">Last Trained:</span>
              <span className="font-medium text-gray-800">
                {new Date(status.flood_model.last_trained).toLocaleDateString()}
              </span>
            </div>
          </div>
        </div>
      </div>

      {/* System Status */}
      <div className="mt-6 p-4 bg-gray-50 rounded-lg">
        <div className="flex items-center justify-between">
          <span className="text-sm font-medium text-gray-700">System Status:</span>
          <span className={`text-sm font-semibold ${
            status.system_status === 'operational' ? 'text-green-600' : 'text-red-600'
          }`}>
            {status.system_status.charAt(0).toUpperCase() + status.system_status.slice(1)}
          </span>
        </div>
      </div>
    </motion.div>
  );
};
