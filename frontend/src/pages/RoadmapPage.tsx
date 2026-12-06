import { useCallback, useEffect, useMemo, useState } from 'react';
import {
  AlertCircle,
  CheckCircle2,
  ChevronDown,
  ChevronRight,
  Clock,
  HelpCircle,
  Loader2,
  Lock,
  RefreshCw,
  Unlock,
} from 'lucide-react';
import { ApiError } from '../api/client';
import { roadmapApi } from '../api/phase3';
import { AppShell } from '../components/AppShell';
import { TaskExplanationPanel } from '../components/TaskExplanationPanel';
import { useAuth } from '../context/AuthContext';
import type { Roadmap, RoadmapTask, TaskProgressStatus } from '../types/api';
import {
  DIFFICULTY_STYLES,
  STATUS_META,
  buildTaskExplanation,
  formatCategory,
} from '../utils/formatting';

type FilterMode = 'all' | 'unlocked' | 'pending' | 'completed';

const YEAR_TITLES: Record<number, string> = {
  1: '1st Year — Foundation Building',
  2: '2nd Year — Technical Development',
  3: '3rd Year — Industry & Internship Prep',
  4: '4th Year — Placement Readiness',
};

export function RoadmapPage() {
  const { profile } = useAuth();
  const [roadmap, setRoadmap] = useState<Roadmap | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [generating, setGenerating] = useState(false);
  const [filterMode, setFilterMode] = useState<FilterMode>('all');
  const [expandedSemesters, setExpandedSemesters] = useState<Record<number, boolean>>(() => {
    const cur = profile?.current_semester ?? 1;
    return { [cur]: true };
  });
  const [expandedExplainId, setExpandedExplainId] = useState<string | null>(null);
  const [updatingTaskId, setUpdatingTaskId] = useState<string | null>(null);
  const [editingTaskNote, setEditingTaskNote] = useState<{
    taskId: string;
    hours: number;
    notes: string;
  } | null>(null);

  const loadRoadmap = useCallback(async () => {
    setError(null);
    try {
      const res = await roadmapApi.getCurrent();
      setRoadmap(res);
    } catch (err) {
      if (err instanceof ApiError && err.status === 404) {
        setRoadmap(null);
      } else {
        setError(err instanceof ApiError ? err.message : 'Unable to load roadmap.');
      }
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadRoadmap();
  }, [loadRoadmap]);

  useEffect(() => {
    if (profile?.current_semester) {
      setExpandedSemesters((prev) => ({
        ...prev,
        [profile.current_semester]: true,
      }));
    }
  }, [profile?.current_semester]);

  const handleGenerate = async () => {
    setGenerating(true);
    setError(null);
    try {
      const res = await roadmapApi.generate('manual_regeneration');
      setRoadmap(res);
      if (profile?.current_semester) {
        setExpandedSemesters({ [profile.current_semester]: true });
      }
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Unable to generate roadmap.');
    } finally {
      setGenerating(false);
    }
  };

  const handleStatusChange = async (
    task: RoadmapTask,
    nextStatus: TaskProgressStatus,
    loggedHours?: number,
    notes?: string | null,
  ) => {
    setUpdatingTaskId(task.id);
    setError(null);
    try {
      await roadmapApi.updateTaskProgress(task.id, {
        status: nextStatus,
        logged_hours: loggedHours ?? task.logged_hours,
        notes: notes !== undefined ? notes : task.notes,
      });
      await loadRoadmap();
      setEditingTaskNote(null);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Unable to update task progress.');
    } finally {
      setUpdatingTaskId(null);
    }
  };

  const tasksBySemester = useMemo(() => {
    const map: Record<number, RoadmapTask[]> = {
      1: [],
      2: [],
      3: [],
      4: [],
      5: [],
      6: [],
      7: [],
      8: [],
    };
    if (!roadmap) return map;

    roadmap.tasks.forEach((task) => {
      const matches =
        filterMode === 'all' ||
        (filterMode === 'unlocked' && task.is_unlocked) ||
        (filterMode === 'pending' && task.status !== 'completed') ||
        (filterMode === 'completed' && task.status === 'completed');

      if (matches && map[task.semester]) {
        map[task.semester].push(task);
      }
    });

    Object.values(map).forEach((list) =>
      list.sort((a, b) => a.order_in_semester - b.order_in_semester),
    );
    return map;
  }, [roadmap, filterMode]);

  const toggleSemester = (sem: number) => {
    setExpandedSemesters((prev) => ({ ...prev, [sem]: !prev[sem] }));
  };

  return (
    <AppShell
      title="4-Year / 8-Semester Roadmap"
      subtitle="Prerequisite-ordered learning path personalized to your target career"
    >
      {loading ? (
        <div className="py-20 flex flex-col items-center justify-center gap-3 text-sm text-slate-500">
          <Loader2 className="h-6 w-6 animate-spin text-indigo-600" />
          <span>Loading your 8-semester roadmap...</span>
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
              <h2 className="text-lg font-semibold text-slate-900">
                No active roadmap generated yet
              </h2>
              <p className="text-sm text-slate-600 max-w-lg mx-auto">
                Generate your personalized 8-semester roadmap based on your current semester, diagnostic skill assessment, and target career goal.
              </p>
              <button
                type="button"
                disabled={generating}
                onClick={() => void handleGenerate()}
                className="inline-flex items-center gap-2 rounded-xl bg-indigo-600 px-5 py-2.5 text-sm font-semibold text-white hover:bg-indigo-700 disabled:opacity-60 cursor-pointer"
              >
                {generating ? (
                  <Loader2 className="h-4 w-4 animate-spin" />
                ) : (
                  <RefreshCw className="h-4 w-4" />
                )}
                <span>Generate My 8-Semester Roadmap</span>
              </button>
            </div>
          ) : roadmap ? (
            <>
              {/* Header summary & controls */}
              <section className="rounded-2xl border border-slate-200 bg-white p-5 sm:p-6 shadow-xs space-y-4">
                <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
                  <div>
                    <div className="flex flex-wrap items-center gap-2">
                      <span className="rounded-full bg-indigo-50 border border-indigo-200 px-2.5 py-0.5 text-xs font-semibold text-indigo-700">
                        Version {roadmap.version}
                      </span>
                      {roadmap.career_name && (
                        <span className="text-sm font-semibold text-slate-900">
                          {roadmap.career_name}
                        </span>
                      )}
                    </div>
                    <p className="mt-1 text-xs text-slate-500">
                      {roadmap.completed_tasks} of {roadmap.total_tasks} tasks completed (
                      {Math.round(roadmap.overall_progress_percent)}%)
                    </p>
                  </div>

                  <div className="flex flex-wrap items-center gap-2">
                    <button
                      type="button"
                      disabled={generating}
                      onClick={() => void handleGenerate()}
                      className="inline-flex items-center gap-2 rounded-xl bg-indigo-600 px-4 py-2 text-sm font-semibold text-white hover:bg-indigo-700 disabled:opacity-60 cursor-pointer"
                    >
                      {generating ? (
                        <Loader2 className="h-4 w-4 animate-spin" />
                      ) : (
                        <RefreshCw className="h-4 w-4" />
                      )}
                      <span>Regenerate Roadmap</span>
                    </button>
                  </div>
                </div>

                <div className="h-2 w-full rounded-full bg-slate-100 overflow-hidden">
                  <div
                    className="h-full rounded-full bg-emerald-600 transition-all"
                    style={{
                      width: `${Math.min(100, Math.max(0, roadmap.overall_progress_percent))}%`,
                    }}
                  />
                </div>

                <div className="flex flex-wrap items-center justify-between gap-3 pt-1">
                  <div className="flex flex-wrap gap-2">
                    {(
                      [
                        { id: 'all', label: 'All Tasks' },
                        { id: 'unlocked', label: 'Unlocked Only' },
                        { id: 'pending', label: 'Pending' },
                        { id: 'completed', label: 'Completed' },
                      ] as const
                    ).map((pill) => (
                      <button
                        key={pill.id}
                        type="button"
                        onClick={() => setFilterMode(pill.id)}
                        className={`rounded-full px-3 py-1 text-xs font-medium border transition-colors cursor-pointer ${
                          filterMode === pill.id
                            ? 'bg-indigo-600 border-indigo-600 text-white'
                            : 'bg-slate-50 border-slate-200 text-slate-600 hover:bg-slate-100'
                        }`}
                      >
                        {pill.label}
                      </button>
                    ))}
                  </div>

                  <div className="flex items-center gap-2 text-xs">
                    <button
                      type="button"
                      onClick={() =>
                        setExpandedSemesters({
                          1: true,
                          2: true,
                          3: true,
                          4: true,
                          5: true,
                          6: true,
                          7: true,
                          8: true,
                        })
                      }
                      className="text-indigo-600 hover:text-indigo-700 font-medium cursor-pointer"
                    >
                      Expand all
                    </button>
                    <span className="text-slate-300">|</span>
                    <button
                      type="button"
                      onClick={() => setExpandedSemesters({})}
                      className="text-slate-600 hover:text-slate-800 font-medium cursor-pointer"
                    >
                      Collapse all
                    </button>
                  </div>
                </div>
              </section>

              {/* Year 1-4 / Semester 1-8 Accordions */}
              {[1, 2, 3, 4].map((year) => {
                const sems = [(year - 1) * 2 + 1, year * 2];
                return (
                  <section key={year} className="space-y-3">
                    <h2 className="text-sm font-bold uppercase tracking-wider text-slate-500 px-1">
                      {YEAR_TITLES[year]}
                    </h2>

                    <div className="space-y-3">
                      {sems.map((sem) => {
                        const tasks = tasksBySemester[sem] ?? [];
                        const allSemTasks = roadmap.tasks.filter((t) => t.semester === sem);
                        const completedCount = allSemTasks.filter(
                          (t) => t.status === 'completed',
                        ).length;
                        const totalHours = allSemTasks.reduce(
                          (sum, t) => sum + t.estimated_hours,
                          0,
                        );
                        const isCurrentSem = profile?.current_semester === sem;
                        const isOpen = Boolean(expandedSemesters[sem]);

                        return (
                          <div
                            key={sem}
                            className={`rounded-2xl border bg-white shadow-xs overflow-hidden ${
                              isCurrentSem ? 'border-indigo-300 ring-1 ring-indigo-100' : 'border-slate-200'
                            }`}
                          >
                            <button
                              type="button"
                              onClick={() => toggleSemester(sem)}
                              className="w-full px-5 py-4 flex items-center justify-between gap-4 hover:bg-slate-50/70 transition-colors cursor-pointer text-left"
                            >
                              <div className="flex items-center gap-3 min-w-0">
                                {isOpen ? (
                                  <ChevronDown className="h-4 w-4 text-slate-500 shrink-0" />
                                ) : (
                                  <ChevronRight className="h-4 w-4 text-slate-500 shrink-0" />
                                )}
                                <div className="min-w-0">
                                  <div className="flex flex-wrap items-center gap-2">
                                    <span className="text-base font-semibold text-slate-900">
                                      Semester {sem}
                                    </span>
                                    {isCurrentSem && (
                                      <span className="rounded-full bg-indigo-600 px-2 py-0.5 text-[10px] font-semibold text-white">
                                        Current Semester
                                      </span>
                                    )}
                                  </div>
                                  <p className="text-xs text-slate-500 mt-0.5">
                                    {completedCount}/{allSemTasks.length} completed · {totalHours}{' '}
                                    est. hours
                                  </p>
                                </div>
                              </div>

                              <div className="hidden sm:flex items-center gap-3 w-40 shrink-0">
                                <div className="h-2 flex-1 rounded-full bg-slate-100 overflow-hidden">
                                  <div
                                    className="h-full rounded-full bg-emerald-600"
                                    style={{
                                      width: `${
                                        allSemTasks.length > 0
                                          ? Math.round((completedCount / allSemTasks.length) * 100)
                                          : 0
                                      }%`,
                                    }}
                                  />
                                </div>
                                <span className="text-xs font-semibold text-slate-700 tabular-nums w-9 text-right">
                                  {allSemTasks.length > 0
                                    ? Math.round((completedCount / allSemTasks.length) * 100)
                                    : 0}
                                  %
                                </span>
                              </div>
                            </button>

                            {isOpen && (
                              <div className="border-t border-slate-200 divide-y divide-slate-100 bg-slate-50/30">
                                {tasks.length === 0 ? (
                                  <p className="px-5 py-6 text-xs text-slate-500 text-center">
                                    No tasks match the current filter in Semester {sem}.
                                  </p>
                                ) : (
                                  tasks.map((task) => {
                                    const statusMeta = STATUS_META[task.status];
                                    const isExplainOpen = expandedExplainId === task.id;
                                    const isBusy = updatingTaskId === task.id;
                                    const isEditingNote = editingTaskNote?.taskId === task.id;
                                    const explanation = buildTaskExplanation(task);

                                    return (
                                      <div key={task.id} className="p-4 sm:p-5 bg-white space-y-3">
                                        <div className="flex flex-col lg:flex-row lg:items-start lg:justify-between gap-3">
                                          <div className="space-y-1.5 min-w-0">
                                            <div className="flex flex-wrap items-center gap-1.5 text-[11px] font-medium">
                                              <span className="rounded-md bg-slate-100 px-2 py-0.5 text-slate-700">
                                                {formatCategory(task.category)}
                                              </span>
                                              <span
                                                className={`rounded-full border px-2 py-0.5 capitalize ${
                                                  DIFFICULTY_STYLES[task.difficulty] ??
                                                  'bg-slate-100 text-slate-700 border-slate-200'
                                                }`}
                                              >
                                                {task.difficulty}
                                              </span>
                                              {task.primary_skill_name && (
                                                <span className="rounded-full bg-indigo-50 border border-indigo-200 px-2 py-0.5 text-indigo-700">
                                                  {task.primary_skill_name}
                                                </span>
                                              )}
                                              <span className="inline-flex items-center gap-1 text-slate-500 ml-1">
                                                <Clock className="h-3 w-3" />
                                                {task.estimated_hours}h
                                              </span>
                                              {task.is_mandatory && (
                                                <span className="rounded-full bg-slate-900 text-white px-2 py-0.5 text-[10px]">
                                                  Core
                                                </span>
                                              )}
                                            </div>

                                            <h3 className="text-sm sm:text-base font-semibold text-slate-900">
                                              {task.title}
                                            </h3>
                                            <p className="text-xs sm:text-sm text-slate-600 leading-relaxed">
                                              {task.description}
                                            </p>

                                            {/* Prerequisite / Lock indicator */}
                                            <div className="flex flex-wrap items-center gap-2 pt-1">
                                              {task.is_unlocked ? (
                                                <span className="inline-flex items-center gap-1 text-[11px] font-medium text-emerald-700">
                                                  <Unlock className="h-3.5 w-3.5" />
                                                  <span>Unlocked</span>
                                                </span>
                                              ) : (
                                                <span className="inline-flex items-center gap-1 text-[11px] font-medium text-amber-700 bg-amber-50 border border-amber-200 rounded-full px-2.5 py-0.5">
                                                  <Lock className="h-3 w-3" />
                                                  <span>
                                                    Requires:{' '}
                                                    {task.prerequisites
                                                      .filter((p) => p.status !== 'completed')
                                                      .map((p) => p.title)
                                                      .join(', ') || 'Prerequisite'}
                                                  </span>
                                                </span>
                                              )}
                                            </div>
                                          </div>

                                          {/* Status controls */}
                                          <div className="flex flex-wrap items-center gap-2 shrink-0">
                                            <button
                                              type="button"
                                              onClick={() =>
                                                setExpandedExplainId(isExplainOpen ? null : task.id)
                                              }
                                              className={`inline-flex items-center gap-1.5 rounded-lg border px-3 py-1.5 text-xs font-medium transition-colors cursor-pointer ${
                                                isExplainOpen
                                                  ? 'border-indigo-300 bg-indigo-50 text-indigo-700'
                                                  : 'border-slate-200 bg-white text-slate-700 hover:bg-slate-50'
                                              }`}
                                            >
                                              <HelpCircle className="h-3.5 w-3.5" />
                                              <span>Why recommended?</span>
                                            </button>

                                            <div className="relative flex items-center gap-1.5">
                                              {isBusy && (
                                                <Loader2 className="h-3.5 w-3.5 animate-spin text-indigo-600" />
                                              )}
                                              <select
                                                aria-label={`Status for ${task.title}`}
                                                value={task.status}
                                                disabled={isBusy}
                                                onChange={(e) =>
                                                  void handleStatusChange(
                                                    task,
                                                    e.target.value as TaskProgressStatus,
                                                  )
                                                }
                                                className={`rounded-lg border px-2.5 py-1.5 text-xs font-semibold cursor-pointer focus:outline-none focus:ring-2 focus:ring-indigo-500/20 ${statusMeta.badgeClass}`}
                                              >
                                                <option value="not_started">Not Started</option>
                                                <option value="in_progress">In Progress</option>
                                                <option value="completed">Completed</option>
                                                <option value="needs_revision">Needs Revision</option>
                                              </select>
                                            </div>

                                            <button
                                              type="button"
                                              onClick={() =>
                                                setEditingTaskNote(
                                                  isEditingNote
                                                    ? null
                                                    : {
                                                        taskId: task.id,
                                                        hours: task.logged_hours,
                                                        notes: task.notes ?? '',
                                                      },
                                                )
                                              }
                                              className="rounded-lg border border-slate-200 px-2.5 py-1.5 text-xs font-medium text-slate-600 hover:bg-slate-50 cursor-pointer"
                                            >
                                              Log Hours / Notes
                                            </button>
                                          </div>
                                        </div>

                                        {isEditingNote && editingTaskNote && (
                                          <div className="rounded-xl border border-slate-200 bg-slate-50 p-3.5 flex flex-col sm:flex-row items-stretch sm:items-end gap-3">
                                            <div className="w-full sm:w-32">
                                              <label
                                                htmlFor={`roadmap-logged-hours-${task.id}`}
                                                className="block text-[11px] font-medium text-slate-600"
                                              >
                                                Logged hours
                                              </label>
                                              <input
                                                id={`roadmap-logged-hours-${task.id}`}
                                                type="number"
                                                min={0}
                                                max={200}
                                                step={0.5}
                                                value={editingTaskNote.hours}
                                                onChange={(e) =>
                                                  setEditingTaskNote({
                                                    ...editingTaskNote,
                                                    hours: Number(e.target.value),
                                                  })
                                                }
                                                className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-2.5 py-1.5 text-xs"
                                              />
                                            </div>
                                            <div className="flex-1">
                                              <label
                                                htmlFor={`roadmap-study-notes-${task.id}`}
                                                className="block text-[11px] font-medium text-slate-600"
                                              >
                                                Study notes
                                              </label>
                                              <input
                                                id={`roadmap-study-notes-${task.id}`}
                                                type="text"
                                                value={editingTaskNote.notes}
                                                onChange={(e) =>
                                                  setEditingTaskNote({
                                                    ...editingTaskNote,
                                                    notes: e.target.value,
                                                  })
                                                }
                                                placeholder="What did you build or practice?"
                                                className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-2.5 py-1.5 text-xs"
                                              />
                                            </div>
                                            <button
                                              type="button"
                                              disabled={isBusy}
                                              onClick={() =>
                                                void handleStatusChange(
                                                  task,
                                                  task.status,
                                                  editingTaskNote.hours,
                                                  editingTaskNote.notes,
                                                )
                                              }
                                              className="inline-flex items-center justify-center gap-1 rounded-lg bg-indigo-600 px-3.5 py-1.5 text-xs font-semibold text-white hover:bg-indigo-700 cursor-pointer"
                                            >
                                              <CheckCircle2 className="h-3.5 w-3.5" />
                                              <span>Save</span>
                                            </button>
                                          </div>
                                        )}

                                        {isExplainOpen && (
                                          <TaskExplanationPanel explanation={explanation} />
                                        )}
                                      </div>
                                    );
                                  })
                                )}
                              </div>
                            )}
                          </div>
                        );
                      })}
                    </div>
                  </section>
                );
              })}
            </>
          ) : null}
        </div>
      )}
    </AppShell>
  );
}
