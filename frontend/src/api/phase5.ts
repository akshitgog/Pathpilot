import { apiFetch } from './client';
import type {
  AdminCompanyPayload,
  AdminCompanyRead,
  AdminDeleteResponse,
  AdminMetrics,
  AdminProjectPayload,
  AdminProjectRead,
  AdminResourcePayload,
  AdminResourceRead,
  AdminUser,
  AdminUsersResponse,
  AdminUserUpdateRequest,
  AiConfig,
  AiConfigUpdateRequest,
  AiHealthResponse,
  MentorSendMessageResponse,
  MentorSession,
  MentorSessionMessagesResponse,
  MentorSessionsResponse,
} from '../types/api';

export const mentorApi = {
  listSessions(): Promise<MentorSessionsResponse> {
    return apiFetch<MentorSessionsResponse>('/api/v1/mentor/sessions');
  },

  createSession(title?: string): Promise<MentorSession> {
    return apiFetch<MentorSession>('/api/v1/mentor/sessions', {
      method: 'POST',
      body: JSON.stringify(title ? { title } : {}),
    });
  },

  getMessages(sessionId: string): Promise<MentorSessionMessagesResponse> {
    return apiFetch<MentorSessionMessagesResponse>(
      `/api/v1/mentor/sessions/${encodeURIComponent(sessionId)}/messages`,
    );
  },

  sendMessage(sessionId: string, content: string): Promise<MentorSendMessageResponse> {
    return apiFetch<MentorSendMessageResponse>(
      `/api/v1/mentor/sessions/${encodeURIComponent(sessionId)}/messages`,
      {
        method: 'POST',
        body: JSON.stringify({ content }),
      },
    );
  },

  deleteSession(sessionId: string): Promise<{ deleted: boolean }> {
    return apiFetch<{ deleted: boolean }>(
      `/api/v1/mentor/sessions/${encodeURIComponent(sessionId)}`,
      { method: 'DELETE' },
    );
  },
};

export const adminApi = {
  getAiConfig(): Promise<AiConfig> {
    return apiFetch<AiConfig>('/api/v1/admin/ai-config');
  },

  updateAiConfig(payload: AiConfigUpdateRequest): Promise<AiConfig> {
    return apiFetch<AiConfig>('/api/v1/admin/ai-config', {
      method: 'PUT',
      body: JSON.stringify(payload),
    });
  },

  getAiHealth(): Promise<AiHealthResponse> {
    return apiFetch<AiHealthResponse>('/api/v1/admin/ai-health');
  },

  getMetrics(): Promise<AdminMetrics> {
    return apiFetch<AdminMetrics>('/api/v1/admin/metrics');
  },

  listUsers(): Promise<AdminUsersResponse> {
    return apiFetch<AdminUsersResponse>('/api/v1/admin/users');
  },

  updateUser(userId: string, payload: AdminUserUpdateRequest): Promise<AdminUser> {
    return apiFetch<AdminUser>(`/api/v1/admin/users/${encodeURIComponent(userId)}`, {
      method: 'PATCH',
      body: JSON.stringify(payload),
    });
  },

  createResource(payload: AdminResourcePayload): Promise<AdminResourceRead> {
    return apiFetch<AdminResourceRead>('/api/v1/admin/resources', {
      method: 'POST',
      body: JSON.stringify(payload),
    });
  },

  updateResource(
    resourceId: string,
    payload: Partial<AdminResourcePayload>,
  ): Promise<AdminResourceRead> {
    return apiFetch<AdminResourceRead>(
      `/api/v1/admin/resources/${encodeURIComponent(resourceId)}`,
      {
        method: 'PUT',
        body: JSON.stringify(payload),
      },
    );
  },

  deleteResource(resourceId: string): Promise<AdminDeleteResponse> {
    return apiFetch<AdminDeleteResponse>(
      `/api/v1/admin/resources/${encodeURIComponent(resourceId)}`,
      { method: 'DELETE' },
    );
  },

  createProject(payload: AdminProjectPayload): Promise<AdminProjectRead> {
    return apiFetch<AdminProjectRead>('/api/v1/admin/projects', {
      method: 'POST',
      body: JSON.stringify(payload),
    });
  },

  updateProject(
    projectId: string,
    payload: Partial<AdminProjectPayload>,
  ): Promise<AdminProjectRead> {
    return apiFetch<AdminProjectRead>(
      `/api/v1/admin/projects/${encodeURIComponent(projectId)}`,
      {
        method: 'PUT',
        body: JSON.stringify(payload),
      },
    );
  },

  deleteProject(projectId: string): Promise<AdminDeleteResponse> {
    return apiFetch<AdminDeleteResponse>(
      `/api/v1/admin/projects/${encodeURIComponent(projectId)}`,
      { method: 'DELETE' },
    );
  },

  createCompany(payload: AdminCompanyPayload): Promise<AdminCompanyRead> {
    return apiFetch<AdminCompanyRead>('/api/v1/admin/companies', {
      method: 'POST',
      body: JSON.stringify(payload),
    });
  },

  updateCompany(
    companyId: string,
    payload: Partial<AdminCompanyPayload>,
  ): Promise<AdminCompanyRead> {
    return apiFetch<AdminCompanyRead>(
      `/api/v1/admin/companies/${encodeURIComponent(companyId)}`,
      {
        method: 'PUT',
        body: JSON.stringify(payload),
      },
    );
  },

  deleteCompany(companyId: string): Promise<AdminDeleteResponse> {
    return apiFetch<AdminDeleteResponse>(
      `/api/v1/admin/companies/${encodeURIComponent(companyId)}`,
      { method: 'DELETE' },
    );
  },
};
