import { useState, useEffect, useCallback } from 'react';
import { fetchMarkets } from '../lib/api';

export function useMarkets() {
  const [markets, setMarkets] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const load = useCallback(async () => {
    setLoading(true);
    try {
      const res = await fetchMarkets();
      setMarkets(res.data || []);
    } catch (err) {
      setError(err.message || 'Failed to load markets');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    load();
    const timer = setInterval(load, 300000); // refresh every 5 min
    return () => clearInterval(timer);
  }, [load]);

  return { markets, loading, error, refetch: load };
}
