import { useState } from "react";
import { Container, Paper, Typography, TextField, Button, Alert } from "@mui/material";
import InventoryItemSelect from "../../components/InventoryItemSelect"; // XATO TUZATILDI
import EmployeeSelect from "../../components/EmployeeSelect"; // XATO TUZATILDI
import api from "../../api"; // XATO TUZATILDI

const todayISO = () => new Date().toISOString().slice(0, 10);

export default function WarehousePageV2() {
  const [sana, setSana] = useState(todayISO());
  const [employee_id, setEmployeeId] = useState("");
  const [item_id, setItemId] = useState("");
  const [quantity, setQuantity] = useState("");
  const [msg, setMsg] = useState(null);
  const [err, setErr] = useState("");

  const canSave = employee_id && item_id && Number(quantity) > 0;

  const submit = async () => {
    setMsg(null); setErr("");
    try {
      await api.post("employees/take-product/v2/", {
        sana, employee_id, item_id, quantity: Number(quantity || 0),
      });
      setMsg("Chiqim saqlandi (Hodimga yozildi).");
      setQuantity("");
    } catch (e) {
      const m = e?.response?.data?.detail || "Saqlashda xatolik";
      setErr(typeof m === "string" ? m : JSON.stringify(m));
    }
  };

  return (
    <Container sx={{ mt: 3, mb: 6 }}>
      <Typography variant="h4" sx={{ mb: 1 }}>🌾 Ombor → Hodim</Typography>
      <Paper sx={{ p: 2 }}>
        <TextField type="date" label="Sana" value={sana} onChange={(e) => setSana(e.target.value)} InputLabelProps={{ shrink: true }} sx={{ my: 1 }} />
        <EmployeeSelect value={employee_id} onChange={(e) => setEmployeeId(e.target.value)} />
        <InventoryItemSelect value={item_id} onChange={(e) => setItemId(e.target.value)} />
        <TextField type="number" label="Miqdor" value={quantity} onChange={(e) => setQuantity(e.target.value)} fullWidth variant="standard" sx={{ my: 1 }} />
        {err && <Alert severity="error" sx={{ mt: 1 }}>{err}</Alert>}
        {msg && <Alert severity="success" sx={{ mt: 1 }}>{msg}</Alert>}
        <Button variant="contained" sx={{ mt: 2 }} disabled={!canSave} onClick={submit}>Saqlash</Button>
      </Paper>
    </Container>
  );
}
