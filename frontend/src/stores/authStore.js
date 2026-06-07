import { create } from 'zustand';
import api from '../services/api';

const useAuthStore = create((set, get) => ({
  user: null,
  organization: null,
  token: localStorage.getItem('token'),
  refreshToken: localStorage.getItem('refreshToken'),
  isLoading: false,
  error: null,

  register: async (data) => {
    set({ isLoading: true, error: null });
    try {
      const res = await api.post('/auth/register', data);
      const { access_token, refresh_token, user } = res.data;
      localStorage.setItem('token', access_token);
      localStorage.setItem('refreshToken', refresh_token);
      set({ user, token: access_token, refreshToken: refresh_token, isLoading: false });
      return { success: true };
    } catch (err) {
      const error = err.response?.data?.detail || 'Registration failed';
      set({ error, isLoading: false });
      return { success: false, error };
    }
  },

  login: async (email, password) => {
    set({ isLoading: true, error: null });
    try {
      const res = await api.post('/auth/login', { email, password });
      const { access_token, refresh_token, user } = res.data;
      localStorage.setItem('token', access_token);
      localStorage.setItem('refreshToken', refresh_token);
      set({ user, token: access_token, refreshToken: refresh_token, isLoading: false });
      return { success: true };
    } catch (err) {
      const error = err.response?.data?.detail || 'Invalid credentials';
      set({ error, isLoading: false });
      return { success: false, error };
    }
  },

  logout: () => {
    localStorage.removeItem('token');
    localStorage.removeItem('refreshToken');
    set({ user: null, token: null, refreshToken: null, organization: null, error: null });
  },

  fetchMe: async () => {
    try {
      const res = await api.get('/auth/me');
      set({ user: res.data, organization: res.data.organization });
    } catch {
      get().logout();
    }
  },

  changePassword: async (currentPassword, newPassword) => {
    try {
      await api.post('/auth/change-password', { current_password: currentPassword, new_password: newPassword });
      return { success: true };
    } catch (err) {
      return { success: false, error: err.response?.data?.detail || 'Failed' };
    }
  },

  forgotPassword: async (email) => {
    try {
      await api.post('/auth/forgot-password', { email });
      return { success: true };
    } catch (err) {
      return { success: false, error: err.response?.data?.detail || 'Failed' };
    }
  },

  resetPassword: async (token, newPassword) => {
    try {
      await api.post('/auth/reset-password', { token, new_password: newPassword });
      return { success: true };
    } catch (err) {
      return { success: false, error: err.response?.data?.detail || 'Failed' };
    }
  },
}));

export default useAuthStore;
