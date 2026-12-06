import { apiFetch } from './client';
import type {
  Assessment,
  AssessmentResult,
  AssessmentSubmitRequest,
  AuthResponse,
  CareerPath,
  ForgotPasswordResponse,
  LoginRequest,
  RegisterRequest,
  ResetPasswordRequest,
  Skill,
  StudentProfile,
  UpdateProfileRequest,
  User,
} from '../types/api';

export const authApi = {
  register(payload: RegisterRequest): Promise<AuthResponse> {
    return apiFetch<AuthResponse>('/api/v1/auth/register', {
      method: 'POST',
      body: JSON.stringify(payload),
      skipAuth: true,
      skipRetry: true,
    });
  },

  login(payload: LoginRequest): Promise<AuthResponse> {
    return apiFetch<AuthResponse>('/api/v1/auth/login', {
      method: 'POST',
      body: JSON.stringify(payload),
      skipAuth: true,
      skipRetry: true,
    });
  },

  refresh(refreshToken: string): Promise<AuthResponse> {
    return apiFetch<AuthResponse>('/api/v1/auth/refresh', {
      method: 'POST',
      body: JSON.stringify({ refresh_token: refreshToken }),
      skipAuth: true,
      skipRetry: true,
    });
  },

  logout(refreshToken?: string | null): Promise<{ message: string }> {
    return apiFetch<{ message: string }>('/api/v1/auth/logout', {
      method: 'POST',
      body: JSON.stringify(refreshToken ? { refresh_token: refreshToken } : {}),
      skipRetry: true,
    });
  },

  me(): Promise<User> {
    return apiFetch<User>('/api/v1/auth/me');
  },

  forgotPassword(email: string): Promise<ForgotPasswordResponse> {
    return apiFetch<ForgotPasswordResponse>('/api/v1/auth/forgot-password', {
      method: 'POST',
      body: JSON.stringify({ email }),
      skipAuth: true,
      skipRetry: true,
    });
  },

  resetPassword(payload: ResetPasswordRequest): Promise<{ message: string }> {
    return apiFetch<{ message: string }>('/api/v1/auth/reset-password', {
      method: 'POST',
      body: JSON.stringify(payload),
      skipAuth: true,
      skipRetry: true,
    });
  },
};

export const profileApi = {
  getMe(): Promise<StudentProfile> {
    return apiFetch<StudentProfile>('/api/v1/profiles/me');
  },

  updateMe(payload: UpdateProfileRequest): Promise<StudentProfile> {
    return apiFetch<StudentProfile>('/api/v1/profiles/me', {
      method: 'PUT',
      body: JSON.stringify(payload),
    });
  },
};

export const catalogApi = {
  listCareers(): Promise<CareerPath[]> {
    return apiFetch<CareerPath[]>('/api/v1/careers');
  },

  getCareer(careerId: string): Promise<CareerPath> {
    return apiFetch<CareerPath>(`/api/v1/careers/${encodeURIComponent(careerId)}`);
  },

  listSkills(): Promise<Skill[]> {
    return apiFetch<Skill[]>('/api/v1/skills');
  },
};

export const assessmentApi = {
  getOnboarding(): Promise<Assessment> {
    return apiFetch<Assessment>('/api/v1/assessments/onboarding');
  },

  submit(assessmentId: string, payload: AssessmentSubmitRequest): Promise<AssessmentResult> {
    return apiFetch<AssessmentResult>(`/api/v1/assessments/${encodeURIComponent(assessmentId)}/submit`, {
      method: 'POST',
      body: JSON.stringify(payload),
    });
  },
};
