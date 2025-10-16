import React, { useState, useEffect, useCallback } from 'react';
import { Link } from 'react-router-dom';
import api from '../../api';
import { toArray } from '../../utils/toArray'; // <-- YANGI
import {
  Table, TableBody, TableCell, TableContainer, TableHead, TableRow, Paper,
  Container, CircularProgress, Alert, Button, Box,
  Dialog, DialogActions, DialogContent, DialogTitle, TextField,
  IconButton, Select, MenuItem, FormControl, InputLabel, OutlinedInput
} from '@mui/material';
import DeleteIcon from '@mui/icons-material/Delete';
import EditIcon from '@mui/icons-material/Edit';

function AnimalListPage() {
  const [animals, setAnimals] = useState([]);     // massiv bilan boshlaymiz
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [open, setOpen] = useState(false);
  const [editingAnimal, setEditingAnimal] = useState(null);

  const [formData, setFormData] = useState({
    tag_number: '', name: '', breed: '', birth_date: '', gender: '',
    status: 'buzoq', entry_type: 'tugilgan', notes: '', groups: []
  });

  const [groups, setGroups] = useState([]);      // massiv
  const [searchTerm, setSearchTerm] = useState('');

  const fetchData = useCallback(async () => {
    try {
      setLoading(true);
      setError(null);
      const params = {};
      if (searchTerm) params.search = searchTerm;

      const [animalsRes, groupsRes] = await Promise.all([
        api.get('animals/', { params }),
        api.get('animal-groups/'),
      ]);

      setAnimals(toArray(animalsRes.data));      // <-- NORMALIZE
      setGroups(toArray(groupsRes.data));        // <-- NORMALIZE
    } catch (err) {
      setError(err?.response?.data?.detail || err.message);
    } finally {
      setLoading(false);
    }
  }, [searchTerm]);

  useEffect(() => {
    const t = setTimeout(fetchData, 300);        // debounce
    return () => clearTimeout(t);
  }, [fetchData]);

  const handleOpen = (animal = null) => {
    setEditingAnimal(animal);
    if (animal) {
      setFormData({
        tag_number: animal.tag_number || '',
        name: animal.name || '',
        breed: animal.breed || '',
        birth_date: animal.birth_date || '',
        gender: animal.gender || '',
        status: animal.status || 'buzoq',
        entry_type: animal.entry_type || 'tugilgan',
        notes: animal.notes || '',
        // API'dan groups may be array of {id,name} yoki id'lar bo'lishi mumkin
        groups: Array.isArray(animal.groups) ? animal.groups.map(g => (typeof g === 'object' ? g.id : g)) : [],
      });
    } else {
      setFormData({
        tag_number: '', name: '', breed: '', birth_date: '', gender: '',
        status: 'buzoq', entry_type: 'tugilgan', notes: '', groups: []
      });
    }
    setOpen(true);
  };

  const handleClose = () => { setOpen(false); setEditingAnimal(null); };

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({ ...prev, [name]: value }));
  };

  const handleSubmit = async () => {
    const { groups: g, ...rest } = formData;
    const payload = { ...rest, group_ids: g.map(x => (typeof x === 'object' ? x.id : x)) };

    try {
      if (editingAnimal) {
        // AGAR backend lookup_field='tag_number' bo'lsa, tag_number bilan qoldiring:
        // await api.put(`animals/${editingAnimal.tag_number}/`, payload);

        // Standart DRF (pk=id) bo'lsa — id bilan PUT qilamiz:
        await api.put(`animals/${editingAnimal.id}/`, payload);
      } else {
        await api.post('animals/', { ...payload, is_active: true });
      }
      fetchData();
      handleClose();
    } catch (err) {
      const errorData = err.response?.data;
      const msg = errorData ? JSON.stringify(errorData) : 'Xatolik!';
      alert(`Ma'lumot saqlanmadi: ${msg}`);
      console.error(err);
    }
  };

  const handleDelete = async (identifier) => {
    if (!window.confirm(`'${identifier}' hayvon o‘chirilsinmi?`)) return;
    try {
      // AGAR lookup_field='tag_number' bo'lsa:
      // await api.delete(`animals/${identifier}/`);

      // DRF pk=id bo'lsa:
      await api.delete(`animals/${identifier}/`);
      fetchData();
    } catch (err) {
      alert("O'chirishda xatolik yuz berdi!");
      console.error(err);
    }
  };

  return (
    <Container sx={{ mt: 4 }}>
      <Box sx={{ display: 'flex', gap: 2, mb: 3 }}>
        <TextField
          label="Qidiruv (birka, laqab, zot)"
          variant="outlined" size="small" sx={{ flexGrow: 1 }}
          value={searchTerm} onChange={(e) => setSearchTerm(e.target.value)}
        />
        <Button variant="contained" onClick={() => handleOpen()}>
          + Yangi Hayvon Qo'shish
        </Button>
      </Box>

      {loading && (
        <Box sx={{ display: 'flex', justifyContent: 'center', my: 4 }}>
          <CircularProgress />
        </Box>
      )}

      {error && <Alert severity="error">Xatolik: {error}</Alert>}

      {!loading && !error && (
        <TableContainer component={Paper}>
          <Table>
            <TableHead>
              <TableRow>
                <TableCell><b>Birka Raqami</b></TableCell>
                <TableCell><b>Laqabi</b></TableCell>
                <TableCell><b>Statusi</b></TableCell>
                <TableCell><b>Zoti</b></TableCell>
                <TableCell align="right"><b>Amallar</b></TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {(animals || []).map((a) => (
                <TableRow key={a.id}>
                  <TableCell>
                    {/* Detal yo'lingizga moslang */}
                    <Link to={`/animal/${a.id}`}>{a.tag_number || a.id}</Link>
                  </TableCell>
                  <TableCell>{a.name || '-'}</TableCell>
                  <TableCell>{a.status || '-'}</TableCell>
                  <TableCell>{a.breed || '-'}</TableCell>
                  <TableCell align="right">
                    <IconButton onClick={() => handleOpen(a)} color="primary" size="small"><EditIcon /></IconButton>
                    <IconButton onClick={() => handleDelete(a.id)} color="error" size="small"><DeleteIcon /></IconButton>
                    {/* Agar lookup_field=tag_number bo'lsa: handleDelete(a.tag_number) */}
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </TableContainer>
      )}

      <Dialog open={open} onClose={handleClose} fullWidth maxWidth="sm">
        <DialogTitle>{editingAnimal ? "Hayvonni Tahrirlash" : "Yangi Hayvon Qo'shish"}</DialogTitle>
        <DialogContent>
          <TextField
            autoFocus margin="dense" name="tag_number" label="Birka Raqami"
            fullWidth variant="standard"
            value={formData.tag_number} onChange={handleInputChange} disabled={!!editingAnimal}
          />
          <TextField margin="dense" name="name" label="Laqabi" fullWidth variant="standard"
            value={formData.name} onChange={handleInputChange} />
          <FormControl fullWidth margin="dense" variant="standard">
            <InputLabel>Statusi</InputLabel>
            <Select name="status" value={formData.status} onChange={handleInputChange} label="Statusi">
              <MenuItem value="buzoq">Buzoq</MenuItem>
              <MenuItem value="gʻunajin">Gʻunajin</MenuItem>
              <MenuItem value="novvos">Novvos</MenuItem>
              <MenuItem value="sogin_sigir">Sogʻin Sigir</MenuItem>
              <MenuItem value="bogoz_sigir">Boʻgʻoz Sigir</MenuItem>
              <MenuItem value="quruq_sigir">Quruqdagi Sigir</MenuItem>
              <MenuItem value="naslli_buqa">Naslli Buqa</MenuItem>
            </Select>
          </FormControl>
          <FormControl fullWidth margin="dense" variant="standard">
            <InputLabel>Kirim Turi</InputLabel>
            <Select name="entry_type" value={formData.entry_type} onChange={handleInputChange} label="Kirim Turi">
              <MenuItem value="tugilgan">Fermada tugʻilgan</MenuItem>
              <MenuItem value="sotib_olingan">Sotib olingan</MenuItem>
            </Select>
          </FormControl>
          <TextField margin="dense" name="breed" label="Zoti" fullWidth variant="standard"
            value={formData.breed} onChange={handleInputChange} />
          <TextField margin="dense" name="birth_date" label="Tug'ilgan Sana" type="date" fullWidth variant="standard"
            value={formData.birth_date} InputLabelProps={{ shrink: true }} onChange={handleInputChange} />
          <FormControl fullWidth margin="dense" variant="standard">
            <InputLabel>Jinsi</InputLabel>
            <Select name="gender" value={formData.gender} onChange={handleInputChange} label="Jinsi">
              <MenuItem value="erkak">Erkak</MenuItem>
              <MenuItem value="urgʻochi">Urgʻochi</MenuItem>
            </Select>
          </FormControl>
          <FormControl fullWidth margin="dense" variant="standard">
            <InputLabel>Guruhlari</InputLabel>
            <Select
              name="groups"
              multiple
              value={formData.groups}
              onChange={handleInputChange}
              input={<OutlinedInput label="Guruhlari" />}
            >
              {(groups || []).map((g) => (
                <MenuItem key={g.id} value={g.id}>{g.name}</MenuItem>
              ))}
            </Select>
          </FormControl>
          <TextField margin="dense" name="notes" label="Izohlar" fullWidth multiline rows={2}
            variant="standard" value={formData.notes} onChange={handleInputChange} />
        </DialogContent>
        <DialogActions>
          <Button onClick={handleClose}>Bekor Qilish</Button>
          <Button onClick={handleSubmit}>Saqlash</Button>
        </DialogActions>
      </Dialog>
    </Container>
  );
}

export default AnimalListPage;
