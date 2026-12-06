import { useCallback, useEffect, useState } from 'react';
import {
  AlertCircle,
  CheckCircle2,
  ExternalLink,
  Loader2,
  Rocket,
  ShieldAlert,
} from 'lucide-react';
import { ApiError } from '../api/client';
import { opportunitiesApi } from '../api/phase4';
import { AppShell } from '../components/AppShell';
import type {
  OpportunityItem,
  OpportunityProgressStatus,
} from '../types/api';

const TYPE_FILTERS = [
  { id: '', label: 'All Guides & Listings' },
  { id: 'internship_guide', label: 'Internship Guides' },
  { id: 'hackathon_guide', label: 'Hackathon Guides' },
  { id: 'external_listing', label: 'External Listings' },
] as const;

const TYPE_BADGES: Record<string, { label: string; className: string }> = {
  internship_guide: {
    label: 'Internship Guide',
    className: 'bg-indigo-50 text-indigo-700 border-indigo-200',
  },
  hackathon_guide: {
    label: 'Hackathon Guide',
    className: 'bg-emerald-50 text-emerald-700 border-emerald-200',
  },
  external_listing: {
    label: 'External Listing',
    className: 'bg-amber-50 text-amber-800 border-amber-200',
  },
};

const OPP_STATUS_STYLES: Record<OpportunityProgressStatus, string> = {
  saved: 'bg-slate-100 text-slate-700 border-slate-200',
  preparing: 'bg-indigo-50 text-indigo-700 border-indigo-200',
  applied: 'bg-sky-50 text-sky-700 border-sky-200',
  completed: 'bg-emerald-50 text-emerald-700 border-emerald-200',
};

export function OpportunitiesPage() {
  const [items, setItems] = useState<OpportunityItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [typeFilter, setTypeFilter] = useState<string>('');
  const [updatingId, setUpdatingId] = useState<string | null>(null);

  const loadOpportunities = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await opportunitiesApi.list(typeFilter || undefined);
      setItems(data);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Unable to load opportunities.');
    } finally {
      setLoading(false);
    }
  }, [typeFilter]);

  useEffect(() => {
    void loadOpportunities();
  }, [loadOpportunities]);

  const handleUpdate = async (
    item: OpportunityItem,
    nextStatus: OpportunityProgressStatus,
    nextChecklist: Record<string, boolean>,
  ) => {
    setUpdatingId(item.id);
    setError(null);
    try {
      const updated = await opportunitiesApi.updateProgress(item.id, {
        status: nextStatus,
        checklist_state: nextChecklist,
      });
      setItems((prev) => prev.map((it) => (it.id === updated.id ? updated : it)));
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Unable to update preparation progress.');
    } finally {
      setUpdatingId(null);
    }
  };

  return (
    <AppShell
      title="Internships & Hackathons"
      subtitle="Preparation checklists, team playbooks, and verified external portals"
    >
      <div className="space-y-6">
        {error && (
          <div className="flex items-start gap-2.5 rounded-xl border border-rose-200 bg-rose-50 p-4 text-sm text-rose-800">
            <AlertCircle className="h-4 w-4 mt-0.5 shrink-0 text-rose-600" />
            <span>{error}</span>
          </div>
        )}

        {/* Filter Bar + External Link Disclaimer */}
        <section className="rounded-2xl border border-slate-200 bg-white p-4 sm:p-5 shadow-xs flex flex-col md:flex-row md:items-center md:justify-between gap-4">
          <div className="flex flex-wrap gap-2">
            {TYPE_FILTERS.map((f) => (
              <button
                key={f.id || 'all'}
                type="button"
                onClick={() => setTypeFilter(f.id)}
                className={`rounded-full px-3.5 py-1.5 text-xs font-semibold border transition-colors cursor-pointer ${
                  typeFilter === f.id
                    ? 'bg-indigo-600 border-indigo-600 text-white'
                    : 'bg-slate-50 border-slate-200 text-slate-600 hover:bg-slate-100'
                }`}
              >
                {f.label}
              </button>
            ))}
          </div>

          <div className="inline-flex items-center gap-1.5 text-xs text-slate-500">
            <ShieldAlert className="h-4 w-4 text-amber-600 shrink-0" />
            <span>External portals are labeled clearly; PathPilot does not auto-apply.</span>
          </div>
        </section>

        {loading ? (
          <div className="py-20 flex flex-col items-center justify-center gap-3 text-sm text-slate-500">
            <Loader2 className="h-6 w-6 animate-spin text-indigo-600" />
            <span>Loading guides and opportunities...</span>
          </div>
        ) : items.length === 0 ? (
          <div className="rounded-2xl border border-dashed border-slate-300 bg-white p-10 text-center text-sm text-slate-500">
            No opportunities found for this category.
          </div>
        ) : (
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
            {items.map((item) => {
              const badge = TYPE_BADGES[item.opportunity_type] ?? {
                label: item.opportunity_type,
                className: 'bg-slate-100 text-slate-700 border-slate-200',
              };
              const statusValue: OpportunityProgressStatus = item.status ?? 'saved';
              const isBusy = updatingId === item.id;
              const checklistDone = item.checklist_json.filter(
                (c) => item.checklist_state?.[c.id],
              ).length;

              return (
                <article
                  key={item.id}
                  className="rounded-2xl border border-slate-200 bg-white p-5 sm:p-6 shadow-xs flex flex-col justify-between gap-4"
                >
                  <div className="space-y-3.5">
                    <div className="flex flex-wrap items-start justify-between gap-2">
                      <div className="flex flex-wrap items-center gap-1.5 text-[11px] font-medium">
                        <span className={`rounded-full border px-2.5 py-0.5 ${badge.className}`}>
                          {badge.label}
                        </span>
                        <span className="rounded-md bg-slate-100 px-2 py-0.5 text-slate-700">
                          Sem {item.target_semester_min}+
                        </span>
                        {item.is_external && (
                          <span className="inline-flex items-center gap-1 rounded-full bg-amber-50 border border-amber-200 px-2 py-0.5 text-amber-800 font-semibold">
                            <ExternalLink className="h-3 w-3" />
                            External Resource
                          </span>
                        )}
                      </div>

                      <div className="flex items-center gap-1.5 shrink-0">
                        {isBusy && <Loader2 className="h-3.5 w-3.5 animate-spin text-indigo-600" />}
                        <select
                          aria-label={`Preparation status for ${item.title}`}
                          value={statusValue}
                          disabled={isBusy}
                          onChange={(e) =>
                            void handleUpdate(
                              item,
                              e.target.value as OpportunityProgressStatus,
                              item.checklist_state ?? {},
                            )
                          }
                          className={`rounded-lg border px-2.5 py-1 text-xs font-semibold cursor-pointer ${OPP_STATUS_STYLES[statusValue]}`}
                        >
                          <option value="saved">Saved</option>
                          <option value="preparing">Preparing</option>
                          <option value="applied">Applied</option>
                          <option value="completed">Completed</option>
                        </select>
                      </div>
                    </div>

                    <div>
                      <div className="flex items-start gap-2">
                        <Rocket className="h-4 w-4 text-indigo-600 mt-1 shrink-0" />
                        <h3 className="text-base font-semibold text-slate-900">{item.title}</h3>
                      </div>
                      <p className="mt-1.5 text-sm text-slate-600 leading-relaxed">
                        {item.description}
                      </p>
                    </div>

                    {item.required_skill_names && item.required_skill_names.length > 0 && (
                      <div className="flex flex-wrap gap-1.5">
                        {item.required_skill_names.map((skillName) => (
                          <span
                            key={skillName}
                            className="rounded-md bg-slate-100 border border-slate-200 px-2 py-0.5 text-[11px] font-medium text-slate-700"
                          >
                            {skillName}
                          </span>
                        ))}
                      </div>
                    )}

                    {/* Interactive Checklist */}
                    {item.checklist_json.length > 0 && (
                      <div className="rounded-xl border border-slate-200 bg-slate-50/70 p-3.5 space-y-2">
                        <div className="flex items-center justify-between text-xs font-semibold text-slate-700">
                          <span>Preparation Checklist</span>
                          <span className="text-slate-500 tabular-nums">
                            {checklistDone}/{item.checklist_json.length} done
                          </span>
                        </div>
                        <div className="space-y-1.5">
                          {item.checklist_json.map((step) => {
                            const checked = Boolean(item.checklist_state?.[step.id]);
                            return (
                              <button
                                key={step.id}
                                type="button"
                                disabled={isBusy}
                                onClick={() => {
                                  const nextState = {
                                    ...(item.checklist_state ?? {}),
                                    [step.id]: !checked,
                                  };
                                  void handleUpdate(item, statusValue, nextState);
                                }}
                                className="w-full flex items-start gap-2.5 text-left rounded-lg p-1.5 hover:bg-white transition-colors cursor-pointer"
                              >
                                <span
                                  className={`mt-0.5 flex h-4 w-4 shrink-0 items-center justify-center rounded border ${
                                    checked
                                      ? 'bg-emerald-600 border-emerald-600 text-white'
                                      : 'bg-white border-slate-300'
                                  }`}
                                >
                                  {checked && <CheckCircle2 className="h-3 w-3" />}
                                </span>
                                <span
                                  className={`text-xs leading-relaxed ${
                                    checked ? 'line-through text-slate-400' : 'text-slate-700'
                                  }`}
                                >
                                  {step.label}
                                </span>
                              </button>
                            );
                          })}
                        </div>
                      </div>
                    )}
                  </div>

                  {item.external_url && (
                    <div className="pt-2 border-t border-slate-100 flex items-center justify-between gap-2">
                      <span className="text-[11px] text-slate-400">
                        {item.last_verified_at
                          ? `Verified ${new Date(item.last_verified_at).toLocaleDateString()}`
                          : 'External portal link'}
                      </span>
                      <a
                        href={item.external_url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="inline-flex items-center gap-1.5 rounded-xl border border-indigo-200 bg-indigo-50 px-3.5 py-1.5 text-xs font-semibold text-indigo-700 hover:bg-indigo-100"
                      >
                        <span>Visit External Portal</span>
                        <ExternalLink className="h-3.5 w-3.5" />
                      </a>
                    </div>
                  )}
                </article>
              );
            })}
          </div>
        )}
      </div>
    </AppShell>
  );
}
