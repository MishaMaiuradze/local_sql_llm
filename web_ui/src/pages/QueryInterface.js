import React, { useState, useEffect } from 'react';
import { useQuery, useMutation } from 'react-query';
import { queryAPI } from '../services/api';
import toast from 'react-hot-toast';
import {
  PaperAirplaneIcon,
  CodeBracketIcon,
  TableCellsIcon,
  DocumentTextIcon,
} from '@heroicons/react/24/outline';

const QueryInterface = () => {
  const [query, setQuery] = useState('');
  const [queryHistory, setQueryHistory] = useState([]);
  const [selectedQuery, setSelectedQuery] = useState(null);

  // Get available tables
  const { data: tablesData } = useQuery('tables', queryAPI.getTables, {
    refetchOnWindowFocus: false,
  });

  // Submit query mutation
  const submitQueryMutation = useMutation(queryAPI.submitQuery, {
    onSuccess: (data) => {
      const newQuery = {
        id: Date.now(),
        timestamp: new Date().toISOString(),
        naturalQuery: query,
        sqlQuery: data.sql_query,
        result: data.result,
        explanation: data.explanation,
      };
      setQueryHistory([newQuery, ...queryHistory]);
      setQuery('');
      toast.success('Query processed successfully!');
    },
    onError: (error) => {
      toast.error(error.response?.data?.detail || 'Failed to process query');
    },
  });

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!query.trim()) {
      toast.error('Please enter a query');
      return;
    }
    submitQueryMutation.mutate(query);
  };

  const handleQueryClick = (queryItem) => {
    setSelectedQuery(queryItem);
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Query Interface</h1>
        <p className="text-gray-600">
          Ask questions in natural language and get SQL queries with results
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Query Input */}
        <div className="lg:col-span-2 space-y-6">
          {/* Query Form */}
          <div className="card">
            <h2 className="text-lg font-semibold text-gray-900 mb-4">
              Natural Language Query
            </h2>
            <form onSubmit={handleSubmit} className="space-y-4">
              <div>
                <label htmlFor="query" className="block text-sm font-medium text-gray-700 mb-2">
                  Ask your question
                </label>
                <textarea
                  id="query"
                  value={query}
                  onChange={(e) => setQuery(e.target.value)}
                  placeholder="e.g., Show me all customers from California with orders over $1000"
                  className="input-field h-32 resize-none"
                  disabled={submitQueryMutation.isLoading}
                />
              </div>
              <div className="flex justify-end">
                <button
                  type="submit"
                  disabled={submitQueryMutation.isLoading || !query.trim()}
                  className="btn-primary flex items-center"
                >
                  {submitQueryMutation.isLoading ? (
                    <div className="loading-spinner mr-2"></div>
                  ) : (
                    <PaperAirplaneIcon className="h-5 w-5 mr-2" />
                  )}
                  {submitQueryMutation.isLoading ? 'Processing...' : 'Submit Query'}
                </button>
              </div>
            </form>
          </div>

          {/* Available Tables */}
          {tablesData && (
            <div className="card">
              <h2 className="text-lg font-semibold text-gray-900 mb-4 flex items-center">
                <TableCellsIcon className="h-5 w-5 mr-2" />
                Available Tables
              </h2>
              <div className="grid grid-cols-2 md:grid-cols-3 gap-2">
                {tablesData.tables?.map((table) => (
                  <div
                    key={table}
                    className="bg-gray-100 px-3 py-2 rounded-md text-sm font-medium text-gray-700"
                  >
                    {table}
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>

        {/* Query History */}
        <div className="space-y-6">
          <div className="card">
            <h2 className="text-lg font-semibold text-gray-900 mb-4">Query History</h2>
            <div className="space-y-3 max-h-96 overflow-y-auto">
              {queryHistory.length === 0 ? (
                <p className="text-gray-500 text-sm">No queries yet</p>
              ) : (
                queryHistory.map((queryItem) => (
                  <div
                    key={queryItem.id}
                    onClick={() => handleQueryClick(queryItem)}
                    className={`p-3 rounded-lg border cursor-pointer transition-colors ${
                      selectedQuery?.id === queryItem.id
                        ? 'border-blue-500 bg-blue-50'
                        : 'border-gray-200 hover:border-gray-300'
                    }`}
                  >
                    <p className="text-sm font-medium text-gray-900 truncate">
                      {queryItem.naturalQuery}
                    </p>
                    <p className="text-xs text-gray-500 mt-1">
                      {new Date(queryItem.timestamp).toLocaleString()}
                    </p>
                  </div>
                ))
              )}
            </div>
          </div>
        </div>
      </div>

      {/* Results Section */}
      {selectedQuery && (
        <div className="space-y-6">
          {/* SQL Query */}
          <div className="card">
            <h2 className="text-lg font-semibold text-gray-900 mb-4 flex items-center">
              <CodeBracketIcon className="h-5 w-5 mr-2" />
              Generated SQL Query
            </h2>
            <div className="bg-gray-900 text-green-400 p-4 rounded-lg overflow-x-auto">
              <pre className="text-sm">{selectedQuery.sqlQuery}</pre>
            </div>
          </div>

          {/* Results */}
          <div className="card">
            <h2 className="text-lg font-semibold text-gray-900 mb-4 flex items-center">
              <DocumentTextIcon className="h-5 w-5 mr-2" />
              Query Results
            </h2>
            <div className="overflow-x-auto">
              {selectedQuery.result && selectedQuery.result.length > 0 ? (
                <table className="min-w-full divide-y divide-gray-200">
                  <thead className="bg-gray-50">
                    <tr>
                      {Object.keys(selectedQuery.result[0]).map((header) => (
                        <th
                          key={header}
                          className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider"
                        >
                          {header}
                        </th>
                      ))}
                    </tr>
                  </thead>
                  <tbody className="bg-white divide-y divide-gray-200">
                    {selectedQuery.result.map((row, index) => (
                      <tr key={index}>
                        {Object.values(row).map((value, cellIndex) => (
                          <td
                            key={cellIndex}
                            className="px-6 py-4 whitespace-nowrap text-sm text-gray-900"
                          >
                            {String(value)}
                          </td>
                        ))}
                      </tr>
                    ))}
                  </tbody>
                </table>
              ) : (
                <p className="text-gray-500">No results found</p>
              )}
            </div>
          </div>

          {/* Explanation */}
          <div className="card">
            <h2 className="text-lg font-semibold text-gray-900 mb-4">Explanation</h2>
            <p className="text-gray-700">{selectedQuery.explanation}</p>
          </div>
        </div>
      )}
    </div>
  );
};

export default QueryInterface; 