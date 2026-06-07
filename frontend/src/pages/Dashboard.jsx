import React from 'react';
import { Star, TrendingUp, MessageSquare, Eye, ArrowUpRight, ArrowDownRight } from 'lucide-react';
import { AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts';
import Card, { CardHeader, CardTitle, CardContent } from '../components/ui/Card';
import Badge from '../components/ui/Badge';
import StarRating from '../components/ui/StarRating';
import Spinner from '../components/ui/Spinner';
import useDashboardStore from '../stores/dashboardStore';
import useReviewStore from '../stores/reviewStore';
import { formatDate, calculateAverageRating, calculateNps } from '../utils/helpers';

const COLORS = ['#10b981', '#f59e0b', '#ef4444'];

export default function Dashboard() {
  const { stats, trends, sentimentBreakdown, isLoading } = useDashboardStore();
  const { reviews } = useReviewStore();

  if (isLoading && !stats) return <Spinner size="lg" />;

  const avgRating = calculateAverageRating(reviews);
  const nps = calculateNps(reviews);

  const statCards = [
    { title: 'Total Reviews', value: stats?.total_reviews || 0, change: stats?.reviews_change || 0, icon: MessageSquare, color: 'bg-blue-500' },
    { title: 'Average Rating', value: avgRating, change: stats?.rating_change || 0, icon: Star, color: 'bg-amber-500' },
    { title: 'NPS Score', value: nps, change: stats?.nps_change || 0, icon: TrendingUp, color: 'bg-green-500' },
    { title: 'Page Views', value: stats?.page_views || 0, change: stats?.views_change || 0, icon: Eye, color: 'bg-purple-500' },
  ];

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Dashboard</h1>
        <p className="text-gray-500 mt-1">Overview of your review performance</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        {statCards.map((card) => (
          <Card key={card.title}>
            <div className="flex items-start justify-between">
              <div>
                <p className="text-sm text-gray-500">{card.title}</p>
                <p className="text-2xl font-bold text-gray-900 mt-1">{card.value}</p>
                <div className="flex items-center gap-1 mt-2">
                  {card.change >= 0 ? (
                    <ArrowUpRight className="w-4 h-4 text-green-500" />
                  ) : (
                    <ArrowDownRight className="w-4 h-4 text-red-500" />
                  )}
                  <span className={`text-sm font-medium ${card.change >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                    {Math.abs(card.change)}%
                  </span>
                  <span className="text-sm text-gray-400">vs last period</span>
                </div>
              </div>
              <div className={`w-10 h-10 ${card.color} rounded-lg flex items-center justify-center`}>
                <card.icon className="w-5 h-5 text-white" />
              </div>
            </div>
          </Card>
        ))}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <Card className="lg:col-span-2">
          <CardHeader>
            <CardTitle>Review Trends</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={trends || []}>
                  <defs>
                    <linearGradient id="colorReviews" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="#6366f1" stopOpacity={0.3} />
                      <stop offset="95%" stopColor="#6366f1" stopOpacity={0} />
                    </linearGradient>
                  </defs>
                  <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
                  <XAxis dataKey="date" tick={{ fontSize: 12 }} stroke="#9ca3af" />
                  <YAxis tick={{ fontSize: 12 }} stroke="#9ca3af" />
                  <Tooltip />
                  <Area type="monotone" dataKey="count" stroke="#6366f1" fill="url(#colorReviews)" strokeWidth={2} />
                </AreaChart>
              </ResponsiveContainer>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Sentiment</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="h-48">
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={sentimentBreakdown || [
                      { name: 'Positive', value: 60 },
                      { name: 'Neutral', value: 25 },
                      { name: 'Negative', value: 15 },
                    ]}
                    cx="50%" cy="50%" innerRadius={40} outerRadius={70}
                    dataKey="value" nameKey="name"
                  >
                    {sentimentBreakdown?.map((_, i) => (
                      <Cell key={i} fill={COLORS[i % COLORS.length]} />
                    )) || COLORS.map((c, i) => <Cell key={i} fill={c} />)}
                  </Pie>
                  <Tooltip />
                </PieChart>
              </ResponsiveContainer>
            </div>
            <div className="space-y-2 mt-2">
              {(sentimentBreakdown || [
                { name: 'Positive', value: 60 },
                { name: 'Neutral', value: 25 },
                { name: 'Negative', value: 15 },
              ]).map((item, i) => (
                <div key={item.name} className="flex items-center justify-between text-sm">
                  <div className="flex items-center gap-2">
                    <div className="w-3 h-3 rounded-full" style={{ backgroundColor: COLORS[i] }} />
                    <span className="text-gray-600">{item.name}</span>
                  </div>
                  <span className="font-medium">{item.value}%</span>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Recent Reviews</CardTitle>
        </CardHeader>
        <CardContent>
          {reviews.length === 0 ? (
            <p className="text-gray-500 text-center py-8">No reviews yet. Start collecting!</p>
          ) : (
            <div className="space-y-4">
              {reviews.slice(0, 5).map((review) => (
                <div key={review.id} className="flex items-start gap-4 p-4 rounded-lg hover:bg-gray-50 transition-colors">
                  <div className="w-10 h-10 bg-gray-100 rounded-full flex items-center justify-center flex-shrink-0">
                    <span className="text-sm font-medium text-gray-600">
                      {(review.author_name || 'A').charAt(0).toUpperCase()}
                    </span>
                  </div>
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center gap-2">
                      <span className="font-medium text-gray-900">{review.author_name || 'Anonymous'}</span>
                      <StarRating rating={review.rating} size="sm" />
                    </div>
                    {review.title && <p className="text-sm font-medium text-gray-800 mt-1">{review.title}</p>}
                    <p className="text-sm text-gray-600 mt-1 line-clamp-2">{review.content}</p>
                    <div className="flex items-center gap-3 mt-2">
                      <span className="text-xs text-gray-400">{formatDate(review.created_at)}</span>
                      <Badge variant={
                        review.sentiment === 'positive' ? 'success' :
                        review.sentiment === 'negative' ? 'danger' : 'default'
                      }>
                        {review.sentiment || 'pending'}
                      </Badge>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
