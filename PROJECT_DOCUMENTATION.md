# PathPilot — Adaptive B.Tech Academic & Career Mentorship Platform
## Comprehensive Project Report (B.Tech Final-Year Documentation)

---

## 1. Executive Summary

**PathPilot** is an adaptive, local-first academic and career mentorship web platform purpose-built for undergraduate engineering (B.Tech) students across their four-year (eight-semester) degree lifecycle. Rather than offering static checklists or disconnected job links, PathPilot unifies baseline skill diagnostics, prerequisite-ordered 8-semester roadmaps, weighted skill-gap analytics, hour-budgeted weekly study plans, structured DSA/project/opportunity/placement preparation trackers, and a privacy-preserving AI mentor into one cohesive system.

The system is implemented as a containerized client-server modular monolith using **React 19 + TypeScript + Vite + Tailwind CSS + Recharts** on the frontend, **Python 3.12 + FastAPI + SQLAlchemy 2.0 + Alembic** on the backend, **PostgreSQL 16** (36 normalized tables across 8 domains) for persistence, and a stateless **LiteLLM** gateway paired with an always-available deterministic fallback engine.

---

## 2. Problem Statement & Motivation

Undergraduate B.Tech students routinely enter engineering programs without structured guidance connecting classroom semesters to industry expectations across programming fundamentals, Data Structures & Algorithms (DSA), core CS subjects (OOP, DBMS, OS, Computer Networks), practical software projects, hackathons, internships, and campus placements. Consequently:
1. First- and second-year students often attempt advanced topics (e.g., frameworks or dynamic programming) before mastering prerequisite foundations, leading to frustration and burnout.
2. Third-year students switching career goals or starting late lack catch-up plans calibrated to their remaining semesters and realistic weekly study hours.
3. Existing online tools treat career guidance as generic role checklists, omit explainability (*why* a task matters now), conflate task completion with verified skill mastery, or depend exclusively on paid/cloud AI APIs.

PathPilot addresses these gaps by encoding B.Tech domain knowledge into a **transparent, prerequisite-enforced, locally executable recommendation engine** that adapts as a student's profile, assessments, and progress evolve.

---

## 3. Objectives & Scope Boundaries

### 3.1 Primary Objectives
1. Generate personalized **4-year (8-semester)** roadmaps tailored to academic year (1–4), current semester (1–8), target career goal, baseline skills, and weekly study hours.
2. Enforce **prerequisite DAG ordering** so dependent milestones remain locked until foundational prerequisites are completed.
3. Quantify **skill gaps** with explicit distinction between unassessed skills (`Not Assessed`) and verified low proficiency (`0%`), paired with 5-factor weighted priority scoring and human-readable explanations.
4. Translate long-term roadmaps into realistic **weekly study plans** bounded by `available_hours_per_week` with automatic workload overload warnings.
5. Track **evidence-based progress** separately from task completion checkboxes, preserving verified skill integrity.
6. Provide unified preparation workflows for **DSA**, **curated learning resources**, **portfolio projects**, **internships/hackathons**, and **company placement profiles** (with sourced/approximate disclaimers).
7. Offer a **context-aware AI Mentor** using strictly PII-stripped academic context, free-tier LiteLLM routing (with optional local Ollama), and zero-key deterministic fallback.

### 3.2 Explicit Out-of-Scope Boundaries
In accordance with [prd.txt](file:///c:/Users/Galactus/OneDrive/Desktop/Pathpilot/prd.txt) §2.2, PathPilot explicitly **does not**:
- Guarantee internships, interviews, or job placements.
- Perform automated job applications or act as a live recruitment marketplace.
- Conduct accredited university examinations or replace faculty/placement officers.
- Claim proprietary or leaked company interview questions (company hiring stages are labeled with `source_attribution`, `data_confidence`, and subject-to-change disclaimers).
- Host or sell paid courses directly.

---

## 4. Literature & Open-Source Repository Review Summary

Before implementation, six public career-guidance and placement-readiness repositories were evaluated in [OPEN_SOURCE_COMPARISON.md](file:///c:/Users/Galactus/OneDrive/Desktop/Pathpilot/OPEN_SOURCE_COMPARISON.md):
1. `pratiksijapati/ai-career-recommendation-system` (Career Navigator)
2. `CDAC-PROJECT-PGCP-AC-015/AI-POWERED-CAREER-GUIDANCE-SYSTEM`
3. `AgSpades/trellis` (Trellis)
4. `Anilbirada/Smart-Placement-Readiness-Analyser`
5. `taqiyaDevHub/Career_Catalyst`
6. `SamayGandhi/CareerPath`

### Key Findings & Clean-Room Rationale
- **Licensing Policy:** None of the six evaluated repositories carried an OSI-approved open-source license (`LICENSE` absent in five; `UNLICENSED`/`private: true` in `CareerPath`). Therefore, PathPilot was built **100% clean-room** with zero copied code, schemas, datasets, or prompts.
- **Domain Gaps Identified Across Existing Tools:**
  - None supported a **4-year / 8-semester B.Tech academic roadmap** (at most generic 4–6 stage checklists).
  - Most lacked relational database integrity (relying on in-memory CSVs or MongoDB) or required external SaaS auth (e.g., Appwrite).
  - None combined **prerequisite DAG ordering**, **hour-budgeted weekly planning with overload detection**, **DSA/opportunity/company trackers**, and **PII-stripped AI mentorship with deterministic fallback** in a single platform.

---

## 5. System Analysis & Requirements Summary

PathPilot implements **19 functional requirements** (`FR-01`–`FR-15` from `prd.txt` plus `FR-16`–`FR-19` extensions documented in [REQUIREMENTS_ANALYSIS.md](file:///c:/Users/Galactus/OneDrive/Desktop/Pathpilot/REQUIREMENTS_ANALYSIS.md) and [FEATURE_MATRIX.md](file:///c:/Users/Galactus/OneDrive/Desktop/Pathpilot/FEATURE_MATRIX.md)) and **8 non-functional requirements** (`NFR-01`–`NFR-08`):

- **Functional Coverage:** Auth & dev-mode/admin password recovery (`FR-01`), student profile (`FR-02`), career goal selection (`FR-03`), initial/periodic skill assessment (`FR-04`), 8-semester roadmap generation (`FR-05`), skill-gap analysis (`FR-06`), beginner-safe resource recommendations (`FR-07`), project tracking (`FR-08`), ordered DSA tracker (`FR-09`), internship/hackathon guidance (`FR-10`), company placement prep (`FR-11`), task/milestone progress (`FR-12`), adaptive prerequisite engine (`FR-13`), context-aware AI mentor (`FR-14`), centralized dashboard (`FR-15`), adaptive weekly planner (`FR-16`), opportunity tracker (`FR-17`), admin catalog/user management (`FR-18`), and admin AI provider config (`FR-19`).
- **Non-Functional Coverage:** Performance (`selectinload` eager loading, pure-Python engine), Security (PBKDF2-HMAC-SHA256, PyJWT HS256, RBAC, PII stripping), Usability (plain-language explanations, responsive UI), Scalability (data-driven taxonomy & seed catalog), Reliability (ACID transactions, uniform error handlers, multi-provider + deterministic fallback), Compatibility (Docker Compose + modern browsers), Maintainability (layered architecture + Alembic + TypeScript strict mode), and Explainability (`StructuredExplanation` + `score_breakdown`).

---

## 6. System Design & Architecture

PathPilot follows a four-container local-first topology (see [ARCHITECTURE.md](file:///c:/Users/Galactus/OneDrive/Desktop/Pathpilot/ARCHITECTURE.md) for full diagrams and schema details):

- **Frontend (`frontend/`):** React 19 SPA with `AuthContext`, token auto-refresh wrapper (`src/api/client.ts`), responsive `AppShell` sidebar/drawer, `TaskExplanationPanel`, and Recharts visualizations across 15 page components.
- **Backend (`backend/`):** FastAPI modular monolith exposing `/api/v1/*` endpoints across 15 API routers, Pydantic v2 schemas, 9 domain service modules, and 5 pure-Python engine modules.
- **Database (`postgres`):** PostgreSQL 16 Alpine hosting **36 normalized tables** across **8 domain modules** (`user`, `taxonomy`, `assessment`, `roadmap`, `planner`, `resources`, `career_prep`, `mentor`), migrated via `backend/alembic/versions/0001_initial_schema.py`.
- **AI Gateway (`litellm`):** Stateless LiteLLM proxy routing `mentor-chat` across Gemini, Groq, OpenRouter, or optional Ollama, backed by `DeterministicMentorFallback`.

---

## 7. Core Module Descriptions (20 Modules)

| # | Module | Backend Implementation | Database Tables | Frontend Page(s) |
|---|---|---|---|---|
| 1 | **Authentication & Session Security** | `api/v1/auth.py`, `services/auth_service.py`, `core/security.py` | `users`, `password_reset_tokens` | `LandingPage`, `AuthPage` |
| 2 | **Student Profile & Preferences** | `api/v1/profiles.py`, `services/profile_service.py` | `student_profiles` | `OnboardingPage`, `ProfileSettingsPage` |
| 3 | **Career Goal Explorer & Selector** | `api/v1/careers.py`, `services/profile_service.py` | `career_paths`, `career_skills` | `OnboardingPage`, `ProfileSettingsPage` |
| 4 | **Initial & Periodic Skill Assessment** | `api/v1/assessments.py`, `services/assessment_service.py` | `assessments`, `assessment_questions`, `assessment_attempts`, `assessment_responses`, `student_skills` | `OnboardingPage`, `SkillAnalysisPage` |
| 5 | **Personalized 4-Year Roadmap Generator** | `api/v1/roadmaps.py`, `engine/roadmap_builder.py` | `task_templates`, `roadmaps`, `roadmap_tasks` | `RoadmapPage` |
| 6 | **Semester-Wise & Milestone Curriculum View** | `api/v1/roadmaps.py`, `services/roadmap_service.py` | `roadmap_tasks`, `student_progress` | `RoadmapPage` |
| 7 | **Skill-Gap Analysis & Visualization** | `api/v1/skills.py`, `engine/skill_gap.py` | `skills`, `skill_aliases`, `career_skills`, `student_skills` | `SkillAnalysisPage` |
| 8 | **Learning Resource Recommendations** | `api/v1/resources.py`, `services/tracker_service.py` | `learning_resources` | `ProjectsResourcesPage` |
| 9 | **Project Recommendation & Portfolio Tracker** | `api/v1/projects.py`, `services/tracker_service.py` | `projects`, `project_skills`, `student_projects` | `ProjectsResourcesPage` |
| 10 | **DSA & Competitive Programming Tracker** | `api/v1/dsa.py`, `services/tracker_service.py` | `dsa_topics`, `dsa_problems`, `student_dsa_progress` | `DsaTrackerPage` |
| 11 | **Internship & Hackathon Guidance** | `api/v1/opportunities.py`, `services/tracker_service.py` | `opportunities`, `student_opportunity_progress` | `OpportunitiesPage` |
| 12 | **Placement & Company Preparation Hub** | `api/v1/placements.py`, `services/tracker_service.py` | `company_profiles`, `student_company_prep` | `PlacementPrepPage` |
| 13 | **Progress & Activity History Tracker** | `api/v1/roadmaps.py`, `services/roadmap_service.py` | `student_progress`, `roadmap_tasks` | `ProgressPage`, `RoadmapPage` |
| 14 | **Adaptive Rule & Prerequisite DAG Engine** | `engine/dag_sorter.py`, `engine/scorer.py`, `engine/roadmap_builder.py` | `task_prerequisites`, `skill_prerequisites`, `roadmap_task_dependencies`, `recommendation_logs` | `RoadmapPage`, `DashboardPage`, `TaskExplanationPanel` |
| 15 | **Centralized Student Dashboard & Charts** | `api/v1/dashboard.py`, `services/dashboard_service.py` | Aggregated student reads across core tables | `DashboardPage` |
| 16 | **Context-Aware AI Mentorship Assistant** | `api/v1/mentor.py`, `services/mentor_service.py` | `ai_chat_sessions`, `ai_chat_messages` | `MentorChatPage` |
| 17 | **Adaptive Weekly Study Planner** | `api/v1/planner.py`, `services/planner_service.py`, `engine/weekly_planner.py` | `weekly_plans`, `weekly_plan_items` | `WeeklyPlannerPage` |
| 18 | **Opportunity Pipeline & Readiness Tracker** | `api/v1/opportunities.py`, `services/tracker_service.py` | `opportunities`, `student_opportunity_progress`, `student_skills` | `OpportunitiesPage` |
| 19 | **Admin Content, Catalog & User Management** | `api/v1/admin.py`, `services/admin_service.py` | `users`, `learning_resources`, `projects`, `company_profiles`, `career_paths` | `AdminPage` |
| 20 | **Admin AI Provider & LiteLLM Configuration** | `api/v1/admin.py`, `services/admin_service.py` | `ai_provider_configs` | `AdminPage` |

---

## 8. Seven Key Distinctive Features Implemented

1. **DF-1 (4-Year / 8-Semester Adaptive Roadmap):** `build_personalized_roadmap()` maps tasks across Semesters 1–8 using remaining semester capacity (`target_sem_budget`), ensuring Year 3 catch-up tasks land in active/future semesters rather than Semester 1.
2. **DF-2 (Normalized Prerequisite DAG & Kahn's Sort):** Both `skills` and `task_templates` enforce DAG edges (`skill_prerequisites`, `task_prerequisites`) verified at seed time by `assert_acyclic_dag()` and ordered at runtime by `_kahn_topological_sort()` with cycle-breaking safeguards.
3. **DF-3 (Explainable Skill-Gap & 5-Factor Scoring):** `compute_skill_analysis()` separates `not_assessed` from `0%`, classifies into 4 priority buckets (`critical_gap`, `focus_next`, `on_track`, `exceeds`), and `score_task()` computes `w1=0.30, w2=0.25, w3=0.20, w4=0.15, w5=0.10` with a 6-field `StructuredExplanation`.
4. **DF-4 (Adaptive Weekly Hour-Budgeted Planner):** `generate_weekly_plan()` packs only unlocked incomplete tasks in 0.5-hour increments across weekday/weekend slots within `available_hours_per_week` and raises `is_overloaded` warnings when mandatory catch-up or semester pace exceeds capacity.
5. **DF-5 (Evidence-Based Progress & Mastery Guard):** `compute_unlocked_and_next_actions()` unlocks downstream tasks on completion while keeping `skill_proficiency_mutated=False`; verified skill levels change only via `assessment_service.py` grading (supporting `mcq`, `multi_select` with partial credit/penalty, and `self_rating`).
6. **DF-6 (Unified Career Prep Hub):** Connects 9 ordered DSA topics (48 problems), 30 curated resources (ordered by student experience level so beginners see beginner items first), 18 projects with skill readiness indicators, 10 opportunities with external-link flags and checklist persistence, and 6 company profiles with `source_attribution` and `data_confidence` metadata.
7. **DF-7 (PII-Stripped AI Mentor + LiteLLM + Zero-Key Fallback):** `MentorContextBuilder` strips `name`, `email`, `college`, `career_objectives`, and personal `notes`, calls LiteLLM (`gemini/gemini-3.5-flash-lite` → Groq → OpenRouter → optional Ollama), and falls back seamlessly to `DeterministicMentorFallback`.

---

## 9. Implementation Highlights & Seed Dataset Scale

PathPilot ships with a rich, verified, idempotent curriculum dataset seeded by [backend/app/seeds/seed_runner.py](file:///c:/Users/Galactus/OneDrive/Desktop/Pathpilot/backend/app/seeds/seed_runner.py):
- **9 Career Paths:** `sde`, `fullstack`, `frontend`, `backend`, `data-analyst`, `data-scientist`, `ml-engineer`, `cybersecurity`, `cloud-devops`
- **39 Canonical Skills** with **72 Skill Aliases**, **48 Skill Prerequisites**, and **130 Career-Skill Requirement Mappings** (validated per career so priority weights are consistent)
- **56 Task Templates** with **70 Task Prerequisites** (validated strictly acyclic via Kahn's algorithm and semester-ordered at seed time)
- **15 Onboarding Diagnostic Questions** covering core B.Tech domains
- **30 Learning Resources**, **18 Portfolio Projects**
- **9 Ordered DSA Topics** and **48 Curated DSA Problems**
- **10 Opportunities** (internships/hackathons) and **6 Company Placement Profiles** (`google`, `microsoft`, `amazon`, `adobe`, `atlassian`, `tcs-prime-digital`)

---

## 10. Testing Strategy & Verification Coverage

PathPilot's backend test suite (`backend/tests/`) uses **Pytest** and **pytest-asyncio** with an isolated SQLite in-memory database and FastAPI `TestClient` fixture defined in [backend/tests/conftest.py](file:///c:/Users/Galactus/OneDrive/Desktop/Pathpilot/backend/tests/conftest.py) (`PRAGMA foreign_keys=ON` enabled per connection). Across **11 test modules**, the repository defines **48 automated tests** (**31 unit tests** + **17 integration tests**):

### 10.1 Unit Test Suites (`backend/tests/unit/`)
- `test_security.py` (5 tests): PBKDF2-HMAC-SHA256 hashing/verification, reset token hashing, JWT access/refresh roundtrips, expiry rejection, and RBAC dependency checks.
- `test_assessment_grading.py` (3 tests): MCQ grading, multi-select partial credit & false-positive penalties, and self-rating scale normalization.
- `test_engine_skill_gap.py` (5 tests): `not_assessed` vs `0%` distinction, priority bucket classification, weighted readiness clamping, prerequisite readiness flags, and empty requirements handling.
- `test_engine_dag.py` (4 tests): Valid DAG ordering & deterministic tie-breaking, cycle-breaking fallback, self-loop handling, and strict acyclicity verification over the live seeded `SKILLS` and `TASK_TEMPLATES` datasets.
- `test_engine_roadmap.py` (6 tests): 5-factor `ScoringWeights` validation and `StructuredExplanation` fields, Year 1 vs Year 3 catch-up allocation, preservation of completed tasks, distinct career roadmaps, cyclic edge safety, and `skill_proficiency_mutated=False` verification.
- `test_engine_weekly_planner.py` (5 tests): Weekly budget adherence & locked/completed exclusion, urgent catch-up overload flags, semester pace overload flags, future-semester fallback, and empty candidate handling.
- `test_mentor_fallback.py` (3 tests): Strict PII stripping & bounded turn history in `MentorContextBuilder`, async LiteLLM HTTP failover to `DeterministicMentorFallback`, and direct fallback output grounding.

### 10.2 Integration Test Suites (`backend/tests/integration/`)
- `test_phase2_auth_profile.py` (7 tests): Health check, register/duplicate/login/refresh/logout lifecycle, dev vs prod password reset, RBAC `401`/`403`, profile & career catalog CRUD, assessment submission & `student_skills` persistence, and seeded demo account verification.
- `test_phase3_roadmap_planner.py` (3 tests): Skill analysis `not_assessed` vs `0%` API behavior, roadmap generation/unlocking/non-mutation of verified skills, and end-to-end weekly planner + dashboard aggregation.
- `test_phase4_trackers.py` (5 tests): Beginner resource ordering & filters, project readiness & status lifecycle, ordered DSA topics & problem status updates, opportunity external badges & checklist persistence, and company placement disclaimers & prep tracking.
- `test_phase5_mentor_admin.py` (2 tests): Mentor session ownership & fallback chat lifecycle, and Admin RBAC (`403` for students), AI config updates, user management, and catalog CRUD.

### 10.3 Frontend Verification
- TypeScript strict compilation (`tsc -b` / `tsc --noEmit`) and Vite production bundling (`npm run build`).

---

## 11. Limitations, Risks & Mitigations

| Limitation / Risk | Mitigation Implemented in PathPilot |
|---|---|
| **Free-tier LLM rate limits & availability** (e.g., Gemini/Groq RPM/TPM quotas) | Bounded context (`max_context_turns=6`, `max_tokens=700`), multi-provider LiteLLM failover, and always-on `DeterministicMentorFallback`. |
| **Company hiring criteria drift over time** | Every `CompanyProfile` stores `source_attribution`, `data_confidence`, and `last_verified_at`, rendered with explicit approximate/subject-to-change UI disclaimers. |
| **External link rot in resources & opportunities** | `LearningResource` and `Opportunity` track `last_checked_at` / `last_verified_at` and allow Admins to update or deactivate entries via `/admin`. |
| **No outbound SMTP server in local/academic demos** | Single-use SHA-256 reset tokens work out of the box with dev-mode preview (`APP_ENV=development`) without requiring email infrastructure. |
| **16 GB Windows/WSL2 host memory pressure** | Core Compose services enforce `mem_limit` caps (~2.5 GB total), LiteLLM runs statelessly with `--num_workers 1`, and `.wslconfig` tuning is documented. |

---

## 12. Conclusion & Future Scope

PathPilot demonstrates that a **deterministic, explainable, local-first academic engine** paired with a **privacy-conscious AI gateway** can solve the four-year planning gap for B.Tech students without heavy ML runtime overhead or mandatory cloud API costs.

### Planned Post-v1 Enhancements
- **Human Faculty / Alumni Mentor Role:** Extend `users.role` with a `mentor` role and cohort review workflows.
- **Data-Driven Collaborative Recommendations:** Leverage accumulated `recommendation_logs` and student progress telemetry to calibrate difficulty estimates and personalized ordering.
- **Automated Resume & GitHub Portfolio Analyzer:** Parse student project repositories and resumes to suggest targeted skill verification and bullet improvements.
- **External Coding-Platform Sync & Calendar Export:** Optional background sync for coding profiles and iCalendar (`.ics`) export from `weekly_plans`.
