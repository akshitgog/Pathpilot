import { useCallback, useEffect, useState } from 'react';
import {
  AlertCircle,
  AlertTriangle,
  Briefcase,
  CheckCircle2,
  Info,
  Loader2,
  ShieldCheck,
} from 'lucide-react';
import { ApiError } from '../api/client';
import { placementsApi } from '../api/phase4';
import { AppShell } from '../components/AppShell';
import type { CompanyProfile, CompanyReadinessStatus } from '../types/api';

const READINESS_META: Record<
  CompanyReadinessStatus,
  { label: string; badgeClass: string }
> = {
  exploring: {
    label: 'Exploring',
    badgeClass: 'bg-slate-100 text-slate-700 border-slate-200',
  },
  preparing: {
    label: 'Preparing',
    badgeClass: 'bg-indigo-50 text-indigo-700 border-indigo-200',
  },
  ready: {
    label: 'Ready',
    badgeClass: 'bg-emerald-50 text-emerald-700 border-emerald-200',
  },
};

const PREP_ROUNDS_CHECKLIST = [
  {
    id: 'aptitude',
    label: 'Aptitude & Logical Reasoning: Practice timed quantitative and analytical puzzles',
  },
  {
    id: 'coding_oa',
    label: 'Coding Assessment: Solve 2–3 timed medium DSA problems under 60–90 minutes',
  },
  {
    id: 'technical_core',
    label: 'Technical Interviews: Revise OOP, DBMS/SQL, OS, CN, and project architecture',
  },
  {
    id: 'hr_behavioral',
    label: 'HR & Behavioral: Prepare STAR stories for teamwork, ownership, and project trade-offs',
  },
];

export function PlacementPrepPage() {
  const [companies, setCompanies] = useState<CompanyProfile[]>([]);
  const [selectedSlug, setSelectedSlug] = useState<string>('');
  const [loading, setLoading] = useState(true);
  const [updating, setUpdating] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const loadCompanies = useCallback(async () => {
    setError(null);
    try {
      const data = await placementsApi.listCompanies();
      setCompanies(data);
      setSelectedSlug((prev) => prev || data[0]?.slug || '');
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Unable to load company profiles.');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadCompanies();
  }, [loadCompanies]);

  const selectedCompany = companies.find((c) => c.slug === selectedSlug) ?? companies[0] ?? null;

  const handleUpdatePrep = async (
    company: CompanyProfile,
    nextStatus: CompanyReadinessStatus,
    nextChecklist: Record<string, boolean>,
  ) => {
    setUpdating(true);
    setError(null);
    try {
      const updated = await placementsApi.updateCompanyPrep(company.id, {
        readiness_status: nextStatus,
        checklist_state: nextChecklist,
      });
      setCompanies((prev) => prev.map((c) => (c.id === updated.id ? updated : c)));
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Unable to save placement prep.');
    } finally {
      setUpdating(false);
    }
  };

  return (
    <AppShell
      title="Placement & Company Prep"
      subtitle="Company hiring processes, sourced patterns, and round-by-round preparation"
    >
      {loading ? (
        <div className="py-20 flex flex-col items-center justify-center gap-3 text-sm text-slate-500">
          <Loader2 className="h-6 w-6 animate-spin text-indigo-600" />
          <span>Loading company placement profiles...</span>
        </div>
      ) : (
        <div className="space-y-6">
          {error && (
            <div className="flex items-start gap-2.5 rounded-xl border border-rose-200 bg-rose-50 p-4 text-sm text-rose-800">
              <AlertCircle className="h-4 w-4 mt-0.5 shrink-0 text-rose-600" />
              <span>{error}</span>
            </div>
          )}

          {companies.length === 0 ? (
            <div className="rounded-2xl border border-dashed border-slate-300 bg-white p-10 text-center text-sm text-slate-500">
              No company profiles available yet.
            </div>
          ) : (
            <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
              {/* Company Selector List */}
              <aside className="lg:col-span-4 space-y-2.5">
                <h2 className="text-xs font-semibold uppercase tracking-wider text-slate-500 px-1">
                  Select Target Company ({companies.length})
                </h2>
                <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-1 gap-2.5">
                  {companies.map((company) => {
                    const isSelected = selectedCompany?.id === company.id;
                    const rMeta = READINESS_META[company.readiness_status] ?? READINESS_META.exploring;
                    return (
                      <button
                        key={company.id}
                        type="button"
                        onClick={() => setSelectedSlug(company.slug)}
                        className={`rounded-2xl border p-4 text-left transition-all cursor-pointer ${
                          isSelected
                            ? 'border-indigo-600 bg-indigo-50/70 ring-1 ring-indigo-600/20'
                            : 'border-slate-200 bg-white hover:bg-slate-50'
                        }`}
                      >
                        <div className="flex items-center justify-between gap-2">
                          <span className="text-base font-bold text-slate-900">{company.name}</span>
                          <span
                            className={`rounded-full border px-2 py-0.5 text-[11px] font-semibold ${rMeta.badgeClass}`}
                          >
                            {rMeta.label}
                          </span>
                        </div>
                        <p className="mt-1 text-xs text-slate-600 line-clamp-2">
                          {company.role_focus}
                        </p>
                      </button>
                    );
                  })}
                </div>
              </aside>

              {/* Selected Company Detail */}
              {selectedCompany && (
                <section className="lg:col-span-8 space-y-5">
                  {/* Accuracy & Attribution Banner (prd.txt FR-11) */}
                  <div className="rounded-2xl border border-amber-200 bg-amber-50/80 p-4 flex items-start gap-3">
                    <AlertTriangle className="h-5 w-5 text-amber-700 shrink-0 mt-0.5" />
                    <div className="text-xs text-amber-900 space-y-1">
                      <div className="flex flex-wrap items-center gap-2">
                        <span className="font-bold uppercase tracking-wider">
                          {selectedCompany.data_confidence === 'sourced'
                            ? 'Sourced Data'
                            : 'Approximate · Subject to Change'}
                        </span>
                        {selectedCompany.last_verified_at && (
                          <span className="text-amber-800">
                            · Last verified{' '}
                            {new Date(selectedCompany.last_verified_at).toLocaleDateString()}
                          </span>
                        )}
                      </div>
                      <p>
                        <strong>Source:</strong> {selectedCompany.source_attribution}. Historical
                        hiring stages are guidance only and never guaranteed selection criteria.
                      </p>
                    </div>
                  </div>

                  {/* Overview Card */}
                  <div className="rounded-2xl border border-slate-200 bg-white p-5 sm:p-6 shadow-xs space-y-4">
                    <div className="flex flex-col sm:flex-row sm:items-start sm:justify-between gap-4">
                      <div>
                        <div className="flex items-center gap-2">
                          <Briefcase className="h-5 w-5 text-indigo-600" />
                          <h2 className="text-xl font-bold text-slate-900">
                            {selectedCompany.name}
                          </h2>
                        </div>
                        <p className="mt-1 text-sm font-medium text-indigo-700">
                          {selectedCompany.role_focus}
                        </p>
                      </div>

                      <div className="flex items-center gap-2 shrink-0">
                        {updating && (
                          <Loader2 className="h-4 w-4 animate-spin text-indigo-600" />
                        )}
                        <label
                          htmlFor="company-readiness"
                          className="text-xs font-medium text-slate-500"
                        >
                          Readiness:
                        </label>
                        <select
                          id="company-readiness"
                          value={selectedCompany.readiness_status}
                          disabled={updating}
                          onChange={(e) =>
                            void handleUpdatePrep(
                              selectedCompany,
                              e.target.value as CompanyReadinessStatus,
                              selectedCompany.checklist_state ?? {},
                            )
                          }
                          className={`rounded-lg border px-3 py-1.5 text-xs font-semibold cursor-pointer ${
                            READINESS_META[selectedCompany.readiness_status]?.badgeClass ??
                            READINESS_META.exploring.badgeClass
                          }`}
                        >
                          <option value="exploring">Exploring</option>
                          <option value="preparing">Preparing</option>
                          <option value="ready">Ready</option>
                        </select>
                      </div>
                    </div>

                    <div className="rounded-xl border border-slate-200 bg-slate-50/70 p-3.5 text-xs sm:text-sm text-slate-700 flex items-start gap-2">
                      <Info className="h-4 w-4 text-slate-500 mt-0.5 shrink-0" />
                      <div>
                        <strong className="text-slate-900">Eligibility Summary: </strong>
                        {selectedCompany.eligibility_summary}
                      </div>
                    </div>

                    {/* Frequent Topics */}
                    {selectedCompany.frequent_topics.length > 0 && (
                      <div>
                        <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-500 mb-2">
                          Frequently Practiced Topics
                        </h3>
                        <div className="flex flex-wrap gap-2">
                          {selectedCompany.frequent_topics.map((topic) => (
                            <span
                              key={topic}
                              className="rounded-full bg-indigo-50 border border-indigo-200 px-3 py-1 text-xs font-medium text-indigo-700"
                            >
                              {topic}
                            </span>
                          ))}
                        </div>
                      </div>
                    )}
                  </div>

                  {/* Hiring Process Stages Timeline */}
                  <div className="rounded-2xl border border-slate-200 bg-white p-5 sm:p-6 shadow-xs space-y-4">
                    <h3 className="text-base font-semibold text-slate-900">
                      Typical Hiring Process Stages
                    </h3>
                    <div className="space-y-3">
                      {selectedCompany.hiring_stages_json.map((st) => (
                        <div
                          key={st.stage}
                          className="flex items-start gap-3.5 rounded-xl border border-slate-200 bg-slate-50/50 p-4"
                        >
                          <span className="flex h-7 w-7 shrink-0 items-center justify-center rounded-full bg-indigo-600 text-xs font-bold text-white tabular-nums">
                            {st.stage}
                          </span>
                          <div>
                            <h4 className="text-sm font-semibold text-slate-900">{st.name}</h4>
                            <p className="mt-1 text-xs sm:text-sm text-slate-600 leading-relaxed">
                              {st.details}
                            </p>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>

                  {/* Interactive Prep Checklist */}
                  <div className="rounded-2xl border border-slate-200 bg-white p-5 sm:p-6 shadow-xs space-y-4">
                    <div className="flex items-center justify-between gap-2">
                      <div className="flex items-center gap-2">
                        <ShieldCheck className="h-4 w-4 text-emerald-600" />
                        <h3 className="text-base font-semibold text-slate-900">
                          Preparation Checklist ({selectedCompany.name})
                        </h3>
                      </div>
                      <span className="text-xs font-medium text-slate-500 tabular-nums">
                        {
                          PREP_ROUNDS_CHECKLIST.filter(
                            (r) => selectedCompany.checklist_state?.[r.id],
                          ).length
                        }
                        /{PREP_ROUNDS_CHECKLIST.length} completed
                      </span>
                    </div>

                    <div className="space-y-2">
                      {PREP_ROUNDS_CHECKLIST.map((item) => {
                        const checked = Boolean(selectedCompany.checklist_state?.[item.id]);
                        return (
                          <button
                            key={item.id}
                            type="button"
                            disabled={updating}
                            onClick={() => {
                              const nextState = {
                                ...(selectedCompany.checklist_state ?? {}),
                                [item.id]: !checked,
                              };
                              void handleUpdatePrep(
                                selectedCompany,
                                selectedCompany.readiness_status,
                                nextState,
                              );
                            }}
                            className="w-full flex items-start gap-3 rounded-xl border border-slate-200 p-3.5 text-left hover:bg-slate-50 transition-colors cursor-pointer"
                          >
                            <span
                              className={`mt-0.5 flex h-5 w-5 shrink-0 items-center justify-center rounded-md border ${
                                checked
                                  ? 'bg-emerald-600 border-emerald-600 text-white'
                                  : 'bg-white border-slate-300'
                              }`}
                            >
                              {checked && <CheckCircle2 className="h-3.5 w-3.5" />}
                            </span>
                            <span
                              className={`text-sm ${
                                checked ? 'line-through text-slate-400' : 'text-slate-700'
                              }`}
                            >
                              {item.label}
                            </span>
                          </button>
                        );
                      })}
                    </div>
                  </div>
                </section>
              )}
            </div>
          )}
        </div>
      )}
    </AppShell>
  );
}
