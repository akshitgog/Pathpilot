import { useCallback, useEffect, useMemo, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  AlertCircle,
  AlertTriangle,
  CalendarDays,
  CheckCircle2,
  Clock,
  Loader2,
  RefreshCw,
} from 'lucide-react';
import { ApiError } from '../api/client';
import { plannerApi } from '../api/phase3';
import { AppShell } from '../components/AppShell';
import type { DaySlot, WeeklyPlan, WeeklyPlanItem } from '../types/api';
import { DAY_SLOTS, DIFFICULTY_STYLES, formatCategory } from '../utils/formatting';

function HoursInput({
  value,
  disabled,
  label,
  onCommit,
  onInvalid,
}: {
  value: number;
  disabled: boolean;
  label: string;
  onCommit: (nextHours: number) => Promise<boolean>;
  onInvalid: (msg: string) => void;
}) {
  const [draft, setDraft] = useState(String(value));

  useEffect(() => {
    setDraft(String(value));
  }, [value]);

  const commit = async () => {
    const parsed = Number(draft);
    if (Number.isNaN(parsed) || parsed < 0.5 || parsed > 40) {
      setDraft(String(value));
      onInvalid('Allocated hours must be between 0.5 and 40.');
      return;
    }
    if (parsed === Number(value)) return;
    const ok = await onCommit(parsed);
    if (!ok) {
      setDraft(String(value));
    }
  };

  return (
    <input
      type="number"
      min={0.5}
      max={40}
      step={0.5}
      disabled={disabled}
      aria-label={label}
      value={draft}
      onChange={(e) => setDraft(e.target.value)}
      onBlur={() => void commit()}
      onKeyDown={(e) => {
        if (e.key === 'Enter') {
          (e.currentTarget as HTMLInputElement).blur();
        }
      }}
      className="w-12 bg-transparent text-right font-semibold text-slate-900 tabular-nums focus:outline-none disabled:opacity-60"
    />
  );
}

export function WeeklyPlannerPage() {
  const [plan, setPlan] = useState<WeeklyPlan | null>(null);
  const [loading, setLoading] = useState(true);
  const [generating, setGenerating] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [selectedDayFilter, setSelectedDayFilter] = useState<'all' | DaySlot>('all');
  const [updatingItemId, setUpdatingItemId] = useState<string | null>(null);

  const loadPlan = useCallback(async () => {
    setError(null);
    try {
      const res = await plannerApi.getWeekly();
      setPlan(res);
    } catch (err) {
      if (err instanceof ApiError && err.status === 404) {
        setPlan(null);
      } else {
        setError(err instanceof ApiError ? err.message : 'Unable to load weekly plan.');
      }
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadPlan();
  }, [loadPlan]);

  const handleGenerate = async () => {
    setGenerating(true);
    setError(null);
    try {
      const res = await plannerApi.generateWeekly();
      setPlan(res);
    } catch (err) {
      setError(
        err instanceof ApiError
          ? err.message
          : 'Unable to generate weekly plan. Ensure your roadmap is generated first.',
      );
    } finally {
      setGenerating(false);
    }
  };

  const handleUpdateItem = async (
    item: WeeklyPlanItem,
    patch: { is_done?: boolean; day_slot?: DaySlot; allocated_hours?: number },
  ): Promise<boolean> => {
    setUpdatingItemId(item.id);
    setError(null);
    try {
      await plannerApi.updateItem(item.id, patch);
      await loadPlan();
      return true;
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Unable to update weekly item.');
      return false;
    } finally {
      setUpdatingItemId(null);
    }
  };

  const groupedByDay = useMemo(() => {
    const groups: Record<DaySlot, WeeklyPlanItem[]> = {
      mon: [],
      tue: [],
      wed: [],
      thu: [],
      fri: [],
      sat: [],
      sun: [],
      flexible: [],
    };
    if (!plan) return groups;
    plan.items.forEach((item) => {
      if (groups[item.day_slot]) {
        groups[item.day_slot].push(item);
      } else {
        groups.flexible.push(item);
      }
    });
    return groups;
  }, [plan]);

  const visibleSlots = useMemo(() => {
    if (selectedDayFilter !== 'all') {
      return DAY_SLOTS.filter((d) => d.value === selectedDayFilter);
    }
    return DAY_SLOTS.filter((d) => groupedByDay[d.value].length > 0);
  }, [selectedDayFilter, groupedByDay]);

  const completedItemsCount = plan ? plan.items.filter((i) => i.is_done).length : 0;

  return (
    <AppShell
      title="Adaptive Weekly Planner"
      subtitle="Unlocked semester tasks packed inside your weekly study hour budget"
    >
      {loading ? (
        <div className="py-20 flex flex-col items-center justify-center gap-3 text-sm text-slate-500">
          <Loader2 className="h-6 w-6 animate-spin text-indigo-600" />
          <span>Loading your weekly study plan...</span>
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
                  void loadPlan();
                }}
                className="inline-flex items-center gap-1.5 self-start sm:self-auto rounded-lg border border-rose-300 bg-white px-3 py-1.5 text-xs font-semibold text-rose-800 hover:bg-rose-100 cursor-pointer shrink-0"
              >
                <RefreshCw className="h-3.5 w-3.5" />
                <span>Retry</span>
              </button>
            </div>
          )}

          {!plan && !error ? (
            <div className="rounded-2xl border border-slate-200 bg-white p-8 text-center space-y-4 shadow-xs">
              <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-xl bg-indigo-50 text-indigo-600">
                <CalendarDays className="h-6 w-6" />
              </div>
              <h2 className="text-lg font-semibold text-slate-900">No weekly study plan yet</h2>
              <p className="text-sm text-slate-600 max-w-lg mx-auto">
                Pack your highest-priority unlocked roadmap tasks into this week&apos;s available study hours. If you haven&apos;t generated your 8-semester roadmap yet, do that first.
              </p>
              <div className="flex flex-wrap items-center justify-center gap-3">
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
                  <span>Generate Weekly Plan</span>
                </button>
                <Link
                  to="/roadmap"
                  className="rounded-xl border border-slate-200 px-4 py-2.5 text-sm font-medium text-slate-700 hover:bg-slate-50"
                >
                  View Roadmap
                </Link>
              </div>
            </div>
          ) : plan ? (
            <>
              {/* Weekly Budget Header */}
              <section className="rounded-2xl border border-slate-200 bg-white p-5 sm:p-6 shadow-xs space-y-4">
                <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
                  <div>
                    <div className="flex flex-wrap items-center gap-2 text-xs font-medium text-slate-500">
                      <span>Week starting {plan.week_start_date}</span>
                      <span>·</span>
                      <span>
                        {completedItemsCount}/{plan.items.length} items done
                      </span>
                    </div>
                    <div className="mt-1 flex items-baseline gap-2">
                      <h2 className="text-xl font-bold text-slate-900 tabular-nums">
                        {plan.planned_hours} / {plan.budget_hours} hrs planned
                      </h2>
                      {plan.is_overloaded ? (
                        <span className="rounded-full bg-amber-50 border border-amber-200 px-2.5 py-0.5 text-xs font-semibold text-amber-800">
                          Over Budget
                        </span>
                      ) : (
                        <span className="rounded-full bg-emerald-50 border border-emerald-200 px-2.5 py-0.5 text-xs font-semibold text-emerald-700">
                          Within Budget
                        </span>
                      )}
                    </div>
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
                      <span>Generate / Refresh Week Plan</span>
                    </button>
                  </div>
                </div>

                {/* Budget Progress Bar */}
                <div className="h-2.5 w-full rounded-full bg-slate-100 overflow-hidden">
                  <div
                    className={`h-full rounded-full transition-all ${
                      plan.is_overloaded ? 'bg-amber-500' : 'bg-indigo-600'
                    }`}
                    style={{
                      width: `${Math.min(
                        100,
                        Math.round((plan.planned_hours / Math.max(1, plan.budget_hours)) * 100),
                      )}%`,
                    }}
                  />
                </div>

                {plan.is_overloaded && (
                  <div className="flex items-start gap-2.5 rounded-xl border border-amber-200 bg-amber-50 p-3.5 text-xs sm:text-sm text-amber-900">
                    <AlertTriangle className="h-4 w-4 mt-0.5 shrink-0 text-amber-600" />
                    <div>
                      <p className="font-semibold">Weekly workload exceeds your study budget</p>
                      <p className="mt-0.5 text-amber-800">
                        {plan.overload_warning ||
                          'Consider reducing allocated hours per task, shifting items to Flexible, or increasing your weekly hours in Profile.'}
                      </p>
                    </div>
                  </div>
                )}

                {/* Day Filter Pills */}
                <div className="flex flex-wrap gap-1.5 pt-1">
                  <button
                    type="button"
                    onClick={() => setSelectedDayFilter('all')}
                    className={`rounded-full px-3 py-1 text-xs font-medium border cursor-pointer ${
                      selectedDayFilter === 'all'
                        ? 'bg-indigo-600 border-indigo-600 text-white'
                        : 'bg-slate-50 border-slate-200 text-slate-600 hover:bg-slate-100'
                    }`}
                  >
                    All Scheduled ({plan.items.length})
                  </button>
                  {DAY_SLOTS.map((slot) => (
                    <button
                      key={slot.value}
                      type="button"
                      onClick={() => setSelectedDayFilter(slot.value)}
                      className={`rounded-full px-3 py-1 text-xs font-medium border cursor-pointer ${
                        selectedDayFilter === slot.value
                          ? 'bg-indigo-600 border-indigo-600 text-white'
                          : 'bg-slate-50 border-slate-200 text-slate-600 hover:bg-slate-100'
                      }`}
                    >
                      {slot.short} ({groupedByDay[slot.value].length})
                    </button>
                  ))}
                </div>
              </section>

              {/* Grouped Items */}
              {visibleSlots.length === 0 ? (
                <div className="rounded-2xl border border-dashed border-slate-300 bg-white p-8 text-center text-sm text-slate-500">
                  No tasks scheduled for this day slot. Switch day slots on any item or pick “All Scheduled”.
                </div>
              ) : (
                <div className="space-y-4">
                  {visibleSlots.map((slot) => {
                    const items = groupedByDay[slot.value];
                    const dayHours = items.reduce((sum, i) => sum + Number(i.allocated_hours), 0);

                    return (
                      <section
                        key={slot.value}
                        className="rounded-2xl border border-slate-200 bg-white overflow-hidden shadow-xs"
                      >
                        <div className="px-5 py-3 bg-slate-50/80 border-b border-slate-200 flex items-center justify-between">
                          <h3 className="text-sm font-semibold text-slate-900">{slot.label}</h3>
                          <span className="text-xs font-medium text-slate-500 tabular-nums">
                            {dayHours.toFixed(1)} hrs · {items.length} task
                            {items.length === 1 ? '' : 's'}
                          </span>
                        </div>

                        {items.length === 0 ? (
                          <p className="px-5 py-4 text-xs text-slate-500">No items assigned.</p>
                        ) : (
                          <div className="divide-y divide-slate-100">
                            {items.map((item) => {
                              const isBusy = updatingItemId === item.id;
                              return (
                                <div
                                  key={item.id}
                                  className="p-4 sm:px-5 flex flex-col sm:flex-row sm:items-center justify-between gap-3"
                                >
                                  <div className="flex items-start gap-3 min-w-0">
                                    <button
                                      type="button"
                                      disabled={isBusy}
                                      onClick={() =>
                                        void handleUpdateItem(item, { is_done: !item.is_done })
                                      }
                                      aria-label={`Mark ${item.task_title} as ${
                                        item.is_done ? 'not done' : 'done'
                                      }`}
                                      className={`mt-0.5 flex h-5 w-5 shrink-0 items-center justify-center rounded-md border transition-colors cursor-pointer ${
                                        item.is_done
                                          ? 'bg-emerald-600 border-emerald-600 text-white'
                                          : 'bg-white border-slate-300 hover:border-indigo-500'
                                      }`}
                                    >
                                      {item.is_done && <CheckCircle2 className="h-3.5 w-3.5" />}
                                    </button>

                                    <div className="min-w-0">
                                      <p
                                        className={`text-sm font-semibold ${
                                          item.is_done
                                            ? 'line-through text-slate-400'
                                            : 'text-slate-900'
                                        }`}
                                      >
                                        {item.task_title}
                                      </p>
                                      <div className="mt-1 flex flex-wrap items-center gap-1.5 text-[11px] font-medium">
                                        <span className="rounded-md bg-slate-100 px-2 py-0.5 text-slate-700">
                                          Sem {item.task_semester}
                                        </span>
                                        <span className="rounded-md bg-slate-100 px-2 py-0.5 text-slate-700">
                                          {formatCategory(item.task_category)}
                                        </span>
                                        <span
                                          className={`rounded-full border px-2 py-0.5 capitalize ${
                                            DIFFICULTY_STYLES[item.task_difficulty] ??
                                            'bg-slate-100 text-slate-700 border-slate-200'
                                          }`}
                                        >
                                          {item.task_difficulty}
                                        </span>
                                        {item.primary_skill_name && (
                                          <span className="rounded-full bg-indigo-50 border border-indigo-200 px-2 py-0.5 text-indigo-700">
                                            {item.primary_skill_name}
                                          </span>
                                        )}
                                      </div>
                                    </div>
                                  </div>

                                  <div className="flex flex-wrap items-center gap-2 shrink-0 pl-8 sm:pl-0">
                                    {isBusy && (
                                      <Loader2 className="h-3.5 w-3.5 animate-spin text-indigo-600" />
                                    )}

                                    <select
                                      aria-label={`Day slot for ${item.task_title}`}
                                      value={item.day_slot}
                                      disabled={isBusy}
                                      onChange={(e) =>
                                        void handleUpdateItem(item, {
                                          day_slot: e.target.value as DaySlot,
                                        })
                                      }
                                      className="rounded-lg border border-slate-200 bg-white px-2.5 py-1.5 text-xs font-medium text-slate-700 cursor-pointer"
                                    >
                                      {DAY_SLOTS.map((d) => (
                                        <option key={d.value} value={d.value}>
                                          {d.label}
                                        </option>
                                      ))}
                                    </select>

                                    <div className="inline-flex items-center gap-1 rounded-lg border border-slate-200 bg-slate-50 px-2 py-1 text-xs">
                                      <Clock className="h-3.5 w-3.5 text-slate-500" />
                                      <HoursInput
                                        value={Number(item.allocated_hours)}
                                        disabled={isBusy}
                                        label={`Allocated hours for ${item.task_title}`}
                                        onInvalid={(msg) => setError(msg)}
                                        onCommit={(nextVal) =>
                                          handleUpdateItem(item, { allocated_hours: nextVal })
                                        }
                                      />
                                      <span className="text-slate-500">h</span>
                                    </div>
                                  </div>
                                </div>
                              );
                            })}
                          </div>
                        )}
                      </section>
                    );
                  })}
                </div>
              )}
            </>
          ) : null}
        </div>
      )}
    </AppShell>
  );
}
