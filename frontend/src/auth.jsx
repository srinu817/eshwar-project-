import React, { createContext, useContext, useState } from 'react';
import { Navigate, useLocation } from 'react-router-dom';
import api from './api';
const AuthContext = createContext(null);
export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => { try { return JSON.parse(localStorage.getItem('eshwar_user')); } catch { return null; } });
  const login = async (credentials, audience) => { const { data } = await api.post('/auth/login/', { ...credentials, audience }); localStorage.setItem('eshwar_access', data.access); localStorage.setItem('eshwar_refresh', data.refresh); localStorage.setItem('eshwar_user', JSON.stringify(data.user)); setUser(data.user); return data.user; };
  const logout = () => { localStorage.removeItem('eshwar_access'); localStorage.removeItem('eshwar_refresh'); localStorage.removeItem('eshwar_user'); setUser(null); };
  return <AuthContext.Provider value={{ user, login, logout }}>{children}</AuthContext.Provider>;
}
export const useAuth = () => useContext(AuthContext);
export function CustomerProtectedRoute({ children }) { const { user } = useAuth(); const loc = useLocation(); if (!user) return <Navigate to="/login" state={{ from: loc.pathname }} replace />; if (user.role !== 'CUSTOMER') return <Navigate to="/admin/login" replace />; return children; }
export function AdminProtectedRoute({ children }) { const { user } = useAuth(); if (!user) return <Navigate to="/admin/login" replace />; if (!['ADMIN','SUPERADMIN'].includes(user.role)) return <Navigate to="/" replace />; return children; }
export function SuperAdminProtectedRoute({ children }) { const { user } = useAuth(); if (!user) return <Navigate to="/admin/login" replace />; return user.role === 'SUPERADMIN' ? children : <Navigate to="/admin/dashboard" replace />; }
