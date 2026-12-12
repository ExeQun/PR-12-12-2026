import axios from 'axios';

const api = axios.create({
  baseURL: 'http://127.0.0.1:8000/api/',
  headers: { 'Content-Type': 'application/json' }
});

// Добавляем JWT токен к каждому запросу
api.interceptors.request.use(config => {
  const token = localStorage.getItem('access_token');
  
  // ОТПРАВЛЯЕМ ТОКЕН ТОЛЬКО ЕСЛИ ОН НЕ ФЕЙКОВЫЙ
  if (token && token !== 'fake-token') {
    config.headers.Authorization = `Bearer ${token}`;
  }
  
  // Для FormData убираем Content-Type, чтобы браузер сам выставил boundary
  if (config.data instanceof FormData) {
    delete config.headers['Content-Type'];
  }
  return config;
});

export default api;