import api from './api';

const reviewService = {
  getAll: (params) => api.get('/reviews', { params }),
  getById: (id) => api.get(`/reviews/${id}`),
  create: (data) => api.post('/reviews', data),
  update: (id, data) => api.patch(`/reviews/${id}`, data),
  delete: (id) => api.delete(`/reviews/${id}`),
  reply: (id, content) => api.post(`/reviews/${id}/reply`, { content }),
  bulkImport: (file) => {
    const formData = new FormData();
    formData.append('file', file);
    return api.post('/reviews/bulk-import', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
  },
  getAnalytics: (params) => api.get('/analytics/reviews', { params }),
  export: (format) => api.post('/export/reviews', { format }, { responseType: 'blob' }),
};

export default reviewService;
