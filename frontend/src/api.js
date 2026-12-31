import axios from 'axios';
const configuredApiBase = (import.meta.env.VITE_API_BASE_URL || import.meta.env.VITE_API_URL || '').trim();
const defaultApiBase = import.meta.env.DEV ? 'http://127.0.0.1:8000/api' : 'https://backend-ja3y.onrender.com/api';
const trimmedApiBase = (configuredApiBase || defaultApiBase).trim().replace(/\/+$/, '');
const baseURL = /\/api$/i.test(trimmedApiBase) ? trimmedApiBase : `${trimmedApiBase}/api`;
const api = axios.create({ baseURL });
export const mediaUrl = path => {
  if (!path) return '';
  if (/^(?:https?:)?\/\//i.test(path) || /^(?:data|blob):/i.test(path)) return path;
  const origin = baseURL.replace(/\/api$/i, '');
  return `${origin}${path.startsWith('/') ? path : `/${path}`}`;
};
api.interceptors.request.use(config => { const token = localStorage.getItem('eshwar_access'); if (token) config.headers.Authorization = `Bearer ${token}`; return config; });
api.interceptors.response.use(r => r, async error => { const original = error.config; if (error.response?.status === 401 && !original._retried) { const refresh = localStorage.getItem('eshwar_refresh'); if (refresh) { original._retried = true; try { const result = await axios.post(`${api.defaults.baseURL}/auth/token/refresh/`, { refresh }); localStorage.setItem('eshwar_access', result.data.access); if (result.data.refresh) localStorage.setItem('eshwar_refresh', result.data.refresh); original.headers.Authorization = `Bearer ${result.data.access}`; return api(original); } catch { localStorage.removeItem('eshwar_access'); localStorage.removeItem('eshwar_refresh'); localStorage.removeItem('eshwar_user'); } } } return Promise.reject(error); });
export const messageOf = e => e?.response?.data?.detail || (typeof e?.response?.data === 'object' ? Object.values(e.response.data).flat().join(' ') : null) || 'Something went wrong. Please try again.';
export default api;
