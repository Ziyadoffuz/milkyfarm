import { useEffect, useState } from 'react';
import { fetchList } from '../api/list';

export function useList(url, params) {
  const [items, setItems] = useState([]);
  const [loading, setLoad] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    let on = true;
    setLoad(true);
    fetchList(url, params)
      .then((arr) => on && setItems(arr))
      .catch((e) => on && setError(e))
      .finally(() => on && setLoad(false));
    return () => { on = false; };
  }, [url, JSON.stringify(params || {})]);

  return { items, loading, error, reload: () => fetchList(url, params).then(setItems) };
}
