import React from 'react';
import { Link } from 'react-router-dom';
import { useQuery } from 'react-query';
import { queryAPI } from '../services/api';
import {
  ChartBarIcon,
  TableCellsIcon,
  AcademicCapIcon,
  Cog6ToothIcon,
} from '@heroicons/react/24/outline';

const Dashboard = () => {
  const { data: tablesData } = useQuery('tables', queryAPI.getTables, {
    refetchOnWindowFocus: false,
  });

  const stats = [
    {
      name: 'Available Tables',
      value: tablesData?.tables?.length || 0,
      icon: TableCellsIcon,
      color: 'bg-blue-500',
    },
    {
      name: 'Model Status',
      value: 'Active',
      icon: AcademicCapIcon,
      color: 'bg-green-500',
    },
    {
      name: 'Database',
      value: 'AdventureWorks2019',
      icon: ChartBarIcon,
      color: 'bg-purple-500',
    },
  ];

  const quickActions = [
    {
      name: 'Start Querying',
      description: 'Ask questions in natural language',
      href: '/query',
      icon: ChartBarIcon,
      color: 'bg-blue-500',
    },
    {
      name: 'Train Model',
      description: 'Improve model performance',
      href: '/training',
      icon: AcademicCapIcon,
      color: 'bg-green-500',
    },
    {
      name: 'Settings',
      description: 'Configure your preferences',
      href: '/settings',
      icon: Cog6ToothIcon,
      color: 'bg-gray-500',
    },
  ];

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Dashboard</h1>
        <p className="text-gray-600">
          Welcome to your SQL LLM interface. Start querying your database with natural language.
        </p>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {stats.map((stat) => (
          <div key={stat.name} className="card">
            <div className="flex items-center">
              <div className={`flex-shrink-0 p-3 rounded-lg ${stat.color}`}>
                <stat.icon className="h-6 w-6 text-white" />
              </div>
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-500">{stat.name}</p>
                <p className="text-2xl font-semibold text-gray-900">{stat.value}</p>
              </div>
            </div>
          </div>
        ))}
      </div>

      {/* Quick Actions */}
      <div>
        <h2 className="text-lg font-semibold text-gray-900 mb-4">Quick Actions</h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          {quickActions.map((action) => (
            <Link
              key={action.name}
              to={action.href}
              className="card hover:shadow-lg transition-shadow duration-200"
            >
              <div className="flex items-center">
                <div className={`flex-shrink-0 p-3 rounded-lg ${action.color}`}>
                  <action.icon className="h-6 w-6 text-white" />
                </div>
                <div className="ml-4">
                  <p className="text-sm font-medium text-gray-900">{action.name}</p>
                  <p className="text-sm text-gray-500">{action.description}</p>
                </div>
              </div>
            </Link>
          ))}
        </div>
      </div>

      {/* Recent Activity */}
      <div className="card">
        <h2 className="text-lg font-semibold text-gray-900 mb-4">Getting Started</h2>
        <div className="space-y-4">
          <div className="flex items-start space-x-3">
            <div className="flex-shrink-0 w-8 h-8 bg-blue-100 rounded-full flex items-center justify-center">
              <span className="text-blue-600 font-semibold text-sm">1</span>
            </div>
            <div>
              <p className="text-sm font-medium text-gray-900">
                Try your first natural language query
              </p>
              <p className="text-sm text-gray-500">
                Go to the Query Interface and ask questions like "Show me all customers" or "What's the average order value?"
              </p>
            </div>
          </div>
          <div className="flex items-start space-x-3">
            <div className="flex-shrink-0 w-8 h-8 bg-green-100 rounded-full flex items-center justify-center">
              <span className="text-green-600 font-semibold text-sm">2</span>
            </div>
            <div>
              <p className="text-sm font-medium text-gray-900">
                Train the model on your data
              </p>
              <p className="text-sm text-gray-500">
                Visit the Training page to improve the model's understanding of your database schema.
              </p>
            </div>
          </div>
          <div className="flex items-start space-x-3">
            <div className="flex-shrink-0 w-8 h-8 bg-purple-100 rounded-full flex items-center justify-center">
              <span className="text-purple-600 font-semibold text-sm">3</span>
            </div>
            <div>
              <p className="text-sm font-medium text-gray-900">
                Explore your database structure
              </p>
              <p className="text-sm text-gray-500">
                Check the available tables and understand your data structure for better queries.
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Dashboard; 