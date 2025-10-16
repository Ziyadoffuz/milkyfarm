// src/pages/staff/StaffFinanceLayout.jsx
import { Outlet, NavLink, useLocation } from "react-router-dom";
import { Box, Tabs, Tab, Paper, Typography } from "@mui/material";

function a11yProps(index) { return { id: `tab-${index}`, "aria-controls": `tabpanel-${index}` }; }

export default function StaffFinanceLayout() {
  const { pathname } = useLocation();
  const routes = ["/staff/milk", "/staff/warehouse", "/staff/cash", "/staff/close"];
  const current = routes.findIndex(r => pathname.startsWith(r));
  const value = current === -1 ? 0 : current;

  return (
    <Box sx={{ mt: 2 }}>
      <Typography variant="h4" sx={{ mb: 1 }}>👨‍🌾 Ishchilar moliyasi</Typography>
      <Paper sx={{ mb: 2 }}>
        <Tabs value={value} variant="scrollable" scrollButtons allowScrollButtonsMobile>
          <Tab label="🥛 Sut so‘g‘imi" component={NavLink} to="/staff/milk" {...a11yProps(0)} />
          <Tab label="🌾 Ombor → Hodim" component={NavLink} to="/staff/warehouse" {...a11yProps(1)} />
          <Tab label="💵 Pul (Avans)" component={NavLink} to="/staff/cash" {...a11yProps(2)} />
          <Tab label="📅 Oy yakuni" component={NavLink} to="/staff/close" {...a11yProps(3)} />
        </Tabs>
      </Paper>

      <Outlet />
    </Box>
  );
}
