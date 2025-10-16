// src/pages/finance/QarzdorlikPage.jsx
import React, { useState, useEffect, useCallback } from 'react';
import api from '../../api';
import { toArray } from '../../utils/toArray';
import {
  Table, TableBody, TableCell, TableContainer, TableHead, TableRow, Paper,
  Container, CircularProgress, Alert, Button, Box, Typography,
  Dialog, DialogActions, DialogContent, DialogTitle, TextField,
  Select, MenuItem, FormControl, InputLabel, IconButton, Checkbox, FormControlLabel
} from '@mui/material';
import PaymentIcon from '@mui/icons-material/Payment';

function DebtTable({ title, debts, onPay, showAction = true }) {
  const list = Array.isArray(debts) ? debts : [];
  return (
    <Box sx={{ mb: 4 }}>
      <Typography variant="h5" gutterBottom>{title}</Typography>
      {list.length === 0 ? (
        <Paper sx={{ p: 2, textAlign: 'center', color: 'text.secondary' }}>
          Bu bo'limda hozircha yozuvlar yo'q.
        </Paper>
      ) : (
        <TableContainer component={Paper}>
          <Table size="small">
            <TableHead>
              <TableRow>
                <TableCell><b>Kontragent</b></TableCell>
                <TableCell><b>Tavsifi</b></TableCell>
                <TableCell><b>Umumiy Summa</b></TableCell>
                <TableCell><b>To'langan</b></TableCell>
                <TableCell><b>Qolgan Qarz</b></TableCell>
                <TableCell><b>Status</b></TableCell>
                {showAction && <TableCell align="right"><b>Amal</b></TableCell>}
              </TableRow>
            </TableHead>
            <TableBody>
              {list.map((q) => {
                const total  = Number(q.boshlangich_summa ?? 0);
                const paid   = Number(q.paid_amount ?? 0);
                const remain = Number(q.remaining_balance ?? (total - paid));
                return (
                  <TableRow key={q.id}>
                    <TableCell>{q.kontragent?.name || '-'}</TableCell>
                    <TableCell>{q.description || '-'}</TableCell>
                    <TableCell>{total.toLocaleString()} so'm</TableCell>
                    <TableCell sx={{ color: 'green' }}>{paid.toLocaleString()} so'm</TableCell>
                    <TableCell sx={{ color: 'red', fontWeight: 'bold' }}>{remain.toLocaleString()} so'm</TableCell>
                    <TableCell>{q.status || '-'}</TableCell>
                    {showAction && (
                      <TableCell align="right">
                        <IconButton size="small" color="primary" onClick={() => onPay(q)} title="To'lov qo'shish">
                          <PaymentIcon />
                        </IconButton>
                      </TableCell>
                    )}
                  </TableRow>
                );
              })}
            </TableBody>
          </Table>
        </TableContainer>
      )}
    </Box>
  );
}

export default function QarzdorlikPage() {
  // doim massiv/bo'sh obyektlar bilan boshlaymiz
  const [debts, setDebts] = useState([]);
  const [kassalar, setKassalar] = useState([]);
  const [hisoblar, setHisoblar] = useState([]);
  const [kontragentlar, setKontragentlar] = useState([]);

  const [loading, setLoading] = useState(true);
  const [error, setError]     = useState(null);

  // create modal
  const [openAdd, setOpenAdd] = useState(false);
  const [formData, setFormData] = useState({
    kontragent_id: '',
    qarz_type: 'olinadigan',
    boshlangich_summa: '',
    description: ''
  });

  // pay modal
  const [openPay, setOpenPay] = useState(false);
  const [payQarz, setPayQarz] = useState(null);
  const [autoAllocate, setAutoAllocate] = useState(true);
  const [strategy, setStrategy] = useState('fifo');
  const [payForm, setPayForm] = useState({
    sana: new Date().toISOString().split('T')[0],
    hisob_id: '',
    kassa_id: '',
    summa: '',
    description: ''
  });

  const fetchData = useCallback(async () => {
    try {
      setLoading(true);
      setError(null);

      const [debtsRes, kassaRes, hisobRes, kontragentRes] = await Promise.all([
        api.get('qarzlar/'),
        api.get('kassalar/'),
        api.get('hisoblar/'),
        api.get('kontragentlar/')
      ]);

      setDebts(toArray(debtsRes.data));
      setKassalar(toArray(kassaRes.data));
      setHisoblar(toArray(hisobRes.data));
      setKontragentlar(toArray(kontragentRes.data));
    } catch (err) {
      console.error(err);
      setError("Ma'lumotlarni yuklashda xatolik.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => { fetchData(); }, [fetchData]);

  // ---- Create debt ----
  const openAddModal = () => setOpenAdd(true);
  const closeAddModal = () => {
    setOpenAdd(false);
    setFormData({ kontragent_id: '', qarz_type: 'olinadigan', boshlangich_summa: '', description: '' });
  };
  const onAddChange = (e) => setFormData({ ...formData, [e.target.name]: e.target.value });

  const submitAdd = async () => {
    if (!formData.kontragent_id || !formData.boshlangich_summa) {
      alert("Iltimos, 'Kontragent' va 'Boshlang'ich Summa' maydonlarini to'ldiring.");
      return;
    }
    try {
      await api.post('qarzlar/', {
        ...formData,
        kontragent_id: Number(formData.kontragent_id),
        boshlangich_summa: parseFloat(formData.boshlangich_summa)
      });
      await fetchData();
      closeAddModal();
    } catch (err) {
      const errorData = err.response?.data;
      let msg = "Qarz qo'shishda xato.";
      if (errorData && typeof errorData === 'object') {
        msg = Object.entries(errorData).map(([k, v]) => `${k}: ${Array.isArray(v) ? v.join(', ') : v}`).join('\n');
      }
      alert(msg);
    }
  };

  // ---- Pay debt ----
  const openPayModal = (qarz) => {
    setPayQarz(qarz);
    setAutoAllocate(true);
    setStrategy('fifo');
    setPayForm({
      sana: new Date().toISOString().split('T')[0],
      hisob_id: '',
      kassa_id: '',
      summa: '',
      description: ''
    });
    setOpenPay(true);
  };
  const closePayModal = () => { setOpenPay(false); setPayQarz(null); };
  const onPayChange = (e) => setPayForm({ ...payForm, [e.target.name]: e.target.value });

  const submitPay = async () => {
    if (!payQarz) return;
    const { sana, hisob_id, kassa_id, summa, description } = payForm;
    if (!hisob_id || !kassa_id || !summa) {
      alert("Hisob, kassa va summa to'ldirilishi kerak.");
      return;
    }
    try {
      if (autoAllocate) {
        // kontragentning shu turdagi barcha qarzlariga avtomatik taqsimlash
        await api.post('qarzlar/apply-payment/', {
          sana,
          hisob_id: Number(hisob_id),
          kassa_id: Number(kassa_id),
          summa: parseFloat(summa),
          description,
          kontragent_id: payQarz.kontragent?.id ?? payQarz.kontragent_id,
          qarz_type: payQarz.qarz_type,
          strategy,
        });
      } else {
        // bitta qarzga manual yozish
        const isDebtor = payQarz.qarz_type === 'olinadigan';
        const payload = {
          sana,
          summa: parseFloat(summa),
          description,
          hisob_id: Number(hisob_id),
          kontragent_id: payQarz.kontragent?.id ?? payQarz.kontragent_id,
          tegishli_qarz_id: payQarz.id,
          from_kassa_id: isDebtor ? null : Number(kassa_id),
          to_kassa_id: isDebtor ? Number(kassa_id) : null,
        };
        await api.post('tranzaksiyalar/', payload);
      }
      await fetchData();
      closePayModal();
    } catch (err) {
      const errorData = err.response?.data;
      const msg = errorData
        ? (typeof errorData === 'string'
            ? errorData
            : Object.entries(errorData).map(([k, v]) => `${k}: ${Array.isArray(v) ? v.join(', ') : v}`).join('\n'))
        : "To'lov saqlanmadi.";
      alert(msg);
    }
  };

  // xavfsiz filterlar
  const listDebts = Array.isArray(debts) ? debts : [];
  const ochiqYokiQisman = listDebts.filter(d => d.status !== 'tolangan');
  const yopilganlar      = listDebts.filter(d => d.status === 'tolangan');
  const olinadigan       = ochiqYokiQisman.filter(d => d.qarz_type === 'olinadigan');
  const tolanadigan      = ochiqYokiQisman.filter(d => d.qarz_type === 'tolanadigan');

  return (
    <Container sx={{ mt: 4 }}>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 4 }}>
        <Typography variant="h4">Qarzdorlik Jurnali</Typography>
        <Button variant="contained" onClick={openAddModal}>+ Yangi Qarz</Button>
      </Box>

      {loading && <Box sx={{ display: 'flex', justifyContent: 'center' }}><CircularProgress /></Box>}
      {error && <Alert severity="error">{error}</Alert>}

      {!loading && !error && (
        <>
          <DebtTable title="Sizga Qarzdorlar (Debitorlar)" debts={olinadigan} onPay={openPayModal} />
          <DebtTable title="Sizning Qarzlaringiz (Kreditorlar)" debts={tolanadigan} onPay={openPayModal} />
          <DebtTable title="Yopilgan Qarzdorliklar" debts={yopilganlar} onPay={() => {}} showAction={false} />
        </>
      )}

      {/* Create debt */}
      <Dialog open={openAdd} onClose={closeAddModal} fullWidth maxWidth="sm">
        <DialogTitle>Yangi Qarz Qo'shish</DialogTitle>
        <DialogContent>
          <FormControl fullWidth margin="dense" variant="standard">
            <InputLabel>Kontragent</InputLabel>
            <Select name="kontragent_id" value={formData.kontragent_id} onChange={onAddChange}>
              {kontragentlar.map(k => (
                <MenuItem key={k.id} value={k.id}>{k.name} ({k.kontragent_type})</MenuItem>
              ))}
            </Select>
          </FormControl>
          <FormControl fullWidth margin="dense" variant="standard">
            <InputLabel>Qarz Turi</InputLabel>
            <Select name="qarz_type" value={formData.qarz_type} onChange={onAddChange}>
              <MenuItem value="olinadigan">Olinadigan (Menga qarzdor)</MenuItem>
              <MenuItem value="tolanadigan">To'lanadigan (Men qarzdorman)</MenuItem>
            </Select>
          </FormControl>
          <TextField
            margin="dense" name="boshlangich_summa" label="Boshlang'ich summa"
            type="number" fullWidth variant="standard"
            value={formData.boshlangich_summa} onChange={onAddChange}
          />
          <TextField
            margin="dense" name="description" label="Tavsifi"
            type="text" fullWidth variant="standard"
            value={formData.description} onChange={onAddChange}
          />
        </DialogContent>
        <DialogActions>
          <Button onClick={closeAddModal}>Bekor</Button>
          <Button onClick={submitAdd}>Saqlash</Button>
        </DialogActions>
      </Dialog>

      {/* Pay debt */}
      <Dialog open={openPay} onClose={closePayModal} fullWidth maxWidth="sm">
        <DialogTitle>Qarzga To'lov Qo'shish</DialogTitle>
        <DialogContent>
          <FormControlLabel
            control={<Checkbox checked={autoAllocate} onChange={(e)=>setAutoAllocate(e.target.checked)} />}
            label="Avtomatik taqsimlash (shu kontragentning shu turdagi barcha qarzlariga)"
          />
          {autoAllocate && (
            <FormControl fullWidth margin="dense" variant="standard">
              <InputLabel>Taqsimlash strategiyasi</InputLabel>
              <Select value={strategy} onChange={(e)=>setStrategy(e.target.value)}>
                <MenuItem value="fifo">FIFO (eng eski qarzdan)</MenuItem>
                <MenuItem value="lifo">LIFO (eng yangi qarzdan)</MenuItem>
                <MenuItem value="smallest">Eng kichik qolganidan</MenuItem>
                <MenuItem value="largest">Eng katta qolganidan</MenuItem>
              </Select>
            </FormControl>
          )}
          <TextField
            margin="dense" name="sana" label="Sana" type="date"
            fullWidth variant="standard" value={payForm.sana}
            onChange={onPayChange} InputLabelProps={{ shrink: true }}
          />
          <FormControl fullWidth margin="dense" variant="standard">
            <InputLabel>Hisob (Kategoriya)</InputLabel>
            <Select name="hisob_id" value={payForm.hisob_id} onChange={onPayChange}>
              {hisoblar.map(h => (
                <MenuItem key={h.id} value={h.id}>{h.name} ({h.hisob_type})</MenuItem>
              ))}
            </Select>
          </FormControl>
          <FormControl fullWidth margin="dense" variant="standard">
            <InputLabel>{payQarz?.qarz_type === 'olinadigan' ? 'Qaysi Kassaga (Kirim)' : 'Qaysi Kassadan (Chiqim)'}</InputLabel>
            <Select name="kassa_id" value={payForm.kassa_id} onChange={onPayChange}>
              {kassalar.map(k => <MenuItem key={k.id} value={k.id}>{k.name}</MenuItem>)}
            </Select>
          </FormControl>
          <TextField
            margin="dense" name="summa" label="Summa (so'm)"
            type="number" fullWidth variant="standard"
            value={payForm.summa} onChange={onPayChange}
          />
          <TextField
            margin="dense" name="description" label="Izoh"
            type="text" fullWidth variant="standard"
            value={payForm.description} onChange={onPayChange}
          />
        </DialogContent>
        <DialogActions>
          <Button onClick={closePayModal}>Bekor</Button>
          <Button onClick={submitPay}>Saqlash</Button>
        </DialogActions>
      </Dialog>
    </Container>
  );
}
