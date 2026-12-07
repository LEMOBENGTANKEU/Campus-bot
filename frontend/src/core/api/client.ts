/* Core API client for CampusBot */
import axios, { type AxiosAdapter, type AxiosRequestConfig } from 'axios';
import { isMockMode } from '@/core/config/env';
import { executeMockRequest } from '@/mocks/engine';

export const apiClient = axios.create({
  baseURL: process.env.EXPO_PUBLIC_API_BASE_URL || 'http://localhost:8000',
  headers: {
    'Content-Type': 'application/json',
  },
});

const mockAdapter: AxiosAdapter = async (config: AxiosRequestConfig) => {
  let body: unknown;
  if (typeof config.data === 'string') {
    try {
      body = JSON.parse(config.data);
    } catch {
      body = config.data;
    }
  } else {
    body = config.data;
  }

  const result = await executeMockRequest(
    String(config.method || 'get').toUpperCase() as 'GET' | 'POST' | 'PUT' | 'DELETE',
    String(config.url || ''),
    body,
  );

  return {
    data: result.data,
    status: result.status,
    statusText: result.status >= 400 ? 'Mock API Error' : 'OK',
    headers: {},
    config,
  };
};

apiClient.interceptors.request.use((config) => {
  if (isMockMode()) {
    config.adapter = mockAdapter;
  }
  return config;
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
  },
);