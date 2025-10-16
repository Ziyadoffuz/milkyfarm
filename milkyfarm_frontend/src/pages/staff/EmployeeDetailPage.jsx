import React, { useEffect, useState, useCallback } from 'react';
import { useParams, Link } from 'react-router-dom';
import api from '../../api';
import {
  Container, Paper, Typography, Box, Button,
  Table, TableBody, TableCell, TableContainer, TableHead, TableRow, Alert, CircularProgress
} from '@mui/material';
import EmployeePayModal from '../../components/staff/EmployeePayModal';

export default function EmployeeDetailPage() {
  const { id } = useParams();
  const [emp, setEmp] = useState(null);
  const [txns, setTxns] = useState([]);
  const [loading, setLoading] = useState(true);
  const [err, setErr] = useState(null);
  const [payOpen, setPayOpen] = useState(false);

  const load = useCallback(async () => {
    try {
      setErr(null);
      setLoading(true);
      const [eRes, tRes] = await Promise.all([
        api.get(`employees/${id}/`),
        api.get('employee-txns/', { params: { employee: id } })
      ]);
      setEmp(eRes.data);
      setTxns(Array.isArray(tRes.data) ? tRes.data : []);
    } catch (e) {
      setErr("Ma'lumotlarni yuklab bo'lmadi.");
    } finally {
      setLoading(false);
    }
  }, [id]);

  useEffect(() => { load(); }, [load]);

  if (loading) return <Container sx={{ mt: 4, textAlign: 'center' }}><CircularProgress /></Container>;
  if (err) return <Container sx={{ mt: 4 }}><Alert severity="error">{err}</Alert></Container>;
  if (!emp) return <Container sx={{ mt: 4 }}><Alert severity="info">Xodim topilmadi.</Alert></Container>;

  return (
    <Container sx={{ mt: 4, mb: 4 }}>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
        <Typography variant="h5">{emp.full_name}</Typography>
        <Box sx={{ display: 'flex', gap: 1 }}>
          <Button component={Link} to="/staff" variant="outlined">← Ro‘yxat</Button>
          <Button variant="contained" onClick={() => setPayOpen(true)}>Oylik to‘lash</Button>
        </Box>
      </Box>

      <Paper sx={{ p: 2, mb: 2 }}>
        <Typography variant="subtitle1">Lavozim: {emp.position || '-'}</Typography>
        <Typography variant="subtitle1">Boshlagan sana: {emp.start_date}</Typography>
        <Typography variant="subtitle1">Bazaviy oylik: {emp.base_salary}</Typography>
      </Paper>

      <Typography variant="h6" sx={{ mb: 1 }}>Xodim operatsiyalari</Typography>
      <TableContainer component={Paper}>
        <Table size="small">
          <TableHead>
            <TableRow>
              <TableCell><b>Sana</b></TableCell>
              <TableCell><b>Turi</b></TableCell>
              <TableCell><b>Summasi</b></TableCell>
              <TableCell><b>Izoh</b></TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {txns.map(t => (
              <TableRow key={t.id}>
                <TableCell>{t.date}</TableCell>
                <TableCell>{t.type}</TableCell>
                <TableCell>{Number(t.amount).toLocaleString()} so‘m</TableCell>
                <TableCell>{t.notes || '-'}</TableCell>
              </TableRow>
            ))}
            {txns.length === 0 && (
              <TableRow><TableCell colSpan={4} align="center">Hali yozuv yo‘q</TableCell></TableRow>
            )}
          </TableBody>
        </Table>
      </TableContainer>

      <EmployeePayModal
        open={payOpen}
        onClose={(ok) => { setPayOpen(false); if (ok) load(); }}
        employee={emp}
      />
    </Container>
  );
}
