import { useCallback, useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  AlertCircle,
  AlertTriangle,
  ArrowRight,
  BarChart3,
  CalendarDays,
  CheckCircle2,
  ClipboardCheck,
  Clock,
  Compass,
  GraduationCap,
  Loader2,
  RefreshCw,
  Sparkles,
} from 'lucide-react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { ApiError } from '../api/client';
import { dashboardApi, plannerApi, roadmapApi } from '../api/phase3';
import { AppShell } from '../components/AppShell';
import { TaskExplanationPanel } from '../components/TaskExplanationPanel';
import { useAuth } from '../context/AuthContext';
import type { DashboardResponse, TaskProgressStatus } from '../types/api';
import {
  PRIORITY_BUCKET_META,
  SKILL_STATUS_META,
  STATUS_META,
  formatCategory,
} from '../utils/formatting';

export function DashboardPage() {
  const { user } = useAuth();
  const [data, setData] = useState<DashboardResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [regenerating, setRegenerating] = useState(false);
  const [updatingTaskId, setUpdatingTaskId] = useState<string | null>(null);
  const [updatingPlanItemId, setUpdatingPlanItemId] = useState<string | null>(null);

  const loadDashboard = useCallback(async () => {
    setError(null);
    try {
      const res = await dashboardApi.get();
      setData(res);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Unable to load dashboard data.');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadDashboard();
  }, [loadDashboard]);

  const handleRegenerateRoadmap = async () => {
    setRegenerating(true);
    setError(null);
    try {
      await roadmapApi.generate('dashboard_regeneration');
      await loadDashboard();
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Unable to generate roadmap.');
    } finally {
      setRegenerating(false);
    }
  };

  const handleQuickTaskStatus = async (taskId: string, status: TaskProgressStatus) => {
    setUpdatingTaskId(taskId);
    setError(null);
    try {
      await roadmapApi.updateTaskProgress(taskId, { status });
      await loadDashboard();
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Unable to update task status.');
    } finally {
      setUpdatingTaskId(null);
    }
  };

  const handleToggleWeeklyItem = async (itemId: string, currentDone: boolean) => {
    setUpdatingPlanItemId(itemId);
    setError(null);
    try {
      await plannerApi.updateItem(itemId, { is_done: !currentDone });
      await loadDashboard();
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Unable to update weekly item.');
    } finally {
      setUpdatingPlanItemId(null);
    }
  };

  return (
    <AppShell
      title="Student Dashboard"
      subtitle="Your personalized academic stage, skill readiness, and next actions"
    >
      {loading ? (
        <div className="py-20 flex flex-col items-center justify-center gap-3 text-sm text-slate-500">
          <Loader2 className="h-6 w-6 animate-spin text-indigo-600" />
          <span>Loading your dashboard...</span>
        </div>
      ) : (
        <div className="space-y-6">
          {error && (
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 rounded-xl border border-rose-200 bg-rose-50 p-4 text-sm text-rose-800">
              <div className="flex items-start gap-2.5">
                <AlertCircle className="h-4 w-4 mt-0.5 shrink-0 text-rose-600" />
                <span>{error}</span>
              </div>
              <button
                type="button"
                onClick={() => {
                  setLoading(true);
                  void loadDashboard();
                }}
                className="inline-flex items-center gap-1.5 self-start sm:self-auto rounded-lg border border-rose-300 bg-white px-3 py-1.5 text-xs font-semibold text-rose-800 hover:bg-rose-100 cursor-pointer shrink-0"
              >
                <RefreshCw className="h-3.5 w-3.5" />
                <span>Retry</span>
              </button>
            </div>
          )}

          {data && (
            <>
              {/* Student Stage Header */}
              <section className="rounded-2xl border border-slate-200 bg-white p-5 sm:p-6 shadow-xs">
                <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between gap-4">
                  <div className="space-y-1.5">
                    <div className="flex flex-wrap items-center gap-2 text-xs font-medium">
                      <span className="inline-flex items-center gap-1.5 rounded-full bg-indigo-50 border border-indigo-200 px-2.5 py-0.5 text-indigo-700">
                        <GraduationCap className="h-3.5 w-3.5" />
                        Year {data.profile.academic_year} · Semester {data.profile.current_semester}
                      </span>
                      {data.profile.target_career && (
                        <span className="inline-flex items-center gap-1.5 rounded-full bg-emerald-50 border border-emerald-200 px-2.5 py-0.5 text-emerald-700">
                          <Compass className="h-3.5 w-3.5" />
                          {data.profile.target_career.name}
                        </span>
                      )}
                      <span className="inline-flex items-center gap-1.5 rounded-full bg-slate-100 border border-slate-200 px-2.5 py-0.5 text-slate-700">
                        <Clock className="h-3.5 w-3.5" />
                        {data.profile.available_hours_per_week} hrs/week budget
                      </span>
                    </div>
                    <h2 className="text-xl font-bold text-slate-900">
                      Welcome back, {user?.name ?? 'Student'}
                    </h2>
                    <p className="text-sm text-slate-600">
                      {data.roadmap_id
                        ? `Active Roadmap v${data.roadmap_version ?? 1} · Keep completing unlocked milestones to advance your career readiness.`
                        : 'You have completed onboarding! Generate your personalized 8-semester roadmap to get started.'}
                    </p>
                  </div>

                  <div className="flex flex-wrap items-center gap-2.5 shrink-0">
                    <button
                      type="button"
                      disabled={regenerating}
                      onClick={() => void handleRegenerateRoadmap()}
                      className="inline-flex items-center gap-2 rounded-xl bg-indigo-600 px-4 py-2 text-sm font-semibold text-white hover:bg-indigo-700 disabled:opacity-60 transition-colors cursor-pointer"
                    >
                      {regenerating ? (
                        <Loader2 className="h-4 w-4 animate-spin" />
                      ) : (
                        <RefreshCw className="h-4 w-4" />
                      )}
                      <span>{data.roadmap_id ? 'Regenerate Roadmap' : 'Generate Roadmap'}</span>
                    </button>

                    <Link
                      to="/onboarding"
                      className="inline-flex items-center gap-2 rounded-xl border border-slate-200 bg-white px-4 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50 transition-colors"
                    >
                      <ClipboardCheck className="h-4 w-4 text-slate-500" />
                      <span>Update Assessment</span>
                    </Link>
                  </div>
                </div>
              </section>

              {/* KPI Cards */}
              <section className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
                <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs">
                  <p className="text-xs font-medium text-slate-500">Overall Roadmap Progress</p>
                  <div className="mt-2 flex items-baseline justify-between">
                    <span className="text-2xl font-bold text-slate-900 tabular-nums">
                      {Math.round(data.overall_progress_percent)}%
                    </span>
                    <span className="text-xs text-slate-500 tabular-nums">
                      {data.completed_tasks_count}/{data.total_tasks_count} tasks
                    </span>
                  </div>
                  <div className="mt-3 h-2 w-full rounded-full bg-slate-100 overflow-hidden">
                    <div
                      className="h-full rounded-full bg-indigo-600 transition-all"
                      style={{
                        width: `${Math.min(100, Math.max(0, data.overall_progress_percent))}%`,
                      }}
                    />
                  </div>
                </div>

                <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs">
                  <p className="text-xs font-medium text-slate-500">
                    Semester {data.profile.current_semester} Progress
                  </p>
                  <div className="mt-2 flex items-baseline justify-between">
                    <span className="text-2xl font-bold text-slate-900 tabular-nums">
                      {Math.round(data.current_semester_progress_percent)}%
                    </span>
                    <span className="text-xs text-indigo-600 font-medium">
                      {data.in_progress_tasks_count} active
                    </span>
                  </div>
                  <div className="mt-3 h-2 w-full rounded-full bg-slate-100 overflow-hidden">
                    <div
                      className="h-full rounded-full bg-emerald-600 transition-all"
                      style={{
                        width: `${Math.min(
                          100,
                          Math.max(0, data.current_semester_progress_percent),
                        )}%`,
                      }}
                    />
                  </div>
                </div>

                <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs">
                  <p className="text-xs font-medium text-slate-500">Career Readiness Score</p>
                  <div className="mt-2 flex items-baseline justify-between">
                    <span className="text-2xl font-bold text-slate-900 tabular-nums">
                      {Math.round(data.career_readiness_percent)}%
                    </span>
                    <Link
                      to="/skills"
                      className="text-xs font-medium text-indigo-600 hover:text-indigo-700"
                    >
                      View gaps →
                    </Link>
                  </div>
                  <div className="mt-3 h-2 w-full rounded-full bg-slate-100 overflow-hidden">
                    <div
                      className="h-full rounded-full bg-sky-600 transition-all"
                      style={{
                        width: `${Math.min(100, Math.max(0, data.career_readiness_percent))}%`,
                      }}
                    />
                  </div>
                </div>

                <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs">
                  <p className="text-xs font-medium text-slate-500">Skill Evidence Coverage</p>
                  <div className="mt-2 flex items-baseline justify-between">
                    <span className="text-2xl font-bold text-slate-900 tabular-nums">
                      {data.assessed_skills_count}/{data.total_required_skills}
                    </span>
                    <span className="text-xs text-amber-700 font-medium">
                      {data.not_assessed_skills_count} not assessed
                    </span>
                  </div>
                  <p className="mt-3 text-xs text-slate-500">
                    {data.not_assessed_skills_count > 0
                      ? 'Unassessed skills remain flagged separately from 0%.'
                      : 'All target career skills have baseline evidence.'}
                  </p>
                </div>
              </section>

              {/* Charts + Skill Gaps */}
              <section className="grid grid-cols-1 lg:grid-cols-12 gap-6">
                <div className="lg:col-span-7 rounded-2xl border border-slate-200 bg-white p-5 sm:p-6 shadow-xs">
                  <div className="flex items-center justify-between gap-2 mb-4">
                    <div>
                      <h3 className="text-base font-semibold text-slate-900">
                        8-Semester Roadmap Completion
                      </h3>
                      <p className="text-xs text-slate-500">
                        Progress percentage across Semesters 1 to 8
                      </p>
                    </div>
                    <Link
                      to="/roadmap"
                      className="inline-flex items-center gap-1 text-xs font-semibold text-indigo-600 hover:text-indigo-700"
                    >
                      <span>Open Roadmap</span>
                      <ArrowRight className="h-3.5 w-3.5" />
                    </Link>
                  </div>

                  {data.semester_summaries.length > 0 ? (
                    <div className="h-64 w-full">
                      <ResponsiveContainer width="100%" height="100%">
                        <BarChart
                          data={data.semester_summaries.map((s) => ({
                            ...s,
                            label: `Sem ${s.semester}`,
                          }))}
                          margin={{ top: 8, right: 12, left: -16, bottom: 4 }}
                        >
                          <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                          <XAxis dataKey="label" tick={{ fontSize: 12, fill: '#475569' }} />
                          <YAxis domain={[0, 100]} tick={{ fontSize: 11, fill: '#475569' }} />
                          <Tooltip
                            formatter={(val) => [`${Math.round(Number(val))}%`, 'Completed']}
                            contentStyle={{
                              borderRadius: '0.75rem',
                              borderColor: '#e2e8f0',
                              fontSize: '12px',
                            }}
                          />
                          <Bar
                            dataKey="completion_percent"
                            fill="#4f46e5"
                            radius={[6, 6, 0, 0]}
                          />
                        </BarChart>
                      </ResponsiveContainer>
                    </div>
                  ) : (
                    <div className="h-56 flex items-center justify-center text-sm text-slate-500 border border-dashed border-slate-200 rounded-xl">
                      Generate your roadmap to see semester-wise breakdown.
                    </div>
                  )}
                </div>

                {/* Top Skill Gaps */}
                <div className="lg:col-span-5 rounded-2xl border border-slate-200 bg-white p-5 sm:p-6 shadow-xs flex flex-col">
                  <div className="flex items-center justify-between gap-2 mb-4">
                    <div className="flex items-center gap-2">
                      <BarChart3 className="h-4 w-4 text-indigo-600" />
                      <h3 className="text-base font-semibold text-slate-900">Top Skill Gaps</h3>
                    </div>
                    <Link
                      to="/skills"
                      className="text-xs font-semibold text-indigo-600 hover:text-indigo-700"
                    >
                      Full Analysis →
                    </Link>
                  </div>

                  {data.top_skill_gaps.length > 0 ? (
                    <div className="space-y-3 flex-1">
                      {data.top_skill_gaps.slice(0, 5).map((gap) => {
                        const bucket = PRIORITY_BUCKET_META[gap.priority_bucket];
                        const statusMeta = SKILL_STATUS_META[gap.assessment_status];
                        return (
                          <div
                            key={gap.skill_id}
                            className="rounded-xl border border-slate-200 bg-slate-50/60 p-3 space-y-2"
                          >
                            <div className="flex items-start justify-between gap-2">
                              <div>
                                <p className="text-sm font-semibold text-slate-900">
                                  {gap.skill_name}
                                </p>
                                <span
                                  className={`inline-block mt-1 rounded-full border px-2 py-0.5 text-[10px] font-medium ${statusMeta.badgeClass}`}
                                >
                                  {statusMeta.label}
                                </span>
                              </div>
                              <span
                                className={`rounded-full border px-2 py-0.5 text-[10px] font-semibold shrink-0 ${bucket.badgeClass}`}
                              >
                                {bucket.label}
                              </span>
                            </div>

                            <div className="flex items-center justify-between text-xs text-slate-600 tabular-nums">
                              <span>
                                Current:{' '}
                                <strong className="text-slate-900">
                                  {gap.current_level === null
                                    ? 'Not Assessed'
                                    : `${Math.round(gap.current_level)}%`}
                                </strong>
                              </span>
                              <span>
                                Target: <strong>{gap.required_level}%</strong> · Gap:{' '}
                                <strong className="text-rose-700">
                                  {Math.round(gap.skill_gap)}%
                                </strong>
                              </span>
                            </div>
                          </div>
                        );
                      })}
                    </div>
                  ) : (
                    <div className="flex-1 flex items-center justify-center text-sm text-slate-500 border border-dashed border-slate-200 rounded-xl p-6 text-center">
                      No skill gaps identified yet for your selected career goal.
                    </div>
                  )}
                </div>
              </section>

              {/* Next Recommended Actions + Weekly Snapshot */}
              <section className="grid grid-cols-1 lg:grid-cols-12 gap-6">
                <div className="lg:col-span-8 rounded-2xl border border-slate-200 bg-white p-5 sm:p-6 shadow-xs space-y-4">
                  <div className="flex items-center justify-between gap-2">
                    <div className="flex items-center gap-2">
                      <Sparkles className="h-4 w-4 text-indigo-600" />
                      <div>
                        <h3 className="text-base font-semibold text-slate-900">
                          Recommended Next Actions
                        </h3>
                        <p className="text-xs text-slate-500">
                          Highest-priority unlocked tasks based on prerequisites, gaps, and your semester
                        </p>
                      </div>
                    </div>
                    <Link
                      to="/roadmap"
                      className="text-xs font-semibold text-indigo-600 hover:text-indigo-700 shrink-0"
                    >
                      All Tasks →
                    </Link>
                  </div>

                  {data.next_actions.length > 0 ? (
                    <div className="space-y-4">
                      {data.next_actions.map((action) => {
                        const statusMeta = STATUS_META[action.status];
                        const isBusy = updatingTaskId === action.task_id;
                        return (
                          <div
                            key={action.task_id}
                            className="rounded-xl border border-slate-200 bg-white p-4 space-y-3"
                          >
                            <div className="flex flex-col sm:flex-row sm:items-start sm:justify-between gap-3">
                              <div className="space-y-1">
                                <div className="flex flex-wrap items-center gap-2 text-[11px] font-medium">
                                  <span className="rounded-md bg-slate-100 px-2 py-0.5 text-slate-700">
                                    Sem {action.semester}
                                  </span>
                                  <span className="rounded-md bg-slate-100 px-2 py-0.5 text-slate-700">
                                    {formatCategory(action.category)}
                                  </span>
                                  <span
                                    className={`rounded-full border px-2 py-0.5 ${statusMeta.badgeClass}`}
                                  >
                                    {statusMeta.label}
                                  </span>
                                  {action.is_mandatory && (
                                    <span className="rounded-full bg-indigo-50 border border-indigo-200 px-2 py-0.5 text-indigo-700">
                                      Core Requirement
                                    </span>
                                  )}
                                </div>
                                <h4 className="text-base font-semibold text-slate-900">
                                  {action.title}
                                </h4>
                              </div>

                              <div className="flex items-center gap-2 shrink-0">
                                {action.status !== 'in_progress' && action.status !== 'completed' && (
                                  <button
                                    type="button"
                                    disabled={isBusy}
                                    onClick={() =>
                                      void handleQuickTaskStatus(action.task_id, 'in_progress')
                                    }
                                    className="rounded-lg border border-indigo-200 bg-indigo-50 px-3 py-1.5 text-xs font-semibold text-indigo-700 hover:bg-indigo-100 disabled:opacity-60 cursor-pointer"
                                  >
                                    Start
                                  </button>
                                )}
                                {action.status !== 'completed' && (
                                  <button
                                    type="button"
                                    disabled={isBusy}
                                    onClick={() =>
                                      void handleQuickTaskStatus(action.task_id, 'completed')
                                    }
                                    className="inline-flex items-center gap-1 rounded-lg bg-emerald-600 px-3 py-1.5 text-xs font-semibold text-white hover:bg-emerald-700 disabled:opacity-60 cursor-pointer"
                                  >
                                    {isBusy ? (
                                      <Loader2 className="h-3.5 w-3.5 animate-spin" />
                                    ) : (
                                      <CheckCircle2 className="h-3.5 w-3.5" />
                                    )}
                                    <span>Complete</span>
                                  </button>
                                )}
                              </div>
                            </div>

                            <TaskExplanationPanel explanation={action.explanation} compact />
                          </div>
                        );
                      })}
                    </div>
                  ) : (
                    <div className="rounded-xl border border-dashed border-slate-200 p-8 text-center text-sm text-slate-500">
                      Generate or update your roadmap to receive unlocked next actions.
                    </div>
                  )}
                </div>

                {/* This Week's Plan Snapshot */}
                <div className="lg:col-span-4 rounded-2xl border border-slate-200 bg-white p-5 sm:p-6 shadow-xs flex flex-col space-y-4">
                  <div className="flex items-center justify-between gap-2">
                    <div className="flex items-center gap-2">
                      <CalendarDays className="h-4 w-4 text-indigo-600" />
                      <h3 className="text-base font-semibold text-slate-900">This Week&apos;s Plan</h3>
                    </div>
                    <Link
                      to="/planner"
                      className="text-xs font-semibold text-indigo-600 hover:text-indigo-700"
                    >
                      Open Planner →
                    </Link>
                  </div>

                  {data.weekly_plan ? (
                    <>
                      <div className="rounded-xl border border-slate-200 bg-slate-50/70 p-3.5 space-y-2">
                        <div className="flex items-center justify-between text-xs">
                          <span className="text-slate-600">Planned vs. Budget</span>
                          <span className="font-semibold text-slate-900 tabular-nums">
                            {data.weekly_plan.planned_hours} / {data.weekly_plan.budget_hours} hrs
                          </span>
                        </div>
                        <div className="h-2 w-full rounded-full bg-slate-200 overflow-hidden">
                          <div
                            className={`h-full rounded-full ${
                              data.weekly_plan.is_overloaded ? 'bg-amber-500' : 'bg-emerald-600'
                            }`}
                            style={{
                              width: `${Math.min(
                                100,
                                Math.round(
                                  (data.weekly_plan.planned_hours /
                                    Math.max(1, data.weekly_plan.budget_hours)) *
                                    100,
                                ),
                              )}%`,
                            }}
                          />
                        </div>
                        {data.weekly_plan.is_overloaded && (
                          <p className="flex items-center gap-1.5 text-[11px] font-medium text-amber-800">
                            <AlertTriangle className="h-3.5 w-3.5 shrink-0" />
                            <span>Weekly budget overloaded — review slots in Planner.</span>
                          </p>
                        )}
                      </div>

                      <div className="space-y-2 flex-1">
                        {data.weekly_plan.items.slice(0, 6).map((item) => (
                          <label
                            key={item.id}
                            className="flex items-start gap-2.5 rounded-xl border border-slate-200 p-3 hover:bg-slate-50 cursor-pointer"
                          >
                            <input
                              type="checkbox"
                              checked={item.is_done}
                              disabled={updatingPlanItemId === item.id}
                              onChange={() => void handleToggleWeeklyItem(item.id, item.is_done)}
                              className="mt-0.5 h-4 w-4 rounded border-slate-300 text-indigo-600 focus:ring-indigo-500"
                            />
                            <div className="min-w-0 flex-1">
                              <p
                                className={`text-xs font-medium ${
                                  item.is_done
                                    ? 'line-through text-slate-400'
                                    : 'text-slate-800'
                                }`}
                              >
                                {item.task_title}
                              </p>
                              <p className="mt-0.5 text-[11px] text-slate-500 uppercase">
                                {item.day_slot} · {item.allocated_hours}h
                              </p>
                            </div>
                          </label>
                        ))}
                        {data.weekly_plan.items.length === 0 && (
                          <p className="text-xs text-slate-500 py-4 text-center">
                            No items scheduled yet for this week.
                          </p>
                        )}
                      </div>
                    </>
                  ) : (
                    <div className="flex-1 flex flex-col items-center justify-center text-center border border-dashed border-slate-200 rounded-xl p-6 space-y-3">
                      <p className="text-xs text-slate-600">
                        Pack your unlocked tasks into a realistic weekly schedule.
                      </p>
                      <Link
                        to="/planner"
                        className="inline-flex items-center gap-1.5 rounded-lg bg-indigo-600 px-3.5 py-2 text-xs font-semibold text-white hover:bg-indigo-700"
                      >
                        <span>Create Weekly Plan</span>
                        <ArrowRight className="h-3.5 w-3.5" />
                      </Link>
                    </div>
                  )}
                </div>
              </section>
            </>
          )}
        </div>
      )}
    </AppShell>
  );
}
