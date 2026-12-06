import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
  type ReactNode,
} from 'react';
import {
  clearTokens,
  getAccessToken,
  getRefreshToken,
  setTokens,
  setUnauthorizedHandler,
} from '../api/client';
import { authApi, profileApi } from '../api/phase2';
import type {
  AuthResponse,
  LoginRequest,
  RegisterRequest,
  StudentProfile,
  User,
} from '../types/api';

interface AuthContextValue {
  user: User | null;
  profile: StudentProfile | null;
  isLoading: boolean;
  isAuthenticated: boolean;
  login: (payload: LoginRequest) => Promise<AuthResponse>;
  register: (payload: RegisterRequest) => Promise<AuthResponse>;
  logout: () => Promise<void>;
  refreshUser: () => Promise<void>;
  setProfile: (profile: StudentProfile | null) => void;
}

const AuthContext = createContext<AuthContextValue | undefined>(undefined);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [profile, setProfile] = useState<StudentProfile | null>(null);
  const [isLoading, setIsLoading] = useState<boolean>(true);

  const resetSessionState = useCallback(() => {
    clearTokens();
    setUser(null);
    setProfile(null);
  }, []);

  const loadAuthenticatedState = useCallback(async () => {
    const token = getAccessToken();
    const refreshToken = getRefreshToken();

    if (!token && !refreshToken) {
      setUser(null);
      setProfile(null);
      setIsLoading(false);
      return;
    }

    try {
      const currentUser = await authApi.me();
      setUser(currentUser);
      try {
        const studentProfile = await profileApi.getMe();
        setProfile(studentProfile);
      } catch {
        // Admins or brand-new users before profile creation may not have a StudentProfile row yet
        setProfile(null);
      }
    } catch {
      resetSessionState();
    } finally {
      setIsLoading(false);
    }
  }, [resetSessionState]);

  useEffect(() => {
    setUnauthorizedHandler(() => {
      setUser(null);
      setProfile(null);
    });
    void loadAuthenticatedState();
    return () => {
      setUnauthorizedHandler(null);
    };
  }, [loadAuthenticatedState]);

  const login = useCallback(async (payload: LoginRequest): Promise<AuthResponse> => {
    const auth = await authApi.login(payload);
    setTokens(auth.access_token, auth.refresh_token);
    setUser(auth.user);
    try {
      const studentProfile = await profileApi.getMe();
      setProfile(studentProfile);
    } catch {
      setProfile(null);
    }
    return auth;
  }, []);

  const register = useCallback(async (payload: RegisterRequest): Promise<AuthResponse> => {
    const auth = await authApi.register(payload);
    setTokens(auth.access_token, auth.refresh_token);
    setUser(auth.user);
    try {
      const studentProfile = await profileApi.getMe();
      setProfile(studentProfile);
    } catch {
      setProfile(null);
    }
    return auth;
  }, []);

  const logout = useCallback(async (): Promise<void> => {
    const refreshToken = getRefreshToken();
    try {
      if (getAccessToken()) {
        await authApi.logout(refreshToken);
      }
    } catch {
      // Best-effort server logout; always clear local tokens
    } finally {
      resetSessionState();
    }
  }, [resetSessionState]);

  const refreshUser = useCallback(async (): Promise<void> => {
    setIsLoading(true);
    await loadAuthenticatedState();
  }, [loadAuthenticatedState]);

  const value = useMemo<AuthContextValue>(
    () => ({
      user,
      profile,
      isLoading,
      isAuthenticated: Boolean(user),
      login,
      register,
      logout,
      refreshUser,
      setProfile,
    }),
    [user, profile, isLoading, login, register, logout, refreshUser],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth(): AuthContextValue {
  const ctx = useContext(AuthContext);
  if (!ctx) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return ctx;
}
