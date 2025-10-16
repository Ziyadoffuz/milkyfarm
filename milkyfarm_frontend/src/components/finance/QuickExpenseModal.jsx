import React, { useEffect, useMemo, useState } from 'react';
import api from '../../api';
import toArray from '../../utils/toArray';
import {
  Dialog, DialogTitle, DialogContent, DialogActions,
  Button, TextField, FormControl, InputLabel, Select, MenuItem, Alert, Grid
} from '@mui/material';
import EmployeeSelect from '../EmployeeSelect';
import KontragentSelect from '../KontragentSelect';

export default function QuickExpenseModal({ open, onClose }) {
  const [kassalar, setKassalar] = useState([]);
  const [hisoblar, setHisoblar] = useState([]);
  const [kontragents, setKontragents] = useState([]);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState(null);

  const [form, setForm] = useState({
    sana: new Date().toISOString().split('T')[0],
    hisob_id: '',
    from_kassa_id: '',
    kontragent_id: '',
    employee_id: '',
    summa: '',
    description: ''
  });

  useEffect(() => {
    if (!open) return;
    (async () => {
      try {
        setError(null);
        const [kassaRes, hisobRes, kontrRes] = await Promise.all([
          api.get('kassalar/'),
          api.get('hisoblar/'),
          api.get('kontragentlar/')
        ]);
        const kassas = toArray(kassaRes.data);
        const hisobs = toArray(hisobRes.data).filter(h => (h.hisob_type || '').toLowerCase() === 'xarajat');
        const kontrs = toArray(kontrRes.data);

        setKassalar(kassas);
        setHisoblar(hisobs);
        setKontragents(kontrs);

        setForm(prev => ({
          ...prev,
          from_kassa_id: prev.from_kassa_id || (kassas[0]?.id || ''),
          hisob_id: prev.hisob_id || (hisobs[0]?.id || '')
        }));
      } catch { setError("Ma'lumotlarni yuklab bo'lmadi."); }
    })();
  }, [open]);

  const selectedHisob = useMemo(
    () => hisoblar.find(h => h.id === form.hisob_id),
    [form.hisob_id, hisoblar]
  );
  const isSalaryPayment = (selectedHisob?.special_type || '').toLowerCase() === 'oylik';

  const onChange = (e) => {
    const { name, value } = e.target;
    const numeric = ['hisob_id','from_kassa_id','employee_id','kontragent_id'].includes(name) ? Number(value) : value;
    setForm(prev => ({ ...prev, [name]: numeric }));
  };

  const submit = async () => {
    setError(null);
    if (!form.hisob_id || !form.from_kassa_id) return setError("Hisob va kassa tanlang.");
    const amount = parseFloat(form.summa);
    if (!amount || amount <= 0) return setError("To‘g‘ri summa kiriting.");

    try {
      setSaving(true);
      if (isSalaryPayment) {
        if (!form.employee_id) return setError("Oylik uchun xodimni tanlang.");
        await api.post('employees/pay-salary/v1/', {
          sana: form.sana,
          employee_id: Number(form.employee_id),
          from_kassa_id: Number(form.from_kassa_id),
          hisob_id: Number(form.hisob_id),
          summa: amount,
          description: form.description || ''
        });
      } else {
        await api.post('tranzaksiyalar/', {
          sana: form.sana,
          hisob_id: Number(form.hisob_id),
          from_kassa_id: Number(form.from_kassa_id),
          to_kassa_id: null,
          summa: amount,
          description: form.description || '',
          kontragent_id: form.kontragent_id || null,
          animal: null,
          tegishli_qarz: null
        });
      }
      onClose(true);
    } catch (err) {
      const data = err.response?.data;
      setError(typeof data === 'string' ? data : (data ? JSON.stringify(data) : "Saqlashda xatolik."));
    } finally { setSaving(false); }
  };

  return (
    <Dialog open={open} onClose={() => onClose(false)} fullWidth maxWidth="sm">
      <DialogTitle>Tez xarajat qo‘shish</DialogTitle>
      <DialogContent>
        {error && <Alert severity="error" sx={{ mb: 2, whiteSpace: 'pre-wrap' }}>{error}</Alert>}
        <Grid container spacing={2} sx={{ mt: 0 }}>
          <Grid item xs={12} md={6}>
            <TextField fullWidth label="Sana" type="date" name="sana" value={form.sana} onChange={onChange} InputLabelProps={{ shrink: true }} />
          </Grid>
          <Grid item xs={12} md={6}>
            <FormControl fullWidth>
              <InputLabel>Hisob (xarajat)</InputLabel>
              <Select name="hisob_id" value={form.hisob_id} label="Hisob (xarajat)" onChange={onChange}>
                {(hisoblar || []).map(h => (
                  <MenuItem key={h.id} value={h.id}>
                    {h.name}{(h.special_type || '').toLowerCase()==='oylik' ? ' — (Oylik)' : ''}
                  </MenuItem>
                ))}
              </Select>
            </FormControl>
          </Grid>

          {isSalaryPayment ? (
            <Grid item xs={12}>
              <EmployeeSelect name="employee_id" value={form.employee_id} onChange={onChange} required />
            </Grid>
          ) : (
            <Grid item xs={12}>
              <KontragentSelect
                name="kontragent_id"
                value={form.kontragent_id}
                onChange={onChange}
                kontragentList={(kontragents || []).filter(k => (k.kontragent_type || '') !== 'xodim')}
                allowEmpty
              />
            </Grid>
          )}

          <Grid item xs={12} md={6}>
            <FormControl fullWidth>
              <InputLabel>Kassa (chiqim)</InputLabel>
              <Select name="from_kassa_id" value={form.from_kassa_id} label="Kassa (chiqim)" onChange={onChange}>
                {(kassalar || []).map(k => <MenuItem key={k.id} value={k.id}>{k.name}</MenuItem>)}
              </Select>
            </FormControl>
          </Grid>
          <Grid item xs={12} md={6}>
            <TextField fullWidth label="Summa (so‘m)" type="number" name="summa" value={form.summa} onChange={onChange} />
          </Grid>
          <Grid item xs={12}>
            <TextField fullWidth label="Izoh" name="description" value={form.description} onChange={onChange} />
          </Grid>
        </Grid>
      </DialogContent>
      <DialogActions>
        <Button onClick={() => onClose(false)}>Bekor</Button>
        <Button onClick={submit} disabled={saving}>{saving ? 'Saqlanmoqda…' : 'Saqlash'}</Button>
      </DialogActions>
    </Dialog>
  );
}
