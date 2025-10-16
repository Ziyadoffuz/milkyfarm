import React from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import Navbar from './components/Navbar';

// YANGILANGAN IMPORT YO'LLARI
import AnimalListPage from './pages/animal/AnimalListPage';
import AnimalDetailPage from './pages/animal/AnimalDetailPage';
import LoginPage from './pages/auth/LoginPage';
import MoliyaDashboardPage from './pages/financial/MoliyaDashboardPage';
import MoliyaPage from './pages/financial/MoliyaPage';
import QarzdorlikPage from './pages/financial/QarzdorlikPage';
import XarajatCreatePage from './pages/financial/XarajatCreatePage';
import TransferCreatePage from './pages/financial/TransferCreatePage';
import StaffFinanceLayout from './pages/staff/StaffFinanceLayout';
import MilkPageV2 from './pages/staff/MilkPageV2';
import WarehousePageV2 from './pages/staff/WarehousePageV2';
import EmployeeFinancePage from './pages/staff/EmployeeFinancePage';
import MonthClosePage from './pages/staff/MonthClosePage';
import EmployeeDetailPage from './pages/staff/EmployeeDetailPage';


import { useAuth } from './context/AuthContext';
import { CircularProgress, Box } from '@mui/material';

function PrivateRoute({ children }) {
  const { authToken, loading } = useAuth();
  if (loading) {
    return (
      <Box sx={{ display: 'flex', justifyContent: 'center', mt: 5 }}>
        <CircularProgress />
      </Box>
    );
  }
  return authToken ? children : <Navigate to="/login" />;
}

export default function App() {
  const { authToken } = useAuth();

  return (
    <>
      {authToken && <Navbar />}

      <Routes>
        {/* Auth */}
        <Route path="/login" element={<LoginPage />} />

        {/* Asosiy bo'limlar */}
        <Route path="/" element={<PrivateRoute><AnimalListPage /></PrivateRoute>} />
        <Route path="/animal/:tagNumber" element={<PrivateRoute><AnimalDetailPage /></PrivateRoute>} />
        
        {/* Moliya bo'limi */}
        <Route path="/moliya/dashboard" element={<PrivateRoute><MoliyaDashboardPage /></PrivateRoute>} />
        <Route path="/moliya/tranzaksiyalar" element={<PrivateRoute><MoliyaPage /></PrivateRoute>} />
        <Route path="/moliya/qarzlar" element={<PrivateRoute><QarzdorlikPage /></PrivateRoute>} />
        <Route path="/moliya/xarajat" element={<PrivateRoute><XarajatCreatePage /></PrivateRoute>} />
        <Route path="/moliya/transfer" element={<PrivateRoute><TransferCreatePage /></PrivateRoute>} />

        {/* Xodimlar moliyasi bo'limi (tabs bilan) */}
        <Route
          path="/staff"
          element={<PrivateRoute><StaffFinanceLayout /></PrivateRoute>}
        >
          <Route index element={<Navigate to="milk" replace />} />
          <Route path="/staff/:id" element={<EmployeeDetailPage />} />
          <Route path="milk" element={<MilkPageV2 />} />
          <Route path="warehouse" element={<WarehousePageV2 />} />
          <Route path="cash" element={<EmployeeFinancePage />} />
          <Route path="close" element={<MonthClosePage />} />
        </Route>

        {/* Boshqa barcha manzillar uchun asosiy sahifaga yo'naltirish */}
        <Route path="*" element={<Navigate to="/" />} />
      </Routes>
    </>
  );
}
