import React, { useEffect, useState } from 'react';
import api from '../../api';
import toArray from '../../utils/toArray';
import {
  Dialog, DialogTitle, DialogContent, DialogActions,
  Button, TextField, FormControl, InputLabel, Select, MenuItem, Alert, Box
} from '@mui/material';

export default function EmployeePayModal({ open, onClose, employee }) {
  const [kassalar, setKassalar] = useState([]);
  const [hisoblar, setHisoblar] = useState([]);
  const [error, setError] = useState(null);
  const [saving, setSaving] = useState(false);

  const [form, setForm] = useState({
    sana: new Date().toISOString().split('T')[0],
    from_kassa_id: '',
    hisob_id: '',
    summa: '',
    description: ''
  });

  useEffect(() => {
    if (!open) return;
    (async () => {
      try {
        setError(null);
        const [kassaRes, hisobRes] = await Promise.all([
          api.get('kassalar/'),
          api.get('hisoblar/')
        ]);
        const kassas = toArray(kassaRes.data);
        const hisobs = toArray(hisobRes.data).filter(h => (h.hisob_type || '').toLowerCase() === 'xarajat');

        setKassalar(kassas);
        setHisoblar(hisobs);

        const oylik = hisobs.find(h => (h.special_type || '').toLowerCase() === 'oylik');
        setForm(prev => ({
          ...prev,
          from_kassa_id: prev.from_kassa_id || (kassas[0]?.id || ''),
          hisob_id: prev.hisob_id || (oylik?.id || hisobs[0]?.id || ''),
          description: prev.description || `Oylik to'lov — ${employee?.full_name || ''}`
        }));
      } catch {
        setError("Ma'lumotlarni yuklab bo'lmadi.");
      }
    })();
  }, [open, employee]);

  const onChange = (e) => {
    const { name, value } = e.target;
    const numeric = ['from_kassa_id','hisob_id'].includes(name) ? Number(value) : value;
    setForm(f => ({ ...f, [name]: numeric }));
  };

  const submit = async () => {
    setError(null);
    if (!employee?.id) return setError("Xodim topilmadi.");
    if (!form.from_kassa_id || !form.hisob_id) return setError("Kassa va Hisob tanlang.");
    const amount = parseFloat(form.summa);
    if (!amount || amount <= 0) return setError("To‘g‘ri summa kiriting.");

    try {
      setSaving(true);
      await api.post('employees/pay-salary/v1/', {
        sana: form.sana,
        employee_id: Number(employee.id),
        from_kassa_id: Number(form.from_kassa_id),
        hisob_id: Number(form.hisob_id),
        summa: amount,
        description: form.description || ''
      });
      onClose(true);
    } catch (err) {
      const data = err?.response?.data;
      setError(typeof data === 'string' ? data : (data ? JSON.stringify(data) : "Saqlashda xatolik."));
    } finally {
      setSaving(false);
    }
  };

  return (
    <Dialog open={open} onClose={() => onClose(false)} fullWidth maxWidth="sm">
      <DialogTitle>Oylik to‘lash — {employee?.full_name}</DialogTitle>
      <DialogContent>
        {error && <Alert severity="error" sx={{ mb: 2, whiteSpace: 'pre-wrap' }}>{error}</Alert>}
        <Box sx={{ display: 'grid', gap: 2, mt: 1 }}>
          <TextField
            label="Sana" type="date" name="sana" value={form.sana}
            onChange={onChange} InputLabelProps={{ shrink: true }}
          />
          <FormControl>
            <InputLabel>Kassa (chiqim)</InputLabel>
            <Select name="from_kassa_id" label="Kassa (chiqim)" value={form.from_kassa_id} onChange={onChange}>
              {(kassalar || []).map(k => <MenuItem key={k.id} value={k.id}>{k.name}</MenuItem>)}
            </Select>
          </FormControl>
          <FormControl>
            <InputLabel>Hisob (xarajat)</InputLabel>
            <Select name="hisob_id" label="Hisob (xarajat)" value={form.hisob_id} onChange={onChange}>
              {(hisoblar || []).map(h => (
                <MenuItem key={h.id} value={h.id}>
                  {h.name}{(h.special_type || '').toLowerCase()==='oylik' ? ' — (Oylik)' : ''}
                </MenuItem>
              ))}
            </Select>
          </FormControl>
          <TextField label="Summa (so‘m)" name="summa" type="number" value={form.summa} onChange={onChange} />
          <TextField label="Izoh" name="description" value={form.description} onChange={onChange} />
        </Box>
      </DialogContent>
      <DialogActions>
        <Button onClick={() => onClose(false)}>Bekor</Button>
        <Button onClick={submit} disabled={saving}>{saving ? 'Saqlanmoqda…' : 'To‘lash'}</Button>
      </DialogActions>
    </Dialog>
  );
}
