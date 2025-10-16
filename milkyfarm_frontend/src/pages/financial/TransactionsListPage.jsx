import React, { useEffect, useState, useCallback } from 'react';
import api from '../../api';
import toArray from '../../utils/toArray';
import { Container, Paper, Typography, Box, Button, Table, TableBody, TableCell, TableHead, TableRow, TableContainer, CircularProgress, Alert } from '@mui/material';
import QuickExpenseModal from '../../components/finance/QuickExpenseModal';

export default function TransactionsListPage() {
  const [rows, setRows] = useState([]);
  const [loading, setLoading] = useState(true);
  const [err, setErr] = useState(null);
  const [open, setOpen] = useState(false);

  const load = useCallback(async () => {
    try {
      setErr(null);
      setLoading(true);
      const r = await api.get('tranzaksiyalar/');
      setRows(toArray(r.data));
    } catch (e) {
      setErr("Ma'lumotlarni yuklab bo'lmadi.");
    } finally { setLoading(false); }
  }, []);

  useEffect(() => { load(); }, [load]);

  return (
    <Container sx={{ mt: 4, mb: 4 }}>
      <Box sx={{ display:'flex', justifyContent:'space-between', alignItems:'center', mb:2 }}>
        <Typography variant="h5">Tranzaksiyalar</Typography>
        <Button variant="contained" onClick={() => setOpen(true)}>+ Xarajat</Button>
      </Box>

      {loading ? (
        <Box sx={{ textAlign:'center' }}><CircularProgress /></Box>
      ) : err ? (
        <Alert severity="error">{err}</Alert>
      ) : (
        <TableContainer component={Paper}>
          <Table size="small">
            <TableHead>
              <TableRow>
                <TableCell><b>Sana</b></TableCell>
                <TableCell><b>Hisob</b></TableCell>
                <TableCell><b>Summa</b></TableCell>
                <TableCell><b>Kassa</b></TableCell>
                <TableCell><b>Izoh</b></TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {rows.map(r => (
                <TableRow key={r.id}>
                  <TableCell>{r.sana}</TableCell>
                  <TableCell>{r.hisob?.name || '-'}</TableCell>
                  <TableCell>{Number(r.summa).toLocaleString()} so‘m</TableCell>
                  <TableCell>{r.from_kassa?.name || r.to_kassa?.name || '-'}</TableCell>
                  <TableCell>{r.description || '-'}</TableCell>
                </TableRow>
              ))}
              {rows.length === 0 && (
                <TableRow><TableCell colSpan={5} align="center">Hali yozuv yo‘q</TableCell></TableRow>
              )}
            </TableBody>
          </Table>
        </TableContainer>
      )}

      <QuickExpenseModal open={open} onClose={(ok) => { setOpen(false); if (ok) load(); }} />
    </Container>
  );
}
