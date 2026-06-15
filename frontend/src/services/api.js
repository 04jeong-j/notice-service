import axios from 'axios';
import { API_BASE_URL } from '../utils/constants';

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json'
  }
});

export const userAPI = {
  register: (token) => api.post('/users', { token }),
  getUser: (userId) => api.get(`/users/${userId}`),
};

export const keywordAPI = {
  getKeywords: (userId) => api.get(`/users/${userId}/keywords`),
  addKeyword: (userId, keywordText) =>
    api.post(`/users/${userId}/keywords`, { keywordText }),
  updateKeyword: (userId, keywordId, keywordText) =>
    api.put(`/users/${userId}/keywords/${keywordId}`, { keywordText }),
  deleteKeyword: (keywordId) => api.delete(`/keywords/${keywordId}`),
};

export const historyAPI = {
  getHistories: (userId) => api.get(`/users/${userId}/histories`),
};

export const devAPI = {
  createTestNotice: (title, content, boardCode = 'TEST') =>
    api.post('/dev/test-notices', { title, content, boardCode }),
};

export default api;
