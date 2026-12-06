import { useCallback, useEffect, useState } from 'react';
import {
  AlertCircle,
  BookOpen,
  CheckCircle2,
  ExternalLink,
  FolderGit2,
  Loader2,
  RefreshCw,
  Search,
  ShieldAlert,
  Sparkles,
} from 'lucide-react';
import { ApiError } from '../api/client';
import { catalogApi } from '../api/phase2';
import { projectsApi, resourcesApi } from '../api/phase4';
import { AppShell } from '../components/AppShell';
import type {
  LearningResource,
  ProjectItem,
  ProjectStatus,
  Skill,
} from '../types/api';
import { DIFFICULTY_STYLES, formatCategory } from '../utils/formatting';

type ActiveTab = 'resources' | 'projects';

const PROJECT_STATUS_META: Record<
  ProjectStatus,
  { label: string; badgeClass: string }
> = {
  planned: {
    label: 'Planned',
    badgeClass: 'bg-slate-100 text-slate-700 border-slate-200',
  },
  in_progress: {
    label: 'In Progress',
    badgeClass: 'bg-indigo-50 text-indigo-700 border-indigo-200',
  },
  completed: {
    label: 'Completed',
    badgeClass: 'bg-emerald-50 text-emerald-700 border-emerald-200',
  },
};

export function ProjectsResourcesPage() {
  const [activeTab, setActiveTab] = useState<ActiveTab>('resources');

  // Resources state
  const [skills, setSkills] = useState<Skill[]>([]);
  const [resources, setResources] = useState<LearningResource[]>([]);
  const [resourcesLoading, setResourcesLoading] = useState(true);
  const [resourcesError, setResourcesError] = useState<string | null>(null);
  const [resSearch, setResSearch] = useState('');
  const [debouncedResSearch, setDebouncedResSearch] = useState('');
  const [resSkillId, setResSkillId] = useState('');
  const [resDifficulty, setResDifficulty] = useState('');
  const [resType, setResType] = useState('');

  // Projects state
  const [projects, setProjects] = useState<ProjectItem[]>([]);
  const [projectsLoading, setProjectsLoading] = useState(true);
  const [projectsError, setProjectsError] = useState<string | null>(null);
  const [projDifficulty, setProjDifficulty] = useState('');
  const [projStatus, setProjStatus] = useState('');
  const [updatingProjectId, setUpdatingProjectId] = useState<string | null>(null);
  const [editingProject, setEditingProject] = useState<{
    id: string;
    repo_url: string;
    notes: string;
  } | null>(null);

  useEffect(() => {
    const timer = window.setTimeout(() => {
      setDebouncedResSearch(resSearch);
    }, 250);
    return () => window.clearTimeout(timer);
  }, [resSearch]);

  useEffect(() => {
    catalogApi
      .listSkills()
      .then(setSkills)
      .catch(() => {
        // Non-blocking
      });
  }, []);

  const loadResources = useCallback(async () => {
    setResourcesLoading(true);
    setResourcesError(null);
    try {
      const data = await resourcesApi.list({
        skill_id: resSkillId || undefined,
        difficulty: resDifficulty || undefined,
        resource_type: resType || undefined,
        q: debouncedResSearch || undefined,
      });
      setResources(data);
    } catch (err) {
      setResourcesError(
        err instanceof ApiError ? err.message : 'Unable to load learning resources.',
      );
    } finally {
      setResourcesLoading(false);
    }
  }, [resSkillId, resDifficulty, resType, debouncedResSearch]);

  const loadProjects = useCallback(async () => {
    setProjectsLoading(true);
    setProjectsError(null);
    try {
      const data = await projectsApi.list({
        difficulty: projDifficulty || undefined,
        status: projStatus || undefined,
      });
      setProjects(data);
    } catch (err) {
      setProjectsError(
        err instanceof ApiError ? err.message : 'Unable to load project recommendations.',
      );
    } finally {
      setProjectsLoading(false);
    }
  }, [projDifficulty, projStatus]);

  useEffect(() => {
    void loadResources();
  }, [loadResources]);

  useEffect(() => {
    void loadProjects();
  }, [loadProjects]);

  const handleUpdateProject = async (
    project: ProjectItem,
    nextStatus: ProjectStatus,
    repoUrl?: string | null,
    notes?: string | null,
  ) => {
    setUpdatingProjectId(project.id);
    setProjectsError(null);
    try {
      const updated = await projectsApi.updateStatus(project.id, {
        status: nextStatus,
        repo_url: repoUrl !== undefined ? repoUrl : project.repo_url,
        notes: notes !== undefined ? notes : project.notes,
      });
      setProjects((prev) => prev.map((p) => (p.id === updated.id ? updated : p)));
      setEditingProject(null);
    } catch (err) {
      setProjectsError(err instanceof ApiError ? err.message : 'Unable to update project status.');
    } finally {
      setUpdatingProjectId(null);
    }
  };

  return (
    <AppShell
      title="Projects & Learning Resources"
      subtitle="Free curated study materials and tiered portfolio projects matched to your level"
    >
      <div className="space-y-6">

        {/* Section Tabs */}
        <div className="flex flex-wrap items-center gap-2 border-b border-slate-200 pb-3">
          <button
            type="button"
            onClick={() => setActiveTab('resources')}
            className={`inline-flex items-center gap-2 rounded-xl px-4 py-2 text-sm font-semibold transition-colors cursor-pointer ${
              activeTab === 'resources'
                ? 'bg-indigo-600 text-white shadow-xs'
                : 'bg-white border border-slate-200 text-slate-700 hover:bg-slate-50'
            }`}
          >
            <BookOpen className="h-4 w-4" />
            <span>Learning Resources ({resources.length})</span>
          </button>

          <button
            type="button"
            onClick={() => setActiveTab('projects')}
            className={`inline-flex items-center gap-2 rounded-xl px-4 py-2 text-sm font-semibold transition-colors cursor-pointer ${
              activeTab === 'projects'
                ? 'bg-indigo-600 text-white shadow-xs'
                : 'bg-white border border-slate-200 text-slate-700 hover:bg-slate-50'
            }`}
          >
            <FolderGit2 className="h-4 w-4" />
            <span>Project Recommendations ({projects.length})</span>
          </button>
        </div>

        {/* TAB 1: LEARNING RESOURCES */}
        {activeTab === 'resources' && (
          <div className="space-y-5">
            {resourcesError && (
              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 rounded-xl border border-rose-200 bg-rose-50 p-4 text-sm text-rose-800">
                <div className="flex items-start gap-2.5">
                  <AlertCircle className="h-4 w-4 mt-0.5 shrink-0 text-rose-600" />
                  <span>{resourcesError}</span>
                </div>
                <button
                  type="button"
                  onClick={() => void loadResources()}
                  className="inline-flex items-center gap-1.5 self-start sm:self-auto rounded-lg border border-rose-300 bg-white px-3 py-1.5 text-xs font-semibold text-rose-800 hover:bg-rose-100 cursor-pointer shrink-0"
                >
                  <RefreshCw className="h-3.5 w-3.5" />
                  <span>Retry</span>
                </button>
              </div>
            )}

            <div className="flex items-start gap-2.5 rounded-xl border border-amber-200 bg-amber-50/70 px-4 py-3 text-xs text-amber-900">
              <ShieldAlert className="h-4 w-4 mt-0.5 shrink-0 text-amber-600" />
              <span>
                External learning links open on third-party sites outside PathPilot. Content availability, licensing, and free-tier terms remain subject to each external provider.
              </span>
            </div>

            <section className="rounded-2xl border border-slate-200 bg-white p-4 sm:p-5 shadow-xs">
              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
                <div className="relative">
                  <Search className="pointer-events-none absolute left-3 top-2.5 h-4 w-4 text-slate-400" />
                  <input
                    type="text"
                    aria-label="Search learning resources"
                    value={resSearch}
                    onChange={(e) => setResSearch(e.target.value)}
                    placeholder="Search resources..."
                    className="w-full rounded-lg border border-slate-300 pl-9 pr-3 py-2 text-sm focus:border-indigo-500 focus:outline-none focus:ring-2 focus:ring-indigo-500/20"
                  />
                </div>

                <select
                  aria-label="Filter by skill"
                  value={resSkillId}
                  onChange={(e) => setResSkillId(e.target.value)}
                  className="rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm text-slate-700"
                >
                  <option value="">All Skills</option>
                  {skills.map((s) => (
                    <option key={s.id} value={s.id}>
                      {s.name}
                    </option>
                  ))}
                </select>

                <select
                  aria-label="Filter by difficulty"
                  value={resDifficulty}
                  onChange={(e) => setResDifficulty(e.target.value)}
                  className="rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm text-slate-700"
                >
                  <option value="">All Difficulty Levels</option>
                  <option value="beginner">Beginner</option>
                  <option value="intermediate">Intermediate</option>
                  <option value="advanced">Advanced</option>
                </select>

                <select
                  aria-label="Filter by resource type"
                  value={resType}
                  onChange={(e) => setResType(e.target.value)}
                  className="rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm text-slate-700"
                >
                  <option value="">All Resource Types</option>
                  <option value="documentation">Documentation</option>
                  <option value="course">Course</option>
                  <option value="video">Video</option>
                  <option value="article">Article</option>
                  <option value="practice">Practice</option>
                  <option value="book">Book</option>
                </select>
              </div>
            </section>

            {resourcesLoading ? (
              <div className="py-16 flex items-center justify-center gap-2 text-sm text-slate-500">
                <Loader2 className="h-5 w-5 animate-spin text-indigo-600" />
                <span>Loading learning resources...</span>
              </div>
            ) : resources.length === 0 && !resourcesError ? (
              <div className="rounded-2xl border border-dashed border-slate-300 bg-white p-10 text-center text-sm text-slate-500">
                No learning resources match your current filters.
              </div>
            ) : resources.length > 0 ? (
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                {resources.map((res) => (
                  <article
                    key={res.id}
                    className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs flex flex-col justify-between gap-4"
                  >
                    <div className="space-y-2.5">
                      <div className="flex flex-wrap items-center gap-1.5 text-[11px] font-medium">
                        {res.recommended_for_student && (
                          <span className="inline-flex items-center gap-1 rounded-full bg-indigo-50 border border-indigo-200 px-2 py-0.5 text-indigo-700 font-semibold">
                            <Sparkles className="h-3 w-3" />
                            Recommended
                          </span>
                        )}
                        <span
                          className={`rounded-full border px-2 py-0.5 capitalize ${
                            DIFFICULTY_STYLES[res.difficulty_level] ??
                            'bg-slate-100 text-slate-700 border-slate-200'
                          }`}
                        >
                          {res.difficulty_level}
                        </span>
                        <span className="rounded-md bg-slate-100 px-2 py-0.5 text-slate-700 capitalize">
                          {res.resource_type}
                        </span>
                        {res.is_free && (
                          <span className="rounded-full bg-emerald-50 border border-emerald-200 px-2 py-0.5 text-emerald-700">
                            Free
                          </span>
                        )}
                      </div>

                      <h3 className="text-base font-semibold text-slate-900 leading-snug">
                        {res.title}
                      </h3>

                      <div className="flex flex-wrap items-center gap-2 text-xs text-slate-500">
                        <span className="font-medium text-slate-700">{res.provider_name}</span>
                        {res.skill_name && (
                          <>
                            <span>·</span>
                            <span>{res.skill_name}</span>
                          </>
                        )}
                      </div>
                    </div>

                    <a
                      href={res.url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="inline-flex items-center justify-center gap-1.5 rounded-xl border border-slate-200 bg-slate-50 px-3.5 py-2 text-xs font-semibold text-indigo-700 hover:bg-indigo-50 hover:border-indigo-200 transition-colors"
                    >
                      <span>Open External Resource</span>
                      <ExternalLink className="h-3.5 w-3.5" />
                    </a>
                  </article>
                ))}
              </div>
            ) : null}
          </div>
        )}

        {/* TAB 2: PROJECTS */}
        {activeTab === 'projects' && (
          <div className="space-y-5">
            {projectsError && (
              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 rounded-xl border border-rose-200 bg-rose-50 p-4 text-sm text-rose-800">
                <div className="flex items-start gap-2.5">
                  <AlertCircle className="h-4 w-4 mt-0.5 shrink-0 text-rose-600" />
                  <span>{projectsError}</span>
                </div>
                <button
                  type="button"
                  onClick={() => void loadProjects()}
                  className="inline-flex items-center gap-1.5 self-start sm:self-auto rounded-lg border border-rose-300 bg-white px-3 py-1.5 text-xs font-semibold text-rose-800 hover:bg-rose-100 cursor-pointer shrink-0"
                >
                  <RefreshCw className="h-3.5 w-3.5" />
                  <span>Retry</span>
                </button>
              </div>
            )}

            <section className="rounded-2xl border border-slate-200 bg-white p-4 sm:p-5 shadow-xs flex flex-wrap gap-3">
              <select
                aria-label="Filter projects by difficulty"
                value={projDifficulty}
                onChange={(e) => setProjDifficulty(e.target.value)}
                className="rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm text-slate-700"
              >
                <option value="">All Difficulty Levels</option>
                <option value="beginner">Beginner</option>
                <option value="intermediate">Intermediate</option>
                <option value="advanced">Advanced</option>
              </select>

              <select
                aria-label="Filter projects by status"
                value={projStatus}
                onChange={(e) => setProjStatus(e.target.value)}
                className="rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm text-slate-700"
              >
                <option value="">All Tracking Statuses</option>
                <option value="planned">Planned</option>
                <option value="in_progress">In Progress</option>
                <option value="completed">Completed</option>
              </select>
            </section>

            {projectsLoading ? (
              <div className="py-16 flex items-center justify-center gap-2 text-sm text-slate-500">
                <Loader2 className="h-5 w-5 animate-spin text-indigo-600" />
                <span>Loading portfolio projects...</span>
              </div>
            ) : projects.length === 0 && !projectsError ? (
              <div className="rounded-2xl border border-dashed border-slate-300 bg-white p-10 text-center text-sm text-slate-500">
                No projects match the selected filters.
              </div>
            ) : projects.length > 0 ? (
              <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
                {projects.map((proj) => {
                  const statusValue: ProjectStatus = proj.status ?? 'planned';
                  const statusMeta = PROJECT_STATUS_META[statusValue];
                  const isBusy = updatingProjectId === proj.id;
                  const isEditing = editingProject?.id === proj.id;

                  return (
                    <article
                      key={proj.id}
                      className="rounded-2xl border border-slate-200 bg-white p-5 sm:p-6 shadow-xs flex flex-col justify-between gap-4"
                    >
                      <div className="space-y-3">
                        <div className="flex flex-wrap items-start justify-between gap-2">
                          <div className="flex flex-wrap items-center gap-1.5 text-[11px] font-medium">
                            <span
                              className={`rounded-full border px-2.5 py-0.5 capitalize ${
                                DIFFICULTY_STYLES[proj.difficulty] ??
                                'bg-slate-100 text-slate-700 border-slate-200'
                              }`}
                            >
                              {proj.difficulty}
                            </span>
                            {proj.category && (
                              <span className="rounded-md bg-slate-100 px-2 py-0.5 text-slate-700">
                                {formatCategory(proj.category)}
                              </span>
                            )}
                            {proj.career_name && (
                              <span className="rounded-md bg-indigo-50 px-2 py-0.5 text-indigo-700">
                                {proj.career_name}
                              </span>
                            )}
                          </div>

                          <div className="flex items-center gap-1.5">
                            {isBusy && (
                              <Loader2 className="h-3.5 w-3.5 animate-spin text-indigo-600" />
                            )}
                            <select
                              aria-label={`Status for ${proj.title}`}
                              value={statusValue}
                              disabled={isBusy}
                              onChange={(e) =>
                                void handleUpdateProject(
                                  proj,
                                  e.target.value as ProjectStatus,
                                )
                              }
                              className={`rounded-lg border px-2.5 py-1 text-xs font-semibold cursor-pointer ${statusMeta.badgeClass}`}
                            >
                              <option value="planned">Planned</option>
                              <option value="in_progress">In Progress</option>
                              <option value="completed">Completed</option>
                            </select>
                          </div>
                        </div>

                        <div>
                          <h3 className="text-base sm:text-lg font-semibold text-slate-900">
                            {proj.title}
                          </h3>
                          <p className="mt-1 text-sm text-slate-600 leading-relaxed">
                            {proj.description}
                          </p>
                        </div>

                        {proj.technology_stack.length > 0 && (
                          <div className="flex flex-wrap gap-1.5">
                            {proj.technology_stack.map((tech) => (
                              <span
                                key={tech}
                                className="rounded-md bg-slate-100 border border-slate-200 px-2 py-0.5 text-[11px] font-mono text-slate-700"
                              >
                                {tech}
                              </span>
                            ))}
                          </div>
                        )}

                        {proj.required_skills.length > 0 && (
                          <div>
                            <p className="text-xs font-semibold text-slate-700 mb-1.5">
                              Required Skills
                            </p>
                            <div className="flex flex-wrap gap-1.5">
                              {proj.required_skills.map((sk) => (
                                <span
                                  key={sk.skill_id}
                                  className={`rounded-full border px-2.5 py-0.5 text-[11px] font-medium ${
                                    sk.is_met
                                      ? 'bg-emerald-50 border-emerald-200 text-emerald-700'
                                      : 'bg-amber-50 border-amber-200 text-amber-800'
                                  }`}
                                >
                                  {sk.is_met ? '✓ ' : ''}
                                  {sk.skill_name}
                                </span>
                              ))}
                            </div>
                          </div>
                        )}

                        {proj.expected_outcome && (
                          <p className="text-xs text-slate-600">
                            <strong className="text-slate-800">Expected Outcome: </strong>
                            {proj.expected_outcome}
                          </p>
                        )}

                        {proj.learning_objectives.length > 0 && (
                          <ul className="text-xs text-slate-600 space-y-1">
                            {proj.learning_objectives.map((obj) => (
                              <li key={obj} className="flex items-start gap-1.5">
                                <span className="mt-1.5 h-1.5 w-1.5 rounded-full bg-indigo-500 shrink-0" />
                                <span>{obj}</span>
                              </li>
                            ))}
                          </ul>
                        )}
                      </div>

                      <div className="pt-3 border-t border-slate-100 space-y-3">
                        <div className="flex items-center justify-between gap-2 text-xs">
                          {proj.repo_url ? (
                            <a
                              href={proj.repo_url}
                              target="_blank"
                              rel="noopener noreferrer"
                              className="inline-flex items-center gap-1 text-indigo-600 hover:text-indigo-700 font-medium truncate"
                            >
                              <span>{proj.repo_url}</span>
                              <ExternalLink className="h-3 w-3 shrink-0" />
                            </a>
                          ) : (
                            <span className="text-slate-400">No GitHub repo linked yet</span>
                          )}

                          <button
                            type="button"
                            onClick={() =>
                              setEditingProject(
                                isEditing
                                  ? null
                                  : {
                                      id: proj.id,
                                      repo_url: proj.repo_url ?? '',
                                      notes: proj.notes ?? '',
                                    },
                              )
                            }
                            className="shrink-0 rounded-lg border border-slate-200 px-2.5 py-1 font-medium text-slate-700 hover:bg-slate-50 cursor-pointer"
                          >
                            {isEditing ? 'Cancel' : 'Edit Repo & Notes'}
                          </button>
                        </div>

                        {isEditing && editingProject && (
                          <div className="rounded-xl border border-slate-200 bg-slate-50 p-3 space-y-2.5">
                            <div>
                              <label
                                htmlFor={`proj-repo-url-${proj.id}`}
                                className="block text-[11px] font-medium text-slate-600"
                              >
                                Repository URL
                              </label>
                              <input
                                id={`proj-repo-url-${proj.id}`}
                                type="url"
                                value={editingProject.repo_url}
                                onChange={(e) =>
                                  setEditingProject({
                                    ...editingProject,
                                    repo_url: e.target.value,
                                  })
                                }
                                placeholder="https://github.com/username/project"
                                className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-2.5 py-1.5 text-xs"
                              />
                            </div>
                            <div>
                              <label
                                htmlFor={`proj-notes-${proj.id}`}
                                className="block text-[11px] font-medium text-slate-600"
                              >
                                Notes
                              </label>
                              <input
                                id={`proj-notes-${proj.id}`}
                                type="text"
                                value={editingProject.notes}
                                onChange={(e) =>
                                  setEditingProject({
                                    ...editingProject,
                                    notes: e.target.value,
                                  })
                                }
                                placeholder="Milestones completed or key learnings"
                                className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-2.5 py-1.5 text-xs"
                              />
                            </div>
                            <div className="flex justify-end">
                              <button
                                type="button"
                                disabled={isBusy}
                                onClick={() =>
                                  void handleUpdateProject(
                                    proj,
                                    statusValue,
                                    editingProject.repo_url.trim() || null,
                                    editingProject.notes.trim() || null,
                                  )
                                }
                                className="inline-flex items-center gap-1 rounded-lg bg-indigo-600 px-3 py-1.5 text-xs font-semibold text-white hover:bg-indigo-700 cursor-pointer"
                              >
                                <CheckCircle2 className="h-3.5 w-3.5" />
                                <span>Save Details</span>
                              </button>
                            </div>
                          </div>
                        )}
                      </div>
                    </article>
                  );
                })}
              </div>
            ) : null}
          </div>
        )}
      </div>
    </AppShell>
  );
}
