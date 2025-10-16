// src/pages/animals/AnimalDetailPage.jsx
import React, { useState, useEffect, useCallback } from 'react';
import { useParams, Link } from 'react-router-dom';
import api from '../../api';
import { toArray } from '../../utils/toArray';
import {
  Container, Typography, Paper, CircularProgress, Alert, Button,
  List, ListItem, ListItemText, Divider, Grid, Box, AppBar, Toolbar
} from '@mui/material';

function AnimalDetailPage() {
  const { tagNumber } = useParams();

  const [animal, setAnimal] = useState(null);
  const [healthRecords, setHealthRecords] = useState([]);
  const [milkYields, setMilkYields] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError]   = useState(null);

  // tagNumber (masalan, "A-123" yoki "42") bilan hayvonni topish:
  // 1) Agar raqam bo'lsa: /animals/{id}/ ga uramiz
  // 2) Aks holda: /animals/?search=tagNumber dan birinchi topilganini olamiz
  // 3) Agar birinchi urinish (id) 404 qaytsa, search bilan fallback qilamiz (va aksincha)
  const fetchAnimalCore = useCallback(async () => {
    const isNumeric = /^\d+$/.test(String(tagNumber).trim());
    // helper
    const getById = async (id) => api.get(`animals/${id}/`).then(r => r.data);
    const searchOne = async (q) => {
      // DRF pagination bo'lsa ham, toArray normalizatsiya qiladi
      const { data } = await api.get(`animals/`, { params: { search: q } });
      const arr = toArray(data);
      return arr[0] || null;
    };

    // 1-urinish
    if (isNumeric) {
      try {
        return await getById(tagNumber);
      } catch (e) {
        // fallback: search bilan
        return await searchOne(tagNumber);
      }
    } else {
      const found = await searchOne(tagNumber);
      if (found) return found;
      // fallback: agar baribir topilmasa va tagNumber raqamga o'xshasa, id bilan urinib ko'ramiz
      if (/^\d+$/.test(tagNumber)) {
        try { return await getById(tagNumber); } catch { /* pass */ }
      }
      return null;
    }
  }, [tagNumber]);

  const fetchAnimalDetails = useCallback(async () => {
    try {
      setLoading(true);
      setError(null);

      const a = await fetchAnimalCore();
      if (!a) { setAnimal(null); return; }
      setAnimal(a);

      const animalId = a.id;

      // Health
      const [healthRes, milkRes] = await Promise.all([
        api.get(`health-records/`, { params: { animal: animalId } }),
        a.gender === 'urgʻochi' ? api.get(`milk-yields/`, { params: { cow: animalId } }) : Promise.resolve({ data: [] })
      ]);

      setHealthRecords(toArray(healthRes.data));
      setMilkYields(toArray(milkRes.data));
    } catch (err) {
      console.error(err);
      setError("Ma'lumotlarni yuklashda xatolik yuz berdi.");
    } finally {
      setLoading(false);
    }
  }, [fetchAnimalCore]);

  useEffect(() => {
    fetchAnimalDetails();
  }, [fetchAnimalDetails]);

  if (loading) {
    return (
      <Container sx={{ mt: 4, textAlign: 'center' }}>
        <CircularProgress />
      </Container>
    );
  }

  if (error) {
    return (
      <Container sx={{ mt: 4 }}>
        <Alert severity="error">{error}</Alert>
        <Box mt={2}>
          <Button component={Link} to="/" variant="contained">&larr; Ro‘yxatga qaytish</Button>
        </Box>
      </Container>
    );
  }

  if (!animal) {
    return (
      <Container sx={{ mt: 4 }}>
        <Alert severity="info">Hayvon topilmadi.</Alert>
        <Box mt={2}>
          <Button component={Link} to="/" variant="contained">&larr; Ro‘yxatga qaytish</Button>
        </Box>
      </Container>
    );
  }

  return (
    <>
      <AppBar position="static">
        <Toolbar>
          <Typography variant="h6" component="div">
            Hayvon Pasporti: {animal.tag_number || animal.id}
          </Typography>
        </Toolbar>
      </AppBar>

      <Container sx={{ mt: 4, mb: 4 }}>
        <Box mb={2}>
          <Button component={Link} to="/" variant="contained">
            &larr; Barcha Hayvonlar Ro'yxatiga Qaytish
          </Button>
        </Box>

        <Grid container spacing={3}>
          <Grid item xs={12} md={6}>
            <Paper sx={{ p: 3, height: '100%' }}>
              <Typography variant="h5" gutterBottom>Asosiy Ma'lumotlar</Typography>
              <Divider sx={{ mb: 2 }} />
              <Typography><b>Birka:</b> {animal.tag_number || '-'}</Typography>
              <Typography><b>Laqabi:</b> {animal.name || 'Kiritilmagan'}</Typography>
              <Typography><b>Zoti:</b> {animal.breed || '-'}</Typography>
              <Typography><b>Jinsi:</b> {animal.gender || '-'}</Typography>
              <Typography><b>Statusi:</b> {animal.status || '-'}</Typography>
              <Typography><b>Tug'ilgan sana:</b> {animal.birth_date || '-'}</Typography>
              <Typography><b>Onasi (ID):</b> {animal.mother ?? 'Noma`lum'}</Typography>
              <Typography><b>Otasi (ID):</b> {animal.father ?? 'Noma`lum'}</Typography>
            </Paper>
          </Grid>

          <Grid item xs={12} md={6}>
            <Paper sx={{ p: 3, height: '100%' }}>
              <Typography variant="h5" gutterBottom>Tibbiy Tarixi</Typography>
              <Divider sx={{ mb: 1 }} />
              <List dense>
                {healthRecords.length > 0 ? healthRecords.map((rec) => (
                  <ListItem key={rec.id} disableGutters>
                    <ListItemText
                      primary={`${rec.event_date}: ${rec.event_type}`}
                      secondary={rec.description}
                    />
                  </ListItem>
                )) : (
                  <Typography variant="body2">Tibbiy qaydlar topilmadi.</Typography>
                )}
              </List>
            </Paper>
          </Grid>

          {animal.gender === 'urgʻochi' && (
            <Grid item xs={12}>
              <Paper sx={{ p: 3 }}>
                <Typography variant="h5" gutterBottom>Sut Jurnali</Typography>
                <Divider sx={{ mb: 1 }} />
                <List dense>
                  {milkYields.length > 0 ? milkYields.map((rec) => (
                    <ListItem key={rec.id} disableGutters>
                      <ListItemText
                        primary={`${rec.yield_date}: ${rec.amount_liters} litr`}
                      />
                    </ListItem>
                  )) : (
                    <Typography variant="body2">Sut sog'imlari qayd etilmagan.</Typography>
                  )}
                </List>
              </Paper>
            </Grid>
          )}
        </Grid>
      </Container>
    </>
  );
}

export default AnimalDetailPage;
