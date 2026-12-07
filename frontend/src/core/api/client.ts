/* Core API client for CampusBot */
import axios from 'axios';

export const apiClient = axios.create({
  baseURL: process.env.EXPO_PUBLIC_API_BASE_URL || 'http://localhost:8000',
  headers: {
    'Content-Type': 'application/json',
  },
});

/** Interceptor pour gérer les erreurs communes */
apiClient.interceptors.response.use(
  (response) => response.data,
  (error) => {
    if (!error.response) {
      return Promise.reject({
        type: 'NETWORK_ERROR',
        message: 'Network error - check your connection',
      });
    }
    return Promise.reject({
      type: 'API_ERROR',
      status: error.response.status,
      message: error.response.data?.detail || error.response.statusText,
    });
  }
);