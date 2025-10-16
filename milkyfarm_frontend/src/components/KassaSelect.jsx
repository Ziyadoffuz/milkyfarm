import { useEffect, useState } from 'react';
import { FormControl, InputLabel, Select, MenuItem } from '@mui/material';
import api from '../api';

const asArray = (x) => (Array.isArray(x) ? x : (x?.results || x?.items || x?.data || []));

export default function KassaSelect({ label = "Kassa", value, onChange, name = "kassa_id", required = true }) {
  const [items, setItems] = useState([]);

  useEffect(() => {
    let alive = true;
    api.get('kassalar/').then(r => { if (alive) setItems(asArray(r.data)); });
    return () => { alive = false; };
  }, []);

  return (
    <FormControl fullWidth variant="standard" sx={{ my: 1 }}>
      <InputLabel required={required}>{label}</InputLabel>
      <Select name={name} value={value ?? ''} onChange={onChange} label={label}>
        {(items || []).map(it => (
          <MenuItem key={it.id} value={it.id}>{it.name}</MenuItem>
        ))}
      </Select>
    </FormControl>
  );
}
