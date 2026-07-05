import axios from 'axios';
import { io } from 'socket.io-client';

const API_URL = 'http://localhost:8000';

const api = axios.create({
  baseURL: API_URL,
});

// Interceptor to inject bearer JWT token
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Configure Socket.IO socket
export const socket = io(API_URL, {
  autoConnect: false,
});

export default api;
export { API_URL };
