import { useEffect, useState } from "react";
import { Container, Paper, Typography, Stack, TextField, Button, Alert } from "@mui/material";
import EmployeeSelect from "../../components/EmployeeSelect"; // XATO TUZATILDI
import api from "../../api"; // XATO TUZATILDI

const fmtMoney = (v) => `${Number(v || 0).toLocaleString("uz-UZ")} so'm`;

export default function MonthClosePage() {
  const today = new Date();
  const [employee_id, setEmployeeId] = useState("");
  const [year, setYear] = useState(today.getFullYear());
  const [month, setMonth] = useState(today.getMonth() + 1);
  const [summary, setSummary] = useState(null);
  const [err, setErr] = useState("");
  const [msg, setMsg] = useState(null);

  const load = async () => {
    setErr(""); setMsg(null);
    if (!employee_id) { setSummary(null); return; }
    try {
      const { data } = await api.get(`employees/${employee_id}/${year}/${month}/summary/v2/`);
      setSummary(data);
    } catch (e) {
      const m = e?.response?.data?.detail || "Yuklashda xatolik";
      setErr(typeof m === "string" ? m : JSON.stringify(m));
    }
  };
  useEffect(() => { load(); }, [employee_id, year, month]);

  const closeMonth = async () => {
    setErr(""); setMsg(null);
    try {
      const { data } = await api.post("employees/month-close/v2/", { employee_id, year, month });
      setMsg(`Yopildi. Closing: ${fmtMoney(data.closing_balance)}`);
      await load();
    } catch (e) {
      const m = e?.response?.data?.detail || "Yakunlashda xatolik";
      setErr(typeof m === "string" ? m : JSON.stringify(m));
    }
  };

  return (
    <Container sx={{ mt: 3 }}>
      <Typography variant="h4" sx={{ mb: 1 }}>📅 Oy yakuni</Typography>
      <Paper sx={{ p: 2, mb: 2 }}>
        <Stack direction={{ xs: "column", md: "row" }} spacing={2}>
          <EmployeeSelect value={employee_id} onChange={(e) => setEmployeeId(e.target.value)} />
          <TextField label="Yil" type="number" value={year} onChange={(e) => setYear(Number(e.target.value || 0))} />
          <TextField label="Oy" type="number" value={month} onChange={(e) => setMonth(Number(e.target.value || 0))} />
          <Button onClick={load}>Yuklash</Button>
          <Button variant="contained" onClick={closeMonth} disabled={!employee_id}>Yakunlash</Button>
        </Stack>
        {err && <Alert severity="error" sx={{ mt: 1 }}>{err}</Alert>}
        {msg && <Alert severity="success" sx={{ mt: 1 }}>{msg}</Alert>}
      </Paper>

      {summary && (
        <Paper sx={{ p: 2 }}>
          <Typography variant="h6" sx={{ mb: 1 }}>{summary.employee} — {summary.period}</Typography>
          <ul style={{ marginTop: 0 }}>
            <li>Lavozim: {summary.position || "-"}</li>
            <li>Bazaviy oylik: <b>{fmtMoney(summary.base_salary)}</b></li>
            <li>Bonus (shu oy to‘langan): <b>{fmtMoney(summary.bonus_paid_this_month)}</b> {summary.bonus_payout_month ? "(Payout oy)" : ""}</li>
            <li>O‘tgan oy qoldiq: <b>{fmtMoney(summary.previous_balance)}</b></li>
            <li>Berilgan pul: <b>{fmtMoney(summary.cash_received)}</b></li>
            <li>Olingan sut: <b>{fmtMoney(summary.milk_taken_amt)}</b></li>
            <li>Olingan mahsulot: <b>{fmtMoney(summary.product_taken_amt)}</b></li>
            <li>Oy oxiriga qoldiq: <b>{fmtMoney(summary.closing_balance)}</b></li>
          </ul>
        </Paper>
      )}
    </Container>
  );
}
