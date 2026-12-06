import { useCallback, useEffect, useMemo, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  AlertCircle,
  ClipboardCheck,
  GitBranch,
  Info,
  Loader2,
  RefreshCw,
  Target,
} from 'lucide-react';
import {
  Legend,
  PolarAngleAxis,
  PolarGrid,
  PolarRadiusAxis,
  Radar,
  RadarChart,
  ResponsiveContainer,
  Tooltip,
} from 'recharts';
import { ApiError } from '../api/client';
import { skillsApi } from '../api/phase3';
import { AppShell } from '../components/AppShell';
import type { SkillAnalysisResponse } from '../types/api';
import {
  PRIORITY_BUCKET_META,
  SKILL_STATUS_META,
  formatCategory,
} from '../utils/formatting';

type SkillFilter = 'all' | 'gaps' | 'not_assessed' | 'on_track';

export function SkillAnalysisPage() {
  const [analysis, setAnalysis] = useState<SkillAnalysisResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [filter, setFilter] = useState<SkillFilter>('all');

  const loadAnalysis = useCallback(async () => {
    setError(null);
    try {
      const res = await skillsApi.getAnalysis();
      setAnalysis(res);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Unable to load skill analysis.');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadAnalysis();
  }, [loadAnalysis]);

  const radarData = useMemo(() => {
    if (!analysis) return [];
    // Display top 8 highest-weight skills on the radar so labels remain clean
    return [...analysis.skills]
      .sort((a, b) => b.priority_weight - a.priority_weight)
      .slice(0, 8)
      .map((s) => ({
        skill: s.skill_name.length > 18 ? `${s.skill_name.slice(0, 16)}…` : s.skill_name,
        fullSkill: s.skill_name,
        Required: s.required_level,
        Current: s.current_level ?? 0,
        isNotAssessed: s.assessment_status === 'not_assessed' || s.current_level === null,
      }));
  }, [analysis]);

  const filteredSkills = useMemo(() => {
    if (!analysis) return [];
    return analysis.skills.filter((s) => {
      if (filter === 'gaps') {
        return s.priority_bucket === 'critical_gap' || s.priority_bucket === 'focus_next';
      }
      if (filter === 'not_assessed') {
        return s.assessment_status === 'not_assessed' || s.current_level === null;
      }
      if (filter === 'on_track') {
        return s.priority_bucket === 'on_track' || s.priority_bucket === 'exceeds';
      }
      return true;
    });
  }, [analysis, filter]);

  return (
    <AppShell
      title="Skill-Gap Analysis"
      subtitle="Compare your verified and self-reported proficiency against target career requirements"
    >
      {loading ? (
        <div className="py-20 flex flex-col items-center justify-center gap-3 text-sm text-slate-500">
          <Loader2 className="h-6 w-6 animate-spin text-indigo-600" />
          <span>Calculating skill gaps...</span>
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
                  void loadAnalysis();
                }}
                className="inline-flex items-center gap-1.5 self-start sm:self-auto rounded-lg border border-rose-300 bg-white px-3 py-1.5 text-xs font-semibold text-rose-800 hover:bg-rose-100 cursor-pointer shrink-0"
              >
                <RefreshCw className="h-3.5 w-3.5" />
                <span>Retry</span>
              </button>
            </div>
          )}

          {analysis && (
            <>
              {/* Header & Summary */}
              <section className="rounded-2xl border border-slate-200 bg-white p-5 sm:p-6 shadow-xs">
                <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
                  <div>
                    <div className="inline-flex items-center gap-1.5 text-xs font-semibold text-indigo-600">
                      <Target className="h-3.5 w-3.5" />
                      <span>Target Career: {analysis.career_name}</span>
                    </div>
                    <h2 className="mt-1 text-xl font-bold text-slate-900">
                      Overall Career Readiness: {Math.round(analysis.overall_readiness_percent)}%
                    </h2>
                    <p className="mt-0.5 text-xs sm:text-sm text-slate-600">
                      {analysis.assessed_skills_count} of {analysis.total_required_skills} required
                      skills assessed · {analysis.not_assessed_skills_count} pending diagnostic
                      evidence
                    </p>
                  </div>

                  <Link
                    to="/onboarding"
                    className="inline-flex items-center gap-2 rounded-xl bg-indigo-600 px-4 py-2 text-sm font-semibold text-white hover:bg-indigo-700 shrink-0"
                  >
                    <ClipboardCheck className="h-4 w-4" />
                    <span>Retake Diagnostic</span>
                  </Link>
                </div>

                <div className="mt-4 flex items-start gap-2 rounded-xl border border-slate-200 bg-slate-50/80 p-3 text-xs text-slate-600">
                  <Info className="h-4 w-4 text-indigo-600 shrink-0 mt-0.5" />
                  <span>
                    <strong>Evidence transparency:</strong> Completing roadmap tasks unlocks the
                    next steps in your plan, while skill proficiency scores update only through
                    verified quizzes or diagnostic self-ratings. Unassessed skills are shown
                    explicitly as <em>Not Assessed</em> rather than conflated with 0%.
                  </span>
                </div>
              </section>

              {/* RadarChart + Bucket Summary */}
              <section className="grid grid-cols-1 lg:grid-cols-12 gap-6">
                <div className="lg:col-span-7 rounded-2xl border border-slate-200 bg-white p-5 sm:p-6 shadow-xs">
                  <h3 className="text-base font-semibold text-slate-900">
                    Current vs. Required Skill Profile
                  </h3>
                  <p className="text-xs text-slate-500">
                    Top {radarData.length} weighted career skills (unassessed skills plot at 0 on
                    the chart)
                  </p>

                  {radarData.length >= 3 ? (
                    <div className="mt-3 h-80 w-full">
                      <ResponsiveContainer width="100%" height="100%">
                        <RadarChart cx="50%" cy="50%" outerRadius="72%" data={radarData}>
                          <PolarGrid stroke="#e2e8f0" />
                          <PolarAngleAxis
                            dataKey="skill"
                            tick={{ fontSize: 11, fill: '#334155' }}
                          />
                          <PolarRadiusAxis
                            angle={30}
                            domain={[0, 100]}
                            tick={{ fontSize: 10, fill: '#64748b' }}
                          />
                          <Radar
                            name="Required Level"
                            dataKey="Required"
                            stroke="#4f46e5"
                            fill="#4f46e5"
                            fillOpacity={0.14}
                          />
                          <Radar
                            name="Current Level"
                            dataKey="Current"
                            stroke="#059669"
                            fill="#059669"
                            fillOpacity={0.28}
                          />
                          <Legend wrapperStyle={{ fontSize: '12px' }} />
                          <Tooltip
                            formatter={(val, name) => [`${Math.round(Number(val))}%`, String(name)]}
                            contentStyle={{
                              borderRadius: '0.75rem',
                              borderColor: '#e2e8f0',
                              fontSize: '12px',
                            }}
                          />
                        </RadarChart>
                      </ResponsiveContainer>
                    </div>
                  ) : (
                    <div className="h-64 flex items-center justify-center text-sm text-slate-500">
                      At least 3 career skills are needed to render the radar chart.
                    </div>
                  )}
                </div>

                {/* Bucket breakdown cards */}
                <div className="lg:col-span-5 rounded-2xl border border-slate-200 bg-white p-5 sm:p-6 shadow-xs space-y-4">
                  <h3 className="text-base font-semibold text-slate-900">Priority Buckets</h3>
                  <div className="space-y-3">
                    {(
                      ['critical_gap', 'focus_next', 'on_track', 'exceeds'] as const
                    ).map((bucketKey) => {
                      const count = analysis.skills.filter(
                        (s) => s.priority_bucket === bucketKey,
                      ).length;
                      const meta = PRIORITY_BUCKET_META[bucketKey];
                      return (
                        <div
                          key={bucketKey}
                          className="flex items-center justify-between rounded-xl border border-slate-200 bg-slate-50/60 p-3.5"
                        >
                          <div className="flex items-center gap-2.5">
                            <span
                              className={`rounded-full border px-2.5 py-0.5 text-xs font-semibold ${meta.badgeClass}`}
                            >
                              {meta.label}
                            </span>
                          </div>
                          <span className="text-lg font-bold text-slate-900 tabular-nums">
                            {count}
                          </span>
                        </div>
                      );
                    })}
                  </div>
                </div>
              </section>

              {/* Detailed Skill-Gap Table */}
              <section className="rounded-2xl border border-slate-200 bg-white shadow-xs overflow-hidden">
                <div className="p-5 sm:px-6 border-b border-slate-200 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
                  <div>
                    <h3 className="text-base font-semibold text-slate-900">
                      Detailed Skill-Gap Breakdown
                    </h3>
                    <p className="text-xs text-slate-500">
                      Skill Gap = max(0, Required Level − Current Level)
                    </p>
                  </div>

                  <div className="flex flex-wrap gap-1.5">
                    {(
                      [
                        { id: 'all', label: `All (${analysis.skills.length})` },
                        { id: 'gaps', label: 'Critical & Focus' },
                        { id: 'not_assessed', label: `Not Assessed (${analysis.not_assessed_skills_count})` },
                        { id: 'on_track', label: 'On Track / Exceeds' },
                      ] as const
                    ).map((tab) => (
                      <button
                        key={tab.id}
                        type="button"
                        onClick={() => setFilter(tab.id)}
                        className={`rounded-full px-3 py-1 text-xs font-medium border cursor-pointer ${
                          filter === tab.id
                            ? 'bg-indigo-600 border-indigo-600 text-white'
                            : 'bg-slate-50 border-slate-200 text-slate-600 hover:bg-slate-100'
                        }`}
                      >
                        {tab.label}
                      </button>
                    ))}
                  </div>
                </div>

                <div className="overflow-x-auto">
                  <table className="w-full text-left border-collapse">
                    <thead>
                      <tr className="border-b border-slate-200 bg-slate-50/70 text-[11px] font-semibold uppercase tracking-wider text-slate-500">
                        <th className="py-3 px-4 sm:px-6">Skill</th>
                        <th className="py-3 px-4">Evidence Status</th>
                        <th className="py-3 px-4">Current</th>
                        <th className="py-3 px-4">Required</th>
                        <th className="py-3 px-4">Gap</th>
                        <th className="py-3 px-4">Priority</th>
                        <th className="py-3 px-4">Prerequisites</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-100 text-sm">
                      {filteredSkills.map((skill) => {
                        const statusMeta = SKILL_STATUS_META[skill.assessment_status];
                        const bucketMeta = PRIORITY_BUCKET_META[skill.priority_bucket];
                        const isNotAssessed =
                          skill.assessment_status === 'not_assessed' ||
                          skill.current_level === null;

                        return (
                          <tr key={skill.skill_id} className="hover:bg-slate-50/50">
                            <td className="py-3.5 px-4 sm:px-6">
                              <p className="font-semibold text-slate-900">{skill.skill_name}</p>
                              <p className="text-xs text-slate-500">
                                {formatCategory(skill.category)}
                                {skill.is_mandatory ? ' · Core Requirement' : ''}
                              </p>
                            </td>
                            <td className="py-3.5 px-4">
                              <span
                                className={`inline-block rounded-full border px-2.5 py-0.5 text-[11px] font-medium ${statusMeta.badgeClass}`}
                              >
                                {statusMeta.label}
                              </span>
                            </td>
                            <td className="py-3.5 px-4 tabular-nums font-medium">
                              {isNotAssessed ? (
                                <span className="text-slate-500 italic text-xs">Not Assessed</span>
                              ) : (
                                <span className="text-slate-900">
                                  {Math.round(skill.current_level ?? 0)}%
                                </span>
                              )}
                            </td>
                            <td className="py-3.5 px-4 tabular-nums font-medium text-slate-700">
                              {skill.required_level}%
                            </td>
                            <td className="py-3.5 px-4 tabular-nums font-bold">
                              <span
                                className={
                                  skill.skill_gap > 0 ? 'text-rose-700' : 'text-emerald-700'
                                }
                              >
                                {Math.round(skill.skill_gap)}%
                              </span>
                            </td>
                            <td className="py-3.5 px-4">
                              <span
                                className={`inline-block rounded-full border px-2.5 py-0.5 text-[11px] font-semibold ${bucketMeta.badgeClass}`}
                              >
                                {bucketMeta.label}
                              </span>
                            </td>
                            <td className="py-3.5 px-4 text-xs">
                              {skill.prerequisites_met ? (
                                <span className="text-emerald-700 font-medium">Met</span>
                              ) : (
                                <div className="flex flex-wrap gap-1">
                                  {skill.missing_prerequisites.map((prereq) => (
                                    <span
                                      key={prereq}
                                      className="inline-flex items-center gap-1 rounded-md bg-amber-50 border border-amber-200 px-2 py-0.5 text-[11px] text-amber-800"
                                    >
                                      <GitBranch className="h-3 w-3" />
                                      {prereq}
                                    </span>
                                  ))}
                                </div>
                              )}
                            </td>
                          </tr>
                        );
                      })}
                      {filteredSkills.length === 0 && (
                        <tr>
                          <td
                            colSpan={7}
                            className="py-8 text-center text-sm text-slate-500"
                          >
                            No skills match the selected filter.
                          </td>
                        </tr>
                      )}
                    </tbody>
                  </table>
                </div>
              </section>
            </>
          )}
        </div>
      )}
    </AppShell>
  );
}
