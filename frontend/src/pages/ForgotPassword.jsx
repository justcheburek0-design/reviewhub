import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { Star, Mail, ArrowLeft, CheckCircle } from 'lucide-react';
import Button from '../components/ui/Button';
import useAuthStore from '../stores/authStore';

export default function ForgotPassword() {
  const [email, setEmail] = useState('');
  const [sent, setSent] = useState(false);
  const [error, setError] = useState('');
  const { forgotPassword, isLoading } = useAuthStore();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    const result = await forgotPassword(email);
    if (result.success) setSent(true);
    else setError(result.error);
  };

  return (
    <div className="w-full max-w-md">
      <div className="flex items-center gap-2 mb-8">
        <div className="w-10 h-10 bg-indigo-600 rounded-xl flex items-center justify-center">
          <Star className="w-6 h-6 text-white" />
        </div>
        <span className="text-2xl font-bold text-gray-900">ReviewHub</span>
      </div>
      {sent ? (
        <div className="text-center">
          <CheckCircle className="w-16 h-16 text-green-500 mx-auto mb-4" />
          <h1 className="text-2xl font-bold text-gray-900 mb-2">Check your email</h1>
          <p className="text-gray-500 mb-6">We've sent a password reset link to {email}</p>
          <Link to="/login" className="btn-primary inline-flex items-center gap-2">
            <ArrowLeft className="w-4 h-4" /> Back to login
          </Link>
        </div>
      ) : (
        <>
          <h1 className="text-2xl font-bold text-gray-900 mb-2">Reset your password</h1>
          <p className="text-gray-500 mb-8">Enter your email and we'll send you a reset link</p>
          {error && <p className="text-sm text-red-600 mb-4">{error}</p>}
          <form onSubmit={handleSubmit} className="space-y-4">
            <div className="space-y-1.5">
              <label className="block text-sm font-medium text-gray-700">Email</label>
              <div className="relative">
                <Mail className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
                <input type="email" value={email} onChange={(e) => setEmail(e.target.value)}
                  placeholder="you@company.com" required
                  className="w-full pl-10 pr-4 py-2 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 outline-none" />
              </div>
            </div>
            <Button type="submit" className="w-full" isLoading={isLoading}>Send Reset Link</Button>
          </form>
          <Link to="/login" className="flex items-center gap-2 text-sm text-indigo-600 hover:text-indigo-700 mt-6 justify-center">
            <ArrowLeft className="w-4 h-4" /> Back to login
          </Link>
        </>
      )}
    </div>
  );
}
