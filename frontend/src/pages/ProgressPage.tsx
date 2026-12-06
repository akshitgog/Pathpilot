import { useCallback, useEffect, useMemo, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  AlertCircle,
  ArrowRight,
  CheckCircle2,
  Clock,
  History,
  Loader2,
  RefreshCw,
  TrendingUp,
} from 'lucide-react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { ApiError } from '../api/client';
import { roadmapApi } from '../api/phase3';
import { AppShell } from '../components/AppShell';
import type { Roadmap } from '../types/api';
import { STATUS_META, formatCategory } from '../utils/formatting';

export function ProgressPage() {
  const [roadmap, setRoadmap] = useState<Roadmap | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const loadRoadmap = useCallback(async () => {
    setError(null);
    try {
      const res = await roadmapApi.getCurrent();
      setRoadmap(res);
    } catch (err) {
      if (err instanceof ApiError && err.status === 404) {
        setRoadmap(null);
      } else {
        setError(err instanceof ApiError ? err.message : 'Unable to load progress history.');
      }
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadRoadmap();
  }, [loadRoadmap]);

  const stats = useMemo(() => {
    if (!roadmap) {
      return {
        completed: 0,
        inProgress: 0,
        needsRevision: 0,
        notStarted: 0,
        totalLoggedHours: 0,
      };
    }

    let completed = 0;
    let inProgress = 0;
    let needsRevision = 0;
    let notStarted = 0;
    let totalLoggedHours = 0;

    roadmap.tasks.forEach((t) => {
      totalLoggedHours += Number(t.logged_hours || 0);
      if (t.status === 'completed') completed += 1;
      else if (t.status === 'in_progress') inProgress += 1;
      else if (t.status === 'needs_revision') needsRevision += 1;
      else notStarted += 1;
    });

    return { completed, inProgress, needsRevision, notStarted, totalLoggedHours };
  }, [roadmap]);

  const semesterChartData = useMemo(() => {
    if (!roadmap) return [];
    const bySem: Record<number, { semester: string; Completed: number; Remaining: number }> = {};
    for (let s = 1; s <= 8; s += 1) {
      bySem[s] = { semester: `Sem ${s}`, Completed: 0, Remaining: 0 };
    }
    roadmap.tasks.forEach((t) => {
      const entry = bySem[t.semester];
      if (!entry) return;
      if (t.status === 'completed') entry.Completed += 1;
      else entry.Remaining += 1;
    });
    return Object.values(bySem);
  }, [roadmap]);

  const categoryChartData = useMemo(() => {
    if (!roadmap) return [];
    const byCat: Record<string, { category: string; completed: number; total: number }> = {};
    roadmap.tasks.forEach((t) => {
      if (!byCat[t.category]) {
        byCat[t.category] = { category: formatCategory(t.category), completed: 0, total: 0 };
      }
      byCat[t.category].total += 1;
      if (t.status === 'completed') {
        byCat[t.category].completed += 1;
      }
    });
    return Object.values(byCat).map((c) => ({
      category: c.category,
      Completion: c.total > 0 ? Math.round((c.completed / c.total) * 100) : 0,
    }));
  }, [roadmap]);

  const activityHistory = useMemo(() => {
    if (!roadmap) return [];
    return roadmap.tasks
      .filter((t) => t.status !== 'not_started' || Number(t.logged_hours) > 0 || t.notes)
      .sort((a, b) => {
        const dateA = a.completion_date ?? a.updated_at ?? '';
        const dateB = b.completion_date ?? b.updated_at ?? '';
        return dateB.localeCompare(dateA);
      });
  }, [roadmap]);

  return (
    <AppShell
      title="Progress & Learning History"
      subtitle="Track completed milestones, study hours, and semester achievements"
    >
      {loading ? (
        <div className="py-20 flex flex-col items-center justify-center gap-3 text-sm text-slate-500">
          <Loader2 className="h-6 w-6 animate-spin text-indigo-600" />
          <span>Loading progress analytics...</span>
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
                  void loadRoadmap();
                }}
                className="inline-flex items-center gap-1.5 self-start sm:self-auto rounded-lg border border-rose-300 bg-white px-3 py-1.5 text-xs font-semibold text-rose-800 hover:bg-rose-100 cursor-pointer shrink-0"
              >
                <RefreshCw className="h-3.5 w-3.5" />
                <span>Retry</span>
              </button>
            </div>
          )}

          {!roadmap && !error ? (
            <div className="rounded-2xl border border-slate-200 bg-white p-8 text-center space-y-4 shadow-xs">
              <h2 className="text-lg font-semibold text-slate-900">No active roadmap found</h2>
              <p className="text-sm text-slate-600">
                Generate your personalized roadmap first to start tracking completion and study hours.
              </p>
              <Link
                to="/roadmap"
                className="inline-flex items-center gap-2 rounded-xl bg-indigo-600 px-5 py-2.5 text-sm font-semibold text-white hover:bg-indigo-700"
              >
                <span>Go to 4-Year Roadmap</span>
                <ArrowRight className="h-4 w-4" />
              </Link>
            </div>
          ) : roadmap ? (
            <>
              {/* Status breakdown KPI cards */}
              <section className="grid grid-cols-2 lg:grid-cols-5 gap-4">
                <div className="rounded-2xl border border-emerald-200 bg-white p-4 shadow-xs">
                  <p className="text-xs font-medium text-slate-500">Completed</p>
                  <p className="mt-1.5 text-2xl font-bold text-emerald-700 tabular-nums">
                    {stats.completed}
                  </p>
                </div>
                <div className="rounded-2xl border border-indigo-200 bg-white p-4 shadow-xs">
                  <p className="text-xs font-medium text-slate-500">In Progress</p>
                  <p className="mt-1.5 text-2xl font-bold text-indigo-700 tabular-nums">
                    {stats.inProgress}
                  </p>
                </div>
                <div className="rounded-2xl border border-amber-200 bg-white p-4 shadow-xs">
                  <p className="text-xs font-medium text-slate-500">Needs Revision</p>
                  <p className="mt-1.5 text-2xl font-bold text-amber-700 tabular-nums">
                    {stats.needsRevision}
                  </p>
                </div>
                <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-xs">
                  <p className="text-xs font-medium text-slate-500">Not Started</p>
                  <p className="mt-1.5 text-2xl font-bold text-slate-700 tabular-nums">
                    {stats.notStarted}
                  </p>
                </div>
                <div className="col-span-2 lg:col-span-1 rounded-2xl border border-slate-200 bg-white p-4 shadow-xs">
                  <div className="flex items-center gap-1.5 text-xs font-medium text-slate-500">
                    <Clock className="h-3.5 w-3.5 text-indigo-600" />
                    <span>Logged Hours</span>
                  </div>
                  <p className="mt-1.5 text-2xl font-bold text-slate-900 tabular-nums">
                    {stats.totalLoggedHours.toFixed(1)}h
                  </p>
                </div>
              </section>

              {/* Charts */}
              <section className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                <div className="rounded-2xl border border-slate-200 bg-white p-5 sm:p-6 shadow-xs">
                  <div className="flex items-center gap-2 mb-4">
                    <TrendingUp className="h-4 w-4 text-indigo-600" />
                    <h3 className="text-base font-semibold text-slate-900">
                      Tasks Across Semesters 1–8
                    </h3>
                  </div>
                  <div className="h-64 w-full">
                    <ResponsiveContainer width="100%" height="100%">
                      <BarChart
                        data={semesterChartData}
                        margin={{ top: 8, right: 12, left: -16, bottom: 4 }}
                      >
                        <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                        <XAxis dataKey="semester" tick={{ fontSize: 11, fill: '#475569' }} />
                        <YAxis allowDecimals={false} tick={{ fontSize: 11, fill: '#475569' }} />
                        <Tooltip
                          contentStyle={{
                            borderRadius: '0.75rem',
                            borderColor: '#e2e8f0',
                            fontSize: '12px',
                          }}
                        />
                        <Legend wrapperStyle={{ fontSize: '12px' }} />
                        <Bar dataKey="Completed" stackId="a" fill="#059669" radius={[0, 0, 0, 0]} />
                        <Bar dataKey="Remaining" stackId="a" fill="#cbd5e1" radius={[4, 4, 0, 0]} />
                      </BarChart>
                    </ResponsiveContainer>
                  </div>
                </div>

                <div className="rounded-2xl border border-slate-200 bg-white p-5 sm:p-6 shadow-xs">
                  <div className="flex items-center gap-2 mb-4">
                    <CheckCircle2 className="h-4 w-4 text-emerald-600" />
                    <h3 className="text-base font-semibold text-slate-900">
                      Completion % by Category
                    </h3>
                  </div>
                  <div className="h-64 w-full">
                    <ResponsiveContainer width="100%" height="100%">
                      <BarChart
                        data={categoryChartData}
                        margin={{ top: 8, right: 12, left: -16, bottom: 20 }}
                      >
                        <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                        <XAxis
                          dataKey="category"
                          tick={{ fontSize: 11, fill: '#475569' }}
                          interval={0}
                          angle={-15}
                          textAnchor="end"
                        />
                        <YAxis domain={[0, 100]} tick={{ fontSize: 11, fill: '#475569' }} />
                        <Tooltip
                          formatter={(val) => [`${val}%`, 'Completion']}
                          contentStyle={{
                            borderRadius: '0.75rem',
                            borderColor: '#e2e8f0',
                            fontSize: '12px',
                          }}
                        />
                        <Bar dataKey="Completion" fill="#4f46e5" radius={[6, 6, 0, 0]} />
                      </BarChart>
                    </ResponsiveContainer>
                  </div>
                </div>
              </section>

              {/* Learning History */}
              <section className="rounded-2xl border border-slate-200 bg-white shadow-xs overflow-hidden">
                <div className="p-5 sm:px-6 border-b border-slate-200 flex items-center justify-between gap-4">
                  <div className="flex items-center gap-2">
                    <History className="h-4 w-4 text-indigo-600" />
                    <div>
                      <h3 className="text-base font-semibold text-slate-900">Learning History</h3>
                      <p className="text-xs text-slate-500">
                        Active, completed, and revised roadmap activities
                      </p>
                    </div>
                  </div>
                  <Link
                    to="/roadmap"
                    className="text-xs font-semibold text-indigo-600 hover:text-indigo-700"
                  >
                    Update Tasks →
                  </Link>
                </div>

                {activityHistory.length === 0 ? (
                  <div className="p-8 text-center text-sm text-slate-500">
                    No activity recorded yet. Start or complete a task in your 4-Year Roadmap!
                  </div>
                ) : (
                  <div className="divide-y divide-slate-100">
                    {activityHistory.map((item) => {
                      const statusMeta = STATUS_META[item.status];
                      const dateLabel = item.completion_date
                        ? `Completed ${new Date(item.completion_date).toLocaleDateString()}`
                        : item.updated_at
                          ? `Updated ${new Date(item.updated_at).toLocaleDateString()}`
                          : 'Active';

                      return (
                        <div
                          key={item.id}
                          className="p-4 sm:px-6 flex flex-col sm:flex-row sm:items-center justify-between gap-3"
                        >
                          <div className="space-y-1 min-w-0">
                            <div className="flex flex-wrap items-center gap-2 text-[11px] font-medium">
                              <span
                                className={`rounded-full border px-2 py-0.5 ${statusMeta.badgeClass}`}
                              >
                                {statusMeta.label}
                              </span>
                              <span className="rounded-md bg-slate-100 px-2 py-0.5 text-slate-700">
                                Sem {item.semester}
                              </span>
                              <span className="rounded-md bg-slate-100 px-2 py-0.5 text-slate-700">
                                {formatCategory(item.category)}
                              </span>
                            </div>
                            <p className="text-sm font-semibold text-slate-900">{item.title}</p>
                            {item.notes && (
                              <p className="text-xs text-slate-600 italic">“{item.notes}”</p>
                            )}
                          </div>

                          <div className="text-xs text-slate-500 sm:text-right shrink-0 space-y-0.5">
                            <p className="font-semibold text-slate-800 tabular-nums">
                              {Number(item.logged_hours).toFixed(1)}h logged
                            </p>
                            <p>{dateLabel}</p>
                          </div>
                        </div>
                      );
                    })}
                  </div>
                )}
              </section>
            </>
          ) : null}
        </div>
      )}
    </AppShell>
  );
}
