import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext'; // XATO TUZATILDI
import {
  Container, Box, TextField, Button, Typography,
  Alert, CircularProgress, Paper
} from '@mui/material';

function LoginPage() {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState(null);

  const navigate = useNavigate();
  const { authToken, loginUser } = useAuth();

  useEffect(() => {
    if (authToken) navigate('/', { replace: true });
  }, [authToken, navigate]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError(null);
    setSubmitting(true);
    try {
      await loginUser(username, password);
      navigate('/', { replace: true });
    } catch (err) {
      const msg =
        err?.response?.data?.non_field_errors?.[0] ||
        err?.response?.data?.detail ||
        err?.message ||
        "Login yoki parol noto'g'ri!";
      setError(msg);
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <Container component="main" maxWidth="xs">
      <Box sx={{ mt: 10 }}>
        <Paper elevation={3} sx={{ p: 4 }}>
          <Typography component="h1" variant="h5" align="center" gutterBottom>
            Tizimga kirish
          </Typography>

          {error && <Alert severity="error" sx={{ mb: 2 }}>{error}</Alert>}

          <Box component="form" onSubmit={handleSubmit}>
            <TextField
              margin="normal" required fullWidth
              id="username" label="Login" name="username"
              autoComplete="username" autoFocus
              value={username} onChange={(e) => setUsername(e.target.value)}
            />
            <TextField
              margin="normal" required fullWidth
              id="password" name="password" label="Parol"
              type="password" autoComplete="current-password"
              value={password} onChange={(e) => setPassword(e.target.value)}
            />
            <Button
              type="submit" fullWidth variant="contained"
              disabled={submitting} sx={{ mt: 3 }}
            >
              {submitting ? <CircularProgress size={22} sx={{ color: 'white' }}/> : 'KIRISH'}
            </Button>
          </Box>
        </Paper>
      </Box>
    </Container>
  );
}

export default LoginPage;
