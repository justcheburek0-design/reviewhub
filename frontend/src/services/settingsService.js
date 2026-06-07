import api from './api';

const settingsService = {
  getOrganization: () => api.get('/settings/organization'),
  updateOrganization: (data) => api.patch('/settings/organization', data),
  getMembers: () => api.get('/settings/members'),
  inviteMember: (data) => api.post('/settings/members/invite', data),
  removeMember: (id) => api.delete(`/settings/members/${id}`),
  updateMemberRole: (id, role) => api.patch(`/settings/members/${id}`, { role }),
};

export default settingsService;
