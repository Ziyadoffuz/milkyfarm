// src/pages/finance/TransferCreatePage.jsx
import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import api from '../../api';
import { toArray } from '../../utils/toArray';
import {
  Container, Paper, Typography, Box, TextField, Button,
  FormControl, InputLabel, Select, MenuItem, Alert, CircularProgress
} from '@mui/material';

export default function TransferCreatePage() {
  const navigate = useNavigate();

  const [kassalar, setKassalar]   = useState([]);   // har doim massiv
  const [hisoblar, setHisoblar]   = useState([]);
  const [error, setError]         = useState(null);
  const [saving, setSaving]       = useState(false);
  const [loading, setLoading]     = useState(true); // ro‘yxatlarni yuklash holati

  const [form, setForm] = useState({
    sana: new Date().toISOString().split('T')[0],
    hisob_id: '',
    from_kassa_id: '',
    to_kassa_id: '',
    summa: '',
    description: ''
  });

  useEffect(() => {
    (async () => {
      try {
        setLoading(true);
        setError(null);
        const [kassaRes, hisobRes] = await Promise.all([
          api.get('kassalar/'),
          api.get('hisoblar/')
        ]);

        const kassaList = toArray(kassaRes.data);
        const hisobList = toArray(hisobRes.data).filter(h => h.hisob_type === 'transfer');

        setKassalar(kassaList);
        setHisoblar(hisobList);
      } catch (e) {
        console.error(e);
        setError("Ma'lumotlarni yuklab bo'lmadi.");
      } finally {
        setLoading(false);
      }
    })();
  }, []);

  const onChange = (e) => setForm(prev => ({ ...prev, [e.target.name]: e.target.value }));

  const submit = async () => {
    setError(null);

    // Front-tekshiruvlar
    if (!form.hisob_id)        return setError("Hisob (transfer kategoriyasi) tanlanmagan.");
    if (!form.from_kassa_id)   return setError("Qaysi kassadan yechiladi — tanlang.");
    if (!form.to_kassa_id)     return setError("Qaysi kassaga o‘tkaziladi — tanlang.");
    if (form.from_kassa_id === form.to_kassa_id) return setError("Bir xil kassalar o‘rtasida transfer bo‘lmaydi.");
    if (!form.summa || Number(form.summa) <= 0)  return setError("To‘g‘ri summa kiriting.");

    const payload = {
      sana: form.sana,
      description: form.description || '',
      summa: parseFloat(form.summa),          // <- number
      hisob_id: Number(form.hisob_id),        // <- number
      from_kassa_id: Number(form.from_kassa_id),
      to_kassa_id: Number(form.to_kassa_id),
      kontragent_id: null
    };

    try {
      setSaving(true);
      await api.post('tranzaksiyalar/', payload);
      navigate('/moliya/tranzaksiyalar');
    } catch (err) {
      console.error(err);
      const data = err.response?.data;
      let msg = "Saqlashda xatolik.";
      if (data && typeof data === 'object') {
        msg = Object.entries(data).map(([k,v]) => `${k}: ${Array.isArray(v)? v.join(', ') : v}`).join('\n');
      } else if (typeof data === 'string') {
        msg = data;
      }
      setError(msg);
    } finally {
      setSaving(false);
    }
  };

  return (
    <Container sx={{ mt: 4, mb: 4 }}>
      <Paper sx={{ p: 3 }}>
        <Typography variant="h5" gutterBottom>Transfer (kassa → kassa)</Typography>

        {error && <Alert severity="error" sx={{ mb: 2, whiteSpace: 'pre-wrap' }}>{error}</Alert>}

        {loading ? (
          <Box sx={{ display: 'flex', justifyContent: 'center', my: 3 }}>
            <CircularProgress />
          </Box>
        ) : (
          <>
            <Box sx={{ display: 'grid', gridTemplateColumns: { md: '1fr 1fr' }, gap: 2 }}>
              <TextField
                label="Sana" type="date" name="sana" value={form.sana}
                onChange={onChange} InputLabelProps={{ shrink: true }}
              />

              <FormControl>
                <InputLabel>Hisob (transfer)</InputLabel>
                <Select
                  label="Hisob (transfer)" name="hisob_id" value={form.hisob_id}
                  onChange={onChange}
                >
                  {hisoblar.map(h => (
                    <MenuItem key={h.id} value={h.id}>{h.name}</MenuItem>
                  ))}
                </Select>
              </FormControl>

              <FormControl>
                <InputLabel>Qaysi kassadan</InputLabel>
                <Select
                  label="Qaysi kassadan" name="from_kassa_id" value={form.from_kassa_id}
                  onChange={onChange}
                >
                  {kassalar.map(k => <MenuItem key={k.id} value={k.id}>{k.name}</MenuItem>)}
                </Select>
              </FormControl>

              <FormControl>
                <InputLabel>Qaysi kassaga</InputLabel>
                <Select
                  label="Qaysi kassaga" name="to_kassa_id" value={form.to_kassa_id}
                  onChange={onChange}
                >
                  {kassalar.map(k => <MenuItem key={k.id} value={k.id}>{k.name}</MenuItem>)}
                </Select>
              </FormControl>

              <TextField
                label="Summa (so‘m)" name="summa" type="number"
                value={form.summa} onChange={onChange}
              />
              <TextField
                label="Tavsif" name="description"
                value={form.description} onChange={onChange}
              />
            </Box>

            <Box sx={{ mt: 3, display: 'flex', gap: 2 }}>
              <Button variant="outlined" onClick={() => navigate(-1)}>Ortga</Button>
              <Button variant="contained" onClick={submit} disabled={saving}>
                {saving ? 'Saqlanmoqda…' : 'Saqlash'}
              </Button>
            </Box>
          </>
        )}
      </Paper>
    </Container>
  );
}
