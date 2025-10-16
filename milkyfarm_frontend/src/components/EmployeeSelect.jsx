import React, { useEffect, useState } from 'react';
import api from '../api';
import toArray from '../utils/toArray';
import { FormControl, InputLabel, Select, MenuItem } from '@mui/material';

export default function EmployeeSelect({ label="Xodim", name="employee_id", value, onChange, required=false }) {
  const [list, setList] = useState([]);

  useEffect(() => {
    (async () => {
      try {
        const r = await api.get('employees/');
        setList(toArray(r.data));
      } catch {
        setList([]);
      }
    })();
  }, []);

  return (
    <FormControl fullWidth>
      <InputLabel>{label}{required ? ' *' : ''}</InputLabel>
      <Select name={name} value={value || ''} label={label} onChange={onChange} required={required}>
        {list.map(e => (
          <MenuItem key={e.id} value={e.id}>{e.full_name}</MenuItem>
        ))}
      </Select>
    </FormControl>
  );
}
