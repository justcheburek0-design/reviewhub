import React from 'react';
import { Outlet, Navigate } from 'react-router-dom';
import { Star } from 'lucide-react';
import useAuthStore from '../../stores/authStore';

export default function AuthLayout() {
  const token = useAuthStore((s) => s.token);

  if (token) return <Navigate to="/" replace />;

  return (
    <div className="min-h-screen bg-gradient-to-br from-indigo-50 via-white to-purple-50 flex">
      <div className="hidden lg:flex lg:w-1/2 bg-indigo-600 items-center justify-center p-12">
        <div className="max-w-md text-white">
          <div className="flex items-center gap-3 mb-8">
            <div className="w-12 h-12 bg-white/20 rounded-xl flex items-center justify-center">
              <Star className="w-7 h-7" />
            </div>
            <span className="text-3xl font-bold">ReviewHub</span>
          </div>
          <h1 className="text-4xl font-bold mb-4">Manage reviews like a pro</h1>
          <p className="text-indigo-200 text-lg">
            Collect, analyze, and showcase customer reviews. Boost your reputation with AI-powered insights.
          </p>
          <div className="mt-8 space-y-4">
            <div className="flex items-center gap-3">
              <div className="w-6 h-6 bg-white/20 rounded-full flex items-center justify-center text-sm">✓</div>
              <span>AI sentiment analysis</span>
            </div>
            <div className="flex items-center gap-3">
              <div className="w-6 h-6 bg-white/20 rounded-full flex items-center justify-center text-sm">✓</div>
              <span>Embeddable review widgets</span>
            </div>
            <div className="flex items-center gap-3">
              <div className="w-6 h-6 bg-white/20 rounded-full flex items-center justify-center text-sm">✓</div>
              <span>CRM & Slack integrations</span>
            </div>
          </div>
        </div>
      </div>
      <div className="flex-1 flex items-center justify-center p-8">
        <Outlet />
      </div>
    </div>
  );
}
