import { useMemo, useState } from "react";
import { 
  Container, Paper, Typography, TextField, Button, Stack, Divider, IconButton, Alert,
  Stepper, Step, StepLabel, StepContent, Box, Card, CardContent, Grid
} from "@mui/material";
import { Add, Delete, CheckCircleOutline, ArrowDownward, ArrowUpward } from "@mui/icons-material";
import api from "../../api";
import KassaSelect from "../../components/KassaSelect";
import KontragentSelect from "../../components/KontragentSelect";
import EmployeeSelect from "../../components/EmployeeSelect";

const n = (v) => Number(v || 0);
const fmt = (v, d = 2) => Number(v || 0).toFixed(d);
const todayISO = () => new Date().toISOString().slice(0, 10);

// Taqsimlash qatorlari uchun alohida komponent
const AllocationRow = ({ item, onChange, onRemove, isCustomer }) => (
  <Grid container spacing={2} alignItems="center" sx={{ mb: 1 }}>
    <Grid item xs={12} sm={6}>
      {isCustomer ? (
        <KontragentSelect value={item.kontragent_id} onChange={(e) => onChange({ ...item, kontragent_id: e.target.value })} />
      ) : (
        <EmployeeSelect value={item.employee_id} onChange={(e) => onChange({ ...item, employee_id: e.target.value })} />
      )}
    </Grid>
    <Grid item xs={10} sm={5}>
      <TextField
        type="number"
        label="Litr"
        variant="outlined"
        size="small"
        value={item.liters}
        onChange={(e) => onChange({ ...item, liters: e.target.value })}
        fullWidth
      />
    </Grid>
    <Grid item xs={2} sm={1}>
      <IconButton color="error" onClick={onRemove} aria-label="o'chirish">
        <Delete />
      </IconButton>
    </Grid>
  </Grid>
);

export default function MilkPageV2() {
  // Bosqichlar uchun state
  const [activeStep, setActiveStep] = useState(0);

  // 1-Qadam ma'lumotlari
  const [sana, setSana] = useState(todayISO());
  const [ertalab, setErtalab] = useState("");
  const [kechki, setKechki] = useState("");

  // 2-Qadam ma'lumotlari
  const [calves, setCalves] = useState("");
  const [internal, setInternal] = useState("");
  const [kassa, setKassa] = useState(""); // Taqsimot kassasi
  const [customers, setCustomers] = useState([]);
  const [employees, setEmployees] = useState([]);
  
  // Umumiy state'lar
  const [error, setError] = useState("");
  const [saving, setSaving] = useState(false);

  // Hisob-kitoblar
  const totalYield = useMemo(() => n(ertalab) + n(kechki), [ertalab, kechki]);
  const totalAllocated = useMemo(() => {
    const customerLiters = customers.reduce((sum, item) => sum + n(item.liters), 0);
    const employeeLiters = employees.reduce((sum, item) => sum + n(item.liters), 0);
    return n(calves) + n(internal) + customerLiters + employeeLiters;
  }, [calves, internal, customers, employees]);
  const remaining = totalYield - totalAllocated;

  const handleNext = () => {
    if (totalYield <= 0) {
      setError("Jami sog'im 0 dan katta bo'lishi kerak.");
      return;
    }
    setError("");
    setActiveStep(1);
  };

  const handleSubmit = async () => {
    if (totalAllocated > totalYield) {
      setError("Taqsimlangan sut miqdori jami sog'imdan ko'p bo'lishi mumkin emas.");
      return;
    }
    if (!kassa) {
      setError("Sotuvdan tushgan pul uchun kassani tanlang.");
      return;
    }
    setError("");
    setSaving(true);

    const payload = {
      sana,
      ertalab: ertalab || "0",
      kechki: kechki || "0",
      calves: calves || "0",
      internal: internal || "0",
      kassa_id: kassa,
      customers: customers.filter(c => c.kontragent_id && n(c.liters) > 0),
      employees: employees.filter(e => e.employee_id && n(e.liters) > 0),
    };

    try {
      await api.post("milk/daily-capture/v2/", payload);
      alert("Ma'lumotlar muvaffaqiyatli saqlandi!");
      // Formalarni tozalash
      setActiveStep(0);
      setErtalab("");
      setKechki("");
      setCalves("");
      setInternal("");
      setKassa("");
      setCustomers([]);
      setEmployees([]);
    } catch (e) {
      const errorData = e.response?.data;
      const errorMessages = errorData ? Object.entries(errorData).map(([key, value]) => `${key}: ${value}`).join('\n') : "Saqlashda xatolik yuz berdi.";
      setError(errorMessages);
    } finally {
      setSaving(false);
    }
  };

  return (
    <Container sx={{ mt: 3, mb: 6 }}>
      <Typography variant="h4" sx={{ mb: 2 }}>🥛 Kunlik Sut Hisoboti</Typography>
      {error && <Alert severity="error" sx={{ mb: 2, whiteSpace: 'pre-wrap' }}>{error}</Alert>}
      
      <Stepper activeStep={activeStep} orientation="vertical">
        {/* QADAM 1: JAMI SOG'IM */}
        <Step>
          <StepLabel>1-Qadam: Jami sog'imni kiritish</StepLabel>
          <StepContent>
            <Card variant="outlined">
              <CardContent>
                <Grid container spacing={2}>
                  <Grid item xs={12} sm={4}>
                    <TextField type="date" label="Sana" value={sana} onChange={(e) => setSana(e.target.value)} InputLabelProps={{ shrink: true }} fullWidth />
                  </Grid>
                  <Grid item xs={12} sm={4}>
                    <TextField type="number" label="Ertalab (litr)" value={ertalab} onChange={(e) => setErtalab(e.target.value)} fullWidth />
                  </Grid>
                  <Grid item xs={12} sm={4}>
                    <TextField type="number" label="Kechki (litr)" value={kechki} onChange={(e) => setKechki(e.target.value)} fullWidth />
                  </Grid>
                </Grid>
                <Typography variant="h6" sx={{ mt: 2 }}>Jami: <b>{fmt(totalYield)} litr</b></Typography>
              </CardContent>
            </Card>
            <Box sx={{ mt: 2 }}>
              <Button variant="contained" onClick={handleNext} disabled={totalYield <= 0} endIcon={<ArrowDownward />}>
                Keyingi Qadam
              </Button>
            </Box>
          </StepContent>
        </Step>

        {/* QADAM 2: TAQSIMLASH */}
        <Step>
          <StepLabel>2-Qadam: Sutni taqsimlash</StepLabel>
          <StepContent>
            <Card variant="outlined">
              <CardContent>
                <Typography variant="h5" gutterBottom>Taqsimot</Typography>
                <Stack direction="row" spacing={2} sx={{ mb: 2, p: 2, background: '#f5f5f5', borderRadius: 1 }}>
                    <Typography>Jami sog'im: <b>{fmt(totalYield)} l</b></Typography>
                    <Divider orientation="vertical" flexItem />
                    <Typography>Taqsimlandi: <b>{fmt(totalAllocated)} l</b></Typography>
                    <Divider orientation="vertical" flexItem />
                    <Typography>Qoldiq: <b style={{ color: remaining < 0 ? "crimson" : "green" }}>{fmt(remaining)} l</b></Typography>
                </Stack>
                
                <Grid container spacing={2} sx={{ mb: 2 }}>
                  <Grid item xs={12} sm={6}>
                     <TextField type="number" label="Buzoqlar uchun (l)" value={calves} onChange={(e) => setCalves(e.target.value)} fullWidth />
                  </Grid>
                   <Grid item xs={12} sm={6}>
                     <TextField type="number" label="Ichki ehtiyoj uchun (l)" value={internal} onChange={(e) => setInternal(e.target.value)} fullWidth />
                  </Grid>
                </Grid>
                
                <Divider sx={{ my: 2 }}>Sotuv va Xodimlar</Divider>
                
                <KassaSelect label="Sotuvdan tushgan pul uchun kassa" value={kassa} onChange={(e) => setKassa(e.target.value)} required={true} />
                
                <Typography variant="h6" sx={{ mt: 2 }}>Mijozlarga sotuv</Typography>
                {customers.map((item, index) => (
                    <AllocationRow key={index} item={item} isCustomer={true} 
                        onChange={(newItem) => setCustomers(customers.map((i, idx) => idx === index ? newItem : i))}
                        onRemove={() => setCustomers(customers.filter((_, idx) => idx !== index))}
                    />
                ))}
                <Button startIcon={<Add />} onClick={() => setCustomers([...customers, {kontragent_id: "", liters: ""}])}>Mijoz qo'shish</Button>

                <Typography variant="h6" sx={{ mt: 2 }}>Xodimlarga berildi</Typography>
                {employees.map((item, index) => (
                    <AllocationRow key={index} item={item} isCustomer={false} 
                        onChange={(newItem) => setEmployees(employees.map((i, idx) => idx === index ? newItem : i))}
                        onRemove={() => setEmployees(employees.filter((_, idx) => idx !== index))}
                    />
                ))}
                <Button startIcon={<Add />} onClick={() => setEmployees([...employees, {employee_id: "", liters: ""}])}>Xodim qo'shish</Button>
              </CardContent>
            </Card>
            <Box sx={{ mt: 2 }}>
              <Button onClick={() => setActiveStep(0)} sx={{ mr: 1 }} startIcon={<ArrowUpward />}>
                Orqaga
              </Button>
              <Button variant="contained" onClick={handleSubmit} disabled={saving} endIcon={<CheckCircleOutline />}>
                {saving ? "Saqlanmoqda..." : "Yakunlash va Saqlash"}
              </Button>
            </Box>
          </StepContent>
        </Step>
      </Stepper>
    </Container>
  );
}

