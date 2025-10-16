import React, { useState, useEffect, useCallback } from 'react';
import api from '../../api';
import {
  Container, Paper, Typography, Box, CircularProgress, Alert,
  Table, TableBody, TableCell, TableContainer, TableHead, TableRow, IconButton, Tooltip
} from '@mui/material';
import RefreshIcon from '@mui/icons-material/Refresh';

const fmtMoney = (v) => `${Number(v || 0).toLocaleString("uz-UZ")} so'm`;

export default function EmployeeBalancesPage() {
  const [balances, setBalances] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const fetchData = useCallback(async () => {
    try {
      setLoading(true);
      setError(null);
      const res = await api.get('reports/employee-live-balances/');
      setBalances(res.data);
    } catch (err) {
      setError("Ma'lumotlarni yuklashda xatolik yuz berdi.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchData();
  }, [fetchData]);

  return (
    <Container sx={{ mt: 3, mb: 4 }}>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
        <Typography variant="h4">Xodimlar Balansi (Joriy Oy)</Typography>
        <Tooltip title="Yangilash">
          <IconButton onClick={fetchData} disabled={loading}>
            <RefreshIcon />
          </IconButton>
        </Tooltip>
      </Box>

      {loading && <Box sx={{ display: 'flex', justifyContent: 'center' }}><CircularProgress /></Box>}
      {error && <Alert severity="error">{error}</Alert>}

      {!loading && !error && (
        <TableContainer component={Paper}>
          <Table>
            <TableHead>
              <TableRow>
                <TableCell><b>Xodim</b></TableCell>
                <TableCell align="right"><b>O'tgan oydan qoldiq</b></TableCell>
                <TableCell align="right"><b>Shu oyning maoshi</b></TableCell>
                <TableCell align="right"><b>Shu oydagi chiqimlar</b></TableCell>
                <TableCell align="right"><b>YAKUNIY BALANS (Hozirgi holat)</b></TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {balances.map((row) => (
                <TableRow key={row.employee_id}>
                  <TableCell component="th" scope="row">
                    <Typography variant="body1" fontWeight="bold">{row.full_name}</Typography>
                    <Typography variant="caption">{row.position}</Typography>
                  </TableCell>
                  <TableCell align="right">{fmtMoney(row.previous_balance)}</TableCell>
                  <TableCell align="right" sx={{ color: 'green' }}>+ {fmtMoney(row.base_salary)}</TableCell>
                  <TableCell align="right" sx={{ color: 'crimson' }}>- {fmtMoney(row.total_deductions_so_far)}</TableCell>
                  <TableCell align="right" sx={{ fontWeight: 'bold', fontSize: '1.1rem', color: row.current_balance >= 0 ? 'green' : 'crimson' }}>
                    {fmtMoney(row.current_balance)}
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </TableContainer>
      )}
       <Typography variant="caption" sx={{ mt: 2, display: 'block' }}>
            Izoh: Yakuniy balans joriy oyning maoshini ham hisobga olgan holda ko'rsatilgan. Musbat qoldiq - ferma xodimdan qarzdor.
        </Typography>
    </Container>
  );
}