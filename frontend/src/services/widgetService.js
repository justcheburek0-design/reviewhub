import api from './api';

const widgetService = {
  getAll: () => api.get('/widgets'),
  getById: (id) => api.get(`/widgets/${id}`),
  create: (data) => api.post('/widgets', data),
  update: (id, data) => api.patch(`/widgets/${id}`, data),
  delete: (id) => api.delete(`/widgets/${id}`),
  getConfig: (id) => api.get(`/widgets/${id}/config`),
  getEmbedCode: (id) => api.get(`/widgets/${id}/embed`),
};

export default widgetService;
