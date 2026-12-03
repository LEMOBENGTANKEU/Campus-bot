/* Shared API types for CampusBot */

/** Base API error response */
export interface ApiError {
  type: 'NETWORK_ERROR' | 'API_ERROR' | 'VALIDATION_ERROR' | 'UNAUTHORIZED' | 'FORBIDDEN' | 'NOT_FOUND';
  status: number;
  message: string;
}

/** Successful API response wrapper */
export interface ApiSuccessResponse<T> {
  success: boolean;
  data: T;
  meta?: {
    pagination?: {
      page: number;
      limit: number;
      total: number;
    };
  };
}

/** Pagination parameters */
export interface PaginationParams {
  page?: number;
  limit?: number;
}

/** Standard API response */
export interface StandardResponse<T> {
  data: T;
  error?: ApiError;
}

/** Common API route types */
export enum ApiRoutes {
  USERS = '/users',
  ME = '/users/me',
  AUTH_LOGIN = '/auth/login',
  AUTH_REGISTER = '/auth/register',
  AUTH_TOKEN_REFRESH = '/auth/token/refresh',
  AUTH_LOGOUT = '/auth/logout',
  FAQS = '/faqs',
  CATEGORIES = '/categories',
  CONVERSATIONS = '/conversations',
  MESSAGES = '/messages',
}