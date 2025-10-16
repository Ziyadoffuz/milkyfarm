import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { AppBar, Toolbar, Typography, Button, Box, Menu, MenuItem } from '@mui/material';
import { useAuth } from '../context/AuthContext';

function Navbar() {
  const { logoutUser } = useAuth();
  const [anchorEl, setAnchorEl] = useState(null);
  const open = Boolean(anchorEl);
  
  const handleMenu = (event) => setAnchorEl(event.currentTarget);
  const handleClose = () => setAnchorEl(null);

  return (
    <AppBar position="static">
      <Toolbar>
        <Typography variant="h6" component={Link} to="/" sx={{ flexGrow: 1, color: 'inherit', textDecoration: 'none' }}>
          Ferma Boshqaruv Tizimi
        </Typography>
        <Box>
          <Button color="inherit" component={Link} to="/">Hayvonlar</Button>
          
          {/* MOLIYA UCHUN OCHILADIGAN MENYU */}
          <Button color="inherit" onClick={handleMenu}>Moliya</Button>
          <Menu anchorEl={anchorEl} open={open} onClose={handleClose}>
            <MenuItem onClick={handleClose} component={Link} to="/moliya/dashboard">Dashboard</MenuItem>
            <MenuItem onClick={handleClose} component={Link} to="/moliya/tranzaksiyalar">Tranzaksiyalar</MenuItem>
            <MenuItem onClick={handleClose} component={Link} to="/moliya/qarzlar">Qarzdorlik</MenuItem>
             <MenuItem onClick={handleClose} component={Link} to="/moliya/xarajat">Xarajat qo‘shish</MenuItem>
  <MenuItem onClick={handleClose} component={Link} to="/moliya/transfer">Transfer (kassa → kassa)</MenuItem>
          </Menu>

          <Button color="inherit" onClick={logoutUser}>Chiqish</Button>
        </Box>
      </Toolbar>
    </AppBar>
  );
}
export default Navbar;