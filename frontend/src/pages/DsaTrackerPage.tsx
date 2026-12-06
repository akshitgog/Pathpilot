import { useCallback, useEffect, useMemo, useState } from 'react';
import {
  AlertCircle,
  CheckCircle2,
  ChevronDown,
  ChevronRight,
  Code2,
  ExternalLink,
  Loader2,
  Lock,
  RefreshCw,
  ShieldAlert,
  Unlock,
} from 'lucide-react';
import { ApiError } from '../api/client';
import { dsaApi } from '../api/phase4';
import { AppShell } from '../components/AppShell';
import type { DsaProblem, DsaProblemStatus, DsaTopic } from '../types/api';

const PROBLEM_DIFFICULTY_STYLES: Record<string, string> = {
  easy: 'bg-emerald-50 text-emerald-700 border-emerald-200',
  medium: 'bg-amber-50 text-amber-800 border-amber-200',
  hard: 'bg-rose-50 text-rose-700 border-rose-200',
};

const PROBLEM_STATUS_STYLES: Record<DsaProblemStatus, string> = {
  todo: 'bg-slate-100 text-slate-700 border-slate-200',
  solved: 'bg-emerald-50 text-emerald-700 border-emerald-200',
  revisit: 'bg-amber-50 text-amber-800 border-amber-200',
};

export function DsaTrackerPage() {
  const [topics, setTopics] = useState<DsaTopic[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [expandedTopics, setExpandedTopics] = useState<Record<string, boolean>>({});
  const [updatingProblemId, setUpdatingProblemId] = useState<string | null>(null);

  const loadTopics = useCallback(async () => {
    setError(null);
    try {
      const data = await dsaApi.listTopics();
      const sorted = [...data].sort((a, b) => a.order_index - b.order_index);
      setTopics(sorted);
      setExpandedTopics((prev) => {
        if (Object.keys(prev).length > 0) return prev;
        const firstIncomplete = sorted.find((t) => t.solved_count < t.total_count) ?? sorted[0];
        return firstIncomplete ? { [firstIncomplete.id]: true } : {};
      });
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Unable to load DSA topics.');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadTopics();
  }, [loadTopics]);

  const handleStatusChange = async (problem: DsaProblem, nextStatus: DsaProblemStatus) => {
    setUpdatingProblemId(problem.id);
    setError(null);
    try {
      await dsaApi.updateProblemStatus(problem.id, {
        status: nextStatus,
        notes: problem.notes ?? null,
      });
      await loadTopics();
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Unable to update problem status.');
    } finally {
      setUpdatingProblemId(null);
    }
  };

  const totals = useMemo(() => {
    let solved = 0;
    let total = 0;
    let revisit = 0;
    topics.forEach((t) => {
      solved += t.solved_count;
      total += t.total_count;
      revisit += t.problems.filter((p) => p.status === 'revisit').length;
    });
    const percent = total > 0 ? Math.round((solved / total) * 100) : 0;
    return { solved, total, revisit, percent };
  }, [topics]);

  const toggleTopic = (topicId: string) => {
    setExpandedTopics((prev) => ({ ...prev, [topicId]: !prev[topicId] }));
  };

  return (
    <AppShell
      title="DSA & Competitive Programming Tracker"
      subtitle="Structured 9-topic sequence from Arrays & Hashing to Dynamic Programming"
    >
      {loading ? (
        <div className="py-20 flex flex-col items-center justify-center gap-3 text-sm text-slate-500">
          <Loader2 className="h-6 w-6 animate-spin text-indigo-600" />
          <span>Loading DSA problem sheet...</span>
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
                  void loadTopics();
                }}
                className="inline-flex items-center gap-1.5 self-start sm:self-auto rounded-lg border border-rose-300 bg-white px-3 py-1.5 text-xs font-semibold text-rose-800 hover:bg-rose-100 cursor-pointer shrink-0"
              >
                <RefreshCw className="h-3.5 w-3.5" />
                <span>Retry</span>
              </button>
            </div>
          )}

          {(!error || topics.length > 0) && (
            <>
              <div className="flex items-start gap-2.5 rounded-xl border border-amber-200 bg-amber-50/70 px-4 py-3 text-xs text-amber-900">
                <ShieldAlert className="h-4 w-4 mt-0.5 shrink-0 text-amber-600" />
                <span>
                  Problem links and practice guides open on third-party coding platforms (such as LeetCode, GeeksforGeeks, or NeetCode) outside PathPilot. Availability and terms belong to their respective providers.
                </span>
              </div>

              {/* Overall Progress Header */}
          <section className="rounded-2xl border border-slate-200 bg-white p-5 sm:p-6 shadow-xs space-y-4">
            <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
              <div>
                <div className="inline-flex items-center gap-1.5 text-xs font-semibold text-indigo-600">
                  <Code2 className="h-4 w-4" />
                  <span>Core DSA Sheet Progress</span>
                </div>
                <h2 className="mt-1 text-2xl font-bold text-slate-900 tabular-nums">
                  {totals.solved} / {totals.total} Problems Solved ({totals.percent}%)
                </h2>
                <p className="mt-0.5 text-xs sm:text-sm text-slate-600">
                  Follow topics in prerequisite order. Mark tough problems as <em>Revisit</em> to
                  review before interviews ({totals.revisit} marked for revisit).
                </p>
              </div>

              <div className="flex items-center gap-2 text-xs shrink-0">
                <button
                  type="button"
                  onClick={() => {
                    const next: Record<string, boolean> = {};
                    topics.forEach((t) => {
                      next[t.id] = true;
                    });
                    setExpandedTopics(next);
                  }}
                  className="text-indigo-600 hover:text-indigo-700 font-semibold cursor-pointer"
                >
                  Expand all
                </button>
                <span className="text-slate-300">|</span>
                <button
                  type="button"
                  onClick={() => setExpandedTopics({})}
                  className="text-slate-600 hover:text-slate-800 font-semibold cursor-pointer"
                >
                  Collapse all
                </button>
              </div>
            </div>

            <div className="h-2.5 w-full rounded-full bg-slate-100 overflow-hidden">
              <div
                className="h-full rounded-full bg-emerald-600 transition-all"
                style={{ width: `${totals.percent}%` }}
              />
            </div>
          </section>

          {/* Topic Sequence */}
          <div className="space-y-3">
            {topics.map((topic) => {
              const isOpen = Boolean(expandedTopics[topic.id]);
              const topicPercent =
                topic.total_count > 0
                  ? Math.round((topic.solved_count / topic.total_count) * 100)
                  : 0;

              return (
                <section
                  key={topic.id}
                  className="rounded-2xl border border-slate-200 bg-white overflow-hidden shadow-xs"
                >
                  <div className="p-4 sm:px-5 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                    <button
                      type="button"
                      onClick={() => toggleTopic(topic.id)}
                      className="flex items-center gap-3 text-left min-w-0 flex-1 cursor-pointer"
                    >
                      {isOpen ? (
                        <ChevronDown className="h-4 w-4 text-slate-500 shrink-0" />
                      ) : (
                        <ChevronRight className="h-4 w-4 text-slate-500 shrink-0" />
                      )}
                      <span className="flex h-7 w-7 shrink-0 items-center justify-center rounded-lg bg-indigo-50 border border-indigo-200 text-xs font-bold text-indigo-700 tabular-nums">
                        {topic.order_index}
                      </span>
                      <div className="min-w-0">
                        <div className="flex flex-wrap items-center gap-2">
                          <h3 className="text-sm sm:text-base font-semibold text-slate-900">
                            {topic.name}
                          </h3>
                          {topic.prerequisite_met ? (
                            <span className="inline-flex items-center gap-1 rounded-full bg-emerald-50 border border-emerald-200 px-2 py-0.5 text-[11px] font-medium text-emerald-700">
                              <Unlock className="h-3 w-3" />
                              Prerequisite met
                            </span>
                          ) : (
                            <span className="inline-flex items-center gap-1 rounded-full bg-amber-50 border border-amber-200 px-2 py-0.5 text-[11px] font-medium text-amber-800">
                              <Lock className="h-3 w-3" />
                              Requires {topic.prerequisite_topic_name ?? 'previous topic'}
                            </span>
                          )}
                        </div>
                        <p className="text-xs text-slate-500 mt-0.5 tabular-nums">
                          {topic.solved_count}/{topic.total_count} solved ({topicPercent}%)
                        </p>
                      </div>
                    </button>

                    <div className="flex items-center gap-3 shrink-0 pl-7 sm:pl-0">
                      <div className="hidden md:block w-28 h-2 rounded-full bg-slate-100 overflow-hidden">
                        <div
                          className="h-full rounded-full bg-emerald-600"
                          style={{ width: `${topicPercent}%` }}
                        />
                      </div>

                      {topic.practice_guide_url && (
                        <a
                          href={topic.practice_guide_url}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="inline-flex items-center gap-1 rounded-lg border border-slate-200 bg-slate-50 px-2.5 py-1 text-xs font-medium text-indigo-700 hover:bg-indigo-50"
                        >
                          <span>Guide</span>
                          <ExternalLink className="h-3 w-3" />
                        </a>
                      )}
                    </div>
                  </div>

                  {isOpen && (
                    <div className="border-t border-slate-200 overflow-x-auto">
                      <table className="w-full text-left border-collapse">
                        <thead>
                          <tr className="bg-slate-50/70 border-b border-slate-200 text-[11px] font-semibold uppercase tracking-wider text-slate-500">
                            <th className="py-2.5 px-4 sm:px-5">Problem</th>
                            <th className="py-2.5 px-3">Difficulty</th>
                            <th className="py-2.5 px-3">Platform</th>
                            <th className="py-2.5 px-4 text-right">Status</th>
                          </tr>
                        </thead>
                        <tbody className="divide-y divide-slate-100 text-sm">
                          {topic.problems.map((prob) => {
                            const isBusy = updatingProblemId === prob.id;
                            return (
                              <tr key={prob.id} className="hover:bg-slate-50/50">
                                <td className="py-3 px-4 sm:px-5">
                                  <div className="flex items-center gap-2">
                                    {prob.status === 'solved' && (
                                      <CheckCircle2 className="h-4 w-4 text-emerald-600 shrink-0" />
                                    )}
                                    <a
                                      href={prob.external_url}
                                      target="_blank"
                                      rel="noopener noreferrer"
                                      className="font-medium text-slate-900 hover:text-indigo-600 inline-flex items-center gap-1.5"
                                    >
                                      <span>{prob.title}</span>
                                      <ExternalLink className="h-3 w-3 text-slate-400 shrink-0" />
                                    </a>
                                  </div>
                                </td>
                                <td className="py-3 px-3">
                                  <span
                                    className={`inline-block rounded-full border px-2.5 py-0.5 text-[11px] font-medium capitalize ${
                                      PROBLEM_DIFFICULTY_STYLES[prob.difficulty] ??
                                      'bg-slate-100 text-slate-700 border-slate-200'
                                    }`}
                                  >
                                    {prob.difficulty}
                                  </span>
                                </td>
                                <td className="py-3 px-3 text-xs text-slate-600">
                                  {prob.platform_name}
                                </td>
                                <td className="py-3 px-4 text-right">
                                  <div className="inline-flex items-center gap-1.5">
                                    {isBusy && (
                                      <Loader2 className="h-3.5 w-3.5 animate-spin text-indigo-600" />
                                    )}
                                    <select
                                      aria-label={`Status for ${prob.title}`}
                                      value={prob.status}
                                      disabled={isBusy}
                                      onChange={(e) =>
                                        void handleStatusChange(
                                          prob,
                                          e.target.value as DsaProblemStatus,
                                        )
                                      }
                                      className={`rounded-lg border px-2.5 py-1 text-xs font-semibold cursor-pointer ${PROBLEM_STATUS_STYLES[prob.status]}`}
                                    >
                                      <option value="todo">Todo</option>
                                      <option value="solved">Solved</option>
                                      <option value="revisit">Revisit</option>
                                    </select>
                                  </div>
                                </td>
                              </tr>
                            );
                          })}
                        </tbody>
                      </table>
                    </div>
                  )}
                </section>
              );
            })}
          </div>
            </>
          )}
        </div>
      )}
    </AppShell>
  );
}
