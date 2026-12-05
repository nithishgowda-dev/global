import React, { createContext, useContext, useEffect, useState } from 'react';
import { apiFetch } from '../api/client';
import type { UserRole } from '../data/mockData';

export interface AuthUser {
  id: string;
  role: UserRole;
  full_name: string;
  preferred_language: string;
  is_verified: boolean;
  is_active: boolean;
  totp_enabled: boolean;
  shared_device_mode: boolean;
  patient_profile_id: string | null;
}

interface AuthSessionResponse {
  user: AuthUser;
  csrf_token: string;
  demo_mode: boolean;
}

interface AuthContextValue {
  user: AuthUser | null;
  loading: boolean;
  demoMode: boolean;
  refreshMe: () => Promise<void>;
  requestOtp: (phone: string, purpose: 'login' | 'register') => Promise<{ sent: boolean; demo_mode: boolean }>;
  verifyOtpLogin: (phone: string, otp: string) => Promise<AuthUser>;
  loginPhone: (phone: string, password: string) => Promise<AuthUser>;
  registerPatient: (payload: {
    full_name: string;
    phone: string;
    password: string;
    role: 'patient' | 'caregiver';
    district: string;
    state: string;
    preferred_language: string;
    is_minor: boolean;
    guardian_phone?: string;
    dpdp_consent_accepted: boolean;
  }) => Promise<AuthUser>;
  loginStaff: (email: string, password: string, totp_code?: string) => Promise<AuthUser>;
  logout: () => Promise<void>;
}

const AuthContext = createContext<AuthContextValue | null>(null);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<AuthUser | null>(null);
  const [loading, setLoading] = useState(true);
  const [demoMode, setDemoMode] = useState(true);

  const refreshMe = async () => {
    try {
      const me = await apiFetch<AuthUser>('/api/v1/auth/me', {}, false);
      setUser(me);
    } catch {
      setUser(null);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    refreshMe();
  }, []);

  const requestOtp = (phone: string, purpose: 'login' | 'register') =>
    apiFetch<{ sent: boolean; demo_mode: boolean }>('/api/v1/auth/otp/request', {
      method: 'POST',
      body: JSON.stringify({ phone, purpose }),
    });

  const verifyOtpLogin = async (phone: string, otp: string) => {
    const res = await apiFetch<AuthSessionResponse>('/api/v1/auth/otp/verify', {
      method: 'POST',
      body: JSON.stringify({ phone, otp, purpose: 'login' }),
    });
    setUser(res.user);
    setDemoMode(res.demo_mode);
    return res.user;
  };

  const registerPatient = async (payload: {
    full_name: string;
    phone: string;
    password: string;
    role: 'patient' | 'caregiver';
    district: string;
    state: string;
    preferred_language: string;
    is_minor: boolean;
    guardian_phone?: string;
    dpdp_consent_accepted: boolean;
  }) => {
    const res = await apiFetch<AuthSessionResponse>('/api/v1/auth/register/patient', {
      method: 'POST',
      body: JSON.stringify(payload),
    });
    setUser(res.user);
    setDemoMode(res.demo_mode);
    return res.user;
  };

  const loginPhone = async (phone: string, password: string) => {
    const res = await apiFetch<AuthSessionResponse>('/api/v1/auth/login/phone', {
      method: 'POST',
      body: JSON.stringify({ phone, password }),
    });
    setUser(res.user);
    setDemoMode(res.demo_mode);
    return res.user;
  };

  const loginStaff = async (email: string, password: string, totp_code?: string) => {
    const res = await apiFetch<AuthSessionResponse>('/api/v1/auth/login', {
      method: 'POST',
      body: JSON.stringify({ email, password, totp_code: totp_code || null }),
    });
    setUser(res.user);
    setDemoMode(res.demo_mode);
    return res.user;
  };

  const logout = async () => {
    try {
      await apiFetch('/api/v1/auth/logout', { method: 'POST' }, false);
    } catch {
      // clear local state regardless
    }
    setUser(null);
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        loading,
        demoMode,
        refreshMe,
        requestOtp,
        verifyOtpLogin,
        loginPhone,
        registerPatient,
        loginStaff,
        logout,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error('useAuth must be used within AuthProvider');
  return ctx;
}
