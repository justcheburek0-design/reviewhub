import { useEffect } from 'react';
import useAuthStore from '../stores/authStore';

export const useAuth = () => {
  const { user, token, isLoading, error, login, register, logout, fetchMe } = useAuthStore();

  useEffect(() => {
    if (token && !user) fetchMe();
  }, [token]);

  return { user, token, isLoading, error, login, register, logout };
};

export default useAuth;
