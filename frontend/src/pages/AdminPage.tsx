import { useCallback, useEffect, useState } from 'react';
import {
  Activity,
  AlertCircle,
  BookOpen,
  Bot,
  Briefcase,
  CheckCircle2,
  FolderGit2,
  KeyRound,
  Loader2,
  Pencil,
  Plus,
  RefreshCw,
  Save,
  ShieldCheck,
  Trash2,
  Users,
  X,
} from 'lucide-react';
import { ApiError } from '../api/client';
import { catalogApi } from '../api/phase2';
import { placementsApi, projectsApi, resourcesApi } from '../api/phase4';
import { adminApi } from '../api/phase5';
import { AppShell } from '../components/AppShell';
import type {
  AdminMetrics,
  AdminUser,
  AiConfig,
  AiHealthResponse,
  AiRoutingMode,
  CareerPath,
  CompanyProfile,
  HiringStage,
  LearningResource,
  ProjectItem,
  Skill,
  UserRole,
} from '../types/api';

type AdminTab = 'overview' | 'users' | 'content';
type ContentSubTab = 'resources' | 'projects' | 'companies';

export function AdminPage() {
  const [activeTab, setActiveTab] = useState<AdminTab>('overview');
  const [contentTab, setContentTab] = useState<ContentSubTab>('resources');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);

  // Tab 1: Metrics & AI Config
  const [metrics, setMetrics] = useState<AdminMetrics | null>(null);
  const [aiConfig, setAiConfig] = useState<AiConfig | null>(null);
  const [fallbackInput, setFallbackInput] = useState('');
  const [aiHealth, setAiHealth] = useState<AiHealthResponse | null>(null);
  const [savingAi, setSavingAi] = useState(false);
  const [checkingHealth, setCheckingHealth] = useState(false);

  // Tab 2: Users
  const [users, setUsers] = useState<AdminUser[]>([]);
  const [userSearch, setUserSearch] = useState('');
  const [updatingUserId, setUpdatingUserId] = useState<string | null>(null);
  const [resetPwdTarget, setResetPwdTarget] = useState<{ id: string; email: string; pwd: string } | null>(
    null,
  );

  // Tab 3: Content
  const [skills, setSkills] = useState<Skill[]>([]);
  const [careers, setCareers] = useState<CareerPath[]>([]);
  const [resources, setResources] = useState<LearningResource[]>([]);
  const [projects, setProjects] = useState<ProjectItem[]>([]);
  const [companies, setCompanies] = useState<CompanyProfile[]>([]);
  const [contentBusy, setContentBusy] = useState(false);

  // New resource form
  const [newResTitle, setNewResTitle] = useState('');
  const [newResSkillId, setNewResSkillId] = useState('');
  const [newResUrl, setNewResUrl] = useState('');
  const [newResProvider, setNewResProvider] = useState('');
  const [newResType, setNewResType] = useState('documentation');
  const [newResDiff, setNewResDiff] = useState('beginner');

  // New project form
  const [newProjTitle, setNewProjTitle] = useState('');
  const [newProjDesc, setNewProjDesc] = useState('');
  const [newProjDiff, setNewProjDiff] = useState('beginner');
  const [newProjCategory, setNewProjCategory] = useState('web_dev');
  const [newProjStack, setNewProjStack] = useState('React, TypeScript');
  const [newProjOutcome, setNewProjOutcome] = useState('');
  const [newProjCareerId, setNewProjCareerId] = useState('');

  // New company form
  const [newCompSlug, setNewCompSlug] = useState('');
  const [newCompName, setNewCompName] = useState('');
  const [newCompRole, setNewCompRole] = useState('SDE-1 / Intern');
  const [newCompElig, setNewCompElig] = useState('');
  const [newCompTopics, setNewCompTopics] = useState('Arrays, Trees, DBMS');
  const [newCompSource, setNewCompSource] = useState('Public career pages & campus reports');
  const [newCompConfidence, setNewCompConfidence] = useState<'approximate_subject_to_change' | 'sourced'>(
    'approximate_subject_to_change',
  );
  const [newCompStages, setNewCompStages] = useState<HiringStage[]>([
    { stage: 1, name: 'Online Assessment', details: 'Coding & aptitude evaluation' },
    { stage: 2, name: 'Technical Interviews', details: 'DSA, CS core & project review' },
  ]);

  // Inline edit states
  const [editingResource, setEditingResource] = useState<{
    id: string;
    title: string;
    url: string;
    provider_name: string;
    skill_id: string;
    resource_type: string;
    difficulty_level: string;
    is_free: boolean;
    is_active: boolean;
  } | null>(null);

  const [editingProject, setEditingProject] = useState<{
    id: string;
    title: string;
    description: string;
    difficulty: string;
    category: string;
    technology_stack: string;
    expected_outcome: string;
    career_id: string;
    learning_objectives: string[];
  } | null>(null);

  const [editingCompany, setEditingCompany] = useState<{
    id: string;
    slug: string;
    name: string;
    role_focus: string;
    eligibility_summary: string;
    frequent_topics: string;
    source_attribution: string;
    data_confidence: string;
    hiring_stages_json: HiringStage[];
  } | null>(null);

  const loadOverview = useCallback(async () => {
    const [m, cfg, health] = await Promise.all([
      adminApi.getMetrics(),
      adminApi.getAiConfig(),
      adminApi.getAiHealth(),
    ]);
    setMetrics(m);
    setAiConfig(cfg);
    setFallbackInput(cfg.fallback_models.join(', '));
    setAiHealth(health);
  }, []);

  const loadUsers = useCallback(async () => {
    const res = await adminApi.listUsers();
    setUsers(res.items);
  }, []);

  const loadContent = useCallback(async () => {
    const [skList, crList, resList, projList, compList] = await Promise.all([
      catalogApi.listSkills(),
      catalogApi.listCareers(),
      resourcesApi.list(),
      projectsApi.list(),
      placementsApi.listCompanies(),
    ]);
    setSkills(skList);
    setCareers(crList);
    setResources(resList);
    setProjects(projList);
    setCompanies(compList);
    setNewResSkillId((prev) => prev || skList[0]?.id || '');
  }, []);

  useEffect(() => {
    setLoading(true);
    setError(null);
    Promise.all([loadOverview(), loadUsers(), loadContent()])
      .catch((err) => {
        setError(err instanceof ApiError ? err.message : 'Unable to load admin console data.');
      })
      .finally(() => setLoading(false));
  }, [loadOverview, loadUsers, loadContent]);

  const handleSaveAiConfig = async () => {
    if (!aiConfig) return;
    setSavingAi(true);
    setError(null);
    setNotice(null);
    try {
      const updated = await adminApi.updateAiConfig({
        ai_enabled: aiConfig.ai_enabled,
        routing_mode: aiConfig.routing_mode,
        primary_model: aiConfig.primary_model.trim(),
        fallback_models: fallbackInput
          .split(',')
          .map((s) => s.trim())
          .filter(Boolean),
        max_context_turns: aiConfig.max_context_turns,
      });
      setAiConfig(updated);
      setFallbackInput(updated.fallback_models.join(', '));
      setNotice('AI provider configuration updated.');
      const health = await adminApi.getAiHealth();
      setAiHealth(health);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Unable to update AI configuration.');
    } finally {
      setSavingAi(false);
    }
  };

  const handleCheckHealth = async () => {
    setCheckingHealth(true);
    setError(null);
    try {
      const h = await adminApi.getAiHealth();
      setAiHealth(h);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Health check failed.');
    } finally {
      setCheckingHealth(false);
    }
  };

  const handleUpdateUser = async (
    userId: string,
    patch: { is_active?: boolean; role?: UserRole; reset_password?: string },
  ) => {
    setUpdatingUserId(userId);
    setError(null);
    setNotice(null);
    try {
      const updated = await adminApi.updateUser(userId, patch);
      setUsers((prev) => prev.map((u) => (u.id === updated.id ? updated : u)));
      setResetPwdTarget(null);
      setNotice(`Updated account ${updated.email}.`);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Unable to update user.');
    } finally {
      setUpdatingUserId(null);
    }
  };

  const handleAddResource = async () => {
    if (!newResTitle.trim() || !newResUrl.trim() || !newResSkillId) {
      setNotice(null);
      setError('Please provide a resource title, URL, and skill before adding.');
      return;
    }
    setContentBusy(true);
    setError(null);
    setNotice(null);
    try {
      await adminApi.createResource({
        skill_id: newResSkillId,
        title: newResTitle.trim(),
        resource_type: newResType,
        url: newResUrl.trim(),
        provider_name: newResProvider.trim() || 'Community',
        difficulty_level: newResDiff,
        is_free: true,
        is_active: true,
      });
      setNewResTitle('');
      setNewResUrl('');
      setNewResProvider('');
      await Promise.all([loadContent(), loadOverview()]);
      setNotice('Learning resource added.');
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Unable to add learning resource.');
    } finally {
      setContentBusy(false);
    }
  };

  const handleSaveResourceEdit = async () => {
    if (!editingResource) return;
    if (!editingResource.title.trim() || !editingResource.url.trim() || !editingResource.skill_id) {
      setNotice(null);
      setError('Resource title, URL, and skill are required.');
      return;
    }
    setContentBusy(true);
    setError(null);
    setNotice(null);
    try {
      await adminApi.updateResource(editingResource.id, {
        skill_id: editingResource.skill_id,
        title: editingResource.title.trim(),
        resource_type: editingResource.resource_type,
        url: editingResource.url.trim(),
        provider_name: editingResource.provider_name.trim() || 'Community',
        difficulty_level: editingResource.difficulty_level,
        is_free: editingResource.is_free,
        is_active: editingResource.is_active,
      });
      setEditingResource(null);
      await loadContent();
      setNotice('Learning resource updated.');
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Unable to update learning resource.');
    } finally {
      setContentBusy(false);
    }
  };

  const handleDeleteResource = async (id: string) => {
    setContentBusy(true);
    setError(null);
    try {
      await adminApi.deleteResource(id);
      setResources((prev) => prev.filter((r) => r.id !== id));
      if (editingResource?.id === id) setEditingResource(null);
      setNotice('Resource deleted.');
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Unable to delete resource.');
    } finally {
      setContentBusy(false);
    }
  };

  const handleAddProject = async () => {
    if (!newProjTitle.trim() || !newProjDesc.trim()) {
      setNotice(null);
      setError('Please provide both a project title and description before adding.');
      return;
    }
    setContentBusy(true);
    setError(null);
    setNotice(null);
    try {
      await adminApi.createProject({
        title: newProjTitle.trim(),
        description: newProjDesc.trim(),
        difficulty: newProjDiff,
        category: newProjCategory,
        technology_stack: newProjStack
          .split(',')
          .map((s) => s.trim())
          .filter(Boolean),
        expected_outcome: newProjOutcome.trim() || 'Working deployed portfolio project',
        learning_objectives: ['Clean architecture', 'Testing & documentation'],
        career_id: newProjCareerId || null,
      });
      setNewProjTitle('');
      setNewProjDesc('');
      setNewProjOutcome('');
      await Promise.all([loadContent(), loadOverview()]);
      setNotice('Project added.');
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Unable to add project.');
    } finally {
      setContentBusy(false);
    }
  };

  const handleSaveProjectEdit = async () => {
    if (!editingProject) return;
    if (!editingProject.title.trim() || !editingProject.description.trim()) {
      setNotice(null);
      setError('Project title and description are required.');
      return;
    }
    setContentBusy(true);
    setError(null);
    setNotice(null);
    try {
      await adminApi.updateProject(editingProject.id, {
        title: editingProject.title.trim(),
        description: editingProject.description.trim(),
        difficulty: editingProject.difficulty,
        category: editingProject.category.trim() || 'web_dev',
        technology_stack: editingProject.technology_stack
          .split(',')
          .map((s) => s.trim())
          .filter(Boolean),
        expected_outcome:
          editingProject.expected_outcome.trim() || 'Working deployed portfolio project',
        learning_objectives: editingProject.learning_objectives,
        career_id: editingProject.career_id || null,
      });
      setEditingProject(null);
      await loadContent();
      setNotice('Project updated.');
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Unable to update project.');
    } finally {
      setContentBusy(false);
    }
  };

  const handleDeleteProject = async (id: string) => {
    setContentBusy(true);
    setError(null);
    try {
      await adminApi.deleteProject(id);
      setProjects((prev) => prev.filter((p) => p.id !== id));
      if (editingProject?.id === id) setEditingProject(null);
      setNotice('Project deleted.');
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Unable to delete project.');
    } finally {
      setContentBusy(false);
    }
  };

  const handleAddCompany = async () => {
    if (!newCompSlug.trim() || !newCompName.trim()) {
      setNotice(null);
      setError('Please provide both a company slug and name before adding.');
      return;
    }
    const validStages = newCompStages
      .filter((s) => s.name.trim())
      .map((s, idx) => ({ stage: idx + 1, name: s.name.trim(), details: s.details.trim() }));
    setContentBusy(true);
    setError(null);
    setNotice(null);
    try {
      await adminApi.createCompany({
        slug: newCompSlug.trim().toLowerCase(),
        name: newCompName.trim(),
        role_focus: newCompRole.trim() || 'SDE',
        eligibility_summary: newCompElig.trim() || 'Open to eligible engineering graduates.',
        hiring_stages_json:
          validStages.length > 0
            ? validStages
            : [
                { stage: 1, name: 'Online Assessment', details: 'Coding & aptitude evaluation' },
                { stage: 2, name: 'Technical Interviews', details: 'DSA, CS core & project review' },
              ],
        frequent_topics: newCompTopics
          .split(',')
          .map((s) => s.trim())
          .filter(Boolean),
        source_attribution: newCompSource.trim(),
        data_confidence: newCompConfidence,
      });
      setNewCompSlug('');
      setNewCompName('');
      setNewCompElig('');
      await Promise.all([loadContent(), loadOverview()]);
      setNotice('Company profile added.');
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Unable to add company profile.');
    } finally {
      setContentBusy(false);
    }
  };

  const handleSaveCompanyEdit = async () => {
    if (!editingCompany) return;
    if (!editingCompany.slug.trim() || !editingCompany.name.trim()) {
      setNotice(null);
      setError('Company slug and name are required.');
      return;
    }
    const validStages = editingCompany.hiring_stages_json
      .filter((s) => s.name.trim())
      .map((s, idx) => ({ stage: idx + 1, name: s.name.trim(), details: s.details.trim() }));
    setContentBusy(true);
    setError(null);
    setNotice(null);
    try {
      await adminApi.updateCompany(editingCompany.id, {
        slug: editingCompany.slug.trim().toLowerCase(),
        name: editingCompany.name.trim(),
        role_focus: editingCompany.role_focus.trim() || 'SDE',
        eligibility_summary:
          editingCompany.eligibility_summary.trim() || 'Open to eligible engineering graduates.',
        hiring_stages_json: validStages,
        frequent_topics: editingCompany.frequent_topics
          .split(',')
          .map((s) => s.trim())
          .filter(Boolean),
        source_attribution: editingCompany.source_attribution.trim(),
        data_confidence: editingCompany.data_confidence,
      });
      setEditingCompany(null);
      await loadContent();
      setNotice('Company profile updated.');
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Unable to update company profile.');
    } finally {
      setContentBusy(false);
    }
  };

  const handleDeleteCompany = async (id: string) => {
    setContentBusy(true);
    setError(null);
    try {
      await adminApi.deleteCompany(id);
      setCompanies((prev) => prev.filter((c) => c.id !== id));
      if (editingCompany?.id === id) setEditingCompany(null);
      setNotice('Company profile deleted.');
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Unable to delete company profile.');
    } finally {
      setContentBusy(false);
    }
  };

  const filteredUsers = users.filter((u) => {
    const q = userSearch.trim().toLowerCase();
    if (!q) return true;
    return u.name.toLowerCase().includes(q) || u.email.toLowerCase().includes(q);
  });

  return (
    <AppShell
      title="Admin Console"
      subtitle="System health, AI provider routing, user accounts, and curriculum catalog"
    >
      {loading ? (
        <div className="py-20 flex flex-col items-center justify-center gap-3 text-sm text-slate-500">
          <Loader2 className="h-6 w-6 animate-spin text-indigo-600" />
          <span>Loading admin console...</span>
        </div>
      ) : (
        <div className="space-y-6">
          {error && (
            <div className="flex items-start gap-2.5 rounded-xl border border-rose-200 bg-rose-50 p-4 text-sm text-rose-800">
              <AlertCircle className="h-4 w-4 mt-0.5 shrink-0 text-rose-600" />
              <span>{error}</span>
            </div>
          )}

          {notice && (
            <div className="flex items-start gap-2.5 rounded-xl border border-emerald-200 bg-emerald-50 p-4 text-sm text-emerald-800">
              <CheckCircle2 className="h-4 w-4 mt-0.5 shrink-0 text-emerald-600" />
              <span>{notice}</span>
            </div>
          )}

          {/* Admin Tabs */}
          <div className="flex flex-wrap gap-2 border-b border-slate-200 pb-3">
            {[
              { id: 'overview', label: 'Metrics & AI Config', icon: Activity },
              { id: 'users', label: `Users (${users.length})`, icon: Users },
              { id: 'content', label: 'Content Management', icon: BookOpen },
            ].map((tab) => {
              const Icon = tab.icon;
              return (
                <button
                  key={tab.id}
                  type="button"
                  onClick={() => setActiveTab(tab.id as AdminTab)}
                  className={`inline-flex items-center gap-2 rounded-xl px-4 py-2 text-sm font-semibold transition-colors cursor-pointer ${
                    activeTab === tab.id
                      ? 'bg-indigo-600 text-white'
                      : 'bg-white border border-slate-200 text-slate-700 hover:bg-slate-50'
                  }`}
                >
                  <Icon className="h-4 w-4" />
                  <span>{tab.label}</span>
                </button>
              );
            })}
          </div>

          {/* TAB 1: METRICS & AI CONFIG */}
          {activeTab === 'overview' && (
            <div className="space-y-6">
              {metrics && (
                <section className="grid grid-cols-2 sm:grid-cols-4 lg:grid-cols-7 gap-3">
                  {[
                    { label: 'Users', value: metrics.users_count },
                    { label: 'Profiles', value: metrics.profiles_count },
                    { label: 'Roadmaps', value: metrics.roadmaps_count },
                    { label: 'Tasks Done', value: metrics.completed_tasks_count },
                    { label: 'Resources', value: metrics.resources_count },
                    { label: 'Projects', value: metrics.projects_count },
                    { label: 'Companies', value: metrics.companies_count },
                  ].map((m) => (
                    <div
                      key={m.label}
                      className="rounded-2xl border border-slate-200 bg-white p-4 shadow-xs"
                    >
                      <p className="text-[11px] font-medium text-slate-500">{m.label}</p>
                      <p className="mt-1 text-2xl font-bold text-slate-900 tabular-nums">
                        {m.value}
                      </p>
                    </div>
                  ))}
                </section>
              )}

              <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
                {/* AI Provider Config */}
                {aiConfig && (
                  <section className="lg:col-span-7 rounded-2xl border border-slate-200 bg-white p-5 sm:p-6 shadow-xs space-y-4">
                    <div className="flex items-center justify-between">
                      <div className="flex items-center gap-2">
                        <Bot className="h-5 w-5 text-indigo-600" />
                        <h2 className="text-base font-semibold text-slate-900">
                          AI Provider & Routing Configuration
                        </h2>
                      </div>
                      <label className="inline-flex items-center gap-2 text-xs font-semibold text-slate-700 cursor-pointer">
                        <input
                          type="checkbox"
                          checked={aiConfig.ai_enabled}
                          onChange={(e) =>
                            setAiConfig({ ...aiConfig, ai_enabled: e.target.checked })
                          }
                          className="h-4 w-4 rounded border-slate-300 text-indigo-600"
                        />
                        <span>AI Enabled</span>
                      </label>
                    </div>

                    <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                      <div>
                        <label
                          htmlFor="admin-ai-routing-mode"
                          className="block text-xs font-medium text-slate-700"
                        >
                          Routing Mode
                        </label>
                        <select
                          id="admin-ai-routing-mode"
                          value={aiConfig.routing_mode}
                          onChange={(e) =>
                            setAiConfig({
                              ...aiConfig,
                              routing_mode: e.target.value as AiRoutingMode,
                            })
                          }
                          className="mt-1.5 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm"
                        >
                          <option value="cloud_auto">Cloud Auto (LiteLLM Failover)</option>
                          <option value="local_ollama">Local Ollama</option>
                          <option value="deterministic_only">Deterministic Only (Offline)</option>
                        </select>
                      </div>

                      <div>
                        <label
                          htmlFor="admin-ai-max-turns"
                          className="block text-xs font-medium text-slate-700"
                        >
                          Max Context Turns
                        </label>
                        <input
                          id="admin-ai-max-turns"
                          type="number"
                          min={1}
                          max={20}
                          value={aiConfig.max_context_turns}
                          onChange={(e) =>
                            setAiConfig({
                              ...aiConfig,
                              max_context_turns: Number(e.target.value),
                            })
                          }
                          className="mt-1.5 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm tabular-nums"
                        />
                      </div>
                    </div>

                    <div>
                      <label
                        htmlFor="admin-ai-primary-model"
                        className="block text-xs font-medium text-slate-700"
                      >
                        Primary Model
                      </label>
                      <input
                        id="admin-ai-primary-model"
                        type="text"
                        value={aiConfig.primary_model}
                        onChange={(e) =>
                          setAiConfig({ ...aiConfig, primary_model: e.target.value })
                        }
                        className="mt-1.5 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm font-mono"
                      />
                    </div>

                    <div>
                      <label
                        htmlFor="admin-ai-fallback-models"
                        className="block text-xs font-medium text-slate-700"
                      >
                        Fallback Models (comma-separated)
                      </label>
                      <input
                        id="admin-ai-fallback-models"
                        type="text"
                        value={fallbackInput}
                        onChange={(e) => setFallbackInput(e.target.value)}
                        className="mt-1.5 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm font-mono"
                      />
                    </div>

                    <div className="pt-2 flex justify-end">
                      <button
                        type="button"
                        disabled={savingAi}
                        onClick={() => void handleSaveAiConfig()}
                        className="inline-flex items-center gap-2 rounded-xl bg-indigo-600 px-4 py-2 text-sm font-semibold text-white hover:bg-indigo-700 disabled:opacity-60 cursor-pointer"
                      >
                        {savingAi ? (
                          <Loader2 className="h-4 w-4 animate-spin" />
                        ) : (
                          <Save className="h-4 w-4" />
                        )}
                        <span>Save AI Config</span>
                      </button>
                    </div>
                  </section>
                )}

                {/* AI Gateway Health */}
                <section className="lg:col-span-5 rounded-2xl border border-slate-200 bg-white p-5 sm:p-6 shadow-xs space-y-4">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-2">
                      <ShieldCheck className="h-5 w-5 text-emerald-600" />
                      <h2 className="text-base font-semibold text-slate-900">AI Gateway Health</h2>
                    </div>
                    <button
                      type="button"
                      disabled={checkingHealth}
                      onClick={() => void handleCheckHealth()}
                      className="inline-flex items-center gap-1.5 rounded-lg border border-slate-200 px-3 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-50 cursor-pointer"
                    >
                      {checkingHealth ? (
                        <Loader2 className="h-3.5 w-3.5 animate-spin" />
                      ) : (
                        <RefreshCw className="h-3.5 w-3.5" />
                      )}
                      <span>Test</span>
                    </button>
                  </div>

                  {aiHealth && (
                    <div className="space-y-3 text-xs">
                      <div className="rounded-xl border border-slate-200 bg-slate-50/70 p-3.5 flex items-center justify-between">
                        <span className="font-medium text-slate-600">LiteLLM Reachable</span>
                        <span
                          className={`rounded-full px-2.5 py-0.5 font-semibold border ${
                            aiHealth.litellm_reachable
                              ? 'bg-emerald-50 border-emerald-200 text-emerald-700'
                              : 'bg-amber-50 border-amber-200 text-amber-800'
                          }`}
                        >
                          {aiHealth.litellm_reachable ? 'Online' : 'Offline (Fallback Active)'}
                        </span>
                      </div>
                      <div className="rounded-xl border border-slate-200 bg-slate-50/70 p-3.5 space-y-1.5">
                        <p>
                          <strong>Routing Mode:</strong>{' '}
                          <span className="font-mono">{aiHealth.routing_mode}</span>
                        </p>
                        <p>
                          <strong>Primary Model:</strong>{' '}
                          <span className="font-mono">{aiHealth.primary_model}</span>
                        </p>
                        <p className="text-slate-600">
                          <strong>Detail:</strong> {aiHealth.detail}
                        </p>
                      </div>
                    </div>
                  )}
                </section>
              </div>
            </div>
          )}

          {/* TAB 2: USERS MANAGEMENT */}
          {activeTab === 'users' && (
            <section className="rounded-2xl border border-slate-200 bg-white shadow-xs overflow-hidden">
              <div className="p-4 sm:px-6 border-b border-slate-200 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                <h2 className="text-base font-semibold text-slate-900">User Accounts</h2>
                <input
                  type="text"
                  aria-label="Filter user accounts by name or email"
                  value={userSearch}
                  onChange={(e) => setUserSearch(e.target.value)}
                  placeholder="Filter by name or email..."
                  className="w-full sm:w-64 rounded-lg border border-slate-300 px-3 py-1.5 text-sm"
                />
              </div>

              {resetPwdTarget && (
                <div className="p-4 sm:px-6 bg-amber-50 border-b border-amber-200 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                  <label htmlFor="admin-reset-password-input" className="text-xs text-amber-900">
                    Set temporary password for <strong>{resetPwdTarget.email}</strong>:
                  </label>
                  <div className="flex flex-wrap items-center gap-2">
                    <input
                      id="admin-reset-password-input"
                      type="text"
                      minLength={8}
                      value={resetPwdTarget.pwd}
                      onChange={(e) =>
                        setResetPwdTarget({ ...resetPwdTarget, pwd: e.target.value })
                      }
                      placeholder="New password (min 8 chars)"
                      className="rounded-lg border border-amber-300 bg-white px-3 py-1.5 text-xs"
                    />
                    <button
                      type="button"
                      disabled={resetPwdTarget.pwd.length < 8 || updatingUserId === resetPwdTarget.id}
                      onClick={() =>
                        void handleUpdateUser(resetPwdTarget.id, {
                          reset_password: resetPwdTarget.pwd,
                        })
                      }
                      className="rounded-lg bg-amber-700 px-3 py-1.5 text-xs font-semibold text-white hover:bg-amber-800 disabled:opacity-50 cursor-pointer"
                    >
                      Confirm Reset
                    </button>
                    <button
                      type="button"
                      onClick={() => setResetPwdTarget(null)}
                      className="rounded-lg border border-amber-300 bg-white px-2.5 py-1.5 text-xs text-amber-900 cursor-pointer"
                    >
                      Cancel
                    </button>
                  </div>
                </div>
              )}

              <div className="overflow-x-auto">
                <table className="w-full text-left border-collapse">
                  <thead>
                    <tr className="bg-slate-50/70 border-b border-slate-200 text-[11px] font-semibold uppercase tracking-wider text-slate-500">
                      <th className="py-3 px-4 sm:px-6">User</th>
                      <th className="py-3 px-4">Role</th>
                      <th className="py-3 px-4">Status</th>
                      <th className="py-3 px-4 text-right">Actions</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100 text-sm">
                    {filteredUsers.length === 0 ? (
                      <tr>
                        <td colSpan={4} className="py-10 px-6 text-center text-xs text-slate-500">
                          {userSearch.trim()
                            ? `No user accounts match "${userSearch.trim()}".`
                            : 'No user accounts found.'}
                        </td>
                      </tr>
                    ) : (
                      filteredUsers.map((u) => {
                        const isBusy = updatingUserId === u.id;
                        return (
                          <tr key={u.id} className="hover:bg-slate-50/50">
                            <td className="py-3 px-4 sm:px-6">
                              <p className="font-semibold text-slate-900">{u.name}</p>
                              <p className="text-xs text-slate-500">{u.email}</p>
                            </td>
                            <td className="py-3 px-4">
                              <select
                                aria-label={`Role for ${u.email}`}
                                value={u.role}
                                disabled={isBusy}
                                onChange={(e) =>
                                  void handleUpdateUser(u.id, { role: e.target.value as UserRole })
                                }
                                className="rounded-lg border border-slate-200 bg-white px-2.5 py-1 text-xs font-medium cursor-pointer"
                              >
                                <option value="student">student</option>
                                <option value="admin">admin</option>
                              </select>
                            </td>
                            <td className="py-3 px-4">
                              <span
                                className={`inline-block rounded-full border px-2.5 py-0.5 text-[11px] font-semibold ${
                                  u.is_active
                                    ? 'bg-emerald-50 border-emerald-200 text-emerald-700'
                                    : 'bg-rose-50 border-rose-200 text-rose-700'
                                }`}
                              >
                                {u.is_active ? 'Active' : 'Inactive'}
                              </span>
                            </td>
                            <td className="py-3 px-4">
                              <div className="flex flex-wrap justify-end gap-2">
                                <button
                                  type="button"
                                  disabled={isBusy}
                                  onClick={() =>
                                    void handleUpdateUser(u.id, { is_active: !u.is_active })
                                  }
                                  className="rounded-lg border border-slate-200 px-2.5 py-1 text-xs font-medium text-slate-700 hover:bg-slate-50 cursor-pointer"
                                >
                                  {u.is_active ? 'Deactivate' : 'Activate'}
                                </button>
                                <button
                                  type="button"
                                  disabled={isBusy}
                                  onClick={() =>
                                    setResetPwdTarget({ id: u.id, email: u.email, pwd: '' })
                                  }
                                  className="inline-flex items-center gap-1 rounded-lg border border-slate-200 px-2.5 py-1 text-xs font-medium text-indigo-700 hover:bg-indigo-50 cursor-pointer"
                                >
                                  <KeyRound className="h-3 w-3" />
                                  <span>Reset Password</span>
                                </button>
                              </div>
                            </td>
                          </tr>
                        );
                      })
                    )}
                  </tbody>
                </table>
              </div>
            </section>
          )}

          {/* TAB 3: CONTENT MANAGEMENT */}
          {activeTab === 'content' && (
            <div className="space-y-5">
              <div className="flex flex-wrap gap-2">
                {[
                  { id: 'resources', label: `Resources (${resources.length})`, icon: BookOpen },
                  { id: 'projects', label: `Projects (${projects.length})`, icon: FolderGit2 },
                  { id: 'companies', label: `Companies (${companies.length})`, icon: Briefcase },
                ].map((sub) => {
                  const Icon = sub.icon;
                  return (
                    <button
                      key={sub.id}
                      type="button"
                      onClick={() => setContentTab(sub.id as ContentSubTab)}
                      className={`inline-flex items-center gap-1.5 rounded-full px-3.5 py-1.5 text-xs font-semibold border cursor-pointer ${
                        contentTab === sub.id
                          ? 'bg-slate-900 border-slate-900 text-white'
                          : 'bg-white border-slate-200 text-slate-700 hover:bg-slate-50'
                      }`}
                    >
                      <Icon className="h-3.5 w-3.5" />
                      <span>{sub.label}</span>
                    </button>
                  );
                })}
              </div>

              {/* RESOURCES CRUD */}
              {contentTab === 'resources' && (
                <div className="space-y-4">
                  <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs space-y-3">
                    <h3 className="text-sm font-semibold text-slate-900">Add Learning Resource</h3>
                    <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
                      <input
                        type="text"
                        aria-label="Resource title"
                        value={newResTitle}
                        onChange={(e) => setNewResTitle(e.target.value)}
                        placeholder="Resource title *"
                        className="rounded-lg border border-slate-300 px-3 py-2 text-xs"
                      />
                      <input
                        type="url"
                        aria-label="Resource URL"
                        value={newResUrl}
                        onChange={(e) => setNewResUrl(e.target.value)}
                        placeholder="https://... *"
                        className="rounded-lg border border-slate-300 px-3 py-2 text-xs"
                      />
                      <input
                        type="text"
                        aria-label="Resource provider"
                        value={newResProvider}
                        onChange={(e) => setNewResProvider(e.target.value)}
                        placeholder="Provider (e.g. MDN, freeCodeCamp)"
                        className="rounded-lg border border-slate-300 px-3 py-2 text-xs"
                      />
                      <select
                        aria-label="Resource skill"
                        value={newResSkillId}
                        onChange={(e) => setNewResSkillId(e.target.value)}
                        className="rounded-lg border border-slate-300 bg-white px-3 py-2 text-xs"
                      >
                        {skills.map((s) => (
                          <option key={s.id} value={s.id}>
                            {s.name}
                          </option>
                        ))}
                      </select>
                      <select
                        aria-label="Resource type"
                        value={newResType}
                        onChange={(e) => setNewResType(e.target.value)}
                        className="rounded-lg border border-slate-300 bg-white px-3 py-2 text-xs"
                      >
                        <option value="documentation">Documentation</option>
                        <option value="course">Course</option>
                        <option value="video">Video</option>
                        <option value="article">Article</option>
                        <option value="practice">Practice</option>
                        <option value="book">Book</option>
                      </select>
                      <select
                        aria-label="Resource difficulty"
                        value={newResDiff}
                        onChange={(e) => setNewResDiff(e.target.value)}
                        className="rounded-lg border border-slate-300 bg-white px-3 py-2 text-xs"
                      >
                        <option value="beginner">Beginner</option>
                        <option value="intermediate">Intermediate</option>
                        <option value="advanced">Advanced</option>
                      </select>
                    </div>
                    <div className="flex justify-end">
                      <button
                        type="button"
                        disabled={contentBusy}
                        onClick={() => void handleAddResource()}
                        className="inline-flex items-center gap-1.5 rounded-xl bg-indigo-600 px-4 py-2 text-xs font-semibold text-white hover:bg-indigo-700 cursor-pointer"
                      >
                        <Plus className="h-3.5 w-3.5" />
                        <span>Add Resource</span>
                      </button>
                    </div>
                  </div>

                  <div className="rounded-2xl border border-slate-200 bg-white divide-y divide-slate-100 shadow-xs">
                    {resources.length === 0 ? (
                      <div className="p-8 text-center text-xs text-slate-500">
                        No learning resources found. Add one above to populate the catalog.
                      </div>
                    ) : (
                      resources.map((r) => (
                        <div key={r.id} className="p-4 space-y-3 text-xs">
                          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                            <div className="min-w-0">
                              <p className="font-semibold text-slate-900 truncate">{r.title}</p>
                              <p className="text-slate-500 truncate">
                                {r.provider_name} · {r.difficulty_level} · {r.resource_type} · {r.url}
                              </p>
                            </div>
                            <div className="flex flex-wrap items-center gap-2 shrink-0">
                              <button
                                type="button"
                                disabled={contentBusy}
                                onClick={() =>
                                  setEditingResource(
                                    editingResource?.id === r.id
                                      ? null
                                      : {
                                          id: r.id,
                                          title: r.title,
                                          url: r.url,
                                          provider_name: r.provider_name,
                                          skill_id: r.skill_id,
                                          resource_type: r.resource_type,
                                          difficulty_level: r.difficulty_level,
                                          is_free: r.is_free,
                                          is_active: r.is_active,
                                        },
                                  )
                                }
                                className="rounded-lg border border-slate-200 px-2.5 py-1 text-slate-700 hover:bg-slate-50 inline-flex items-center gap-1 cursor-pointer"
                              >
                                <Pencil className="h-3.5 w-3.5" />
                                <span>{editingResource?.id === r.id ? 'Close' : 'Edit'}</span>
                              </button>
                              <button
                                type="button"
                                disabled={contentBusy}
                                onClick={() => void handleDeleteResource(r.id)}
                                className="rounded-lg border border-rose-200 px-2.5 py-1 text-rose-700 hover:bg-rose-50 inline-flex items-center gap-1 cursor-pointer"
                              >
                                <Trash2 className="h-3.5 w-3.5" />
                                <span>Delete</span>
                              </button>
                            </div>
                          </div>

                          {editingResource?.id === r.id && (
                            <div className="rounded-xl border border-slate-200 bg-slate-50/70 p-3.5 space-y-3">
                              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-2.5">
                                <input
                                  type="text"
                                  aria-label="Edit resource title"
                                  value={editingResource.title}
                                  onChange={(e) =>
                                    setEditingResource({
                                      ...editingResource,
                                      title: e.target.value,
                                    })
                                  }
                                  placeholder="Resource title *"
                                  className="rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs"
                                />
                                <input
                                  type="url"
                                  aria-label="Edit resource URL"
                                  value={editingResource.url}
                                  onChange={(e) =>
                                    setEditingResource({ ...editingResource, url: e.target.value })
                                  }
                                  placeholder="https://... *"
                                  className="rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs"
                                />
                                <input
                                  type="text"
                                  aria-label="Edit resource provider"
                                  value={editingResource.provider_name}
                                  onChange={(e) =>
                                    setEditingResource({
                                      ...editingResource,
                                      provider_name: e.target.value,
                                    })
                                  }
                                  placeholder="Provider"
                                  className="rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs"
                                />
                                <select
                                  aria-label="Edit resource skill"
                                  value={editingResource.skill_id}
                                  onChange={(e) =>
                                    setEditingResource({
                                      ...editingResource,
                                      skill_id: e.target.value,
                                    })
                                  }
                                  className="rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs"
                                >
                                  {skills.map((s) => (
                                    <option key={s.id} value={s.id}>
                                      {s.name}
                                    </option>
                                  ))}
                                </select>
                                <select
                                  aria-label="Edit resource type"
                                  value={editingResource.resource_type}
                                  onChange={(e) =>
                                    setEditingResource({
                                      ...editingResource,
                                      resource_type: e.target.value,
                                    })
                                  }
                                  className="rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs"
                                >
                                  <option value="documentation">Documentation</option>
                                  <option value="course">Course</option>
                                  <option value="video">Video</option>
                                  <option value="article">Article</option>
                                  <option value="practice">Practice</option>
                                  <option value="book">Book</option>
                                </select>
                                <select
                                  aria-label="Edit resource difficulty"
                                  value={editingResource.difficulty_level}
                                  onChange={(e) =>
                                    setEditingResource({
                                      ...editingResource,
                                      difficulty_level: e.target.value,
                                    })
                                  }
                                  className="rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs"
                                >
                                  <option value="beginner">Beginner</option>
                                  <option value="intermediate">Intermediate</option>
                                  <option value="advanced">Advanced</option>
                                </select>
                              </div>
                              <div className="flex flex-wrap items-center justify-between gap-2">
                                <div className="flex flex-wrap items-center gap-4">
                                  <label className="inline-flex items-center gap-1.5 text-xs text-slate-700 cursor-pointer">
                                    <input
                                      type="checkbox"
                                      checked={editingResource.is_free}
                                      onChange={(e) =>
                                        setEditingResource({
                                          ...editingResource,
                                          is_free: e.target.checked,
                                        })
                                      }
                                      className="h-3.5 w-3.5 rounded border-slate-300 text-indigo-600"
                                    />
                                    <span>Free</span>
                                  </label>
                                  <label className="inline-flex items-center gap-1.5 text-xs text-slate-700 cursor-pointer">
                                    <input
                                      type="checkbox"
                                      checked={editingResource.is_active}
                                      onChange={(e) =>
                                        setEditingResource({
                                          ...editingResource,
                                          is_active: e.target.checked,
                                        })
                                      }
                                      className="h-3.5 w-3.5 rounded border-slate-300 text-indigo-600"
                                    />
                                    <span>Active</span>
                                  </label>
                                </div>
                                <div className="flex items-center gap-2">
                                  <button
                                    type="button"
                                    onClick={() => setEditingResource(null)}
                                    className="rounded-lg border border-slate-200 bg-white px-3 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-50 cursor-pointer"
                                  >
                                    Cancel
                                  </button>
                                  <button
                                    type="button"
                                    disabled={contentBusy}
                                    onClick={() => void handleSaveResourceEdit()}
                                    className="inline-flex items-center gap-1 rounded-lg bg-indigo-600 px-3 py-1.5 text-xs font-semibold text-white hover:bg-indigo-700 cursor-pointer"
                                  >
                                    <Save className="h-3.5 w-3.5" />
                                    <span>Save</span>
                                  </button>
                                </div>
                              </div>
                            </div>
                          )}
                        </div>
                      ))
                    )}
                  </div>
                </div>
              )}

              {/* PROJECTS CRUD */}
              {contentTab === 'projects' && (
                <div className="space-y-4">
                  <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs space-y-3">
                    <h3 className="text-sm font-semibold text-slate-900">Add Project</h3>
                    <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
                      <input
                        type="text"
                        aria-label="Project title"
                        value={newProjTitle}
                        onChange={(e) => setNewProjTitle(e.target.value)}
                        placeholder="Project title *"
                        className="rounded-lg border border-slate-300 px-3 py-2 text-xs"
                      />
                      <input
                        type="text"
                        aria-label="Project tech stack"
                        value={newProjStack}
                        onChange={(e) => setNewProjStack(e.target.value)}
                        placeholder="Tech stack (comma-separated)"
                        className="rounded-lg border border-slate-300 px-3 py-2 text-xs"
                      />
                      <select
                        aria-label="Project difficulty"
                        value={newProjDiff}
                        onChange={(e) => setNewProjDiff(e.target.value)}
                        className="rounded-lg border border-slate-300 bg-white px-3 py-2 text-xs"
                      >
                        <option value="beginner">Beginner</option>
                        <option value="intermediate">Intermediate</option>
                        <option value="advanced">Advanced</option>
                      </select>
                      <input
                        type="text"
                        aria-label="Project category"
                        value={newProjCategory}
                        onChange={(e) => setNewProjCategory(e.target.value)}
                        placeholder="Category (e.g. web_dev)"
                        className="rounded-lg border border-slate-300 px-3 py-2 text-xs"
                      />
                      <select
                        aria-label="Project career path"
                        value={newProjCareerId}
                        onChange={(e) => setNewProjCareerId(e.target.value)}
                        className="rounded-lg border border-slate-300 bg-white px-3 py-2 text-xs"
                      >
                        <option value="">General (All careers)</option>
                        {careers.map((c) => (
                          <option key={c.id} value={c.id}>
                            {c.name}
                          </option>
                        ))}
                      </select>
                      <input
                        type="text"
                        aria-label="Project expected outcome"
                        value={newProjOutcome}
                        onChange={(e) => setNewProjOutcome(e.target.value)}
                        placeholder="Expected outcome"
                        className="rounded-lg border border-slate-300 px-3 py-2 text-xs"
                      />
                    </div>
                    <textarea
                      rows={2}
                      aria-label="Project description"
                      value={newProjDesc}
                      onChange={(e) => setNewProjDesc(e.target.value)}
                      placeholder="Project description *"
                      className="w-full rounded-lg border border-slate-300 px-3 py-2 text-xs"
                    />
                    <div className="flex justify-end">
                      <button
                        type="button"
                        disabled={contentBusy}
                        onClick={() => void handleAddProject()}
                        className="inline-flex items-center gap-1.5 rounded-xl bg-indigo-600 px-4 py-2 text-xs font-semibold text-white hover:bg-indigo-700 cursor-pointer"
                      >
                        <Plus className="h-3.5 w-3.5" />
                        <span>Add Project</span>
                      </button>
                    </div>
                  </div>

                  <div className="rounded-2xl border border-slate-200 bg-white divide-y divide-slate-100 shadow-xs">
                    {projects.length === 0 ? (
                      <div className="p-8 text-center text-xs text-slate-500">
                        No projects found. Add one above to populate the catalog.
                      </div>
                    ) : (
                      projects.map((p) => (
                        <div key={p.id} className="p-4 space-y-3 text-xs">
                          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                            <div className="min-w-0">
                              <p className="font-semibold text-slate-900 truncate">{p.title}</p>
                              <p className="text-slate-500 truncate">
                                {p.difficulty} · {p.technology_stack.join(', ')}
                              </p>
                            </div>
                            <div className="flex flex-wrap items-center gap-2 shrink-0">
                              <button
                                type="button"
                                disabled={contentBusy}
                                onClick={() =>
                                  setEditingProject(
                                    editingProject?.id === p.id
                                      ? null
                                      : {
                                          id: p.id,
                                          title: p.title,
                                          description: p.description,
                                          difficulty: p.difficulty,
                                          category: p.category,
                                          technology_stack: p.technology_stack.join(', '),
                                          expected_outcome: p.expected_outcome,
                                          career_id: p.career_id || '',
                                          learning_objectives: p.learning_objectives || [],
                                        },
                                  )
                                }
                                className="rounded-lg border border-slate-200 px-2.5 py-1 text-slate-700 hover:bg-slate-50 inline-flex items-center gap-1 cursor-pointer"
                              >
                                <Pencil className="h-3.5 w-3.5" />
                                <span>{editingProject?.id === p.id ? 'Close' : 'Edit'}</span>
                              </button>
                              <button
                                type="button"
                                disabled={contentBusy}
                                onClick={() => void handleDeleteProject(p.id)}
                                className="rounded-lg border border-rose-200 px-2.5 py-1 text-rose-700 hover:bg-rose-50 inline-flex items-center gap-1 cursor-pointer"
                              >
                                <Trash2 className="h-3.5 w-3.5" />
                                <span>Delete</span>
                              </button>
                            </div>
                          </div>

                          {editingProject?.id === p.id && (
                            <div className="rounded-xl border border-slate-200 bg-slate-50/70 p-3.5 space-y-3">
                              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-2.5">
                                <input
                                  type="text"
                                  aria-label="Edit project title"
                                  value={editingProject.title}
                                  onChange={(e) =>
                                    setEditingProject({ ...editingProject, title: e.target.value })
                                  }
                                  placeholder="Project title *"
                                  className="rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs"
                                />
                                <input
                                  type="text"
                                  aria-label="Edit project tech stack"
                                  value={editingProject.technology_stack}
                                  onChange={(e) =>
                                    setEditingProject({
                                      ...editingProject,
                                      technology_stack: e.target.value,
                                    })
                                  }
                                  placeholder="Tech stack (comma-separated)"
                                  className="rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs"
                                />
                                <select
                                  aria-label="Edit project difficulty"
                                  value={editingProject.difficulty}
                                  onChange={(e) =>
                                    setEditingProject({
                                      ...editingProject,
                                      difficulty: e.target.value,
                                    })
                                  }
                                  className="rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs"
                                >
                                  <option value="beginner">Beginner</option>
                                  <option value="intermediate">Intermediate</option>
                                  <option value="advanced">Advanced</option>
                                </select>
                                <input
                                  type="text"
                                  aria-label="Edit project category"
                                  value={editingProject.category}
                                  onChange={(e) =>
                                    setEditingProject({
                                      ...editingProject,
                                      category: e.target.value,
                                    })
                                  }
                                  placeholder="Category"
                                  className="rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs"
                                />
                                <select
                                  aria-label="Edit project career path"
                                  value={editingProject.career_id}
                                  onChange={(e) =>
                                    setEditingProject({
                                      ...editingProject,
                                      career_id: e.target.value,
                                    })
                                  }
                                  className="rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs"
                                >
                                  <option value="">General (All careers)</option>
                                  {careers.map((c) => (
                                    <option key={c.id} value={c.id}>
                                      {c.name}
                                    </option>
                                  ))}
                                </select>
                                <input
                                  type="text"
                                  aria-label="Edit project expected outcome"
                                  value={editingProject.expected_outcome}
                                  onChange={(e) =>
                                    setEditingProject({
                                      ...editingProject,
                                      expected_outcome: e.target.value,
                                    })
                                  }
                                  placeholder="Expected outcome"
                                  className="rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs"
                                />
                              </div>
                              <textarea
                                rows={2}
                                aria-label="Edit project description"
                                value={editingProject.description}
                                onChange={(e) =>
                                  setEditingProject({
                                    ...editingProject,
                                    description: e.target.value,
                                  })
                                }
                                placeholder="Project description *"
                                className="w-full rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs"
                              />
                              <div className="flex justify-end gap-2">
                                <button
                                  type="button"
                                  onClick={() => setEditingProject(null)}
                                  className="rounded-lg border border-slate-200 bg-white px-3 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-50 cursor-pointer"
                                >
                                  Cancel
                                </button>
                                <button
                                  type="button"
                                  disabled={contentBusy}
                                  onClick={() => void handleSaveProjectEdit()}
                                  className="inline-flex items-center gap-1 rounded-lg bg-indigo-600 px-3 py-1.5 text-xs font-semibold text-white hover:bg-indigo-700 cursor-pointer"
                                >
                                  <Save className="h-3.5 w-3.5" />
                                  <span>Save</span>
                                </button>
                              </div>
                            </div>
                          )}
                        </div>
                      ))
                    )}
                  </div>
                </div>
              )}

              {/* COMPANIES CRUD */}
              {contentTab === 'companies' && (
                <div className="space-y-4">
                  <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs space-y-3">
                    <h3 className="text-sm font-semibold text-slate-900">Add Company Profile</h3>
                    <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
                      <input
                        type="text"
                        aria-label="Company slug"
                        value={newCompSlug}
                        onChange={(e) => setNewCompSlug(e.target.value)}
                        placeholder="Slug (e.g. flipkart) *"
                        className="rounded-lg border border-slate-300 px-3 py-2 text-xs"
                      />
                      <input
                        type="text"
                        aria-label="Company name"
                        value={newCompName}
                        onChange={(e) => setNewCompName(e.target.value)}
                        placeholder="Company Name *"
                        className="rounded-lg border border-slate-300 px-3 py-2 text-xs"
                      />
                      <input
                        type="text"
                        aria-label="Role focus"
                        value={newCompRole}
                        onChange={(e) => setNewCompRole(e.target.value)}
                        placeholder="Role Focus"
                        className="rounded-lg border border-slate-300 px-3 py-2 text-xs"
                      />
                      <input
                        type="text"
                        aria-label="Frequent topics"
                        value={newCompTopics}
                        onChange={(e) => setNewCompTopics(e.target.value)}
                        placeholder="Frequent topics (comma-separated)"
                        className="rounded-lg border border-slate-300 px-3 py-2 text-xs"
                      />
                      <input
                        type="text"
                        aria-label="Source attribution"
                        value={newCompSource}
                        onChange={(e) => setNewCompSource(e.target.value)}
                        placeholder="Source attribution"
                        className="rounded-lg border border-slate-300 px-3 py-2 text-xs"
                      />
                      <select
                        aria-label="Data confidence"
                        value={newCompConfidence}
                        onChange={(e) =>
                          setNewCompConfidence(
                            e.target.value as 'approximate_subject_to_change' | 'sourced',
                          )
                        }
                        className="rounded-lg border border-slate-300 bg-white px-3 py-2 text-xs"
                      >
                        <option value="approximate_subject_to_change">
                          Approximate (Subject to change)
                        </option>
                        <option value="sourced">Sourced</option>
                      </select>
                    </div>
                    <input
                      type="text"
                      aria-label="Eligibility summary"
                      value={newCompElig}
                      onChange={(e) => setNewCompElig(e.target.value)}
                      placeholder="Eligibility summary"
                      className="w-full rounded-lg border border-slate-300 px-3 py-2 text-xs"
                    />
                    <div className="space-y-2 rounded-xl border border-slate-200 bg-slate-50/60 p-3">
                      <div className="flex items-center justify-between">
                        <span className="text-xs font-medium text-slate-700">Hiring Stages</span>
                        <button
                          type="button"
                          onClick={() =>
                            setNewCompStages((prev) => [
                              ...prev,
                              { stage: prev.length + 1, name: '', details: '' },
                            ])
                          }
                          className="inline-flex items-center gap-1 rounded-lg border border-slate-200 bg-white px-2 py-1 text-[11px] font-medium text-slate-700 hover:bg-slate-50 cursor-pointer"
                        >
                          <Plus className="h-3 w-3" />
                          <span>Add Stage</span>
                        </button>
                      </div>
                      {newCompStages.map((st, idx) => (
                        <div key={idx} className="grid grid-cols-1 sm:grid-cols-12 gap-2 items-center">
                          <span className="sm:col-span-1 text-[11px] font-semibold text-slate-500">
                            #{idx + 1}
                          </span>
                          <input
                            type="text"
                            aria-label={`New company stage ${idx + 1} name`}
                            value={st.name}
                            onChange={(e) =>
                              setNewCompStages((prev) =>
                                prev.map((item, i) =>
                                  i === idx ? { ...item, name: e.target.value } : item,
                                ),
                              )
                            }
                            placeholder="Stage name"
                            className="sm:col-span-4 rounded-lg border border-slate-300 bg-white px-2.5 py-1.5 text-xs"
                          />
                          <input
                            type="text"
                            aria-label={`New company stage ${idx + 1} details`}
                            value={st.details}
                            onChange={(e) =>
                              setNewCompStages((prev) =>
                                prev.map((item, i) =>
                                  i === idx ? { ...item, details: e.target.value } : item,
                                ),
                              )
                            }
                            placeholder="Stage details"
                            className="sm:col-span-6 rounded-lg border border-slate-300 bg-white px-2.5 py-1.5 text-xs"
                          />
                          <button
                            type="button"
                            aria-label={`Remove stage ${idx + 1}`}
                            onClick={() =>
                              setNewCompStages((prev) => prev.filter((_, i) => i !== idx))
                            }
                            className="sm:col-span-1 inline-flex items-center justify-center rounded-lg border border-slate-200 bg-white p-1.5 text-slate-500 hover:text-rose-600 cursor-pointer"
                          >
                            <X className="h-3.5 w-3.5" />
                          </button>
                        </div>
                      ))}
                    </div>
                    <div className="flex justify-end">
                      <button
                        type="button"
                        disabled={contentBusy}
                        onClick={() => void handleAddCompany()}
                        className="inline-flex items-center gap-1.5 rounded-xl bg-indigo-600 px-4 py-2 text-xs font-semibold text-white hover:bg-indigo-700 cursor-pointer"
                      >
                        <Plus className="h-3.5 w-3.5" />
                        <span>Add Company</span>
                      </button>
                    </div>
                  </div>

                  <div className="rounded-2xl border border-slate-200 bg-white divide-y divide-slate-100 shadow-xs">
                    {companies.length === 0 ? (
                      <div className="p-8 text-center text-xs text-slate-500">
                        No company profiles found. Add one above to populate placement prep.
                      </div>
                    ) : (
                      companies.map((c) => (
                        <div key={c.id} className="p-4 space-y-3 text-xs">
                          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                            <div className="min-w-0">
                              <p className="font-semibold text-slate-900 truncate">
                                {c.name}{' '}
                                <span className="font-normal text-slate-500">({c.slug})</span>
                              </p>
                              <p className="text-slate-500 truncate">
                                {c.role_focus} · {c.data_confidence} ·{' '}
                                {c.hiring_stages_json?.length || 0} stages
                              </p>
                            </div>
                            <div className="flex flex-wrap items-center gap-2 shrink-0">
                              <button
                                type="button"
                                disabled={contentBusy}
                                onClick={() =>
                                  setEditingCompany(
                                    editingCompany?.id === c.id
                                      ? null
                                      : {
                                          id: c.id,
                                          slug: c.slug,
                                          name: c.name,
                                          role_focus: c.role_focus,
                                          eligibility_summary: c.eligibility_summary,
                                          frequent_topics: (c.frequent_topics || []).join(', '),
                                          source_attribution: c.source_attribution,
                                          data_confidence: c.data_confidence,
                                          hiring_stages_json:
                                            c.hiring_stages_json?.length > 0
                                              ? c.hiring_stages_json.map((s) => ({ ...s }))
                                              : [
                                                  {
                                                    stage: 1,
                                                    name: 'Online Assessment',
                                                    details: 'Coding & aptitude evaluation',
                                                  },
                                                ],
                                        },
                                  )
                                }
                                className="rounded-lg border border-slate-200 px-2.5 py-1 text-slate-700 hover:bg-slate-50 inline-flex items-center gap-1 cursor-pointer"
                              >
                                <Pencil className="h-3.5 w-3.5" />
                                <span>{editingCompany?.id === c.id ? 'Close' : 'Edit'}</span>
                              </button>
                              <button
                                type="button"
                                disabled={contentBusy}
                                onClick={() => void handleDeleteCompany(c.id)}
                                className="rounded-lg border border-rose-200 px-2.5 py-1 text-rose-700 hover:bg-rose-50 inline-flex items-center gap-1 cursor-pointer"
                              >
                                <Trash2 className="h-3.5 w-3.5" />
                                <span>Delete</span>
                              </button>
                            </div>
                          </div>

                          {editingCompany?.id === c.id && (
                            <div className="rounded-xl border border-slate-200 bg-slate-50/70 p-3.5 space-y-3">
                              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-2.5">
                                <input
                                  type="text"
                                  aria-label="Edit company slug"
                                  value={editingCompany.slug}
                                  onChange={(e) =>
                                    setEditingCompany({ ...editingCompany, slug: e.target.value })
                                  }
                                  placeholder="Slug *"
                                  className="rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs"
                                />
                                <input
                                  type="text"
                                  aria-label="Edit company name"
                                  value={editingCompany.name}
                                  onChange={(e) =>
                                    setEditingCompany({ ...editingCompany, name: e.target.value })
                                  }
                                  placeholder="Company name *"
                                  className="rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs"
                                />
                                <input
                                  type="text"
                                  aria-label="Edit company role focus"
                                  value={editingCompany.role_focus}
                                  onChange={(e) =>
                                    setEditingCompany({
                                      ...editingCompany,
                                      role_focus: e.target.value,
                                    })
                                  }
                                  placeholder="Role focus"
                                  className="rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs"
                                />
                                <input
                                  type="text"
                                  aria-label="Edit company frequent topics"
                                  value={editingCompany.frequent_topics}
                                  onChange={(e) =>
                                    setEditingCompany({
                                      ...editingCompany,
                                      frequent_topics: e.target.value,
                                    })
                                  }
                                  placeholder="Frequent topics (comma-separated)"
                                  className="rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs"
                                />
                                <input
                                  type="text"
                                  aria-label="Edit company source attribution"
                                  value={editingCompany.source_attribution}
                                  onChange={(e) =>
                                    setEditingCompany({
                                      ...editingCompany,
                                      source_attribution: e.target.value,
                                    })
                                  }
                                  placeholder="Source attribution"
                                  className="rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs"
                                />
                                <select
                                  aria-label="Edit company data confidence"
                                  value={editingCompany.data_confidence}
                                  onChange={(e) =>
                                    setEditingCompany({
                                      ...editingCompany,
                                      data_confidence: e.target.value,
                                    })
                                  }
                                  className="rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs"
                                >
                                  <option value="approximate_subject_to_change">
                                    Approximate (Subject to change)
                                  </option>
                                  <option value="sourced">Sourced</option>
                                </select>
                              </div>
                              <input
                                type="text"
                                aria-label="Edit company eligibility summary"
                                value={editingCompany.eligibility_summary}
                                onChange={(e) =>
                                  setEditingCompany({
                                    ...editingCompany,
                                    eligibility_summary: e.target.value,
                                  })
                                }
                                placeholder="Eligibility summary"
                                className="w-full rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs"
                              />
                              <div className="space-y-2 rounded-xl border border-slate-200 bg-white p-3">
                                <div className="flex items-center justify-between">
                                  <span className="text-xs font-medium text-slate-700">
                                    Hiring Stages
                                  </span>
                                  <button
                                    type="button"
                                    onClick={() =>
                                      setEditingCompany({
                                        ...editingCompany,
                                        hiring_stages_json: [
                                          ...editingCompany.hiring_stages_json,
                                          {
                                            stage: editingCompany.hiring_stages_json.length + 1,
                                            name: '',
                                            details: '',
                                          },
                                        ],
                                      })
                                    }
                                    className="inline-flex items-center gap-1 rounded-lg border border-slate-200 bg-slate-50 px-2 py-1 text-[11px] font-medium text-slate-700 hover:bg-slate-100 cursor-pointer"
                                  >
                                    <Plus className="h-3 w-3" />
                                    <span>Add Stage</span>
                                  </button>
                                </div>
                                {editingCompany.hiring_stages_json.map((st, idx) => (
                                  <div
                                    key={idx}
                                    className="grid grid-cols-1 sm:grid-cols-12 gap-2 items-center"
                                  >
                                    <span className="sm:col-span-1 text-[11px] font-semibold text-slate-500">
                                      #{idx + 1}
                                    </span>
                                    <input
                                      type="text"
                                      aria-label={`Edit stage ${idx + 1} name`}
                                      value={st.name}
                                      onChange={(e) =>
                                        setEditingCompany({
                                          ...editingCompany,
                                          hiring_stages_json: editingCompany.hiring_stages_json.map(
                                            (item, i) =>
                                              i === idx ? { ...item, name: e.target.value } : item,
                                          ),
                                        })
                                      }
                                      placeholder="Stage name"
                                      className="sm:col-span-4 rounded-lg border border-slate-300 px-2.5 py-1.5 text-xs"
                                    />
                                    <input
                                      type="text"
                                      aria-label={`Edit stage ${idx + 1} details`}
                                      value={st.details}
                                      onChange={(e) =>
                                        setEditingCompany({
                                          ...editingCompany,
                                          hiring_stages_json: editingCompany.hiring_stages_json.map(
                                            (item, i) =>
                                              i === idx
                                                ? { ...item, details: e.target.value }
                                                : item,
                                          ),
                                        })
                                      }
                                      placeholder="Stage details"
                                      className="sm:col-span-6 rounded-lg border border-slate-300 px-2.5 py-1.5 text-xs"
                                    />
                                    <button
                                      type="button"
                                      aria-label={`Remove edit stage ${idx + 1}`}
                                      onClick={() =>
                                        setEditingCompany({
                                          ...editingCompany,
                                          hiring_stages_json:
                                            editingCompany.hiring_stages_json.filter(
                                              (_, i) => i !== idx,
                                            ),
                                        })
                                      }
                                      className="sm:col-span-1 inline-flex items-center justify-center rounded-lg border border-slate-200 p-1.5 text-slate-500 hover:text-rose-600 cursor-pointer"
                                    >
                                      <X className="h-3.5 w-3.5" />
                                    </button>
                                  </div>
                                ))}
                              </div>
                              <div className="flex justify-end gap-2">
                                <button
                                  type="button"
                                  onClick={() => setEditingCompany(null)}
                                  className="rounded-lg border border-slate-200 bg-white px-3 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-50 cursor-pointer"
                                >
                                  Cancel
                                </button>
                                <button
                                  type="button"
                                  disabled={contentBusy}
                                  onClick={() => void handleSaveCompanyEdit()}
                                  className="inline-flex items-center gap-1 rounded-lg bg-indigo-600 px-3 py-1.5 text-xs font-semibold text-white hover:bg-indigo-700 cursor-pointer"
                                >
                                  <Save className="h-3.5 w-3.5" />
                                  <span>Save</span>
                                </button>
                              </div>
                            </div>
                          )}
                        </div>
                      ))
                    )}
                  </div>
                </div>
              )}
            </div>
          )}
        </div>
      )}
    </AppShell>
  );
}
