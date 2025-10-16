import { useEffect, useState } from "react";
import { Container, Paper, Typography, TextField, Button, Stack, Table, TableHead, TableRow, TableCell, TableBody, Alert } from "@mui/material";
import EmployeeSelect from "../../components/EmployeeSelect"; // XATO TUZATILDI
import api from "../../api"; // XATO TUZATILDI

const todayISO = () => new Date().toISOString().slice(0, 10);
const fmtMoney = (v) => `${Number(v || 0).toLocaleString("uz-UZ")} so'm`;

export default function EmployeeFinancePage() {
  const [sana, setSana] = useState(todayISO());
  const [employee_id, setEmployeeId] = useState("");
  const [amount, setAmount] = useState("");
  const [notes, setNotes] = useState("Avans");
  const [rows, setRows] = useState([]);
  const [msg, setMsg] = useState(null);
  const [err, setErr] = useState("");

  const load = async () => {
    if (!employee_id) { setRows([]); return; }
    const r = await api.get("employee-txns/", { params: { employee: employee_id, page_size: 20 } }).catch(() => ({ data: [] }));
    setRows(r.data?.results || r.data || []);
  };

  useEffect(() => { load(); }, [employee_id]);

  const giveCash = async () => {
    setMsg(null); setErr("");
    try {
      await api.post("employees/give-cash/v2/", { sana, employee_id, amount: Number(amount || 0), notes });
      setMsg("Pul berildi.");
      setAmount(""); setNotes("Avans");
      await load();
    } catch (e) {
      const m = e?.response?.data?.detail || "Saqlashda xatolik";
      setErr(typeof m === "string" ? m : JSON.stringify(m));
    }
  };

  const canSave = employee_id && Number(amount) > 0;

  return (
    <Container sx={{ mt: 3, mb: 6 }}>
      <Typography variant="h4" sx={{ mb: 1 }}>💵 Pul (Avans)</Typography>

      <Paper sx={{ p: 2, mb: 2 }}>
        <Stack direction={{ xs: "column", md: "row" }} spacing={2}>
          <TextField type="date" label="Sana" value={sana} onChange={(e) => setSana(e.target.value)} InputLabelProps={{ shrink: true }} />
          <EmployeeSelect value={employee_id} onChange={(e) => setEmployeeId(e.target.value)} />
          <TextField type="number" label="Miqdor (so'm)" value={amount} onChange={(e) => setAmount(e.target.value)} />
          <TextField label="Izoh" value={notes} onChange={(e) => setNotes(e.target.value)} />
          <Button variant="contained" disabled={!canSave} onClick={giveCash}>Pul berish</Button>
        </Stack>
        {err && <Alert severity="error" sx={{ mt: 1 }}>{err}</Alert>}
        {msg && <Alert severity="success" sx={{ mt: 1 }}>{msg}</Alert>}
      </Paper>

      <Paper sx={{ p: 2 }}>
        <Typography variant="h6">So‘nggi 20 ta yozuv</Typography>
        <Table size="small">
          <TableHead>
            <TableRow>
              <TableCell>Sana</TableCell>
              <TableCell>Tur</TableCell>
              <TableCell align="right">Miqdor</TableCell>
              <TableCell>Birlik</TableCell>
              <TableCell align="right">Summa</TableCell>
              <TableCell>Izoh</TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {(rows || []).map((r) => (
              <TableRow key={r.id}>
                <TableCell>{r.date}</TableCell>
                <TableCell>{r.type}</TableCell>
                <TableCell align="right">{r.quantity ?? ""}</TableCell>
                <TableCell>{r.unit || ""}</TableCell>
                <TableCell align="right">{fmtMoney(r.amount)}</TableCell>
                <TableCell>{r.notes || ""}</TableCell>
              </TableRow>
            ))}
            {(!rows || rows.length === 0) && (
              <TableRow><TableCell colSpan={6} align="center">Ma’lumot yo‘q</TableCell></TableRow>
            )}
          </TableBody>
        </Table>
      </Paper>
    </Container>
  );
}
