import { create } from 'zustand';
import api from '../services/api';

const useDashboardStore = create((set) => ({
  stats: null,
  trends: [],
  sentimentBreakdown: [],
  sourceBreakdown: [],
  isLoading: false,

  fetchStats: async () => {
    set({ isLoading: true });
    try {
      const res = await api.get('/dashboard/stats');
      set({ stats: res.data, isLoading: false });
    } catch {
      set({ isLoading: false });
    }
  },

  fetchTrends: async (period = '30d') => {
    try {
      const res = await api.get(`/dashboard/trends?period=${period}`);
      set({ trends: res.data });
    } catch { /* noop */ }
  },

  fetchSentimentBreakdown: async () => {
    try {
      const res = await api.get('/dashboard/sentiment-breakdown');
      set({ sentimentBreakdown: res.data });
    } catch { /* noop */ }
  },

  fetchSourceBreakdown: async () => {
    try {
      const res = await api.get('/dashboard/source-breakdown');
      set({ sourceBreakdown: res.data });
    } catch { /* noop */ }
  },

  fetchAll: async (period = '30d') => {
    set({ isLoading: true });
    try {
      const [stats, trends, sentiment, source] = await Promise.all([
        api.get('/dashboard/stats'),
        api.get(`/dashboard/trends?period=${period}`),
        api.get('/dashboard/sentiment-breakdown'),
        api.get('/dashboard/source-breakdown'),
      ]);
      set({
        stats: stats.data,
        trends: trends.data,
        sentimentBreakdown: sentiment.data,
        sourceBreakdown: source.data,
        isLoading: false,
      });
    } catch {
      set({ isLoading: false });
    }
  },
}));

export default useDashboardStore;
