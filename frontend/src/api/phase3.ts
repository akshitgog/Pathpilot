import { apiFetch } from './client';
import type {
  DashboardResponse,
  Roadmap,
  SkillAnalysisResponse,
  TaskProgressUpdateRequest,
  TaskProgressUpdateResponse,
  UpdateWeeklyPlanItemRequest,
  WeeklyPlan,
  WeeklyPlanItem,
} from '../types/api';

export const dashboardApi = {
  get(): Promise<DashboardResponse> {
    return apiFetch<DashboardResponse>('/api/v1/dashboard');
  },
};

export const skillsApi = {
  getAnalysis(): Promise<SkillAnalysisResponse> {
    return apiFetch<SkillAnalysisResponse>('/api/v1/skills/analysis');
  },
};

export const roadmapApi = {
  getCurrent(): Promise<Roadmap> {
    return apiFetch<Roadmap>('/api/v1/roadmaps/current');
  },

  generate(reason = 'manual_regeneration'): Promise<Roadmap> {
    return apiFetch<Roadmap>('/api/v1/roadmaps/generate', {
      method: 'POST',
      body: JSON.stringify({ generation_reason: reason }),
    });
  },

  updateTaskProgress(
    taskId: string,
    payload: TaskProgressUpdateRequest,
  ): Promise<TaskProgressUpdateResponse> {
    return apiFetch<TaskProgressUpdateResponse>(
      `/api/v1/roadmaps/tasks/${encodeURIComponent(taskId)}/progress`,
      {
        method: 'PATCH',
        body: JSON.stringify(payload),
      },
    );
  },
};

export const plannerApi = {
  getWeekly(): Promise<WeeklyPlan> {
    return apiFetch<WeeklyPlan>('/api/v1/planner/weekly');
  },

  generateWeekly(): Promise<WeeklyPlan> {
    return apiFetch<WeeklyPlan>('/api/v1/planner/weekly/generate', {
      method: 'POST',
    });
  },

  updateItem(itemId: string, payload: UpdateWeeklyPlanItemRequest): Promise<WeeklyPlanItem> {
    return apiFetch<WeeklyPlanItem>(
      `/api/v1/planner/weekly/items/${encodeURIComponent(itemId)}`,
      {
        method: 'PATCH',
        body: JSON.stringify(payload),
      },
    );
  },
};
