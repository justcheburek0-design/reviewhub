import api from './api';

const billingService = {
  getPlans: () => api.get('/billing/plans'),
  getCurrentSubscription: () => api.get('/billing/subscription'),
  createCheckout: (planId) => api.post('/billing/checkout', { plan_id: planId }),
  getPortalUrl: () => api.get('/billing/portal'),
  getInvoices: () => api.get('/billing/invoices'),
};

export default billingService;
