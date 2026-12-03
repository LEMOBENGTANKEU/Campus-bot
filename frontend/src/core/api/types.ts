/* Core API types for CampusBot */

/** API response envelope */
export interface ApiResponse<T> {
  data: T;
  meta: {
    pagination?: {
      page: number;
      limit: number;
      total: number;
    };
  };
  errors?: Array<{
    message: string;
    type?: string;
    path?: string;
  }>;
}

/** Normalized API error */
export interface NormalizedApiError {
  status: number; // 0 pour NETWORK_ERROR / TIMEOUT
  type: 'NETWORK_ERROR' | 'API_ERROR' | 'VALIDATION_ERROR' | 'UNAUTHORIZED' | 'FORBIDDEN' | 'NOT_FOUND';
  message: string;
}

/** Pagination parameters */
export interface PaginationParams {
  page?: number;
  limit?: number;
}

/** Pagination metadata */
export interface PaginationMeta {
  page: number;
  limit: number;
  total: number;
  totalPages: number;
}