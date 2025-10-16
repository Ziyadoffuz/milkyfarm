import axios from 'axios';

function withTrailingSlash(u) { return u && !u.endsWith('/') ? u + '/' : (u || '/'); }

const base =
  process.env.REACT_APP_API_URL ||
  'http://127.0.0.1:8000/api/v1/';

const api = axios.create({
  baseURL: withTrailingSlash(base),
  timeout: 15000,
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('authToken');
  if (token) config.headers.Authorization = `Token ${token}`;
  return config;
});

api.interceptors.response.use(
  (r) => r,
  (error) => {
    if (error?.response?.status === 401) {
      localStorage.removeItem('authToken');
      window.location.href = '/login?expired=1';
    }
    return Promise.reject(error);
  }
);

export default api;
