import type { AuthResponse } from '../types/api';

const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL as string | undefined) ?? '';

const ACCESS_TOKEN_KEY = 'pathpilot_access_token';
const REFRESH_TOKEN_KEY = 'pathpilot_refresh_token';

export class ApiError extends Error {
  status: number;
  details?: unknown;

  constructor(status: number, message: string, details?: unknown) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
    this.details = details;
  }
}

export function getAccessToken(): string | null {
  return localStorage.getItem(ACCESS_TOKEN_KEY);
}

export function getRefreshToken(): string | null {
  return localStorage.getItem(REFRESH_TOKEN_KEY);
}

export function setTokens(accessToken: string, refreshToken: string): void {
  localStorage.setItem(ACCESS_TOKEN_KEY, accessToken);
  localStorage.setItem(REFRESH_TOKEN_KEY, refreshToken);
}

export function clearTokens(): void {
  localStorage.removeItem(ACCESS_TOKEN_KEY);
  localStorage.removeItem(REFRESH_TOKEN_KEY);
}

type UnauthorizedHandler = () => void;
let onUnauthorized: UnauthorizedHandler | null = null;

export function setUnauthorizedHandler(handler: UnauthorizedHandler | null): void {
  onUnauthorized = handler;
}

let refreshPromise: Promise<string | null> | null = null;

async function refreshAccessToken(): Promise<string | null> {
  if (refreshPromise) {
    return refreshPromise;
  }

  const refreshToken = getRefreshToken();
  if (!refreshToken) {
    clearTokens();
    return null;
  }

  refreshPromise = (async () => {
    try {
      const response = await fetch(`${API_BASE_URL}/api/v1/auth/refresh`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ refresh_token: refreshToken }),
      });

      if (!response.ok) {
        clearTokens();
        onUnauthorized?.();
        return null;
      }

      const data = (await response.json()) as AuthResponse;
      setTokens(data.access_token, data.refresh_token);
      return data.access_token;
    } catch {
      clearTokens();
      onUnauthorized?.();
      return null;
    } finally {
      refreshPromise = null;
    }
  })();

  return refreshPromise;
}

async function parseErrorMessage(response: Response): Promise<{ message: string; details?: unknown }> {
  const fallback = `Request failed (${response.status})`;
  try {
    const contentType = response.headers.get('content-type') ?? '';
    if (!contentType.includes('application/json')) {
      const text = await response.text();
      return { message: text || fallback };
    }
    const payload = (await response.json()) as {
      detail?: string | Array<{ loc?: Array<string | number>; msg?: string }>;
      message?: string;
    };

    if (typeof payload.detail === 'string') {
      return { message: payload.detail, details: payload };
    }
    if (Array.isArray(payload.detail) && payload.detail.length > 0) {
      const joined = payload.detail
        .map((item) => {
          const field = item.loc ? item.loc.slice(1).join('.') : '';
          return field ? `${field}: ${item.msg ?? 'Invalid value'}` : (item.msg ?? 'Invalid value');
        })
        .join('; ');
      return { message: joined || fallback, details: payload };
    }
    if (typeof payload.message === 'string') {
      return { message: payload.message, details: payload };
    }
    return { message: fallback, details: payload };
  } catch {
    return { message: fallback };
  }
}

export interface RequestOptions extends RequestInit {
  skipAuth?: boolean;
  skipRetry?: boolean;
}

export async function apiFetch<T>(path: string, options: RequestOptions = {}): Promise<T> {
  const { skipAuth = false, skipRetry = false, headers, body, ...rest } = options;

  const requestHeaders = new Headers(headers);
  if (body !== undefined && !(body instanceof FormData) && !requestHeaders.has('Content-Type')) {
    requestHeaders.set('Content-Type', 'application/json');
  }

  if (!skipAuth) {
    const token = getAccessToken();
    if (token) {
      requestHeaders.set('Authorization', `Bearer ${token}`);
    }
  }

  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...rest,
    headers: requestHeaders,
    body,
  });

  if (response.status === 401 && !skipAuth && !skipRetry) {
    const newAccessToken = await refreshAccessToken();
    if (newAccessToken) {
      const retryHeaders = new Headers(headers);
      if (body !== undefined && !(body instanceof FormData) && !retryHeaders.has('Content-Type')) {
        retryHeaders.set('Content-Type', 'application/json');
      }
      retryHeaders.set('Authorization', `Bearer ${newAccessToken}`);

      const retryResponse = await fetch(`${API_BASE_URL}${path}`, {
        ...rest,
        headers: retryHeaders,
        body,
      });

      if (!retryResponse.ok) {
        const err = await parseErrorMessage(retryResponse);
        throw new ApiError(retryResponse.status, err.message, err.details);
      }

      if (retryResponse.status === 204) {
        return undefined as T;
      }
      return (await retryResponse.json()) as T;
    }
  }

  if (!response.ok) {
    const err = await parseErrorMessage(response);
    throw new ApiError(response.status, err.message, err.details);
  }

  if (response.status === 204) {
    return undefined as T;
  }

  return (await response.json()) as T;
}
