import { create } from 'zustand';
import api from '../services/api';

const useReviewStore = create((set, get) => ({
  reviews: [],
  total: 0,
  page: 1,
  pageSize: 20,
  isLoading: false,
  error: null,
  filters: {
    rating: null,
    status: null,
    sentiment: null,
    source: null,
    dateFrom: null,
    dateTo: null,
    search: '',
  },
  sortBy: 'created_at',
  sortOrder: 'desc',

  setFilters: (filters) => set({ filters: { ...get().filters, ...filters }, page: 1 }),
  setSort: (sortBy, sortOrder) => set({ sortBy, sortOrder }),
  setPage: (page) => set({ page }),

  fetchReviews: async () => {
    set({ isLoading: true });
    try {
      const { filters, sortBy, sortOrder, page, pageSize } = get();
      const params = new URLSearchParams();
      params.append('page', page);
      params.append('page_size', pageSize);
      params.append('sort_by', sortBy);
      params.append('sort_order', sortOrder);
      Object.entries(filters).forEach(([k, v]) => {
        if (v !== null && v !== '') params.append(k, v);
      });
      const res = await api.get(`/reviews?${params}`);
      set({ reviews: res.data.items, total: res.data.total, isLoading: false });
    } catch (err) {
      set({ error: 'Failed to load reviews', isLoading: false });
    }
  },

  fetchReview: async (id) => {
    try {
      const res = await api.get(`/reviews/${id}`);
      return res.data;
    } catch {
      return null;
    }
  },

  createReview: async (data) => {
    try {
      const res = await api.post('/reviews', data);
      await get().fetchReviews();
      return { success: true, data: res.data };
    } catch (err) {
      return { success: false, error: err.response?.data?.detail || 'Failed' };
    }
  },

  updateReview: async (id, data) => {
    try {
      const res = await api.patch(`/reviews/${id}`, data);
      await get().fetchReviews();
      return { success: true, data: res.data };
    } catch (err) {
      return { success: false, error: err.response?.data?.detail || 'Failed' };
    }
  },

  deleteReview: async (id) => {
    try {
      await api.delete(`/reviews/${id}`);
      await get().fetchReviews();
      return { success: true };
    } catch {
      return { success: false };
    }
  },

  bulkImport: async (file) => {
    const formData = new FormData();
    formData.append('file', file);
    try {
      const res = await api.post('/reviews/bulk-import', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      });
      await get().fetchReviews();
      return { success: true, data: res.data };
    } catch (err) {
      return { success: false, error: err.response?.data?.detail || 'Import failed' };
    }
  },

  exportReviews: async (format) => {
    try {
      const res = await api.post('/export/reviews', { format }, { responseType: 'blob' });
      const url = window.URL.createObjectURL(new Blob([res.data]));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', `reviews.${format}`);
      document.body.appendChild(link);
      link.click();
      link.remove();
      return { success: true };
    } catch {
      return { success: false };
    }
  },

  replyToReview: async (reviewId, content) => {
    try {
      await api.post(`/reviews/${reviewId}/reply`, { content });
      await get().fetchReviews();
      return { success: true };
    } catch (err) {
      return { success: false, error: err.response?.data?.detail || 'Failed' };
    }
  },
}));

export default useReviewStore;
