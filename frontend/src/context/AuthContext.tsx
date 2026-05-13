import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
  type ReactNode,
} from 'react';
import { apiGetJson, apiPostJson } from '@/api/client';

const TOKEN_KEY = 'booking_access_token';

export type AuthUser = {
  id: number;
  email: string;
  full_name: string;
  phone: string | null;
};

type AuthCtx = {
  token: string | null;
  user: AuthUser | null;
  loading: boolean;
  login: (email: string, password: string) => Promise<void>;
  register: (email: string, password: string, fullName: string, phone?: string) => Promise<void>;
  logout: () => void;
  refreshUser: () => Promise<void>;
};

const Ctx = createContext<AuthCtx | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [token, setToken] = useState<string | null>(() => localStorage.getItem(TOKEN_KEY));
  const [user, setUser] = useState<AuthUser | null>(null);
  const [loading, setLoading] = useState(true);

  const refreshUser = useCallback(async () => {
    if (!token) {
      setUser(null);
      setLoading(false);
      return;
    }
    try {
      const me = await apiGetJson<AuthUser>('/api/auth/me', token);
      setUser(me);
    } catch {
      setUser(null);
      setToken(null);
      localStorage.removeItem(TOKEN_KEY);
    } finally {
      setLoading(false);
    }
  }, [token]);

  useEffect(() => {
    void refreshUser();
  }, [refreshUser]);

  const login = useCallback(async (email: string, password: string) => {
    const res = await apiPostJson<{ access_token: string }>('/api/auth/login', { email, password });
    localStorage.setItem(TOKEN_KEY, res.access_token);
    setToken(res.access_token);
    setLoading(true);
    const me = await apiGetJson<AuthUser>('/api/auth/me', res.access_token);
    setUser(me);
    setLoading(false);
  }, []);

  const register = useCallback(async (email: string, password: string, fullName: string, phone?: string) => {
    const res = await apiPostJson<{ access_token: string }>('/api/auth/register', {
      email,
      password,
      full_name: fullName,
      phone: phone || undefined,
    });
    localStorage.setItem(TOKEN_KEY, res.access_token);
    setToken(res.access_token);
    setLoading(true);
    const me = await apiGetJson<AuthUser>('/api/auth/me', res.access_token);
    setUser(me);
    setLoading(false);
  }, []);

  const logout = useCallback(() => {
    localStorage.removeItem(TOKEN_KEY);
    setToken(null);
    setUser(null);
  }, []);

  const value = useMemo(
    () => ({ token, user, loading, login, register, logout, refreshUser }),
    [token, user, loading, login, register, logout, refreshUser],
  );

  return <Ctx.Provider value={value}>{children}</Ctx.Provider>;
}

export function useAuth(): AuthCtx {
  const v = useContext(Ctx);
  if (!v) throw new Error('useAuth must be used within AuthProvider');
  return v;
}
