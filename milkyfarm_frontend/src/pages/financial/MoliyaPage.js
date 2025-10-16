// src/pages/finance/MoliyaPage.js
import React, { useState, useEffect, useCallback, useMemo } from 'react';
import api from '../../api';
import { toArray } from '../../utils/toArray';
import {
  Table, TableBody, TableCell, TableContainer, TableHead, TableRow, Paper,
  Container, CircularProgress, Alert, Button, Box, Typography,
  Dialog, DialogActions, DialogContent, DialogTitle, TextField,
  Select, MenuItem, FormControl, InputLabel, IconButton, Stack, Tooltip
} from '@mui/material';
import DeleteIcon from '@mui/icons-material/Delete';
import EditIcon from '@mui/icons-material/Edit';
import ReceiptLongIcon from '@mui/icons-material/ReceiptLong';
import RefreshIcon from '@mui/icons-material/Refresh';

function fmt(n) {
  const v = Number(n || 0);
  return `${v.toLocaleString()} so'm`;
}

export default function MoliyaPage() {
  const [transactions, setTransactions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const today = new Date().toISOString().slice(0, 10);
  const jan1 = new Date(new Date().getFullYear(), 0, 1).toISOString().slice(0, 10);
  const [dateFrom, setDateFrom] = useState(jan1);
  const [dateTo, setDateTo] = useState(today);

  const [open, setOpen] = useState(false);
  const [editingTransaction, setEditingTransaction] = useState(null);

  const [formData, setFormData] = useState({
    sana: today,
    hisob: '',       // id (number)
    summa: '',
    description: '',
    from_kassa: '',  // id (number)
    to_kassa: '',    // id (number)
    kontragent: '',  // id (number yoki '')
    animal: ''       // id (number yoki '')
  });

  const [kassalar, setKassalar] = useState([]);
  const [hisoblar, setHisoblar] = useState([]);
  const [kontragentlar, setKontragentlar] = useState([]);
  const [animals, setAnimals] = useState([]);

  const loadAll = useCallback(async () => {
    try {
      setLoading(true);
      setError(null);
      const [transRes, kassaRes, hisobRes, kontragentRes, animalRes] = await Promise.all([
        api.get('tranzaksiyalar/'),
        api.get('kassalar/'),
        api.get('hisoblar/'),
        api.get('kontragentlar/'),
        api.get('animals/'),
      ]);

      setTransactions(toArray(transRes.data));
      setKassalar(toArray(kassaRes.data));
      setHisoblar(toArray(hisobRes.data));
      setKontragentlar(toArray(kontragentRes.data));
      setAnimals(toArray(animalRes.data));
    } catch (e) {
      setError("Ma'lumotlarni yuklashda xatolik.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => { loadAll(); }, [loadAll]);

  const filteredTransactions = useMemo(() => {
    const list = Array.isArray(transactions) ? transactions : [];
    const df = new Date(dateFrom);
    const dt = new Date(dateTo);
    return list.filter((t) => {
      const d = t?.sana ? new Date(t.sana) : null;
      return d && d >= df && d <= dt;
    });
  }, [transactions, dateFrom, dateTo]);

  const totals = useMemo(() => {
    let dar = 0, xar = 0;
    (filteredTransactions || []).forEach((t) => {
      const typ = t?.hisob?.hisob_type;
      const amt = Number(t?.summa || 0);
      if (typ === 'daromad') dar += amt;
      else if (typ === 'xarajat') xar += amt;
    });
    return { dar, xar, net: dar - xar };
  }, [filteredTransactions]);

  const handleOpen = (tr = null) => {
    setEditingTransaction(tr);
    if (tr) {
      setFormData({
        sana: tr.sana || today,
        hisob: tr.hisob?.id ?? '',
        summa: tr.summa ?? '',
        description: tr.description || '',
        from_kassa: tr.from_kassa?.id ?? '',
        to_kassa: tr.to_kassa?.id ?? '',
        kontragent: tr.kontragent?.id ?? '',
        animal: tr.animal?.id ?? '',
      });
    } else {
      setFormData({
        sana: today,
        hisob: '', summa: '', description: '',
        from_kassa: '', to_kassa: '', kontragent: '', animal: ''
      });
    }
    setOpen(true);
  };

  const handleClose = () => { setOpen(false); setEditingTransaction(null); };

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    // ID maydonlarini son ko‘rinishiga o‘tkazamiz (bo‘sh bo‘lsa bo‘sh qolsin)
    const numericFields = ['hisob', 'from_kassa', 'to_kassa', 'kontragent', 'animal'];
    const newValue = numericFields.includes(name)
      ? (value === '' ? '' : Number(value))
      : value;
    setFormData((prev) => ({ ...prev, [name]: newValue }));
  };

  const selectedHisob = useMemo(
    () => hisoblar.find(h => String(h.id) === String(formData.hisob)),
    [hisoblar, formData.hisob]
  );
  const selectedHisobType = selectedHisob?.hisob_type;

  const handleSubmit = async () => {
    try {
      if (!selectedHisob) {
        alert("Hisob (Kategoriya) tanlanmagan!");
        return;
      }
      if (!formData.summa || Number(formData.summa) <= 0) {
        alert("Summa musbat bo‘lishi kerak.");
        return;
      }

      const payload = {
        sana: formData.sana,
        summa: parseFloat(formData.summa),
        description: formData.description || '',
        hisob_id: formData.hisob || null,
        kontragent_id: formData.kontragent || null,
        animal_id: formData.animal || null,
        from_kassa_id: null,
        to_kassa_id: null,
      };

      if (selectedHisobType === 'xarajat') {
        payload.from_kassa_id = formData.from_kassa || null;
      } else if (selectedHisobType === 'daromad') {
        payload.to_kassa_id = formData.to_kassa || null;
      } else if (selectedHisobType === 'transfer') {
        payload.from_kassa_id = formData.from_kassa || null;
        payload.to_kassa_id = formData.to_kassa || null;
        if (!payload.from_kassa_id || !payload.to_kassa_id) {
          alert("Transfer uchun ikkala kassa ham tanlanishi kerak.");
          return;
        }
        if (payload.from_kassa_id === payload.to_kassa_id) {
          alert("Bir xil kassalar o‘rtasida transfer bo‘lmaydi.");
          return;
        }
      }

      if (editingTransaction) {
        await api.put(`tranzaksiyalar/${editingTransaction.id}/`, payload);
      } else {
        await api.post('tranzaksiyalar/', payload);
      }
      await loadAll();
      handleClose();
    } catch (error) {
      const msg = error?.response?.data ? JSON.stringify(error.response.data) : "Saqlashda xatolik.";
      alert(msg);
    }
  };

  const handleDelete = async (id) => {
    if (!window.confirm("Haqiqatan o‘chirasizmi?")) return;
    try {
      await api.delete(`tranzaksiyalar/${id}/`);
      await loadAll();
    } catch (e) {
      alert("O‘chirishda xatolik.");
    }
  };

  const getKassaName = (tr) => {
    if (tr?.to_kassa && tr?.from_kassa) return `${tr.from_kassa.name} → ${tr.to_kassa.name}`;
    if (tr?.to_kassa) return tr.to_kassa.name;
    if (tr?.from_kassa) return tr.from_kassa.name;
    return '—';
  };

  return (
    <Container sx={{ mt: 3, mb: 6 }}>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
        <Typography variant="h4">Moliyaviy Operatsiyalar</Typography>
        <Stack direction="row" spacing={1}>
          <Button startIcon={<RefreshIcon />} onClick={loadAll}>Yangilash</Button>
          <Button variant="contained" onClick={() => handleOpen()}>+ Yangi</Button>
        </Stack>
      </Box>

      <Stack direction={{ xs: 'column', sm: 'row' }} spacing={2} sx={{ mb: 2 }}>
        <TextField
          type="date" label="Sana (dan)" InputLabelProps={{ shrink: true }}
          value={dateFrom} onChange={(e) => setDateFrom(e.target.value)}
        />
        <TextField
          type="date" label="Sana (gacha)" InputLabelProps={{ shrink: true }}
          value={dateTo} onChange={(e) => setDateTo(e.target.value)}
        />
        <Button variant="outlined" href="/api/export/transactions.xlsx">Excel eksport</Button>
      </Stack>

      <Stack direction={{ xs: 'column', sm: 'row' }} spacing={2} sx={{ mb: 2 }}>
        <Paper sx={{ p: 2, flex: 1 }}>
          <Typography variant="subtitle2">Daromad</Typography>
          <Typography sx={{ fontWeight: 700, color: 'green' }}>{fmt(totals.dar)}</Typography>
        </Paper>
        <Paper sx={{ p: 2, flex: 1 }}>
          <Typography variant="subtitle2">Xarajat</Typography>
          <Typography sx={{ fontWeight: 700, color: 'crimson' }}>{fmt(totals.xar)}</Typography>
        </Paper>
        <Paper sx={{ p: 2, flex: 1 }}>
          <Typography variant="subtitle2">Net</Typography>
          <Typography sx={{ fontWeight: 700 }}>{fmt(totals.net)}</Typography>
        </Paper>
      </Stack>

      {loading && <CircularProgress />}
      {error && <Alert severity="error">{error}</Alert>}

      {!loading && !error && (
        <TableContainer component={Paper}>
          <Table size="small">
            <TableHead>
              <TableRow>
                <TableCell><b>Sana</b></TableCell>
                <TableCell><b>Hisob</b></TableCell>
                <TableCell><b>Summa</b></TableCell>
                <TableCell><b>Kassa</b></TableCell>
                <TableCell><b>Kontragent</b></TableCell>
                <TableCell><b>Izoh</b></TableCell>
                <TableCell align="right"><b>Amallar</b></TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {(filteredTransactions || []).map((tr) => (
                <TableRow key={tr.id}>
                  <TableCell>{tr?.sana || '-'}</TableCell>
                  <TableCell>{tr?.hisob?.name || '-'}</TableCell>
                  <TableCell
                    sx={{
                      color:
                        tr?.hisob?.hisob_type === 'daromad'
                          ? 'green'
                          : tr?.hisob?.hisob_type === 'xarajat'
                          ? 'crimson'
                          : 'inherit',
                      fontWeight: 600
                    }}
                  >
                    {tr?.hisob?.hisob_type === 'daromad'
                      ? '+'
                      : tr?.hisob?.hisob_type === 'xarajat'
                      ? '-'
                      : ''}{' '}
                    {fmt(tr?.summa)}
                  </TableCell>
                  <TableCell>{getKassaName(tr)}</TableCell>
                  <TableCell>{tr?.kontragent?.name || '—'}</TableCell>
                  <TableCell>{tr?.description || '—'}</TableCell>
                  <TableCell align="right">
                    <Tooltip title="Kvitansiya">
                      {/* Backend: path('receipt/<int:tr_id>.pdf', ...) */}
                      <IconButton
                        size="small"
                        component="a"
                        href={`http://127.0.0.1:8000/api/receipt/${tr.id}.pdf`}
                        target="_blank"
                        rel="noreferrer"
                      >
                        <ReceiptLongIcon />
                      </IconButton>
                    </Tooltip>
                    <Tooltip title="Tahrirlash">
                      <IconButton size="small" color="primary" onClick={() => handleOpen(tr)}>
                        <EditIcon />
                      </IconButton>
                    </Tooltip>
                    <Tooltip title="O‘chirish">
                      <IconButton size="small" color="error" onClick={() => handleDelete(tr.id)}>
                        <DeleteIcon />
                      </IconButton>
                    </Tooltip>
                  </TableCell>
                </TableRow>
              ))}
              {(!filteredTransactions || filteredTransactions.length === 0) && (
                <TableRow><TableCell colSpan={7} align="center">Ma’lumot yo‘q</TableCell></TableRow>
              )}
            </TableBody>
          </Table>
        </TableContainer>
      )}

      <Dialog open={open} onClose={handleClose} fullWidth maxWidth="sm">
        <DialogTitle>{editingTransaction ? "Operatsiyani Tahrirlash" : "Yangi Operatsiya Qo‘shish"}</DialogTitle>
        <DialogContent>
          <TextField
            autoFocus margin="dense" name="sana" label="Sana" type="date"
            fullWidth variant="standard" value={formData.sana}
            onChange={handleInputChange} InputLabelProps={{ shrink: true }}
          />

          <FormControl fullWidth margin="dense" variant="standard">
            <InputLabel>Hisob (Kategoriya)</InputLabel>
            <Select name="hisob" value={formData.hisob} onChange={handleInputChange}>
              {(hisoblar || []).map((h) => (
                <MenuItem key={h.id} value={h.id}>
                  {h.name} ({h.hisob_type})
                </MenuItem>
              ))}
            </Select>
          </FormControl>

          {selectedHisobType === 'xarajat' && (
            <FormControl fullWidth margin="dense" variant="standard">
              <InputLabel>Qaysi Kassadan (Chiqim)</InputLabel>
              <Select name="from_kassa" value={formData.from_kassa} onChange={handleInputChange}>
                {(kassalar || []).map(k => <MenuItem key={k.id} value={k.id}>{k.name}</MenuItem>)}
              </Select>
            </FormControl>
          )}

          {selectedHisobType === 'daromad' && (
            <FormControl fullWidth margin="dense" variant="standard">
              <InputLabel>Qaysi Kassaga (Kirim)</InputLabel>
              <Select name="to_kassa" value={formData.to_kassa} onChange={handleInputChange}>
                {(kassalar || []).map(k => <MenuItem key={k.id} value={k.id}>{k.name}</MenuItem>)}
              </Select>
            </FormControl>
          )}

          {selectedHisobType === 'transfer' && (
            <>
              <FormControl fullWidth margin="dense" variant="standard">
                <InputLabel>Qaysi Kassadan</InputLabel>
                <Select name="from_kassa" value={formData.from_kassa} onChange={handleInputChange}>
                  {(kassalar || []).map(k => <MenuItem key={k.id} value={k.id}>{k.name}</MenuItem>)}
                </Select>
              </FormControl>
              <FormControl fullWidth margin="dense" variant="standard">
                <InputLabel>Qaysi Kassaga</InputLabel>
                <Select name="to_kassa" value={formData.to_kassa} onChange={handleInputChange}>
                  {(kassalar || []).map(k => <MenuItem key={k.id} value={k.id}>{k.name}</MenuItem>)}
                </Select>
              </FormControl>
            </>
          )}

          <FormControl fullWidth margin="dense" variant="standard">
            <InputLabel>Kontragent</InputLabel>
            <Select name="kontragent" value={formData.kontragent} onChange={handleInputChange}>
              <MenuItem value=""><em>Yo‘q / Umumiy</em></MenuItem>
              {(kontragentlar || []).map(k => <MenuItem key={k.id} value={k.id}>{k.name}</MenuItem>)}
            </Select>
          </FormControl>

          <FormControl fullWidth margin="dense" variant="standard">
            <InputLabel>Hayvon (ixtiyoriy)</InputLabel>
            <Select name="animal" value={formData.animal} onChange={handleInputChange}>
              <MenuItem value=""><em>Tanlanmagan</em></MenuItem>
              {(animals || []).map(a => (
                <MenuItem key={a.id} value={a.id}>
                  {a.tag_number} {a.name ? `— ${a.name}` : ''}
                </MenuItem>
              ))}
            </Select>
          </FormControl>

          <TextField
            margin="dense" name="summa" label="Summa (so'm)" type="number"
            fullWidth variant="standard" onChange={handleInputChange} value={formData.summa}
          />
          <TextField
            margin="dense" name="description" label="Tavsifi" type="text"
            fullWidth variant="standard" onChange={handleInputChange} value={formData.description}
          />
        </DialogContent>
        <DialogActions>
          <Button onClick={handleClose}>Bekor</Button>
          <Button onClick={handleSubmit}>Saqlash</Button>
        </DialogActions>
      </Dialog>
    </Container>
  );
}
