import React from 'react';
import { FormControl, InputLabel, Select, MenuItem } from '@mui/material';

// Komponent endi 'kontragentList' prop'i orqali tashqaridan ma'lumot oladi
export default function KontragentSelect({
  label = "Kontragent",
  value,
  onChange,
  name = "kontragent_id",
  kontragentList = [], // YANGI: Ma'lumotlar ro'yxati
  allowEmpty = true,
  required = false
}) {
  return (
    <FormControl fullWidth variant="standard" sx={{ my: 1 }}>
      <InputLabel required={required}>{label}</InputLabel>
      <Select name={name} value={value ?? ''} onChange={onChange} label={label}>
        {allowEmpty && <MenuItem value=""><em>Yo‘q / Umumiy</em></MenuItem>}
        {(kontragentList || []).map(it => (
          <MenuItem key={it.id} value={it.id}>{it.name}</MenuItem>
        ))}
      </Select>
    </FormControl>
  );
}