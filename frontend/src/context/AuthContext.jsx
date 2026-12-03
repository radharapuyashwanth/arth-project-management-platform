import { createContext, useContext, useEffect, useState } from 'react';
import api from '../api';
const AuthContext = createContext(null);
export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);
  useEffect(() => { if (sessionStorage.getItem('access')) api.get('/auth/me/').then(r => setUser(r.data)).catch(() => { sessionStorage.clear(); }).finally(() => setLoading(false)); else setLoading(false); }, []);
  const login = async (email, password) => { const { data } = await api.post('/auth/login/', { email, password }); sessionStorage.setItem('access', data.access); sessionStorage.setItem('refresh', data.refresh); const me = await api.get('/auth/me/'); setUser(me.data); };
  const register = (payload) => api.post('/auth/register/', payload);
  const logout = async () => { const refresh = sessionStorage.getItem('refresh'); try { if (refresh) await api.post('/auth/logout/', { refresh }); } finally { sessionStorage.clear(); setUser(null); } };
  return <AuthContext.Provider value={{ user, loading, login, register, logout }}>{children}</AuthContext.Provider>;
}
export const useAuth = () => useContext(AuthContext);
