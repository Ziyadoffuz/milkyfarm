import React, { createContext, useState, useEffect, useContext } from 'react';
import { useNavigate } from 'react-router-dom';
import api from '../api';

const AuthContext = createContext();
export const useAuth = () => useContext(AuthContext);

export const AuthProvider = ({ children }) => {
  const [authToken, setAuthToken] = useState(() => localStorage.getItem('authToken'));
  const [loading, setLoading] = useState(true);
  const navigate = useNavigate();

  useEffect(() => {
    setLoading(false);
  }, []);

  // faqat username, password qabul qiladi va token qaytaradi
  const loginUser = async (username, password) => {
    const { data } = await api.post('get-token/', { username, password });
    const token = data?.token;
    if (!token) throw new Error('Token olinmadi');

    setAuthToken(token);
    localStorage.setItem('authToken', token);
    localStorage.setItem('username', username);
    return token;
  };

  const logoutUser = () => {
    setAuthToken(null);
    localStorage.removeItem('authToken');
    localStorage.removeItem('username');
    navigate('/login');
  };

  const value = { authToken, loading, loginUser, logoutUser };
  return (
    <AuthContext.Provider value={value}>
      {!loading && children}
    </AuthContext.Provider>
  );
};
