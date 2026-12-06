export type UserRole = 'student' | 'admin';

export interface User {
  id: string;
  name: string;
  email: string;
  role: UserRole;
  is_active: boolean;
}

export interface AuthResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
  user: User;
}

export interface ForgotPasswordResponse {
  message: string;
  reset_token?: string | null;
}

export interface LoginRequest {
  email: string;
  password: string;
}

export interface RegisterRequest {
  name: string;
  email: string;
  password: string;
}

export interface ResetPasswordRequest {
  token: string;
  new_password: string;
}

export type ProgrammingExperience = 'none' | 'beginner' | 'intermediate' | 'advanced';
export type LearningStyle = 'visual' | 'reading' | 'hands_on' | 'mixed';

export interface Skill {
  id: string;
  slug: string;
  name: string;
  category: string;
  description: string;
}

export interface CareerRequiredSkill {
  skill_id: string;
  skill?: Skill | null;
  skill_name?: string;
  skill_slug?: string;
  category?: string;
  required_level: number;
  priority_weight: number;
  is_mandatory: boolean;
}

export interface CareerPath {
  id: string;
  slug: string;
  name: string;
  description: string;
  typical_roles: string[];
  required_skills?: CareerRequiredSkill[];
}

export interface StudentProfile {
  id: string;
  user_id: string;
  college: string | null;
  degree: string;
  branch: string | null;
  academic_year: number;
  current_semester: number;
  target_career_id: string | null;
  programming_experience: ProgrammingExperience;
  available_hours_per_week: number;
  preferred_learning_style: LearningStyle;
  career_objectives: string | null;
  onboarding_completed: boolean;
  target_career?: CareerPath | null;
}

export interface UpdateProfileRequest {
  college?: string | null;
  degree?: string;
  branch?: string | null;
  academic_year?: number;
  current_semester?: number;
  target_career_id?: string | null;
  programming_experience?: ProgrammingExperience;
  available_hours_per_week?: number;
  preferred_learning_style?: LearningStyle;
  career_objectives?: string | null;
  onboarding_completed?: boolean;
}

export type QuestionType = 'mcq' | 'multi_select' | 'self_rating';
export type DifficultyLevel = 'beginner' | 'intermediate' | 'advanced';

export interface AssessmentOptionItem {
  id?: string;
  value?: string | number;
  label: string;
  description?: string;
}

export type AssessmentOptionsJson =
  | AssessmentOptionItem[]
  | string[]
  | {
      options?: Array<AssessmentOptionItem | string>;
      choices?: Array<AssessmentOptionItem | string>;
      min?: number;
      max?: number;
      labels?: Record<string, string> | string[];
    };

export interface AssessmentQuestion {
  id: string;
  skill_id: string;
  skill_name: string;
  question_type: QuestionType;
  prompt: string;
  options_json: AssessmentOptionsJson;
  difficulty: DifficultyLevel | string;
  weight: number;
  order_index: number;
}

export interface Assessment {
  id: string;
  slug: string;
  title: string;
  description: string;
  questions: AssessmentQuestion[];
}

export type AssessmentResponseValue =
  | { selected: string }
  | { selected: string[] }
  | { rating: number };

export interface AssessmentResponseSubmission {
  question_id: string;
  response_json: AssessmentResponseValue;
}

export interface AssessmentSubmitRequest {
  responses: AssessmentResponseSubmission[];
}

export interface SkillAssessmentResult {
  skill_id: string;
  skill_name: string;
  proficiency_level: number;
  assessment_status: string;
  earned_score?: number;
  max_score?: number;
}

export interface AssessmentResult {
  attempt_id: string;
  score_percent: number;
  skill_results: SkillAssessmentResult[];
}

// --- Phase 3: Roadmap, Skill-Gap Analysis, Weekly Planner & Dashboard ---

export type TaskProgressStatus = 'not_started' | 'in_progress' | 'completed' | 'needs_revision';

export interface TaskExplanation {
  what_to_do: string;
  why_recommended: string;
  skill_developed: string;
  prerequisites_needed: string[];
  estimated_effort: string;
  what_next: string;
  score_breakdown?: Record<string, number>;
}

export interface RoadmapTaskPrerequisite {
  id: string;
  title: string;
  status: TaskProgressStatus;
}

export interface RoadmapTask {
  id: string;
  roadmap_id: string;
  task_template_id?: string | null;
  primary_skill_id?: string | null;
  primary_skill_name?: string | null;
  title: string;
  description: string;
  semester: number;
  category: string;
  difficulty: string;
  estimated_hours: number;
  priority_score: number;
  is_mandatory: boolean;
  explanation_text: string;
  next_step_text: string;
  order_in_semester: number;
  status: TaskProgressStatus;
  logged_hours: number;
  notes?: string | null;
  completion_date?: string | null;
  updated_at?: string | null;
  is_unlocked: boolean;
  prerequisites: RoadmapTaskPrerequisite[];
  explanation?: TaskExplanation | null;
}

export interface SemesterSummary {
  semester: number;
  year: number;
  total_tasks: number;
  completed_tasks: number;
  in_progress_tasks: number;
  needs_revision_tasks: number;
  completion_percent: number;
  total_estimated_hours: number;
  logged_hours: number;
}

export interface Roadmap {
  id: string;
  user_id: string;
  career_id: string;
  career_name?: string | null;
  version: number;
  status: 'active' | 'archived';
  generation_reason: string;
  generated_at: string;
  overall_progress_percent: number;
  total_tasks: number;
  completed_tasks: number;
  tasks: RoadmapTask[];
  semesters?: SemesterSummary[];
}

export interface TaskProgressUpdateRequest {
  status: TaskProgressStatus;
  logged_hours?: number;
  notes?: string | null;
}

export interface RecommendedAction {
  task_id: string;
  title: string;
  semester: number;
  category: string;
  difficulty: string;
  estimated_hours: number;
  priority_score: number;
  is_mandatory: boolean;
  is_unlocked: boolean;
  status: TaskProgressStatus;
  explanation: TaskExplanation;
}

export interface TaskProgressUpdateResponse {
  task: RoadmapTask;
  overall_progress_percent: number;
  unlocked_task_ids?: string[];
  next_actions?: RecommendedAction[];
}

export type SkillAssessmentStatus = 'not_assessed' | 'self_reported' | 'verified_quiz';
export type SkillPriorityBucket = 'critical_gap' | 'focus_next' | 'on_track' | 'exceeds';

export interface SkillGapItem {
  skill_id: string;
  skill_slug: string;
  skill_name: string;
  category: string;
  required_level: number;
  current_level: number | null;
  assessment_status: SkillAssessmentStatus;
  skill_gap: number;
  priority_weight: number;
  is_mandatory: boolean;
  needs_assessment: boolean;
  priority_bucket: SkillPriorityBucket;
  prerequisites_met: boolean;
  missing_prerequisites: string[];
  last_verified_at?: string | null;
}

export interface SkillAnalysisResponse {
  career_id: string;
  career_name: string;
  overall_readiness_percent: number;
  assessed_skills_count: number;
  not_assessed_skills_count: number;
  total_required_skills: number;
  skills: SkillGapItem[];
}

export type DaySlot = 'mon' | 'tue' | 'wed' | 'thu' | 'fri' | 'sat' | 'sun' | 'flexible';

export interface WeeklyPlanItem {
  id: string;
  weekly_plan_id: string;
  roadmap_task_id: string;
  task_title: string;
  task_semester: number;
  task_category: string;
  task_difficulty: string;
  primary_skill_name?: string | null;
  allocated_hours: number;
  day_slot: DaySlot;
  is_done: boolean;
  order_index: number;
}

export interface WeeklyPlan {
  id: string;
  user_id: string;
  roadmap_id: string;
  week_start_date: string;
  budget_hours: number;
  planned_hours: number;
  is_overloaded: boolean;
  overload_warning?: string | null;
  items: WeeklyPlanItem[];
}

export interface UpdateWeeklyPlanItemRequest {
  is_done?: boolean;
  day_slot?: DaySlot;
  allocated_hours?: number;
}

export interface DashboardResponse {
  profile: StudentProfile;
  roadmap_id?: string | null;
  roadmap_version?: number | null;
  overall_progress_percent: number;
  current_semester_progress_percent: number;
  career_readiness_percent: number;
  assessed_skills_count: number;
  not_assessed_skills_count: number;
  total_required_skills: number;
  completed_tasks_count: number;
  in_progress_tasks_count: number;
  needs_revision_tasks_count: number;
  total_tasks_count: number;
  semester_summaries: SemesterSummary[];
  top_skill_gaps: SkillGapItem[];
  next_actions: RecommendedAction[];
  weekly_plan?: WeeklyPlan | null;
}

// --- Phase 4: Resources, Projects, DSA Tracker, Opportunities & Placement Prep ---

export type ResourceType =
  | 'documentation'
  | 'course'
  | 'video'
  | 'article'
  | 'practice'
  | 'book';

export interface LearningResource {
  id: string;
  skill_id: string;
  skill_name?: string | null;
  title: string;
  resource_type: ResourceType | string;
  url: string;
  provider_name: string;
  difficulty_level: DifficultyLevel | string;
  is_free: boolean;
  last_checked_at?: string | null;
  is_active: boolean;
  recommended_for_student?: boolean;
}

export type ProjectStatus = 'planned' | 'in_progress' | 'completed';

export interface ProjectSkillInfo {
  skill_id: string;
  skill_name: string;
  is_met?: boolean;
  current_level?: number | null;
}

export interface ProjectItem {
  id: string;
  title: string;
  description: string;
  difficulty: DifficultyLevel | string;
  category: string;
  technology_stack: string[];
  expected_outcome: string;
  learning_objectives: string[];
  career_id?: string | null;
  career_name?: string | null;
  required_skills: ProjectSkillInfo[];
  status?: ProjectStatus | null;
  repo_url?: string | null;
  notes?: string | null;
  updated_at?: string | null;
}

export interface ProjectStatusUpdateRequest {
  status: ProjectStatus;
  repo_url?: string | null;
  notes?: string | null;
}

export type DsaProblemStatus = 'todo' | 'solved' | 'revisit';

export interface DsaProblem {
  id: string;
  topic_id: string;
  title: string;
  difficulty: 'easy' | 'medium' | 'hard' | string;
  platform_name: string;
  external_url: string;
  is_core_sheet: boolean;
  status: DsaProblemStatus;
  solved_at?: string | null;
  notes?: string | null;
}

export interface DsaTopic {
  id: string;
  slug: string;
  name: string;
  order_index: number;
  prerequisite_topic_id?: string | null;
  prerequisite_topic_name?: string | null;
  prerequisite_met: boolean;
  practice_guide_url?: string | null;
  solved_count: number;
  total_count: number;
  problems: DsaProblem[];
}

export interface DsaProblemStatusUpdateRequest {
  status: DsaProblemStatus;
  notes?: string | null;
}

export type OpportunityType = 'internship_guide' | 'hackathon_guide' | 'external_listing';
export type OpportunityProgressStatus = 'saved' | 'preparing' | 'applied' | 'completed';

export interface ChecklistItem {
  id: string;
  label: string;
}

export interface OpportunityItem {
  id: string;
  opportunity_type: OpportunityType | string;
  title: string;
  description: string;
  target_semester_min: number;
  required_skill_ids: string[];
  required_skill_names?: string[];
  checklist_json: ChecklistItem[];
  external_url?: string | null;
  is_external: boolean;
  last_verified_at?: string | null;
  status?: OpportunityProgressStatus | null;
  checklist_state: Record<string, boolean>;
  updated_at?: string | null;
}

export interface OpportunityProgressUpdateRequest {
  status: OpportunityProgressStatus;
  checklist_state?: Record<string, boolean>;
}

export type CompanyReadinessStatus = 'exploring' | 'preparing' | 'ready';

export interface HiringStage {
  stage: number;
  name: string;
  details: string;
}

export interface CompanyProfile {
  id: string;
  slug: string;
  name: string;
  role_focus: string;
  eligibility_summary: string;
  hiring_stages_json: HiringStage[];
  frequent_topics: string[];
  source_attribution: string;
  data_confidence: 'sourced' | 'approximate_subject_to_change' | string;
  last_verified_at?: string | null;
  readiness_status: CompanyReadinessStatus;
  checklist_state: Record<string, boolean>;
  updated_at?: string | null;
}

export interface CompanyPrepUpdateRequest {
  readiness_status: CompanyReadinessStatus;
  checklist_state?: Record<string, boolean>;
}

// --- Phase 5 & 6: AI Mentor & Admin Console ---

export interface MentorGroundedRef {
  type?: string;
  id?: string;
  title?: string;
  label?: string;
  url?: string;
  route?: string;
}

export interface MentorSession {
  id: string;
  title: string;
  created_at: string;
  updated_at: string;
}

export interface MentorMessage {
  id: string;
  sender: 'user' | 'assistant';
  content: string;
  provider_used?: string | null;
  mode?: 'llm' | 'deterministic_fallback' | string | null;
  grounded_refs?: MentorGroundedRef[] | null;
  created_at: string;
}

export interface MentorSessionsResponse {
  items: MentorSession[];
}

export interface MentorSessionMessagesResponse {
  session: MentorSession;
  messages: MentorMessage[];
}

export interface MentorSendMessageResponse {
  user_message: MentorMessage;
  assistant_message: MentorMessage;
}

export type AiRoutingMode = 'cloud_auto' | 'local_ollama' | 'deterministic_only';

export interface AiConfig {
  ai_enabled: boolean;
  routing_mode: AiRoutingMode;
  primary_model: string;
  fallback_models: string[];
  max_context_turns: number;
  updated_at?: string | null;
}

export interface AiConfigUpdateRequest {
  ai_enabled: boolean;
  routing_mode: AiRoutingMode;
  primary_model: string;
  fallback_models: string[];
  max_context_turns: number;
}

export interface AiHealthResponse {
  litellm_reachable: boolean;
  routing_mode: AiRoutingMode;
  ai_enabled: boolean;
  primary_model: string;
  detail: string;
}

export interface AdminMetrics {
  users_count: number;
  profiles_count: number;
  roadmaps_count: number;
  completed_tasks_count: number;
  roadmap_tasks_count?: number;
  resources_count: number;
  projects_count: number;
  companies_count: number;
  careers_count?: number;
  skills_count?: number;
}

export interface AdminUser {
  id: string;
  name: string;
  email: string;
  role: UserRole;
  is_active: boolean;
  created_at: string;
  updated_at?: string;
}

export interface AdminUsersResponse {
  items: AdminUser[];
}

export interface AdminUserUpdateRequest {
  is_active?: boolean;
  role?: UserRole;
  reset_password?: string;
}

export interface AdminDeleteResponse {
  deleted: boolean;
  id: string;
}

export interface AdminResourcePayload {
  skill_id: string;
  title: string;
  resource_type: ResourceType | string;
  url: string;
  provider_name: string;
  difficulty_level: DifficultyLevel | string;
  is_free: boolean;
  is_active?: boolean;
}

export interface AdminResourceRead {
  id: string;
  skill_id: string;
  title: string;
  resource_type: string;
  url: string;
  provider_name: string;
  difficulty_level: string;
  is_free: boolean;
  last_checked_at?: string | null;
  is_active: boolean;
}

export interface AdminProjectPayload {
  title: string;
  description: string;
  difficulty: DifficultyLevel | string;
  category: string;
  technology_stack: string[];
  expected_outcome: string;
  learning_objectives: string[];
  career_id?: string | null;
  skill_ids?: string[];
}

export interface AdminProjectRead {
  id: string;
  title: string;
  description: string;
  difficulty: string;
  category: string;
  technology_stack: string[];
  expected_outcome: string;
  learning_objectives: string[];
  career_id?: string | null;
  skill_ids: string[];
}

export interface AdminCompanyPayload {
  slug: string;
  name: string;
  role_focus: string;
  eligibility_summary: string;
  hiring_stages_json: HiringStage[];
  frequent_topics: string[];
  source_attribution: string;
  data_confidence: 'sourced' | 'approximate_subject_to_change' | string;
}

export interface AdminCompanyRead {
  id: string;
  slug: string;
  name: string;
  role_focus: string;
  eligibility_summary: string;
  hiring_stages_json: HiringStage[];
  frequent_topics: string[];
  source_attribution: string;
  data_confidence: string;
  last_verified_at?: string | null;
}


