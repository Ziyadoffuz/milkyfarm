import React, { useEffect, useMemo, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import api from '../../api';
import toArray from '../../utils/toArray';
import {
  Container, Paper, Typography, Box, TextField, Button,
  FormControl, InputLabel, Select, MenuItem, Alert, CircularProgress, Grid
} from '@mui/material';
import KontragentSelect from '../../components/KontragentSelect';
import EmployeeSelect from '../../components/EmployeeSelect';

export default function XarajatCreatePage() {
  const navigate = useNavigate();
  const [kassalar, setKassalar] = useState([]);
  const [hisoblar, setHisoblar] = useState([]);
  const [allKontragents, setAllKontragents] = useState([]);

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [saving, setSaving] = useState(false);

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
    (async () => {
      try {
        setLoading(true);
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
        setAllKontragents(kontrs);

        setForm(prev => ({
          ...prev,
          from_kassa_id: prev.from_kassa_id || (kassas[0]?.id || ''),
          hisob_id: prev.hisob_id || (hisobs[0]?.id || '')
        }));
      } catch (e) {
        setError("Sahifa uchun kerakli ma'lumotlarni yuklab bo'lmadi.");
      } finally {
        setLoading(false);
      }
    })();
  }, []);

  const onChange = (e) => {
    const { name, value } = e.target;
    const numeric = ['hisob_id','from_kassa_id','employee_id','kontragent_id'].includes(name) ? Number(value) : value;
    setForm(prev => ({ ...prev, [name]: numeric }));
  };

  const selectedHisob = useMemo(
    () => hisoblar.find(h => h.id === form.hisob_id),
    [form.hisob_id, hisoblar]
  );
  const isSalaryPayment = (selectedHisob?.special_type || '').toLowerCase() === 'oylik';

  const filteredKontragents = useMemo(() => {
    if (isSalaryPayment) return (allKontragents || []).filter(k => (k.kontragent_type || '') === 'xodim');
    return (allKontragents || []).filter(k => (k.kontragent_type || '') !== 'xodim');
  }, [isSalaryPayment, allKontragents]);

  const handleSubmit = async () => {
    setError(null);
    if (!form.hisob_id || !form.from_kassa_id || !form.summa || Number(form.summa) <= 0) {
      return setError("Sana, Hisob, Kassa va to'g'ri Summa kiritilishi shart.");
    }

    try {
      setSaving(true);
      if (isSalaryPayment) {
        if (!form.employee_id) return setError("Oylik to'lash uchun xodimni tanlang.");
        await api.post('employees/pay-salary/v1/', {
          sana: form.sana,
          employee_id: Number(form.employee_id),
          from_kassa_id: Number(form.from_kassa_id),
          hisob_id: Number(form.hisob_id),
          summa: parseFloat(form.summa),
          description: form.description || ''
        });
      } else {
        const payload = {
          sana: form.sana,
          hisob_id: Number(form.hisob_id),
          from_kassa_id: Number(form.from_kassa_id),
          to_kassa_id: null,
          summa: parseFloat(form.summa),
          description: form.description || '',
          kontragent_id: form.kontragent_id || null,
          animal: null,
          tegishli_qarz: null
        };
        await api.post('tranzaksiyalar/', payload);
      }
      navigate('/moliya/tranzaksiyalar');
    } catch (err) {
      const data = err.response?.data;
      setError(typeof data === 'string' ? data : (data ? JSON.stringify(data) : "Saqlashda xatolik."));
    } finally {
      setSaving(false);
    }
  };

  if (loading) {
    return (
      <Container sx={{ mt: 4, textAlign: 'center' }}>
        <CircularProgress />
        <Typography>Ma'lumotlar yuklanmoqda...</Typography>
      </Container>
    );
  }

  return (
    <Container sx={{ mt: 4, mb: 4 }}>
      <Paper sx={{ p: { xs: 2, md: 3 } }}>
        <Typography variant="h5" gutterBottom>Xarajat qo‘shish</Typography>
        {error && <Alert severity="error" sx={{ mb: 2 }}>{error}</Alert>}

        <Grid container spacing={2}>
          <Grid item xs={12} md={6}>
            <TextField fullWidth label="Sana" type="date" name="sana" value={form.sana} onChange={onChange} InputLabelProps={{ shrink: true }} />
          </Grid>
          <Grid item xs={12} md={6}>
            <FormControl fullWidth>
              <InputLabel>Hisob (xarajat)</InputLabel>
              <Select name="hisob_id" value={form.hisob_id} onChange={onChange}>
                {(hisoblar || []).map(h => (
                  <MenuItem key={h.id} value={h.id}>
                    {h.name}{(h.special_type || '').toLowerCase()==='oylik' ? ' — (Oylik)' : ''}
                  </MenuItem>
                ))}
              </Select>
            </FormControl>
          </Grid>

          {isSalaryPayment ? (
            <Grid item xs={12} md={6}>
              <EmployeeSelect
                label="Xodim"
                name="employee_id"
                value={form.employee_id}
                onChange={onChange}
                required
              />
            </Grid>
          ) : (
            <Grid item xs={12} md={6}>
              <KontragentSelect
                label="Kontragent (ixtiyoriy)"
                name="kontragent_id"
                value={form.kontragent_id}
                onChange={onChange}
                kontragentList={filteredKontragents}
                required={false}
                allowEmpty
              />
            </Grid>
          )}

          <Grid item xs={12} md={6}>
            <FormControl fullWidth>
              <InputLabel>Qaysi kassadan (chiqim)</InputLabel>
              <Select name="from_kassa_id" value={form.from_kassa_id} onChange={onChange}>
                {(kassalar || []).map(k => <MenuItem key={k.id} value={k.id}>{k.name}</MenuItem>)}
              </Select>
            </FormControl>
          </Grid>
          <Grid item xs={12} md={6}>
            <TextField fullWidth label="Summa (so‘m)" name="summa" type="number" value={form.summa} onChange={onChange} />
          </Grid>
          <Grid item xs={12}>
            <TextField fullWidth label="Tavsif / Izoh" name="description" value={form.description} onChange={onChange} />
          </Grid>
        </Grid>

        <Box sx={{ mt: 3, display: 'flex', gap: 2 }}>
          <Button variant="outlined" onClick={() => navigate(-1)} disabled={saving}>Ortga</Button>
          <Button variant="contained" onClick={handleSubmit} disabled={saving}>
            {saving ? <CircularProgress size={24} /> : "Saqlash"}
          </Button>
        </Box>
      </Paper>
    </Container>
  );
}
