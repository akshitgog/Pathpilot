import { apiFetch } from './client';
import type {
  CompanyPrepUpdateRequest,
  CompanyProfile,
  DsaProblem,
  DsaProblemStatusUpdateRequest,
  DsaTopic,
  LearningResource,
  OpportunityItem,
  OpportunityProgressUpdateRequest,
  ProjectItem,
  ProjectStatusUpdateRequest,
} from '../types/api';

export interface ResourceFilters {
  skill_id?: string;
  difficulty?: string;
  resource_type?: string;
  q?: string;
}

export interface ProjectFilters {
  difficulty?: string;
  career_id?: string;
  status?: string;
}

function buildQuery(params: Record<string, string | undefined>): string {
  const sp = new URLSearchParams();
  Object.entries(params).forEach(([k, v]) => {
    if (v && v.trim() !== '') {
      sp.set(k, v.trim());
    }
  });
  const qs = sp.toString();
  return qs ? `?${qs}` : '';
}

export const resourcesApi = {
  list(filters: ResourceFilters = {}): Promise<LearningResource[]> {
    const qs = buildQuery({
      skill_id: filters.skill_id,
      difficulty: filters.difficulty,
      resource_type: filters.resource_type,
      q: filters.q,
    });
    return apiFetch<LearningResource[]>(`/api/v1/resources${qs}`);
  },
};

export const projectsApi = {
  list(filters: ProjectFilters = {}): Promise<ProjectItem[]> {
    const qs = buildQuery({
      difficulty: filters.difficulty,
      career_id: filters.career_id,
      status: filters.status,
    });
    return apiFetch<ProjectItem[]>(`/api/v1/projects${qs}`);
  },

  updateStatus(
    projectId: string,
    payload: ProjectStatusUpdateRequest,
  ): Promise<ProjectItem> {
    return apiFetch<ProjectItem>(
      `/api/v1/projects/${encodeURIComponent(projectId)}/status`,
      {
        method: 'PATCH',
        body: JSON.stringify(payload),
      },
    );
  },
};

export const dsaApi = {
  listTopics(): Promise<DsaTopic[]> {
    return apiFetch<DsaTopic[]>('/api/v1/dsa/topics');
  },

  updateProblemStatus(
    problemId: string,
    payload: DsaProblemStatusUpdateRequest,
  ): Promise<DsaProblem> {
    return apiFetch<DsaProblem>(
      `/api/v1/dsa/problems/${encodeURIComponent(problemId)}/status`,
      {
        method: 'PATCH',
        body: JSON.stringify(payload),
      },
    );
  },
};

export const opportunitiesApi = {
  list(opportunityType?: string): Promise<OpportunityItem[]> {
    const qs = buildQuery({ opportunity_type: opportunityType });
    return apiFetch<OpportunityItem[]>(`/api/v1/opportunities${qs}`);
  },

  updateProgress(
    opportunityId: string,
    payload: OpportunityProgressUpdateRequest,
  ): Promise<OpportunityItem> {
    return apiFetch<OpportunityItem>(
      `/api/v1/opportunities/${encodeURIComponent(opportunityId)}/progress`,
      {
        method: 'PATCH',
        body: JSON.stringify(payload),
      },
    );
  },
};

export const placementsApi = {
  listCompanies(): Promise<CompanyProfile[]> {
    return apiFetch<CompanyProfile[]>('/api/v1/placements/companies');
  },

  updateCompanyPrep(
    companyId: string,
    payload: CompanyPrepUpdateRequest,
  ): Promise<CompanyProfile> {
    return apiFetch<CompanyProfile>(
      `/api/v1/placements/companies/${encodeURIComponent(companyId)}/prep`,
      {
        method: 'PATCH',
        body: JSON.stringify(payload),
      },
    );
  },
};
