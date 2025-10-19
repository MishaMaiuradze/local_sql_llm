import React, { useState } from 'react';
import { useQuery, useMutation } from 'react-query';
import { queryAPI, trainingAPI } from '../services/api';
import toast from 'react-hot-toast';
import {
  AcademicCapIcon,
  CheckIcon,
  XMarkIcon,
  PlayIcon,
} from '@heroicons/react/24/outline';

const Training = () => {
  const [selectedTables, setSelectedTables] = useState([]);
  const [trainingStatus, setTrainingStatus] = useState('idle'); // idle, training, completed, error

  const { data: tablesData } = useQuery('tables', queryAPI.getTables, {
    refetchOnWindowFocus: false,
  });

  const trainModelMutation = useMutation(trainingAPI.trainModel, {
    onMutate: () => {
      setTrainingStatus('training');
    },
    onSuccess: () => {
      setTrainingStatus('completed');
      toast.success('Model training completed successfully!');
    },
    onError: (error) => {
      setTrainingStatus('error');
      toast.error(error.response?.data?.detail || 'Training failed');
    },
  });

  const handleTableToggle = (tableName) => {
    setSelectedTables(prev => 
      prev.includes(tableName)
        ? prev.filter(name => name !== tableName)
        : [...prev, tableName]
    );
  };

  const handleSelectAll = () => {
    if (tablesData?.tables) {
      setSelectedTables(tablesData.tables);
    }
  };

  const handleDeselectAll = () => {
    setSelectedTables([]);
  };

  const handleStartTraining = () => {
    if (selectedTables.length === 0) {
      toast.error('Please select at least one table to train on');
      return;
    }
    trainModelMutation.mutate(selectedTables);
  };

  const getStatusIcon = () => {
    switch (trainingStatus) {
      case 'training':
        return <div className="loading-spinner"></div>;
      case 'completed':
        return <CheckIcon className="h-6 w-6 text-green-500" />;
      case 'error':
        return <XMarkIcon className="h-6 w-6 text-red-500" />;
      default:
        return <AcademicCapIcon className="h-6 w-6 text-gray-400" />;
    }
  };

  const getStatusText = () => {
    switch (trainingStatus) {
      case 'training':
        return 'Training in progress...';
      case 'completed':
        return 'Training completed successfully';
      case 'error':
        return 'Training failed';
      default:
        return 'Ready to train';
    }
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Model Training</h1>
        <p className="text-gray-600">
          Train the LLM on your database tables to improve query accuracy
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Table Selection */}
        <div className="card">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-lg font-semibold text-gray-900">Select Tables</h2>
            <div className="space-x-2">
              <button
                onClick={handleSelectAll}
                className="text-sm text-blue-600 hover:text-blue-700"
              >
                Select All
              </button>
              <button
                onClick={handleDeselectAll}
                className="text-sm text-gray-600 hover:text-gray-700"
              >
                Deselect All
              </button>
            </div>
          </div>

          {tablesData?.tables ? (
            <div className="space-y-2 max-h-96 overflow-y-auto">
              {tablesData.tables.map((table) => (
                <label
                  key={table}
                  className="flex items-center space-x-3 p-3 rounded-lg border hover:bg-gray-50 cursor-pointer"
                >
                  <input
                    type="checkbox"
                    checked={selectedTables.includes(table)}
                    onChange={() => handleTableToggle(table)}
                    className="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded"
                  />
                  <span className="text-sm font-medium text-gray-900">{table}</span>
                </label>
              ))}
            </div>
          ) : (
            <p className="text-gray-500">Loading tables...</p>
          )}

          <div className="mt-4 pt-4 border-t border-gray-200">
            <p className="text-sm text-gray-600">
              Selected: {selectedTables.length} table{selectedTables.length !== 1 ? 's' : ''}
            </p>
          </div>
        </div>

        {/* Training Status */}
        <div className="card">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">Training Status</h2>
          
          <div className="space-y-4">
            <div className="flex items-center space-x-3">
              {getStatusIcon()}
              <span className="text-sm font-medium text-gray-900">{getStatusText()}</span>
            </div>

            {selectedTables.length > 0 && (
              <div className="bg-blue-50 p-4 rounded-lg">
                <h3 className="text-sm font-medium text-blue-900 mb-2">Training Configuration</h3>
                <ul className="text-sm text-blue-800 space-y-1">
                  <li>• Tables to train: {selectedTables.length}</li>
                  <li>• Model will learn schema and sample data</li>
                  <li>• Training improves query accuracy</li>
                </ul>
              </div>
            )}

            <button
              onClick={handleStartTraining}
              disabled={selectedTables.length === 0 || trainingStatus === 'training'}
              className="w-full btn-primary flex items-center justify-center disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {trainingStatus === 'training' ? (
                <>
                  <div className="loading-spinner mr-2"></div>
                  Training...
                </>
              ) : (
                <>
                  <PlayIcon className="h-5 w-5 mr-2" />
                  Start Training
                </>
              )}
            </button>
          </div>
        </div>
      </div>

      {/* Training Information */}
      <div className="card">
        <h2 className="text-lg font-semibold text-gray-900 mb-4">About Model Training</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div>
            <h3 className="text-sm font-medium text-gray-900 mb-2">What happens during training?</h3>
            <ul className="text-sm text-gray-600 space-y-1">
              <li>• Analyzes table schemas and relationships</li>
              <li>• Learns from sample data patterns</li>
              <li>• Improves SQL query generation accuracy</li>
              <li>• Adapts to your specific database structure</li>
            </ul>
          </div>
          <div>
            <h3 className="text-sm font-medium text-gray-900 mb-2">Best practices</h3>
            <ul className="text-sm text-gray-600 space-y-1">
              <li>• Select tables you frequently query</li>
              <li>• Include related tables for better joins</li>
              <li>• Train after schema changes</li>
              <li>• Retrain periodically for optimal performance</li>
            </ul>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Training; 