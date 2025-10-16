import React, { useEffect, useState, useCallback } from 'react';
import api from '../../api'; // XATO TUZATILDI
import {
  Box, Paper, TextField, Button, Typography, Grid, Stack, Alert, CircularProgress,
} from '@mui/material';
import FileDownloadIcon from '@mui/icons-material/FileDownload';
import RefreshIcon from '@mui/icons-material/Refresh';
import CashTrend from '../../components/Charts/CashTrend'; // XATO TUZATILDI

function fmt(n) {
  return Number(n || 0).toLocaleString() + " so'm";
}

export default function MoliyaDashboardPage() {
  const [df, setDf] = useState(new Date(new Date().getFullYear(), 0, 1).toISOString().slice(0, 10));
  const [dt, setDt] = useState(new Date().toISOString().slice(0, 10));
  const [cf, setCF] = useState(null);
  const [pnl, setPnL] = useState(null);
  const [trend, setTrend] = useState([]);
  const [error, setError] = useState(null);
  const [loading, setLoading] = useState(false);
  const [exporting, setExporting] = useState(false);

  const loadAll = useCallback(async () => {
    try {
      setLoading(true);
      setError(null);
      const params = { date_from: df, date_to: dt };
      const [cfRes, pnlRes, trRes] = await Promise.all([
        api.get('reports/cash-flow/', { params }),
        api.get('reports/pnl/', { params }),
        api.get('reports/cash-trend/', { params }),
      ]);
      setCF(cfRes.data);
      setPnL(pnlRes.data);
      setTrend(trRes.data || []);
    } catch (e) {
      setError(e?.response?.data?.detail || 'Hisobotlarni yuklashda xatolik.');
    } finally {
      setLoading(false);
    }
  }, [df, dt]);

  useEffect(() => {
    loadAll();
  }, [loadAll]);

  const handleExportExcel = async () => {
    try {
      setExporting(true);
      const res = await api.get('export/transactions.xlsx', { responseType: 'blob' });
      const blob = new Blob([res.data], {
        type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
      });
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = 'tranzaksiyalar.xlsx';
      document.body.appendChild(a);
      a.click();
      a.remove();
      window.URL.revokeObjectURL(url);
    } catch (e) {
      alert('Excel eksportda xatolik.');
    } finally {
      setExporting(false);
    }
  };

  return (
    <Box p={2}>
      <Typography variant="h4" mb={2}>Moliya Dashboard</Typography>

      <Stack direction={{ xs: 'column', sm: 'row' }} spacing={2} mb={2} alignItems="center">
        <TextField type="date" label="Dan" InputLabelProps={{ shrink: true }} value={df} onChange={(e) => setDf(e.target.value)} />
        <TextField type="date" label="Gacha" InputLabelProps={{ shrink: true }} value={dt} onChange={(e) => setDt(e.target.value)} />
        <Button variant="contained" onClick={loadAll} startIcon={<RefreshIcon />} disabled={loading}>
          Yangilash
        </Button>
        <Button variant="outlined" onClick={handleExportExcel} startIcon={<FileDownloadIcon />} disabled={exporting}>
          {exporting ? 'Yuklanmoqda…' : 'Excel eksport'}
        </Button>
      </Stack>

      {error && <Alert severity="error" sx={{ mb: 2 }}>{error}</Alert>}
      {loading && <Box sx={{ display: 'flex', justifyContent: 'center', my: 4 }}><CircularProgress /></Box>}

      {cf && (
        <Grid container spacing={2} mb={2}>
          {['operatsion', 'investitsion', 'moliya'].map((k) => (
            <Grid item xs={12} md={4} key={k}>
              <Paper style={{ padding: 16 }}>
                <Typography variant="h6">{k.toUpperCase()}</Typography>
                <Typography>Kirim: {fmt(cf[k]?.kirim)}</Typography>
                <Typography>Chiqim: {fmt(cf[k]?.chiqim)}</Typography>
              </Paper>
            </Grid>
          ))}
          <Grid item xs={12}>
            <Paper style={{ padding: 16 }}>
              <Typography variant="h6">Jami Net Cash Flow</Typography>
              <Typography sx={{ fontWeight: 'bold' }}>{fmt(cf.jami)}</Typography>
            </Paper>
          </Grid>
        </Grid>
      )}

      {pnl && (
        <Paper style={{ padding: 16, marginBottom: 16 }}>
          <Typography variant="h6">P&L (Daromad–Xarajat)</Typography>
          <Typography>Daromad: {fmt(pnl.daromad)}</Typography>
          <Typography>Xarajat: {fmt(pnl.xarajat)}</Typography>
          <Typography sx={{ fontWeight: 'bold' }}>Foyda: {fmt(pnl.foyda)}</Typography>
        </Paper>
      )}

      {trend?.length > 0 && (
        <Paper style={{ padding: 16 }}>
          <Typography variant="h6" mb={1}>Kassa balans trendi</Typography>
          <CashTrend data={trend} />
        </Paper>
      )}
    </Box>
  );
}
