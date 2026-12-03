import axios from 'axios';
const api = axios.create({ baseURL: import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api' });
api.interceptors.request.use((config) => {
  const token = sessionStorage.getItem('access');
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});
api.interceptors.response.use((response) => response, async (error) => {
  const original = error.config;
  if (error.response?.status === 401 && !original?._retry && sessionStorage.getItem('refresh') && !original.url?.includes('/auth/')) {
    original._retry = true;
    try {
      const result = await axios.post(`${api.defaults.baseURL}/auth/refresh/`, { refresh: sessionStorage.getItem('refresh') });
      sessionStorage.setItem('access', result.data.access);
      if (result.data.refresh) sessionStorage.setItem('refresh', result.data.refresh);
      original.headers.Authorization = `Bearer ${result.data.access}`;
      return api(original);
    } catch { sessionStorage.clear(); window.location.assign('/login'); }
  }
  return Promise.reject(error);
});
export default api;
