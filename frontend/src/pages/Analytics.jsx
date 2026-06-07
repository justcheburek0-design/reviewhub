import React, { useState } from 'react';
import { TrendingUp, TrendingDown, BarChart3, PieChart as PieIcon, Download } from 'lucide-react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, LineChart, Line, Legend } from 'recharts';
import Card, { CardHeader, CardTitle, CardContent } from '../components/ui/Card';
import Button from '../components/ui/Button';
import Badge from '../components/ui/Badge';
import Select from '../components/ui/Select';
import Spinner from '../components/ui/Spinner';
import { formatDate } from '../utils/helpers';

const ratingDistribution = [
  { rating: '5★', count: 45, percentage: 45 },
  { rating: '4★', count: 25, percentage: 25 },
  { rating: '3★', count: 15, percentage: 15 },
  { rating: '2★', count: 10, percentage: 10 },
  { rating: '1★', count: 5, percentage: 5 },
];

const sourceData = [
  { source: 'Widget', count: 120 },
  { source: 'Email', count: 45 },
  { source: 'Import', count: 30 },
  { source: 'API', count: 15 },
];

export default function Analytics() {
  const [period, setPeriod] = useState('30d');
  const [isLoading] = useState(false);

  const periodOptions = [
    { value: '7d', label: 'Last 7 days' },
    { value: '30d', label: 'Last 30 days' },
    { value: '90d', label: 'Last 90 days' },
    { value: '1y', label: 'Last year' },
  ];

  const trendData = [
    { date: 'Jan', positive: 40, neutral: 15, negative: 5 },
    { date: 'Feb', positive: 45, neutral: 12, negative: 6 },
    { date: 'Mar', positive: 50, neutral: 18, negative: 4 },
    { date: 'Apr', positive: 55, neutral: 10, negative: 7 },
    { date: 'May', positive: 60, neutral: 15, negative: 5 },
    { date: 'Jun', positive: 65, neutral: 12, negative: 8 },
  ];

  const kpis = [
    { label: 'Average Rating', value: '4.3', change: '+0.2', up: true },
    { label: 'Response Rate', value: '78%', change: '+5%', up: true },
    { label: 'Avg Response Time', value: '4.2h', change: '-1.1h', up: true },
    { label: 'Review Volume', value: '210', change: '+12%', up: true },
  ];

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Analytics</h1>
          <p className="text-gray-500 mt-1">Deep insights into your review performance</p>
        </div>
        <div className="flex items-center gap-3">
          <Select options={periodOptions} value={period} onChange={(e) => setPeriod(e.target.value)} />
          <Button variant="secondary">
            <Download className="w-4 h-4" /> Export
          </Button>
        </div>
      </div>

      <div className="flex items-center gap-2">
        <Badge variant="primary">PRO FEATURE</Badge>
        <span className="text-sm text-gray-500">Detailed analytics are available on premium plans</span>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        {kpis.map((kpi) => (
          <Card key={kpi.label}>
            <p className="text-sm text-gray-500">{kpi.label}</p>
            <p className="text-2xl font-bold text-gray-900 mt-1">{kpi.value}</p>
            <div className="flex items-center gap-1 mt-2">
              {kpi.up ? (
                <TrendingUp className="w-4 h-4 text-green-500" />
              ) : (
                <TrendingDown className="w-4 h-4 text-red-500" />
              )}
              <span className={`text-sm font-medium ${kpi.up ? 'text-green-600' : 'text-red-600'}`}>
                {kpi.change}
              </span>
            </div>
          </Card>
        ))}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <BarChart3 className="w-5 h-5" /> Rating Distribution
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-3">
              {ratingDistribution.map((item) => (
                <div key={item.rating} className="flex items-center gap-3">
                  <span className="text-sm font-medium text-gray-600 w-8">{item.rating}</span>
                  <div className="flex-1 bg-gray-100 rounded-full h-6 overflow-hidden">
                    <div
                      className="h-full bg-gradient-to-r from-indigo-500 to-indigo-400 rounded-full transition-all duration-500 flex items-center justify-end pr-2"
                      style={{ width: `${item.percentage}%` }}
                    >
                      <span className="text-xs text-white font-medium">{item.count}</span>
                    </div>
                  </div>
                  <span className="text-sm text-gray-500 w-10 text-right">{item.percentage}%</span>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <PieIcon className="w-5 h-5" /> Review Sources
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="h-56">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={sourceData}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
                  <XAxis dataKey="source" tick={{ fontSize: 12 }} />
                  <YAxis tick={{ fontSize: 12 }} />
                  <Tooltip />
                  <Bar dataKey="count" fill="#6366f1" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </CardContent>
        </Card>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Sentiment Trends</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={trendData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
                <XAxis dataKey="date" tick={{ fontSize: 12 }} />
                <YAxis tick={{ fontSize: 12 }} />
                <Tooltip />
                <Legend />
                <Line type="monotone" dataKey="positive" stroke="#10b981" strokeWidth={2} dot={{ r: 4 }} />
                <Line type="monotone" dataKey="neutral" stroke="#f59e0b" strokeWidth={2} dot={{ r: 4 }} />
                <Line type="monotone" dataKey="negative" stroke="#ef4444" strokeWidth={2} dot={{ r: 4 }} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
