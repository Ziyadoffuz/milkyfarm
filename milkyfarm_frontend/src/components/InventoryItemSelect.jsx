import { useEffect, useState } from 'react';
import { FormControl, InputLabel, Select, MenuItem } from '@mui/material';
import api from '../api';

const asArray = (x) => (Array.isArray(x) ? x : (x?.results || x?.items || x?.data || []));

export default function InventoryItemSelect({
  label = "Mahsulot (ombor)", value, onChange, name = "item_id", showStock = true
}) {
  const [items, setItems] = useState([]);

  useEffect(() => {
    let alive = true;
    api.get('inventory-items/').then(r => { if (alive) setItems(asArray(r.data)); });
    return () => { alive = false; };
  }, []);

  return (
    <FormControl fullWidth variant="standard" sx={{ my: 1 }}>
      <InputLabel>{label}</InputLabel>
      <Select name={name} value={value ?? ''} onChange={onChange} label={label}>
        {(items || []).map(it => (
          <MenuItem key={it.id} value={it.id}>
            {it.name}{showStock ? ` (qoldiq: ${it.stock} ${it.unit || ''})` : ''}
          </MenuItem>
        ))}
      </Select>
    </FormControl>
  );
}
