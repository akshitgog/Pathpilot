import type {
  DaySlot,
  SkillAssessmentStatus,
  SkillPriorityBucket,
  TaskExplanation,
  TaskProgressStatus,
} from '../types/api';

export const STATUS_META: Record<
  TaskProgressStatus,
  { label: string; badgeClass: string; dotClass: string }
> = {
  not_started: {
    label: 'Not Started',
    badgeClass: 'bg-slate-100 text-slate-700 border-slate-200',
    dotClass: 'bg-slate-400',
  },
  in_progress: {
    label: 'In Progress',
    badgeClass: 'bg-indigo-50 text-indigo-700 border-indigo-200',
    dotClass: 'bg-indigo-500',
  },
  completed: {
    label: 'Completed',
    badgeClass: 'bg-emerald-50 text-emerald-700 border-emerald-200',
    dotClass: 'bg-emerald-500',
  },
  needs_revision: {
    label: 'Needs Revision',
    badgeClass: 'bg-amber-50 text-amber-800 border-amber-200',
    dotClass: 'bg-amber-500',
  },
};

export const CATEGORY_LABELS: Record<string, string> = {
  fundamentals: 'Fundamentals',
  dsa: 'DSA',
  core_cs: 'Core CS',
  development: 'Development',
  project: 'Project',
  internship_prep: 'Internship Prep',
  placement_prep: 'Placement Prep',
};

export const DIFFICULTY_STYLES: Record<string, string> = {
  beginner: 'bg-emerald-50 text-emerald-700 border-emerald-200',
  intermediate: 'bg-sky-50 text-sky-700 border-sky-200',
  advanced: 'bg-amber-50 text-amber-800 border-amber-200',
};

export const SKILL_STATUS_META: Record<
  SkillAssessmentStatus,
  { label: string; badgeClass: string }
> = {
  verified_quiz: {
    label: 'Verified Quiz',
    badgeClass: 'bg-emerald-50 text-emerald-700 border-emerald-200',
  },
  self_reported: {
    label: 'Self-Reported',
    badgeClass: 'bg-sky-50 text-sky-700 border-sky-200',
  },
  not_assessed: {
    label: 'Not Assessed (Diagnostic Needed)',
    badgeClass: 'bg-slate-100 text-slate-700 border-slate-300',
  },
};

export const PRIORITY_BUCKET_META: Record<
  SkillPriorityBucket,
  { label: string; badgeClass: string }
> = {
  critical_gap: {
    label: 'Critical Gap',
    badgeClass: 'bg-rose-50 text-rose-700 border-rose-200',
  },
  focus_next: {
    label: 'Focus Next',
    badgeClass: 'bg-amber-50 text-amber-800 border-amber-200',
  },
  on_track: {
    label: 'On Track',
    badgeClass: 'bg-indigo-50 text-indigo-700 border-indigo-200',
  },
  exceeds: {
    label: 'Exceeds Target',
    badgeClass: 'bg-emerald-50 text-emerald-700 border-emerald-200',
  },
};

export const DAY_SLOTS: Array<{ value: DaySlot; label: string; short: string }> = [
  { value: 'mon', label: 'Monday', short: 'Mon' },
  { value: 'tue', label: 'Tuesday', short: 'Tue' },
  { value: 'wed', label: 'Wednesday', short: 'Wed' },
  { value: 'thu', label: 'Thursday', short: 'Thu' },
  { value: 'fri', label: 'Friday', short: 'Fri' },
  { value: 'sat', label: 'Saturday', short: 'Sat' },
  { value: 'sun', label: 'Sunday', short: 'Sun' },
  { value: 'flexible', label: 'Flexible', short: 'Flex' },
];

export function formatCategory(category: string): string {
  return CATEGORY_LABELS[category] ?? category.replace(/_/g, ' ');
}

export function buildTaskExplanation(params: {
  title: string;
  description: string;
  explanation_text: string;
  next_step_text: string;
  estimated_hours: number;
  primary_skill_name?: string | null;
  prerequisites?: Array<{ title: string }>;
  explanation?: TaskExplanation | null;
}): TaskExplanation {
  if (params.explanation) {
    return params.explanation;
  }
  return {
    what_to_do: params.description || params.title,
    why_recommended:
      params.explanation_text || 'Aligned with your target career path and academic semester.',
    skill_developed: params.primary_skill_name || 'Core Engineering Foundation',
    prerequisites_needed: (params.prerequisites ?? []).map((p) => p.title),
    estimated_effort: `${params.estimated_hours} hrs estimated`,
    what_next: params.next_step_text || 'Continue to the next unlocked milestone in your roadmap.',
  };
}
