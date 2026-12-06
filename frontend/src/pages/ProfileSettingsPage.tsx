import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  AlertCircle,
  CheckCircle2,
  Clock,
  Compass,
  GraduationCap,
  Loader2,
  RefreshCw,
  Save,
} from 'lucide-react';
import { ApiError } from '../api/client';
import { catalogApi, profileApi } from '../api/phase2';
import { roadmapApi } from '../api/phase3';
import { AppShell } from '../components/AppShell';
import { useAuth } from '../context/AuthContext';
import type {
  CareerPath,
  LearningStyle,
  ProgrammingExperience,
} from '../types/api';

export function ProfileSettingsPage() {
  const { user, profile, setProfile } = useAuth();
  const [careers, setCareers] = useState<CareerPath[]>([]);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [regenerating, setRegenerating] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [successMsg, setSuccessMsg] = useState<string | null>(null);

  const [college, setCollege] = useState(profile?.college ?? '');
  const [degree, setDegree] = useState(profile?.degree ?? 'B.Tech');
  const [branch, setBranch] = useState(profile?.branch ?? '');
  const [academicYear, setAcademicYear] = useState(profile?.academic_year ?? 1);
  const [currentSemester, setCurrentSemester] = useState(profile?.current_semester ?? 1);
  const [targetCareerId, setTargetCareerId] = useState(profile?.target_career_id ?? '');
  const [experience, setExperience] = useState<ProgrammingExperience>(
    profile?.programming_experience ?? 'beginner',
  );
  const [weeklyHours, setWeeklyHours] = useState(profile?.available_hours_per_week ?? 10);
  const [learningStyle, setLearningStyle] = useState<LearningStyle>(
    profile?.preferred_learning_style ?? 'mixed',
  );
  const [objectives, setObjectives] = useState(profile?.career_objectives ?? '');

  useEffect(() => {
    Promise.all([catalogApi.listCareers(), profileApi.getMe().catch(() => null)])
      .then(([careerList, latestProfile]) => {
        setCareers(careerList);
        const src = latestProfile ?? profile;
        if (src) {
          setProfile(src);
          setCollege(src.college ?? '');
          setDegree(src.degree || 'B.Tech');
          setBranch(src.branch ?? '');
          setAcademicYear(src.academic_year || 1);
          setCurrentSemester(src.current_semester || 1);
          setTargetCareerId(src.target_career_id ?? careerList[0]?.id ?? '');
          setExperience(src.programming_experience || 'beginner');
          setWeeklyHours(src.available_hours_per_week || 10);
          setLearningStyle(src.preferred_learning_style || 'mixed');
          setObjectives(src.career_objectives ?? '');
        }
      })
      .catch((err) => {
        setError(err instanceof ApiError ? err.message : 'Unable to load profile settings.');
      })
      .finally(() => setLoading(false));
  }, []);

  const handleYearChange = (year: number) => {
    setAcademicYear(year);
    const minSem = (year - 1) * 2 + 1;
    const maxSem = year * 2;
    if (currentSemester < minSem || currentSemester > maxSem) {
      setCurrentSemester(minSem);
    }
  };

  const validSemesters = [(academicYear - 1) * 2 + 1, academicYear * 2];

  const saveProfileOnly = async (): Promise<boolean> => {
    setError(null);
    setSuccessMsg(null);
    const updated = await profileApi.updateMe({
      college: college.trim() || null,
      degree: degree.trim() || 'B.Tech',
      branch: branch.trim() || null,
      academic_year: academicYear,
      current_semester: currentSemester,
      target_career_id: targetCareerId || null,
      programming_experience: experience,
      available_hours_per_week: weeklyHours,
      preferred_learning_style: learningStyle,
      career_objectives: objectives.trim() || null,
    });
    setProfile(updated);
    return true;
  };

  const handleSave = async () => {
    setSaving(true);
    try {
      await saveProfileOnly();
      setSuccessMsg('Profile preferences saved successfully.');
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Unable to save profile.');
    } finally {
      setSaving(false);
    }
  };

  const handleSaveAndRegenerate = async () => {
    setRegenerating(true);
    try {
      await saveProfileOnly();
      await roadmapApi.generate('profile_or_goal_change');
      setSuccessMsg(
        'Profile updated and your 8-semester roadmap has been regenerated for your updated goals.',
      );
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Unable to save and regenerate roadmap.');
    } finally {
      setRegenerating(false);
    }
  };

  return (
    <AppShell
      title="Profile & Career Goal Settings"
      subtitle="Update your academic stage, weekly study hours, or switch your target career path"
    >
      {loading ? (
        <div className="py-20 flex flex-col items-center justify-center gap-3 text-sm text-slate-500">
          <Loader2 className="h-6 w-6 animate-spin text-indigo-600" />
          <span>Loading your profile...</span>
        </div>
      ) : (
        <div className="max-w-4xl space-y-6">
          {error && (
            <div className="flex items-start gap-2.5 rounded-xl border border-rose-200 bg-rose-50 p-4 text-sm text-rose-800">
              <AlertCircle className="h-4 w-4 mt-0.5 shrink-0 text-rose-600" />
              <span>{error}</span>
            </div>
          )}

          {successMsg && (
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 rounded-xl border border-emerald-200 bg-emerald-50 p-4 text-sm text-emerald-800">
              <div className="flex items-start gap-2.5">
                <CheckCircle2 className="h-4 w-4 mt-0.5 shrink-0 text-emerald-600" />
                <span>{successMsg}</span>
              </div>
              <Link
                to="/roadmap"
                className="text-xs font-semibold text-emerald-800 underline shrink-0"
              >
                View Updated Roadmap →
              </Link>
            </div>
          )}

          <section className="rounded-2xl border border-slate-200 bg-white p-6 sm:p-8 shadow-xs space-y-6">
            <div className="flex items-center justify-between border-b border-slate-200 pb-4">
              <div>
                <h2 className="text-lg font-bold text-slate-900">{user?.name}</h2>
                <p className="text-xs text-slate-500">{user?.email}</p>
              </div>
              <Link
                to="/onboarding"
                className="text-xs font-semibold text-indigo-600 hover:text-indigo-700"
              >
                Retake Diagnostic Quiz →
              </Link>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
              <div>
                <label htmlFor="profile-college" className="block text-xs font-medium text-slate-700">
                  College
                </label>
                <input
                  id="profile-college"
                  type="text"
                  value={college}
                  onChange={(e) => setCollege(e.target.value)}
                  className="mt-1.5 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                />
              </div>
              <div>
                <label htmlFor="profile-degree" className="block text-xs font-medium text-slate-700">
                  Degree
                </label>
                <input
                  id="profile-degree"
                  type="text"
                  value={degree}
                  onChange={(e) => setDegree(e.target.value)}
                  className="mt-1.5 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                />
              </div>
              <div>
                <label htmlFor="profile-branch" className="block text-xs font-medium text-slate-700">
                  Branch
                </label>
                <input
                  id="profile-branch"
                  type="text"
                  value={branch}
                  onChange={(e) => setBranch(e.target.value)}
                  className="mt-1.5 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                />
              </div>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
              <div>
                <label
                  htmlFor="profile-academic-year"
                  className="flex items-center gap-1.5 text-xs font-medium text-slate-700"
                >
                  <GraduationCap className="h-3.5 w-3.5 text-indigo-600" />
                  <span>Academic Year (1–4)</span>
                </label>
                <select
                  id="profile-academic-year"
                  value={academicYear}
                  onChange={(e) => handleYearChange(Number(e.target.value))}
                  className="mt-1.5 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm"
                >
                  {[1, 2, 3, 4].map((yr) => (
                    <option key={yr} value={yr}>
                      Year {yr}
                    </option>
                  ))}
                </select>
              </div>

              <div>
                <label
                  htmlFor="profile-current-semester"
                  className="block text-xs font-medium text-slate-700"
                >
                  Current Semester (Year {academicYear})
                </label>
                <select
                  id="profile-current-semester"
                  value={currentSemester}
                  onChange={(e) => setCurrentSemester(Number(e.target.value))}
                  className="mt-1.5 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm"
                >
                  {validSemesters.map((sem) => (
                    <option key={sem} value={sem}>
                      Semester {sem}
                    </option>
                  ))}
                </select>
              </div>

              <div>
                <label
                  htmlFor="profile-weekly-hours"
                  className="flex items-center gap-1.5 text-xs font-medium text-slate-700"
                >
                  <Clock className="h-3.5 w-3.5 text-emerald-600" />
                  <span>Hours / Week (1–80)</span>
                </label>
                <input
                  id="profile-weekly-hours"
                  type="number"
                  min={1}
                  max={80}
                  value={weeklyHours}
                  onChange={(e) => setWeeklyHours(Number(e.target.value))}
                  className="mt-1.5 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm tabular-nums"
                />
              </div>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
              <div>
                <label
                  htmlFor="profile-target-career"
                  className="flex items-center gap-1.5 text-xs font-medium text-slate-700"
                >
                  <Compass className="h-3.5 w-3.5 text-indigo-600" />
                  <span>Target Career Goal</span>
                </label>
                <select
                  id="profile-target-career"
                  value={targetCareerId}
                  onChange={(e) => setTargetCareerId(e.target.value)}
                  className="mt-1.5 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm"
                >
                  <option value="">Select career goal...</option>
                  {careers.map((c) => (
                    <option key={c.id} value={c.id}>
                      {c.name}
                    </option>
                  ))}
                </select>
              </div>

              <div>
                <label
                  htmlFor="profile-experience"
                  className="block text-xs font-medium text-slate-700"
                >
                  Programming Experience
                </label>
                <select
                  id="profile-experience"
                  value={experience}
                  onChange={(e) => setExperience(e.target.value as ProgrammingExperience)}
                  className="mt-1.5 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm"
                >
                  <option value="none">None</option>
                  <option value="beginner">Beginner</option>
                  <option value="intermediate">Intermediate</option>
                  <option value="advanced">Advanced</option>
                </select>
              </div>

              <div>
                <label
                  htmlFor="profile-learning-style"
                  className="block text-xs font-medium text-slate-700"
                >
                  Preferred Learning Style
                </label>
                <select
                  id="profile-learning-style"
                  value={learningStyle}
                  onChange={(e) => setLearningStyle(e.target.value as LearningStyle)}
                  className="mt-1.5 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm"
                >
                  <option value="hands_on">Hands-on</option>
                  <option value="visual">Visual</option>
                  <option value="reading">Reading / Docs</option>
                  <option value="mixed">Mixed</option>
                </select>
              </div>
            </div>

            <div>
              <label
                htmlFor="profile-objectives"
                className="block text-xs font-medium text-slate-700"
              >
                Career Objectives
              </label>
              <textarea
                id="profile-objectives"
                rows={3}
                value={objectives}
                onChange={(e) => setObjectives(e.target.value)}
                className="mt-1.5 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
              />
            </div>

            <div className="pt-2 border-t border-slate-200 flex flex-wrap items-center justify-end gap-3">
              <button
                type="button"
                disabled={saving || regenerating}
                onClick={() => void handleSave()}
                className="inline-flex items-center gap-2 rounded-xl border border-slate-200 bg-white px-4 py-2.5 text-sm font-semibold text-slate-700 hover:bg-slate-50 disabled:opacity-60 cursor-pointer"
              >
                {saving ? <Loader2 className="h-4 w-4 animate-spin" /> : <Save className="h-4 w-4" />}
                <span>Save Profile</span>
              </button>

              <button
                type="button"
                disabled={saving || regenerating}
                onClick={() => void handleSaveAndRegenerate()}
                className="inline-flex items-center gap-2 rounded-xl bg-indigo-600 px-5 py-2.5 text-sm font-semibold text-white hover:bg-indigo-700 disabled:opacity-60 cursor-pointer"
              >
                {regenerating ? (
                  <Loader2 className="h-4 w-4 animate-spin" />
                ) : (
                  <RefreshCw className="h-4 w-4" />
                )}
                <span>Save & Regenerate Roadmap</span>
              </button>
            </div>
          </section>
        </div>
      )}
    </AppShell>
  );
}
