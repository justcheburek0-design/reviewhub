import { useEffect } from 'react';
import useDashboardStore from '../stores/dashboardStore';

export const useDashboard = (period = '30d') => {
  const store = useDashboardStore();

  useEffect(() => {
    store.fetchAll(period);
  }, [period]);

  return store;
};

export default useDashboard;
