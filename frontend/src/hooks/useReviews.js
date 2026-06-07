import { useEffect, useCallback } from 'react';
import useReviewStore from '../stores/reviewStore';

export const useReviews = () => {
  const store = useReviewStore();

  useEffect(() => {
    store.fetchReviews();
  }, [store.page, store.filters, store.sortBy, store.sortOrder]);

  const refresh = useCallback(() => store.fetchReviews(), []);

  return { ...store, refresh };
};

export default useReviews;
