/* Environment configuration for CampusBot */

declare global {
  namespace NodeJS {
    interface ProcessEnv {
      EXPO_PUBLIC_API_BASE_URL: string;
      EXPO_PUBLIC_API_MODE: 'mock' | 'live';
    }
  }
}

/** Get the current API base URL */
export function getApiBaseUrl(): string {
  return process.env.EXPO_PUBLIC_API_BASE_URL || 'http://localhost:8000';
}

/** Check if we're in mock mode */
export function isMockMode(): boolean {
  return process.env.EXPO_PUBLIC_API_MODE === 'mock';
}

/** Check if we're in live mode */
export function isLiveMode(): boolean {
  return process.env.EXPO_PUBLIC_API_MODE === 'live';
}