import { useEffect, useMemo, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import {
  AlertCircle,
  ArrowLeft,
  ArrowRight,
  BookOpen,
  Briefcase,
  Check,
  CheckCircle2,
  ClipboardCheck,
  Clock,
  Compass,
  GraduationCap,
  Loader2,
  LogOut,
  Search,
  Sparkles,
} from 'lucide-react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { ApiError } from '../api/client';
import { assessmentApi, catalogApi, profileApi } from '../api/phase2';
import { useAuth } from '../context/AuthContext';
import type {
  Assessment,
  AssessmentOptionItem,
  AssessmentOptionsJson,
  AssessmentQuestion,
  AssessmentResponseValue,
  AssessmentResult,
  CareerPath,
  LearningStyle,
  ProgrammingExperience,
} from '../types/api';

type WizardStep = 1 | 2 | 3 | 4;

interface NormalizedOption {
  value: string;
  label: string;
  description?: string;
}

const BRANCH_PRESETS = [
  'Computer Science & Engineering (CSE)',
  'Information Technology (IT)',
  'Electronics & Communication (ECE)',
  'AI & Machine Learning',
  'Data Science',
];

const EXPERIENCE_OPTIONS: Array<{
  value: ProgrammingExperience;
  label: string;
  hint: string;
}> = [
  { value: 'none', label: 'No prior coding', hint: 'Starting completely from scratch' },
  { value: 'beginner', label: 'Beginner', hint: 'Know basic syntax, loops, or functions' },
  { value: 'intermediate', label: 'Intermediate', hint: 'Built small projects or solved basic DSA' },
  { value: 'advanced', label: 'Advanced', hint: 'Comfortable with full projects & DSA' },
];

const LEARNING_STYLES: Array<{
  value: LearningStyle;
  label: string;
  hint: string;
}> = [
  { value: 'hands_on', label: 'Hands-on Projects', hint: 'Learn best by building code' },
  { value: 'visual', label: 'Visual & Video', hint: 'Diagrams, walkthroughs, video guides' },
  { value: 'reading', label: 'Docs & Articles', hint: 'Structured written guides & docs' },
  { value: 'mixed', label: 'Balanced Mix', hint: 'Combine docs, videos, and practice' },
];

const DEFAULT_RATING_LABELS: Record<number, string> = {
  0: 'Not familiar yet',
  1: 'Basic awareness',
  2: 'Beginner',
  3: 'Intermediate',
  4: 'Proficient',
  5: 'Job-ready',
};

function normalizeChoiceOptions(optionsJson: AssessmentOptionsJson): NormalizedOption[] {
  let rawList: Array<AssessmentOptionItem | string> = [];

  if (Array.isArray(optionsJson)) {
    rawList = optionsJson;
  } else if (optionsJson && typeof optionsJson === 'object') {
    if (Array.isArray(optionsJson.options)) {
      rawList = optionsJson.options;
    } else if (Array.isArray(optionsJson.choices)) {
      rawList = optionsJson.choices;
    }
  }

  return rawList.map((item, idx) => {
    if (typeof item === 'string') {
      return { value: item, label: item };
    }
    const rawVal = item.id ?? item.value ?? item.label ?? String(idx);
    return {
      value: String(rawVal),
      label: item.label ?? String(rawVal),
      description: item.description,
    };
  });
}

function normalizeRatingScale(optionsJson: AssessmentOptionsJson): Array<{ value: number; label: string }> {
  let min = 0;
  let max = 5;
  let labelsMap: Record<number, string> = { ...DEFAULT_RATING_LABELS };

  if (optionsJson && !Array.isArray(optionsJson) && typeof optionsJson === 'object') {
    if (typeof optionsJson.min === 'number') min = optionsJson.min;
    if (typeof optionsJson.max === 'number') max = optionsJson.max;
    if (Array.isArray(optionsJson.labels)) {
      optionsJson.labels.forEach((lbl, idx) => {
        labelsMap[min + idx] = lbl;
      });
    } else if (optionsJson.labels && typeof optionsJson.labels === 'object') {
      Object.entries(optionsJson.labels).forEach(([k, v]) => {
        const num = Number(k);
        if (!Number.isNaN(num) && typeof v === 'string') {
          labelsMap[num] = v;
        }
      });
    }
  }

  const scale: Array<{ value: number; label: string }> = [];
  for (let v = min; v <= max; v += 1) {
    scale.push({ value: v, label: labelsMap[v] ?? `Level ${v}` });
  }
  return scale;
}

function isQuestionAnswered(
  question: AssessmentQuestion,
  answer: AssessmentResponseValue | undefined,
): boolean {
  if (!answer) return false;
  if (question.question_type === 'mcq' && 'selected' in answer && typeof answer.selected === 'string') {
    return answer.selected.length > 0;
  }
  if (
    question.question_type === 'multi_select' &&
    'selected' in answer &&
    Array.isArray(answer.selected)
  ) {
    return answer.selected.length > 0;
  }
  if (question.question_type === 'self_rating' && 'rating' in answer) {
    return typeof answer.rating === 'number';
  }
  return false;
}

function formatStatusLabel(status: string): { text: string; className: string } {
  if (status === 'verified_quiz') {
    return {
      text: 'Verified by Quiz',
      className: 'bg-emerald-50 text-emerald-700 border-emerald-200',
    };
  }
  if (status === 'self_reported') {
    return {
      text: 'Self-Reported',
      className: 'bg-sky-50 text-sky-700 border-sky-200',
    };
  }
  return {
    text: 'Not Assessed',
    className: 'bg-slate-100 text-slate-600 border-slate-200',
  };
}

export function OnboardingPage() {
  const { user, profile, setProfile, logout } = useAuth();
  const navigate = useNavigate();

  const [step, setStep] = useState<WizardStep>(1);
  const [error, setError] = useState<string | null>(null);
  const [saving, setSaving] = useState(false);

  // Step 1: Academic details
  const [college, setCollege] = useState(profile?.college ?? '');
  const [degree, setDegree] = useState(profile?.degree ?? 'B.Tech');
  const [branch, setBranch] = useState(profile?.branch ?? 'Computer Science & Engineering (CSE)');
  const [academicYear, setAcademicYear] = useState<number>(profile?.academic_year ?? 1);
  const [currentSemester, setCurrentSemester] = useState<number>(profile?.current_semester ?? 1);
  const [availableHours, setAvailableHours] = useState<number>(
    profile?.available_hours_per_week ?? 10,
  );
  const [experience, setExperience] = useState<ProgrammingExperience>(
    profile?.programming_experience ?? 'beginner',
  );
  const [learningStyle, setLearningStyle] = useState<LearningStyle>(
    profile?.preferred_learning_style ?? 'mixed',
  );
  const [careerObjectives, setCareerObjectives] = useState(profile?.career_objectives ?? '');

  // Step 2: Career goal explorer
  const [careers, setCareers] = useState<CareerPath[]>([]);
  const [careersLoading, setCareersLoading] = useState(false);
  const [careerSearch, setCareerSearch] = useState('');
  const [selectedCareerId, setSelectedCareerId] = useState<string>(
    profile?.target_career_id ?? '',
  );
  const [careerDetailsMap, setCareerDetailsMap] = useState<Record<string, CareerPath>>({});

  // Step 3: Diagnostic assessment
  const [assessment, setAssessment] = useState<Assessment | null>(null);
  const [assessmentLoading, setAssessmentLoading] = useState(false);
  const [currentQuestionIdx, setCurrentQuestionIdx] = useState(0);
  const [answers, setAnswers] = useState<Record<string, AssessmentResponseValue>>({});
  const [assessmentResult, setAssessmentResult] = useState<AssessmentResult | null>(null);

  // Sync profile fields if profile finishes loading after mount
  useEffect(() => {
    if (!profile) return;
    setCollege(profile.college ?? '');
    setDegree(profile.degree || 'B.Tech');
    setBranch(profile.branch ?? 'Computer Science & Engineering (CSE)');
    setAcademicYear(profile.academic_year || 1);
    setCurrentSemester(profile.current_semester || 1);
    setAvailableHours(profile.available_hours_per_week || 10);
    setExperience(profile.programming_experience || 'beginner');
    setLearningStyle(profile.preferred_learning_style || 'mixed');
    setCareerObjectives(profile.career_objectives ?? '');
    if (profile.target_career_id) {
      setSelectedCareerId(profile.target_career_id);
    }
  }, [profile]);

  // Load careers when entering Step 2
  useEffect(() => {
    if (step !== 2 || careers.length > 0) return;
    setCareersLoading(true);
    setError(null);
    catalogApi
      .listCareers()
      .then((list) => {
        setCareers(list);
        if (!selectedCareerId && list.length > 0) {
          setSelectedCareerId(list[0].id);
        }
      })
      .catch((err) => {
        setError(err instanceof ApiError ? err.message : 'Unable to load career paths.');
      })
      .finally(() => {
        setCareersLoading(false);
      });
  }, [step, careers.length, selectedCareerId]);

  // Fetch career details if required_skills not included in list response
  useEffect(() => {
    if (step !== 2 || !selectedCareerId) return;
    const listMatch = careers.find((c) => c.id === selectedCareerId);
    if (listMatch?.required_skills && listMatch.required_skills.length > 0) return;
    if (careerDetailsMap[selectedCareerId]) return;

    catalogApi
      .getCareer(selectedCareerId)
      .then((detail) => {
        setCareerDetailsMap((prev) => ({ ...prev, [selectedCareerId]: detail }));
      })
      .catch(() => {
        // Non-blocking: card still shows description and typical roles
      });
  }, [step, selectedCareerId, careers, careerDetailsMap]);

  // Load assessment when entering Step 3
  useEffect(() => {
    if (step !== 3 || assessment) return;
    setAssessmentLoading(true);
    setError(null);
    assessmentApi
      .getOnboarding()
      .then((data) => {
        const sortedQuestions = [...data.questions].sort((a, b) => a.order_index - b.order_index);
        setAssessment({ ...data, questions: sortedQuestions });
        setCurrentQuestionIdx(0);
      })
      .catch((err) => {
        setError(err instanceof ApiError ? err.message : 'Unable to load diagnostic assessment.');
      })
      .finally(() => {
        setAssessmentLoading(false);
      });
  }, [step, assessment]);

  const filteredCareers = useMemo(() => {
    const q = careerSearch.trim().toLowerCase();
    if (!q) return careers;
    return careers.filter(
      (c) =>
        c.name.toLowerCase().includes(q) ||
        c.description.toLowerCase().includes(q) ||
        c.typical_roles.some((r) => r.toLowerCase().includes(q)),
    );
  }, [careers, careerSearch]);

  const activeCareerDetail = useMemo(() => {
    if (!selectedCareerId) return null;
    return (
      careerDetailsMap[selectedCareerId] ??
      careers.find((c) => c.id === selectedCareerId) ??
      null
    );
  }, [careerDetailsMap, careers, selectedCareerId]);

  const handleYearChange = (year: number) => {
    setAcademicYear(year);
    const minSem = (year - 1) * 2 + 1;
    const maxSem = year * 2;
    if (currentSemester < minSem || currentSemester > maxSem) {
      setCurrentSemester(minSem);
    }
  };

  const handleStep1Next = () => {
    setError(null);
    if (!college.trim()) {
      setError('Please enter your college or university name.');
      return;
    }
    if (!branch.trim()) {
      setError('Please enter your branch or specialization.');
      return;
    }
    setStep(2);
  };

  const handleSaveProfileAndGoToAssessment = async () => {
    setError(null);
    if (!selectedCareerId) {
      setError('Please select a target career goal to continue.');
      return;
    }

    setSaving(true);
    try {
      const updated = await profileApi.updateMe({
        college: college.trim(),
        degree: degree.trim() || 'B.Tech',
        branch: branch.trim(),
        academic_year: academicYear,
        current_semester: currentSemester,
        target_career_id: selectedCareerId,
        programming_experience: experience,
        available_hours_per_week: availableHours,
        preferred_learning_style: learningStyle,
        career_objectives: careerObjectives.trim() || null,
        onboarding_completed: profile?.onboarding_completed ?? false,
      });
      setProfile(updated);
      setStep(3);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Unable to save your profile.');
    } finally {
      setSaving(false);
    }
  };

  const handleAnswerMcq = (questionId: string, optionValue: string) => {
    setAnswers((prev) => ({
      ...prev,
      [questionId]: { selected: optionValue },
    }));
  };

  const handleToggleMultiSelect = (questionId: string, optionValue: string) => {
    setAnswers((prev) => {
      const current = prev[questionId];
      const existing =
        current && 'selected' in current && Array.isArray(current.selected)
          ? current.selected
          : [];
      const next = existing.includes(optionValue)
        ? existing.filter((v) => v !== optionValue)
        : [...existing, optionValue];
      return {
        ...prev,
        [questionId]: { selected: next },
      };
    });
  };

  const handleSetRating = (questionId: string, rating: number) => {
    setAnswers((prev) => ({
      ...prev,
      [questionId]: { rating },
    }));
  };

  const handleSubmitAssessment = async () => {
    if (!assessment) return;
    setError(null);

    const unansweredIndex = assessment.questions.findIndex(
      (q) => !isQuestionAnswered(q, answers[q.id]),
    );
    if (unansweredIndex !== -1) {
      setCurrentQuestionIdx(unansweredIndex);
      setError(
        `Please answer question ${unansweredIndex + 1} before submitting your diagnostic assessment.`,
      );
      return;
    }

    setSaving(true);
    try {
      const result = await assessmentApi.submit(assessment.id, {
        responses: assessment.questions.map((q) => ({
          question_id: q.id,
          response_json: answers[q.id],
        })),
      });

      // Ensure onboarding_completed is persisted and reflected in AuthContext
      const updatedProfile = await profileApi.updateMe({
        onboarding_completed: true,
      });
      setProfile(updatedProfile);
      setAssessmentResult(result);
      setStep(4);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Unable to submit assessment.');
    } finally {
      setSaving(false);
    }
  };

  const handleSkipBeginnerAssessment = async () => {
    setError(null);
    setSaving(true);
    try {
      const updatedProfile = await profileApi.updateMe({
        onboarding_completed: true,
      });
      setProfile(updatedProfile);
      navigate('/dashboard', { replace: true });
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Unable to complete onboarding.');
    } finally {
      setSaving(false);
    }
  };

  const handleLogout = async () => {
    await logout();
    navigate('/auth', { replace: true });
  };

  const currentQuestion = assessment?.questions[currentQuestionIdx] ?? null;
  const answeredCount = assessment
    ? assessment.questions.filter((q) => isQuestionAnswered(q, answers[q.id])).length
    : 0;

  return (
    <div className="min-h-screen bg-slate-50 flex flex-col">
      {/* Top header */}
      <header className="bg-white border-b border-slate-200 sticky top-0 z-30">
        <div className="max-w-5xl mx-auto px-4 sm:px-6 h-16 flex items-center justify-between gap-4">
          <div className="flex items-center gap-2.5">
            <span className="flex h-9 w-9 items-center justify-center rounded-lg bg-indigo-600 text-white">
              <Compass className="h-5 w-5" />
            </span>
            <div>
              <span className="block text-sm font-semibold text-slate-900">PathPilot Onboarding</span>
              <span className="block text-xs text-slate-500">
                Signed in as {user?.name ?? user?.email}
              </span>
            </div>
          </div>

          <div className="flex items-center gap-3">
            {profile?.onboarding_completed && (
              <Link
                to="/dashboard"
                className="text-xs sm:text-sm font-medium text-indigo-600 hover:text-indigo-700"
              >
                Back to Dashboard
              </Link>
            )}
            <button
              type="button"
              onClick={() => void handleLogout()}
              className="inline-flex items-center gap-1.5 rounded-lg border border-slate-200 bg-white px-3 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-50 cursor-pointer"
            >
              <LogOut className="h-3.5 w-3.5" />
              <span>Logout</span>
            </button>
          </div>
        </div>
      </header>

      <main className="flex-1 max-w-5xl w-full mx-auto px-4 sm:px-6 py-8">
        {/* Stepper */}
        <div className="mb-8">
          <div className="grid grid-cols-3 gap-3 sm:gap-4">
            {[
              { num: 1, label: 'Academic Details', icon: GraduationCap },
              { num: 2, label: 'Career Goal', icon: Briefcase },
              { num: 3, label: 'Skill Assessment', icon: ClipboardCheck },
            ].map((item) => {
              const Icon = item.icon;
              const isCompleted = step > item.num;
              const isCurrent = step === item.num;
              return (
                <div
                  key={item.num}
                  className={`rounded-xl border px-3.5 py-3 flex items-center gap-3 transition-colors ${
                    isCurrent
                      ? 'border-indigo-600 bg-indigo-50/70'
                      : isCompleted
                        ? 'border-emerald-200 bg-emerald-50/60'
                        : 'border-slate-200 bg-white'
                  }`}
                >
                  <span
                    className={`flex h-8 w-8 shrink-0 items-center justify-center rounded-lg text-xs font-semibold ${
                      isCurrent
                        ? 'bg-indigo-600 text-white'
                        : isCompleted
                          ? 'bg-emerald-600 text-white'
                          : 'bg-slate-100 text-slate-500'
                    }`}
                  >
                    {isCompleted ? <Check className="h-4 w-4" /> : <Icon className="h-4 w-4" />}
                  </span>
                  <div className="min-w-0">
                    <p className="text-[11px] font-medium text-slate-500">Step {item.num}</p>
                    <p className="text-xs sm:text-sm font-semibold text-slate-900 truncate">
                      {item.label}
                    </p>
                  </div>
                </div>
              );
            })}
          </div>
        </div>

        {error && (
          <div className="mb-6 flex items-start gap-2.5 rounded-xl border border-rose-200 bg-rose-50 p-4 text-sm text-rose-800">
            <AlertCircle className="h-4 w-4 mt-0.5 shrink-0 text-rose-600" />
            <span>{error}</span>
          </div>
        )}

        {/* STEP 1: ACADEMIC DETAILS */}
        {step === 1 && (
          <section className="rounded-2xl border border-slate-200 bg-white p-6 sm:p-8 shadow-xs space-y-6">
            <div>
              <h1 className="text-xl sm:text-2xl font-bold text-slate-900">
                Tell us about your academic stage
              </h1>
              <p className="mt-1 text-sm text-slate-600">
                PathPilot tailors your 8-semester roadmap and weekly study budget based on your current year, experience, and free time.
              </p>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-5">
              <div>
                <label htmlFor="college" className="block text-sm font-medium text-slate-700">
                  College / University
                </label>
                <input
                  id="college"
                  type="text"
                  value={college}
                  onChange={(e) => setCollege(e.target.value)}
                  placeholder="e.g., NIT Trichy / ABC Institute of Technology"
                  className="mt-1.5 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm text-slate-900 focus:border-indigo-500 focus:outline-none focus:ring-2 focus:ring-indigo-500/20"
                />
              </div>

              <div>
                <label htmlFor="degree" className="block text-sm font-medium text-slate-700">
                  Degree
                </label>
                <input
                  id="degree"
                  type="text"
                  value={degree}
                  onChange={(e) => setDegree(e.target.value)}
                  placeholder="B.Tech"
                  className="mt-1.5 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm text-slate-900 focus:border-indigo-500 focus:outline-none focus:ring-2 focus:ring-indigo-500/20"
                />
              </div>
            </div>

            <div>
              <label htmlFor="branch" className="block text-sm font-medium text-slate-700">
                Branch / Specialization
              </label>
              <input
                id="branch"
                type="text"
                value={branch}
                onChange={(e) => setBranch(e.target.value)}
                placeholder="e.g., Computer Science & Engineering"
                className="mt-1.5 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm text-slate-900 focus:border-indigo-500 focus:outline-none focus:ring-2 focus:ring-indigo-500/20"
              />
              <div className="mt-2 flex flex-wrap gap-2">
                {BRANCH_PRESETS.map((preset) => (
                  <button
                    key={preset}
                    type="button"
                    onClick={() => setBranch(preset)}
                    className={`rounded-full px-3 py-1 text-xs font-medium border transition-colors cursor-pointer ${
                      branch === preset
                        ? 'bg-indigo-50 border-indigo-300 text-indigo-700'
                        : 'bg-slate-50 border-slate-200 text-slate-600 hover:bg-slate-100'
                    }`}
                  >
                    {preset}
                  </button>
                ))}
              </div>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-5">
              <div>
                <span id="onboarding-year-label" className="block text-sm font-medium text-slate-700">
                  Academic Year
                </span>
                <div
                  role="group"
                  aria-labelledby="onboarding-year-label"
                  className="mt-1.5 grid grid-cols-4 gap-2"
                >
                  {[1, 2, 3, 4].map((yr) => (
                    <button
                      key={yr}
                      type="button"
                      onClick={() => handleYearChange(yr)}
                      className={`rounded-lg border py-2 text-sm font-semibold transition-colors cursor-pointer ${
                        academicYear === yr
                          ? 'border-indigo-600 bg-indigo-600 text-white'
                          : 'border-slate-200 bg-white text-slate-700 hover:bg-slate-50'
                      }`}
                    >
                      Year {yr}
                    </button>
                  ))}
                </div>
              </div>

              <div>
                <span id="onboarding-semester-label" className="block text-sm font-medium text-slate-700">
                  Current Semester (1–8)
                </span>
                <div
                  role="group"
                  aria-labelledby="onboarding-semester-label"
                  className="mt-1.5 grid grid-cols-4 sm:grid-cols-8 gap-1.5"
                >
                  {[1, 2, 3, 4, 5, 6, 7, 8].map((sem) => (
                    <button
                      key={sem}
                      type="button"
                      onClick={() => setCurrentSemester(sem)}
                      className={`rounded-lg border py-2 text-xs sm:text-sm font-semibold transition-colors cursor-pointer ${
                        currentSemester === sem
                          ? 'border-indigo-600 bg-indigo-50 text-indigo-700'
                          : 'border-slate-200 bg-white text-slate-700 hover:bg-slate-50'
                      }`}
                    >
                      S{sem}
                    </button>
                  ))}
                </div>
              </div>
            </div>

            {/* Available Weekly Hours */}
            <div className="rounded-xl border border-slate-200 bg-slate-50/70 p-4 space-y-3">
              <div className="flex items-center justify-between gap-4">
                <div className="flex items-center gap-2">
                  <Clock className="h-4 w-4 text-indigo-600" />
                  <label htmlFor="weekly-hours" className="text-sm font-medium text-slate-800">
                    Self-study hours available per week
                  </label>
                </div>
                <span className="rounded-lg bg-white border border-slate-200 px-3 py-1 text-sm font-semibold text-indigo-700 tabular-nums">
                  {availableHours} hrs/week
                </span>
              </div>
              <input
                id="weekly-hours"
                type="range"
                min={2}
                max={40}
                step={1}
                value={Math.min(40, Math.max(2, availableHours))}
                onChange={(e) => setAvailableHours(Number(e.target.value))}
                className="w-full accent-indigo-600 cursor-pointer"
              />
              <div className="flex justify-between text-[11px] text-slate-500">
                <span>2 hrs (Exam crunch)</span>
                <span>10–14 hrs (Ideal college pace)</span>
                <span>40 hrs (Semester break)</span>
              </div>
            </div>

            {/* Programming Experience */}
            <div>
              <label className="block text-sm font-medium text-slate-700">
                Current Programming Experience
              </label>
              <div className="mt-2 grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
                {EXPERIENCE_OPTIONS.map((opt) => (
                  <button
                    key={opt.value}
                    type="button"
                    onClick={() => setExperience(opt.value)}
                    className={`rounded-xl border p-3.5 text-left transition-colors cursor-pointer ${
                      experience === opt.value
                        ? 'border-indigo-600 bg-indigo-50/70'
                        : 'border-slate-200 bg-white hover:bg-slate-50'
                    }`}
                  >
                    <p className="text-sm font-semibold text-slate-900">{opt.label}</p>
                    <p className="mt-0.5 text-xs text-slate-500">{opt.hint}</p>
                  </button>
                ))}
              </div>
            </div>

            {/* Preferred Learning Style */}
            <div>
              <label className="block text-sm font-medium text-slate-700">
                Preferred Learning Style
              </label>
              <div className="mt-2 grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
                {LEARNING_STYLES.map((opt) => (
                  <button
                    key={opt.value}
                    type="button"
                    onClick={() => setLearningStyle(opt.value)}
                    className={`rounded-xl border p-3.5 text-left transition-colors cursor-pointer ${
                      learningStyle === opt.value
                        ? 'border-indigo-600 bg-indigo-50/70'
                        : 'border-slate-200 bg-white hover:bg-slate-50'
                    }`}
                  >
                    <p className="text-sm font-semibold text-slate-900">{opt.label}</p>
                    <p className="mt-0.5 text-xs text-slate-500">{opt.hint}</p>
                  </button>
                ))}
              </div>
            </div>

            <div>
              <label htmlFor="objectives" className="block text-sm font-medium text-slate-700">
                Career Objectives <span className="text-slate-400 font-normal">(optional)</span>
              </label>
              <textarea
                id="objectives"
                rows={2}
                value={careerObjectives}
                onChange={(e) => setCareerObjectives(e.target.value)}
                placeholder="e.g., Land a 3rd-year summer software internship and strengthen DSA fundamentals."
                className="mt-1.5 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm text-slate-900 placeholder:text-slate-400 focus:border-indigo-500 focus:outline-none focus:ring-2 focus:ring-indigo-500/20"
              />
            </div>

            <div className="pt-2 flex justify-end">
              <button
                type="button"
                onClick={handleStep1Next}
                className="inline-flex items-center gap-2 rounded-xl bg-indigo-600 px-5 py-2.5 text-sm font-semibold text-white hover:bg-indigo-700 transition-colors cursor-pointer"
              >
                <span>Continue to Career Goals</span>
                <ArrowRight className="h-4 w-4" />
              </button>
            </div>
          </section>
        )}

        {/* STEP 2: CAREER GOAL EXPLORER */}
        {step === 2 && (
          <section className="space-y-6">
            <div className="rounded-2xl border border-slate-200 bg-white p-6 sm:p-8 shadow-xs space-y-5">
              <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
                <div>
                  <h1 className="text-xl sm:text-2xl font-bold text-slate-900">
                    Explore & pick your target career goal
                  </h1>
                  <p className="mt-1 text-sm text-slate-600">
                    Click any career track to inspect its typical roles and required skills. You can always switch later.
                  </p>
                </div>
                <div className="relative w-full sm:w-64">
                  <Search className="pointer-events-none absolute left-3 top-2.5 h-4 w-4 text-slate-400" />
                  <input
                    type="text"
                    aria-label="Search career roles or tracks"
                    value={careerSearch}
                    onChange={(e) => setCareerSearch(e.target.value)}
                    placeholder="Search roles or tracks..."
                    className="w-full rounded-lg border border-slate-300 pl-9 pr-3 py-2 text-sm focus:border-indigo-500 focus:outline-none focus:ring-2 focus:ring-indigo-500/20"
                  />
                </div>
              </div>

              {careersLoading ? (
                <div className="py-12 flex items-center justify-center gap-2 text-sm text-slate-500">
                  <Loader2 className="h-5 w-5 animate-spin text-indigo-600" />
                  <span>Loading career tracks...</span>
                </div>
              ) : (
                <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
                  {/* Career list */}
                  <div className="lg:col-span-7 grid grid-cols-1 sm:grid-cols-2 gap-3 content-start">
                    {filteredCareers.map((career) => {
                      const isSelected = career.id === selectedCareerId;
                      return (
                        <button
                          key={career.id}
                          type="button"
                          onClick={() => setSelectedCareerId(career.id)}
                          className={`rounded-xl border p-4 text-left transition-all cursor-pointer flex flex-col justify-between ${
                            isSelected
                              ? 'border-indigo-600 bg-indigo-50/70 ring-1 ring-indigo-600/20'
                              : 'border-slate-200 bg-white hover:border-slate-300 hover:bg-slate-50/50'
                          }`}
                        >
                          <div>
                            <div className="flex items-start justify-between gap-2">
                              <h3 className="text-sm font-semibold text-slate-900">{career.name}</h3>
                              {isSelected && (
                                <span className="flex h-5 w-5 shrink-0 items-center justify-center rounded-full bg-indigo-600 text-white">
                                  <Check className="h-3 w-3" />
                                </span>
                              )}
                            </div>
                            <p className="mt-1.5 text-xs text-slate-600 line-clamp-3">
                              {career.description}
                            </p>
                          </div>

                          {career.typical_roles.length > 0 && (
                            <div className="mt-3 flex flex-wrap gap-1.5">
                              {career.typical_roles.slice(0, 2).map((role) => (
                                <span
                                  key={role}
                                  className="rounded-md bg-slate-100 px-2 py-0.5 text-[11px] font-medium text-slate-600"
                                >
                                  {role}
                                </span>
                              ))}
                            </div>
                          )}
                        </button>
                      );
                    })}
                    {filteredCareers.length === 0 && (
                      <p className="col-span-full py-8 text-center text-sm text-slate-500">
                        No career paths matched “{careerSearch}”.
                      </p>
                    )}
                  </div>

                  {/* Career Explorer Detail Panel */}
                  <div className="lg:col-span-5">
                    {activeCareerDetail ? (
                      <div className="rounded-xl border border-slate-200 bg-slate-50/80 p-5 sticky top-24 space-y-4">
                        <div className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-indigo-600">
                          <BookOpen className="h-3.5 w-3.5" />
                          <span>Career Explorer</span>
                        </div>
                        <div>
                          <h2 className="text-lg font-bold text-slate-900">
                            {activeCareerDetail.name}
                          </h2>
                          <p className="mt-1.5 text-sm text-slate-600 leading-relaxed">
                            {activeCareerDetail.description}
                          </p>
                        </div>

                        {activeCareerDetail.typical_roles.length > 0 && (
                          <div>
                            <p className="text-xs font-semibold text-slate-700">Typical Roles</p>
                            <div className="mt-1.5 flex flex-wrap gap-1.5">
                              {activeCareerDetail.typical_roles.map((role) => (
                                <span
                                  key={role}
                                  className="rounded-full bg-white border border-slate-200 px-2.5 py-0.5 text-xs text-slate-700"
                                >
                                  {role}
                                </span>
                              ))}
                            </div>
                          </div>
                        )}

                        {activeCareerDetail.required_skills &&
                          activeCareerDetail.required_skills.length > 0 && (
                            <div>
                              <p className="text-xs font-semibold text-slate-700">
                                Key Skills Mapped ({activeCareerDetail.required_skills.length})
                              </p>
                              <div className="mt-2 space-y-1.5 max-h-52 overflow-y-auto pr-1">
                                {activeCareerDetail.required_skills.map((req) => {
                                  const label =
                                    req.skill?.name ?? req.skill_name ?? req.skill_slug ?? 'Skill';
                                  return (
                                    <div
                                      key={req.skill_id}
                                      className="flex items-center justify-between rounded-lg bg-white border border-slate-200 px-3 py-1.5 text-xs"
                                    >
                                      <span className="font-medium text-slate-800 truncate">
                                        {label}
                                      </span>
                                      <span className="text-slate-500 shrink-0 ml-2 tabular-nums">
                                        Target {req.required_level}%
                                        {req.is_mandatory ? ' · Core' : ''}
                                      </span>
                                    </div>
                                  );
                                })}
                              </div>
                            </div>
                          )}
                      </div>
                    ) : (
                      <div className="rounded-xl border border-dashed border-slate-300 p-8 text-center text-sm text-slate-500">
                        Select a career track on the left to inspect its required skills and roles.
                      </div>
                    )}
                  </div>
                </div>
              )}

              <div className="pt-3 border-t border-slate-200 flex items-center justify-between">
                <button
                  type="button"
                  onClick={() => setStep(1)}
                  className="inline-flex items-center gap-2 rounded-xl border border-slate-200 bg-white px-4 py-2.5 text-sm font-medium text-slate-700 hover:bg-slate-50 cursor-pointer"
                >
                  <ArrowLeft className="h-4 w-4" />
                  <span>Back</span>
                </button>

                <button
                  type="button"
                  disabled={saving || !selectedCareerId}
                  onClick={() => void handleSaveProfileAndGoToAssessment()}
                  className="inline-flex items-center gap-2 rounded-xl bg-indigo-600 px-5 py-2.5 text-sm font-semibold text-white hover:bg-indigo-700 disabled:opacity-60 transition-colors cursor-pointer"
                >
                  {saving && <Loader2 className="h-4 w-4 animate-spin" />}
                  <span>Save & Continue to Assessment</span>
                  <ArrowRight className="h-4 w-4" />
                </button>
              </div>
            </div>
          </section>
        )}

        {/* STEP 3: DIAGNOSTIC SKILL ASSESSMENT */}
        {step === 3 && (
          <section className="rounded-2xl border border-slate-200 bg-white p-6 sm:p-8 shadow-xs space-y-6">
            {experience === 'none' && (
              <div className="rounded-xl border border-emerald-200 bg-emerald-50/70 p-4 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
                <div>
                  <p className="text-sm font-semibold text-emerald-900">
                    Selected: No prior coding experience
                  </p>
                  <p className="mt-0.5 text-xs text-emerald-800">
                    You do not need to take this quiz. Skip straight to your personalized Year 1 beginner roadmap, or take the diagnostic later from Skill Analysis.
                  </p>
                </div>
                <button
                  type="button"
                  onClick={() => void handleSkipBeginnerAssessment()}
                  disabled={saving}
                  className="shrink-0 inline-flex items-center justify-center gap-2 rounded-lg bg-emerald-600 px-4 py-2 text-xs font-semibold text-white hover:bg-emerald-700 disabled:opacity-60 cursor-pointer"
                >
                  {saving ? <Loader2 className="h-3.5 w-3.5 animate-spin" /> : null}
                  <span>Skip Assessment &amp; Start</span>
                </button>
              </div>
            )}
            {assessmentLoading ? (
              <div className="py-16 flex flex-col items-center justify-center gap-3 text-sm text-slate-500">
                <Loader2 className="h-6 w-6 animate-spin text-indigo-600" />
                <span>Loading your diagnostic skill assessment...</span>
              </div>
            ) : assessment && currentQuestion ? (
              <>
                <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 border-b border-slate-200 pb-4">
                  <div>
                    <div className="inline-flex items-center gap-1.5 text-xs font-semibold text-indigo-600">
                      <Sparkles className="h-3.5 w-3.5" />
                      <span>Initial Skill Diagnostic</span>
                    </div>
                    <h1 className="mt-1 text-xl font-bold text-slate-900">{assessment.title}</h1>
                    <p className="mt-0.5 text-sm text-slate-600">{assessment.description}</p>
                  </div>
                  <div className="text-right shrink-0">
                    <p className="text-xs font-medium text-slate-500">Answered</p>
                    <p className="text-lg font-bold text-slate-900 tabular-nums">
                      {answeredCount} / {assessment.questions.length}
                    </p>
                  </div>
                </div>

                {/* Progress bar */}
                <div className="space-y-2">
                  <div className="h-2 w-full rounded-full bg-slate-100 overflow-hidden">
                    <div
                      className="h-full rounded-full bg-indigo-600 transition-all duration-300"
                      style={{
                        width: `${Math.round(
                          ((currentQuestionIdx + 1) / assessment.questions.length) * 100,
                        )}%`,
                      }}
                    />
                  </div>
                  <div className="flex flex-wrap gap-1.5 pt-1">
                    {assessment.questions.map((q, idx) => {
                      const answered = isQuestionAnswered(q, answers[q.id]);
                      const isCurrent = idx === currentQuestionIdx;
                      return (
                        <button
                          key={q.id}
                          type="button"
                          onClick={() => setCurrentQuestionIdx(idx)}
                          className={`h-7 min-w-7 px-2 rounded-md text-xs font-semibold transition-colors cursor-pointer ${
                            isCurrent
                              ? 'bg-indigo-600 text-white'
                              : answered
                                ? 'bg-emerald-50 text-emerald-700 border border-emerald-200'
                                : 'bg-slate-100 text-slate-600 hover:bg-slate-200'
                          }`}
                        >
                          {idx + 1}
                        </button>
                      );
                    })}
                  </div>
                </div>

                {/* Question card */}
                <div className="rounded-xl border border-slate-200 bg-slate-50/50 p-5 sm:p-6 space-y-5">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <div className="flex flex-wrap items-center gap-2">
                      <span className="rounded-full bg-indigo-50 border border-indigo-200 px-2.5 py-0.5 text-xs font-semibold text-indigo-700">
                        {currentQuestion.skill_name}
                      </span>
                      <span className="rounded-full bg-white border border-slate-200 px-2.5 py-0.5 text-xs font-medium text-slate-600 capitalize">
                        {currentQuestion.difficulty}
                      </span>
                      <span className="rounded-full bg-white border border-slate-200 px-2.5 py-0.5 text-xs font-medium text-slate-600">
                        {currentQuestion.question_type === 'mcq'
                          ? 'Single choice'
                          : currentQuestion.question_type === 'multi_select'
                            ? 'Select all that apply'
                            : 'Self rating'}
                      </span>
                    </div>
                    <span className="text-xs font-medium text-slate-500">
                      Question {currentQuestionIdx + 1} of {assessment.questions.length}
                    </span>
                  </div>

                  <h2 className="text-base sm:text-lg font-semibold text-slate-900 leading-snug">
                    {currentQuestion.prompt}
                  </h2>

                  {/* MCQ */}
                  {currentQuestion.question_type === 'mcq' && (
                    <div className="space-y-2.5">
                      {normalizeChoiceOptions(currentQuestion.options_json).map((opt) => {
                        const currentAnswer = answers[currentQuestion.id];
                        const isPicked =
                          currentAnswer &&
                          'selected' in currentAnswer &&
                          currentAnswer.selected === opt.value;
                        return (
                          <button
                            key={opt.value}
                            type="button"
                            onClick={() => handleAnswerMcq(currentQuestion.id, opt.value)}
                            className={`w-full rounded-xl border p-3.5 text-left flex items-start gap-3 transition-colors cursor-pointer ${
                              isPicked
                                ? 'border-indigo-600 bg-indigo-50/80'
                                : 'border-slate-200 bg-white hover:bg-slate-50'
                            }`}
                          >
                            <span
                              className={`mt-0.5 h-4 w-4 rounded-full border flex items-center justify-center shrink-0 ${
                                isPicked ? 'border-indigo-600 bg-indigo-600' : 'border-slate-300'
                              }`}
                            >
                              {isPicked && <span className="h-1.5 w-1.5 rounded-full bg-white" />}
                            </span>
                            <div>
                              <span className="text-sm font-medium text-slate-900">{opt.label}</span>
                              {opt.description && (
                                <p className="text-xs text-slate-500 mt-0.5">{opt.description}</p>
                              )}
                            </div>
                          </button>
                        );
                      })}
                    </div>
                  )}

                  {/* MULTI SELECT */}
                  {currentQuestion.question_type === 'multi_select' && (
                    <div className="space-y-2.5">
                      {normalizeChoiceOptions(currentQuestion.options_json).map((opt) => {
                        const currentAnswer = answers[currentQuestion.id];
                        const selectedList =
                          currentAnswer &&
                          'selected' in currentAnswer &&
                          Array.isArray(currentAnswer.selected)
                            ? currentAnswer.selected
                            : [];
                        const isChecked = selectedList.includes(opt.value);
                        return (
                          <button
                            key={opt.value}
                            type="button"
                            onClick={() => handleToggleMultiSelect(currentQuestion.id, opt.value)}
                            className={`w-full rounded-xl border p-3.5 text-left flex items-start gap-3 transition-colors cursor-pointer ${
                              isChecked
                                ? 'border-indigo-600 bg-indigo-50/80'
                                : 'border-slate-200 bg-white hover:bg-slate-50'
                            }`}
                          >
                            <span
                              className={`mt-0.5 h-4 w-4 rounded-sm border flex items-center justify-center shrink-0 ${
                                isChecked
                                  ? 'border-indigo-600 bg-indigo-600 text-white'
                                  : 'border-slate-300 bg-white'
                              }`}
                            >
                              {isChecked && <Check className="h-3 w-3" />}
                            </span>
                            <div>
                              <span className="text-sm font-medium text-slate-900">{opt.label}</span>
                              {opt.description && (
                                <p className="text-xs text-slate-500 mt-0.5">{opt.description}</p>
                              )}
                            </div>
                          </button>
                        );
                      })}
                    </div>
                  )}

                  {/* SELF RATING */}
                  {currentQuestion.question_type === 'self_rating' && (
                    <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-2.5">
                      {normalizeRatingScale(currentQuestion.options_json).map((item) => {
                        const currentAnswer = answers[currentQuestion.id];
                        const isPicked =
                          currentAnswer &&
                          'rating' in currentAnswer &&
                          currentAnswer.rating === item.value;
                        return (
                          <button
                            key={item.value}
                            type="button"
                            onClick={() => handleSetRating(currentQuestion.id, item.value)}
                            className={`rounded-xl border p-3 text-center transition-colors cursor-pointer ${
                              isPicked
                                ? 'border-indigo-600 bg-indigo-600 text-white'
                                : 'border-slate-200 bg-white text-slate-800 hover:bg-slate-50'
                            }`}
                          >
                            <div className="text-lg font-bold tabular-nums">{item.value}</div>
                            <div
                              className={`mt-1 text-[11px] font-medium ${
                                isPicked ? 'text-indigo-100' : 'text-slate-500'
                              }`}
                            >
                              {item.label}
                            </div>
                          </button>
                        );
                      })}
                    </div>
                  )}
                </div>

                {/* Footer navigation */}
                <div className="flex flex-wrap items-center justify-between gap-3 pt-2">
                  <div className="flex items-center gap-2">
                    <button
                      type="button"
                      onClick={() => setStep(2)}
                      className="rounded-xl border border-slate-200 px-3.5 py-2 text-xs sm:text-sm font-medium text-slate-600 hover:bg-slate-50 cursor-pointer"
                    >
                      Change Goal
                    </button>
                    {currentQuestionIdx > 0 && (
                      <button
                        type="button"
                        onClick={() => setCurrentQuestionIdx((i) => Math.max(0, i - 1))}
                        className="inline-flex items-center gap-1.5 rounded-xl border border-slate-200 bg-white px-4 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50 cursor-pointer"
                      >
                        <ArrowLeft className="h-4 w-4" />
                        <span>Previous</span>
                      </button>
                    )}
                  </div>

                  {currentQuestionIdx < assessment.questions.length - 1 ? (
                    <button
                      type="button"
                      onClick={() =>
                        setCurrentQuestionIdx((i) =>
                          Math.min(assessment.questions.length - 1, i + 1),
                        )
                      }
                      className="inline-flex items-center gap-2 rounded-xl bg-indigo-600 px-5 py-2.5 text-sm font-semibold text-white hover:bg-indigo-700 cursor-pointer"
                    >
                      <span>Next Question</span>
                      <ArrowRight className="h-4 w-4" />
                    </button>
                  ) : (
                    <button
                      type="button"
                      disabled={saving}
                      onClick={() => void handleSubmitAssessment()}
                      className="inline-flex items-center gap-2 rounded-xl bg-emerald-600 px-5 py-2.5 text-sm font-semibold text-white hover:bg-emerald-700 disabled:opacity-60 cursor-pointer"
                    >
                      {saving && <Loader2 className="h-4 w-4 animate-spin" />}
                      <span>{saving ? 'Grading & Saving...' : 'Complete Onboarding Assessment'}</span>
                      <CheckCircle2 className="h-4 w-4" />
                    </button>
                  )}
                </div>
              </>
            ) : (
              <div className="py-12 text-center space-y-4">
                <p className="text-sm text-slate-600">
                  No diagnostic assessment questions were returned by the server.
                </p>
                <button
                  type="button"
                  onClick={() => setStep(2)}
                  className="rounded-xl border border-slate-200 px-4 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50 cursor-pointer"
                >
                  Back to Career Selection
                </button>
              </div>
            )}
          </section>
        )}

        {/* STEP 4: ASSESSMENT RESULT SUMMARY */}
        {step === 4 && assessmentResult && (
          <section className="space-y-6">
            <div className="rounded-2xl border border-emerald-200 bg-white p-6 sm:p-8 shadow-xs">
              <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
                <div>
                  <div className="inline-flex items-center gap-1.5 rounded-full bg-emerald-50 border border-emerald-200 px-3 py-1 text-xs font-semibold text-emerald-700">
                    <CheckCircle2 className="h-3.5 w-3.5" />
                    Onboarding Complete
                  </div>
                  <h1 className="mt-3 text-2xl font-bold text-slate-900">
                    Your Diagnostic Skill Baseline
                  </h1>
                  <p className="mt-1 text-sm text-slate-600">
                    These baseline scores help PathPilot prioritize prerequisite fundamentals before advanced topics.
                  </p>
                </div>

                <div className="rounded-2xl border border-indigo-200 bg-indigo-50/70 px-6 py-4 text-center shrink-0">
                  <p className="text-xs font-semibold uppercase tracking-wider text-indigo-700">
                    Overall Score
                  </p>
                  <p className="mt-1 text-3xl font-bold text-indigo-700 tabular-nums">
                    {Math.round(assessmentResult.score_percent)}%
                  </p>
                </div>
              </div>

              {assessmentResult.skill_results.length > 0 && (
                <div className="mt-8 grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
                  <div className="lg:col-span-6 rounded-xl border border-slate-200 bg-slate-50/50 p-4">
                    <h2 className="text-sm font-semibold text-slate-800 mb-3">
                      Skill Proficiency Breakdown (0–100%)
                    </h2>
                    <div className="h-64 w-full">
                      <ResponsiveContainer width="100%" height="100%">
                        <BarChart
                          data={assessmentResult.skill_results}
                          margin={{ top: 8, right: 12, left: -16, bottom: 24 }}
                        >
                          <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                          <XAxis
                            dataKey="skill_name"
                            tick={{ fontSize: 11, fill: '#475569' }}
                            interval={0}
                            angle={-15}
                            textAnchor="end"
                          />
                          <YAxis domain={[0, 100]} tick={{ fontSize: 11, fill: '#475569' }} />
                          <Tooltip
                            formatter={(val) => [`${val}%`, 'Proficiency']}
                            contentStyle={{
                              borderRadius: '0.75rem',
                              borderColor: '#e2e8f0',
                              fontSize: '12px',
                            }}
                          />
                          <Bar dataKey="proficiency_level" fill="#4f46e5" radius={[6, 6, 0, 0]} />
                        </BarChart>
                      </ResponsiveContainer>
                    </div>
                  </div>

                  <div className="lg:col-span-6 space-y-2.5">
                    {assessmentResult.skill_results.map((sr) => {
                      const badge = formatStatusLabel(sr.assessment_status);
                      return (
                        <div
                          key={sr.skill_id}
                          className="rounded-xl border border-slate-200 bg-white p-3.5"
                        >
                          <div className="flex items-center justify-between gap-2">
                            <span className="text-sm font-semibold text-slate-900">
                              {sr.skill_name}
                            </span>
                            <div className="flex items-center gap-2">
                              <span
                                className={`rounded-full border px-2 py-0.5 text-[11px] font-medium ${badge.className}`}
                              >
                                {badge.text}
                              </span>
                              <span className="text-sm font-bold text-slate-900 tabular-nums">
                                {Math.round(sr.proficiency_level)}%
                              </span>
                            </div>
                          </div>
                          <div className="mt-2 h-1.5 w-full rounded-full bg-slate-100 overflow-hidden">
                            <div
                              className="h-full rounded-full bg-indigo-600"
                              style={{ width: `${Math.min(100, Math.max(0, sr.proficiency_level))}%` }}
                            />
                          </div>
                        </div>
                      );
                    })}
                  </div>
                </div>
              )}

              <div className="mt-8 pt-5 border-t border-slate-200 flex flex-wrap items-center justify-between gap-3">
                <button
                  type="button"
                  onClick={() => {
                    setAssessmentResult(null);
                    setStep(1);
                  }}
                  className="rounded-xl border border-slate-200 px-4 py-2.5 text-sm font-medium text-slate-700 hover:bg-slate-50 cursor-pointer"
                >
                  Edit Profile / Retake
                </button>
                <button
                  type="button"
                  onClick={() => navigate('/dashboard', { replace: true })}
                  className="inline-flex items-center gap-2 rounded-xl bg-indigo-600 px-5 py-2.5 text-sm font-semibold text-white hover:bg-indigo-700 cursor-pointer"
                >
                  <span>Go to Student Dashboard</span>
                  <ArrowRight className="h-4 w-4" />
                </button>
              </div>
            </div>
          </section>
        )}
      </main>
    </div>
  );
}
