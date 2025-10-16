import { useEffect, useState } from 'react';
import { fetchDetail } from '../api/list';

export function useDetail(url, id) {
  const [item, setItem] = useState(null);
  const [loading, setLoad] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    if (!id) return;
    let on = true;
    setLoad(true);
    fetchDetail(url, id)
      .then((obj) => on && setItem(obj))
      .catch((e) => on && setError(e))
      .finally(() => on && setLoad(false));
    return () => { on = false; };
  }, [url, id]);

  return { item, loading, error };
}
