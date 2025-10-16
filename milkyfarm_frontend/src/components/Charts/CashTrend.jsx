// src/components/Charts/CashTrend.jsx
import React from 'react';
import { LineChart, Line, XAxis, YAxis, Tooltip, CartesianGrid, ResponsiveContainer } from 'recharts';

export default function CashTrend({ data }) {
  return (
    <div style={{ width: '100%', height: 300 }}>
      <ResponsiveContainer>
        <LineChart data={data}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis dataKey="month" />
          <YAxis />
          <Tooltip />
          <Line type="monotone" dataKey="running" name="Yig‘indi balans" />
          <Line type="monotone" dataKey="delta" name="Oylik o‘zgarish" />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
