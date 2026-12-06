# PathPilot — Clean-Room Implementation Plan

**Status:** Approved Baseline (Phase 1 Architecture)  
**Target Stack:** React + TypeScript + Vite + Tailwind CSS + Recharts | Python 3.12 + FastAPI + SQLAlchemy 2.0 + Alembic | PostgreSQL 16 | LiteLLM Proxy  
**Reference Specification:** [prd.txt](file:///c:/Users/Galactus/OneDrive/Desktop/Pathpilot/prd.txt) | [TECH_STACK.md](file:///c:/Users/Galactus/OneDrive/Desktop/Pathpilot/TECH_STACK.md)

---

## 1. Clean-Room Architecture & Design Principles

1. **Strict Clean-Room Boundary:** All six inspected reference repositories either lack a `LICENSE` file or carry explicit `UNLICENSED` / `private: true` metadata. **Zero source files, schemas, or UI assets may be copied.** PathPilot is built 100% from scratch in Python 3.12 + PostgreSQL 16 + React/TypeScript, adopting only high-level architectural patterns (e.g., Kahn's topological sort with cycle guard, `Not Assessed` vs `0%` evidence separation, immutable versioned roadmaps, PII-stripped LiteLLM failover with deterministic fallback).
2. **Modular Monolith Backend:** A single FastAPI application (`backend/`) organized by domain modules (`auth`, `profile`, `assessment`, `roadmap`, `planner`, `resources`, `projects`, `dsa`, `opportunities`, `placement`, `mentor`, `admin`) avoids microservice IPC overhead and keeps Docker RAM well under Windows 16 GB limits.
3. **Deterministic Core, Optional AI:** Every core requirement in `prd.txt` (FR-01 through FR-13, FR-15) runs deterministically without internet API keys. LiteLLM (FR-14) enhances conversational mentorship and gracefully degrades to a grounded rule-based responder when offline or unconfigured.
4. **MVP-First Delivery (`prd.txt` §14):** Phases 2–3 deliver the core MVP (Auth, Onboarding, Assessment, 8-Semester Roadmap, Skill-Gap Analysis, Adaptive Progress, Weekly Hour-Budgeted Planner, Dashboard) before Phases 4–5 add Career Prep Trackers (DSA, Internships/Hackathons, Placement Prep) and AI Mentorship.

---

## 2. Repository Directory Layout

```text
Pathpilot/
├── docker-compose.yml              # postgres, backend, frontend, litellm with mem_limits
├── .env.example                    # Documented env vars (DB, JWT, LiteLLM keys, APP_ENV)
├── README.md                       # Quickstart, .wslconfig guide, architecture overview
├── prd.txt                         # Source Project Requirements Specification
├── REQUIREMENTS_ANALYSIS.md        # Extracted FR/NFR & conflict resolutions
├── FEATURE_MATRIX.md               # Module-to-endpoint-to-UI traceability
├── TECH_STACK.md                   # Approved technology & Windows 16GB RAM spec
├── IMPLEMENTATION_PLAN.md          # This build & schema blueprint
├── OPEN_SOURCE_COMPARISON.md       # Clean-room analysis of 6 reference repos
│
├── litellm/
│   └── config.yaml                 # Stateless LiteLLM router (Gemini -> Groq -> OpenRouter -> Ollama)
│
├── backend/
│   ├── Dockerfile                  # python:3.12-slim non-root image
│   ├── pyproject.toml              # Dependencies, ruff, pytest config
│   ├── alembic.ini
│   ├── alembic/
│   │   ├── env.py
│   │   └── versions/               # Deterministic schema migrations (0001_initial.py, ...)
│   ├── app/
│   │   ├── main.py                 # FastAPI app factory, CORS, /api/v1 router, /health
│   │   ├── core/
│   │   │   ├── config.py           # Pydantic BaseSettings
│   │   │   ├── database.py         # SQLAlchemy 2.0 engine & SessionLocal
│   │   │   ├── security.py         # PyJWT encode/decode, Argon2/PBKDF2 hashing, RBAC deps
│   │   │   └── exceptions.py       # Standardized error handlers
│   │   ├── models/                 # SQLAlchemy 2.0 ORM models (24 normalized tables)
│   │   ├── schemas/                # Pydantic v2 request/response DTOs
│   │   ├── engine/                 # Pure-Python deterministic algorithms
│   │   │   ├── skill_gap.py        # SkillGap = max(0, req - cur) & Not-Assessed handling
│   │   │   ├── dag_sorter.py       # Kahn's BFS topological sort + cycle fallback
│   │   │   ├── scorer.py           # 5-factor weighted priority scoring + explanations
│   │   │   ├── roadmap_builder.py  # 4-year / 8-semester roadmap generator & diff updater
│   │   │   └── weekly_planner.py   # Weekly hour-budgeted task packer & overload detector
│   │   ├── services/               # Business logic & AI gateway client
│   │   │   ├── auth_service.py
│   │   │   ├── assessment_service.py
│   │   │   ├── roadmap_service.py
│   │   │   ├── tracker_service.py  # Projects, DSA, Internships/Hackathons, Placements
│   │   │   └── mentor_service.py   # PII-minimized LiteLLM httpx client + deterministic fallback
│   │   ├── api/v1/                 # FastAPI routers
│   │   │   ├── auth.py
│   │   │   ├── profiles.py
│   │   │   ├── careers.py
│   │   │   ├── assessments.py
│   │   │   ├── roadmaps.py
│   │   │   ├── planner.py
│   │   │   ├── resources.py
│   │   │   ├── projects.py
│   │   │   ├── dsa.py
│   │   │   ├── opportunities.py
│   │   │   ├── placements.py
│   │   │   ├── dashboard.py
│   │   │   ├── mentor.py
│   │   │   └── admin.py
│   │   └── seeds/                  # Idempotent CLI & startup seeders (JSON/Python data)
│   │       ├── seed_runner.py
│   │       └── data/               # Careers, skills, prerequisites, templates, DSA, companies
│   └── tests/
│       ├── conftest.py
│       ├── unit/                   # Engine math, DAG cycles, weekly planner, grading
│       └── integration/            # Full API & DB workflow tests
│
└── frontend/
    ├── Dockerfile                  # Multi-stage Vite build + nginx (or dev target)
    ├── package.json
    ├── tsconfig.json
    ├── vite.config.ts
    ├── index.html
    └── src/
        ├── main.tsx
        ├── App.tsx                 # React Router routes & Auth/Role guards
        ├── api/                    # Typed fetch client & domain API modules
        ├── context/                # AuthContext & Toast/Notification state
        ├── types/                  # TypeScript interfaces matching Pydantic DTOs
        ├── components/             # Navbar/Sidebar, Charts (Recharts), TaskCard, ExplainDrawer
        └── pages/
            ├── LandingPage.tsx
            ├── AuthPage.tsx        # Login, Register, Password Recovery
            ├── OnboardingPage.tsx  # Profile + Career Goal + Diagnostic Assessment
            ├── DashboardPage.tsx
            ├── RoadmapPage.tsx     # 4-Year / 8-Semester expandable roadmap + DAG view
            ├── WeeklyPlannerPage.tsx
            ├── SkillAnalysisPage.tsx
            ├── ProjectsResourcesPage.tsx
            ├── DsaTrackerPage.tsx
            ├── OpportunitiesPage.tsx # Internships & Hackathons checklists/trackers
            ├── PlacementPrepPage.tsx # Company profiles, hiring stages, interview prep
            ├── ProgressPage.tsx
            ├── MentorChatPage.tsx
            └── AdminPage.tsx       # Content CRUD + AI provider mode config
```

---

## 3. Normalized PostgreSQL 16 Schema Design (25 Tables)

All tables use UUID or surrogate integer/BIGINT primary keys, `created_at` / `updated_at` UTC timestamps, explicit foreign keys with `ON DELETE CASCADE` or `RESTRICT` as appropriate, and targeted B-tree indexes on lookup/filter keys.

### 3.1 Identity, Auth & Student Profile (3 Tables)
1. **`users`**
   - `id` (PK, UUID), `name` (VARCHAR 120), `email` (VARCHAR 255, UNIQUE, INDEX), `password_hash` (TEXT), `role` (`student` | `admin`), `is_active` (BOOLEAN), `created_at`, `updated_at`.
2. **`password_reset_tokens`**
   - `id` (PK, UUID), `user_id` (FK → `users.id`), `token_hash` (VARCHAR 128, UNIQUE), `expires_at` (TIMESTAMPTZ), `used_at` (TIMESTAMPTZ NULL), `created_at`.
3. **`student_profiles`**
   - `id` (PK, UUID), `user_id` (FK → `users.id`, UNIQUE), `college` (VARCHAR 200), `degree` (VARCHAR 80, default `'B.Tech'`), `branch` (VARCHAR 100), `academic_year` (SMALLINT, `CHECK 1..4`), `current_semester` (SMALLINT, `CHECK 1..8`), `target_career_id` (FK → `career_paths.id`, NULL), `programming_experience` (`none` | `beginner` | `intermediate` | `advanced`), `available_hours_per_week` (SMALLINT, `CHECK 1..80`), `preferred_learning_style` (`visual` | `reading` | `hands_on` | `mixed`), `career_objectives` (TEXT), `onboarding_completed` (BOOLEAN), `created_at`, `updated_at`.

### 3.2 Taxonomy, Skills & Prerequisite DAG (5 Tables)
4. **`career_paths`**
   - `id` (PK, UUID), `slug` (VARCHAR 64, UNIQUE), `name` (VARCHAR 120), `description` (TEXT), `typical_roles` (TEXT[]), `is_active` (BOOLEAN).
5. **`skills`**
   - `id` (PK, UUID), `slug` (VARCHAR 64, UNIQUE), `name` (VARCHAR 120), `category` (`programming` | `dsa` | `core_cs` | `web_dev` | `data_ml` | `cloud_devops` | `security` | `career_soft`), `description` (TEXT).
6. **`skill_aliases`**
   - `id` (PK, UUID), `skill_id` (FK → `skills.id`), `alias` (VARCHAR 120, UNIQUE). *(Deterministic canonicalization without `pgvector`.)*
7. **`career_skills`**
   - `id` (PK, UUID), `career_id` (FK → `career_paths.id`), `skill_id` (FK → `skills.id`), `required_level` (SMALLINT, `CHECK 1..100`), `priority_weight` (NUMERIC(4,3), `CHECK 0..1`), `is_mandatory` (BOOLEAN). `UNIQUE(career_id, skill_id)`.
8. **`skill_prerequisites`**
   - `skill_id` (FK → `skills.id`), `prerequisite_skill_id` (FK → `skills.id`), `PRIMARY KEY (skill_id, prerequisite_skill_id)`, `CHECK (skill_id <> prerequisite_skill_id)`.

### 3.3 Student Skills & Diagnostic Assessments (5 Tables)
9. **`student_skills`**
   - `id` (PK, UUID), `user_id` (FK → `users.id`), `skill_id` (FK → `skills.id`), `proficiency_level` (SMALLINT, `CHECK 0..100`), `assessment_status` (`not_assessed` | `self_reported` | `verified_quiz`), `last_verified_at` (TIMESTAMPTZ NULL), `updated_at`. `UNIQUE(user_id, skill_id)`.
10. **`assessments`**
    - `id` (PK, UUID), `slug` (VARCHAR 64, UNIQUE), `title` (VARCHAR 160), `description` (TEXT), `assessment_type` (`onboarding_diagnostic` | `skill_verification`), `is_active` (BOOLEAN).
11. **`assessment_questions`**
    - `id` (PK, UUID), `assessment_id` (FK → `assessments.id`), `skill_id` (FK → `skills.id`), `question_type` (`mcq` | `multi_select` | `self_rating`), `prompt` (TEXT), `options_json` (JSONB), `correct_answer_json` (JSONB), `difficulty` (`beginner` | `intermediate` | `advanced`), `weight` (NUMERIC(4,2)), `order_index` (SMALLINT).
12. **`assessment_attempts`**
    - `id` (PK, UUID), `user_id` (FK → `users.id`), `assessment_id` (FK → `assessments.id`), `score_percent` (NUMERIC(5,2) NULL), `started_at`, `submitted_at` (TIMESTAMPTZ NULL).
13. **`assessment_responses`**
    - `id` (PK, UUID), `attempt_id` (FK → `assessment_attempts.id`), `question_id` (FK → `assessment_questions.id`), `response_json` (JSONB), `earned_score` (NUMERIC(5,2)). `UNIQUE(attempt_id, question_id)`.

### 3.4 Roadmap Templates, Generated Roadmaps & Progress (5 Tables)
14. **`task_templates`**
    - `id` (PK, UUID), `slug` (VARCHAR 80, UNIQUE), `title` (VARCHAR 180), `description` (TEXT), `primary_skill_id` (FK → `skills.id`), `category` (`fundamentals` | `dsa` | `core_cs` | `development` | `project` | `internship_prep` | `placement_prep`), `difficulty` (`beginner` | `intermediate` | `advanced`), `recommended_semester_min` (SMALLINT `1..8`), `recommended_semester_max` (SMALLINT `1..8`), `estimated_hours` (SMALLINT), `is_active` (BOOLEAN).
15. **`task_prerequisites`**
    - `task_template_id` (FK → `task_templates.id`), `prerequisite_template_id` (FK → `task_templates.id`), `PRIMARY KEY (task_template_id, prerequisite_template_id)`, `CHECK (task_template_id <> prerequisite_template_id)`.
16. **`roadmaps`**
    - `id` (PK, UUID), `user_id` (FK → `users.id`, INDEX), `career_id` (FK → `career_paths.id`), `version` (INT), `status` (`active` | `archived`), `generation_reason` (VARCHAR 120), `generated_at` (TIMESTAMPTZ). `UNIQUE(user_id, version)`.
17. **`roadmap_tasks`**
    - `id` (PK, UUID), `roadmap_id` (FK → `roadmaps.id`, INDEX), `task_template_id` (FK → `task_templates.id` NULL), `primary_skill_id` (FK → `skills.id` NULL), `title` (VARCHAR 180), `description` (TEXT), `semester` (SMALLINT, `CHECK 1..8`), `category` (VARCHAR 40), `difficulty` (VARCHAR 20), `estimated_hours` (SMALLINT), `priority_score` (NUMERIC(5,3)), `is_mandatory` (BOOLEAN), `explanation_text` (TEXT), `next_step_text` (TEXT), `order_in_semester` (SMALLINT).
18. **`student_progress`**
    - `id` (PK, UUID), `user_id` (FK → `users.id`, INDEX), `roadmap_task_id` (FK → `roadmap_tasks.id`), `status` (`not_started` | `in_progress` | `completed` | `needs_revision`), `logged_hours` (NUMERIC(5,1), default 0), `notes` (TEXT NULL), `completion_date` (TIMESTAMPTZ NULL), `updated_at`. `UNIQUE(user_id, roadmap_task_id)`.

*(Note: Task-level prerequisite checks for an instantiated roadmap resolve cleanly via `task_template_id` → `task_prerequisites`, or via an explicit `roadmap_task_dependencies(task_id, prerequisite_task_id)` edge table created during roadmap generation so custom/edited tasks also retain DAG edges.)*

### 3.5 Weekly Study Planner (2 Tables)
19. **`weekly_plans`**
    - `id` (PK, UUID), `user_id` (FK → `users.id`), `roadmap_id` (FK → `roadmaps.id`), `week_start_date` (DATE), `budget_hours` (SMALLINT), `planned_hours` (NUMERIC(5,1)), `is_overloaded` (BOOLEAN), `created_at`. `UNIQUE(user_id, week_start_date)`.
20. **`weekly_plan_items`**
    - `id` (PK, UUID), `weekly_plan_id` (FK → `weekly_plans.id`), `roadmap_task_id` (FK → `roadmap_tasks.id`), `allocated_hours` (NUMERIC(4,1)), `day_slot` (`mon`..`sun` | `flexible`), `is_done` (BOOLEAN), `order_index` (SMALLINT).

### 3.6 Learning Resources & Projects (4 Tables)
21. **`learning_resources`**
    - `id` (PK, UUID), `skill_id` (FK → `skills.id`, INDEX), `title` (VARCHAR 200), `resource_type` (`documentation` | `course` | `video` | `article` | `practice` | `book`), `url` (TEXT), `provider_name` (VARCHAR 80), `difficulty_level` (`beginner` | `intermediate` | `advanced`), `is_free` (BOOLEAN), `last_checked_at` (TIMESTAMPTZ NULL), `is_active` (BOOLEAN).
22. **`projects`**
    - `id` (PK, UUID), `title` (VARCHAR 180), `description` (TEXT), `difficulty` (`beginner` | `intermediate` | `advanced`), `category` (VARCHAR 60), `required_skill_ids` (UUID[] or normalized `project_skills`), `technology_stack` (TEXT[]), `expected_outcome` (TEXT), `learning_objectives` (TEXT[]), `career_id` (FK → `career_paths.id` NULL).
    - *Normalization note:* Include **`project_skills`** (`project_id`, `skill_id`, PK) so project skill prerequisites are strictly relational with foreign keys.
23. **`student_projects`**
    - `id` (PK, UUID), `user_id` (FK → `users.id`), `project_id` (FK → `projects.id`), `status` (`planned` | `in_progress` | `completed`), `repo_url` (TEXT NULL), `notes` (TEXT NULL), `updated_at`. `UNIQUE(user_id, project_id)`.

### 3.7 Career Prep: DSA, Internships/Hackathons & Placement Companies (6 Tables)
24. **`dsa_topics`** & **`dsa_problems`** & **`student_dsa_progress`**
    - `dsa_topics`: `id`, `slug` (UNIQUE), `name`, `order_index`, `prerequisite_topic_id` (self-FK NULL), `practice_guide_url`.
    - `dsa_problems`: `id`, `topic_id` (FK → `dsa_topics.id`), `title`, `difficulty` (`easy` | `medium` | `hard`), `platform_name`, `external_url`, `is_core_sheet` (BOOLEAN).
    - `student_dsa_progress`: `id`, `user_id` (FK → `users.id`), `problem_id` (FK → `dsa_problems.id`), `status` (`todo` | `solved` | `revisit`), `solved_at`, `notes`. `UNIQUE(user_id, problem_id)`.
25. **`opportunities`** & **`student_opportunity_progress`** (Internships & Hackathons)
    - `opportunities`: `id`, `opportunity_type` (`internship_guide` | `hackathon_guide` | `external_listing`), `title`, `description`, `target_semester_min`, `required_skill_ids` / checklist JSONB, `external_url` (TEXT NULL), `is_external` (BOOLEAN), `last_verified_at`.
    - `student_opportunity_progress`: `id`, `user_id` (FK → `users.id`), `opportunity_id` (FK → `opportunities.id`), `status` (`saved` | `preparing` | `applied` | `completed`), `checklist_state` (JSONB), `updated_at`. `UNIQUE(user_id, opportunity_id)`.
26. **`company_profiles`** & **`student_company_prep`** (Placement Prep)
    - `company_profiles`: `id`, `slug` (UNIQUE), `name`, `role_focus`, `eligibility_summary` (TEXT), `hiring_stages_json` (JSONB), `frequent_topics` (TEXT[]), `source_attribution` (VARCHAR 200), `data_confidence` (`sourced` | `approximate_subject_to_change`), `last_verified_at` (TIMESTAMPTZ).
    - `student_company_prep`: `id`, `user_id` (FK → `users.id`), `company_id` (FK → `company_profiles.id`), `readiness_status` (`exploring` | `preparing` | `ready`), `checklist_state` (JSONB), `updated_at`. `UNIQUE(user_id, company_id)`.

### 3.8 AI Mentorship, Config & Explainability Logs (4 Tables)
27. **`ai_chat_sessions`** & **`ai_chat_messages`**
    - `ai_chat_sessions`: `id`, `user_id` (FK → `users.id`), `title`, `created_at`, `updated_at`.
    - `ai_chat_messages`: `id`, `session_id` (FK → `ai_chat_sessions.id`), `sender` (`user` | `assistant`), `content` (TEXT), `provider_used` (VARCHAR 80), `mode` (`llm` | `deterministic_fallback`), `grounded_refs` (JSONB), `created_at`.
28. **`ai_provider_configs`**
    - `id` (PK, SMALLINT, singleton row `1`), `ai_enabled` (BOOLEAN), `routing_mode` (`cloud_auto` | `local_ollama` | `deterministic_only`), `primary_model` (VARCHAR 100), `fallback_models` (TEXT[]), `max_context_turns` (SMALLINT, default 6), `updated_by` (FK → `users.id` NULL), `updated_at`.
29. **`recommendation_logs`**
    - `id` (PK, UUID), `user_id` (FK → `users.id`), `roadmap_id` (FK → `roadmaps.id`), `trigger_event` (`onboarding` | `goal_change` | `task_completed` | `assessment_submitted`), `top_recommendations` (JSONB), `created_at`.

*(Total: 29 cleanly normalized tables grouped across 8 cohesive domains, with strict 3NF/BCNF relational integrity for all core entities and DAGs.)*

---

## 4. Phased Build Sequence (Phases 2–6)

### Phase 2: Infrastructure, Database Schema, Seed Data & Auth Foundation
- **Objectives:** Boot reproducible Dockerized Postgres + FastAPI + React/Vite skeleton; establish migrations, seed taxonomy, auth, profile, and initial skill assessment.
- **Deliverables:**
  - `docker-compose.yml` (with 16 GB Windows memory limits), `.env.example`, `backend/Dockerfile`, `frontend/Dockerfile`.
  - Alembic migration `0001_initial_schema.py` covering all core tables + SQLAlchemy 2.0 models.
  - Idempotent seeders (`seed_runner.py`): 9+ career paths (`SDE`, `Full-Stack`, `Frontend`, `Backend`, `Data Analyst`, `Data Scientist`, `ML Engineer`, `Cybersecurity`, `Cloud/DevOps`), 35+ skills with `skill_aliases` & `skill_prerequisites`, 45+ 8-semester `task_templates` with `task_prerequisites`, and a 15-question `onboarding_diagnostic` assessment.
  - Endpoints: `/api/v1/health`, `/api/v1/auth/{register,login,refresh,logout,forgot-password,reset-password}`, `/api/v1/profiles/me`, `/api/v1/careers`, `/api/v1/assessments/*`.
  - Frontend: `LandingPage`, `AuthPage` (Login/Register/Reset), `OnboardingPage` (Profile + Career Goal + Diagnostic Quiz).
- **Verification Gate:** Fresh `docker compose up --build` runs `alembic upgrade head` and `seed_runner.py` cleanly; a new user registers, completes onboarding + assessment, and refreshes browser without losing state.
- **Tests:** `pytest` unit & integration tests for password hashing, JWT rotation/expiry, duplicate email rejection (409), assessment scoring (`mcq`, `multi_select` partial credit, `self_rating`), and RBAC 401/403 enforcement.

### Phase 3: Deterministic Engine, 8-Semester Roadmap, Weekly Planner & Dashboard (MVP Core)
- **Objectives:** Deliver the adaptive heart of PathPilot (`prd.txt` FR-05, FR-06, FR-12, FR-13, FR-15 + Weekly Planner).
- **Deliverables:**
  - Pure-Python engine (`backend/app/engine/`): `skill_gap.py`, `dag_sorter.py` (Kahn's BFS + cycle guard), `scorer.py` (5-factor weighted scoring + structured explanations), `roadmap_builder.py` (4-year / 8-semester allocation + version archiving on career goal change), `weekly_planner.py` (hour-budgeted weekly plan + overload warnings).
  - Endpoints: `/api/v1/roadmaps/generate`, `/api/v1/roadmaps/current`, `/api/v1/roadmaps/tasks/{task_id}/progress` (triggers adaptive next-action recalculation), `/api/v1/skills/analysis`, `/api/v1/planner/weekly` (`GET`/`POST`/`PATCH`), `/api/v1/dashboard`.
  - Frontend: `DashboardPage` (Recharts progress + next recommended actions + weekly summary), `RoadmapPage` (4-Year / 8-Semester accordion/timeline, prerequisite badges, "Why recommended?" drawer, status toggles), `WeeklyPlannerPage` (weekly hour budget bar, day-slot allocation, overload alert), `SkillAnalysisPage` (Recharts RadarChart + gap table separating `Not Assessed` from `0%`), `ProgressPage`.
- **Verification Gate:** Changing career goal or completing a prerequisite task deterministically unlocks dependent tasks, updates dashboard indicators, and logs a `recommendation_logs` entry without mutating verified skill scores prematurely.
- **Tests:** Comprehensive unit tests for Kahn's sort (valid DAG, multi-root, cycle fallback), skill-gap math (`max(0, req - cur)`, `Not Assessed` status), 5-factor priority ordering, weekly planner capacity & overload flagging, and integration tests for end-to-end onboarding → roadmap → progress update → adaptive next-step shift.

### Phase 4: Career Preparation Modules (Resources, Projects, DSA, Internships/Hackathons, Placements)
- **Objectives:** Fulfill `prd.txt` FR-07 through FR-11 with rich seeded content and progress tracking.
- **Deliverables:**
  - Seeded datasets: curated free learning resources (MDN, freeCodeCamp, GeeksforGeeks, LeetCode, HackerRank, official docs), 15+ tiered projects across domains, 9-topic DSA sheet (Arrays/Strings through Dynamic Programming) with 45+ curated problems, internship/hackathon prep checklists, and 6+ company placement profiles (e.g., Google, Microsoft, Amazon, Adobe, TCS Digital/Prime, Atlassian) clearly tagged with `source_attribution` and `approximate_subject_to_change`.
  - Endpoints: `/api/v1/resources`, `/api/v1/projects` (+ status updates), `/api/v1/dsa/topics`, `/api/v1/dsa/problems/{id}/status`, `/api/v1/opportunities`, `/api/v1/placements/companies`.
  - Frontend: `ProjectsResourcesPage`, `DsaTrackerPage` (topic sequence + solved/revisit progress bars), `OpportunitiesPage` (external link badges + prep checklists), `PlacementPrepPage` (company selector, hiring stages with accuracy disclaimer, aptitude/HR/tech prep checklists).
- **Verification Gate:** Beginner students see beginner-appropriate resources first; external opportunities & company hiring stages display clear external/approximate badges; DSA and project statuses persist and roll up to Dashboard/Progress views.
- **Tests:** Integration tests for difficulty-filtered resource queries, project status transitions (`planned` → `in_progress` → `completed`), DSA topic progress aggregation, and company disclaimer fields in API responses.

### Phase 5: AI Gateway (LiteLLM) & Context-Aware AI Mentorship Assistant
- **Objectives:** Integrate conversational mentorship (`prd.txt` FR-14) with resilient free-tier routing and zero-key fallback.
- **Deliverables:**
  - `litellm/config.yaml` configured for stateless single-worker mode (`--num_workers 1 --max_requests_before_restart 5000`) with `gemini/gemini-3.5-flash-lite` → `groq/openai/gpt-oss-20b` → `openrouter/free` (`drop_params: true`) → optional `ollama_chat/qwen2.5:3b`.
  - `mentor_service.py`: `MentorContextBuilder` (strips PII, injects student year/semester, career goal, top 5 skill gaps, next unlocked tasks, and bounded `<= 6` message history), `httpx` async client with timeout/retry, and `DeterministicMentorFallback` when LiteLLM is unreachable or API keys are unset.
  - Endpoints: `/api/v1/mentor/sessions` (`GET`/`POST`), `/api/v1/mentor/sessions/{id}/messages`, `/api/v1/admin/ai-config` (`GET`/`PUT`), `/api/v1/admin/ai-health`.
  - Frontend: `MentorChatPage` (suggested starter prompts from `prd.txt` FR-14, mode badge showing `AI Mentor` vs `Offline Grounded Mode`, clickable citations to student's roadmap tasks/resources) + Admin AI settings panel.
- **Verification Gate:** Chat works both *with* a live free-tier API key via LiteLLM *and* with all keys removed (`deterministic_fallback` returns accurate context-grounded next steps without crashing). Outbound LiteLLM payload verified PII-free.
- **Tests:** Unit tests verifying PII fields (`email`, `name`, `college`) are absent from outbound LLM prompts; mocked `httpx` tests for HTTP 429/500/timeout failover into deterministic fallback; integration tests for session persistence.

### Phase 6: Admin Console, End-to-End Verification & Demo Readiness
- **Objectives:** Complete Admin role capabilities (`prd.txt` §3.2), verify NFRs (security, performance, responsiveness, 16 GB RAM budget), and prepare final demo state.
- **Deliverables:**
  - Endpoints: `/api/v1/admin/users` (list, activate/deactivate, dev password reset), `/api/v1/admin/{careers,skills,resources,projects,companies}` CRUD, `/api/v1/admin/metrics` (system counts & seed health).
  - Frontend: `AdminPage` (tabbed CRUD for resources, career skills, projects, company profiles, user management, and AI routing mode), responsive audit across desktop/tablet/mobile widths.
  - Seeded demo accounts (`student.demo@pathpilot.local`, `admin.demo@pathpilot.local`) guarded by explicit dev/demo flag.
- **Verification Gate:**
  - Full `pytest` suite passes (0 failures).
  - Frontend `tsc --noEmit` and `npm run build` succeed cleanly.
  - Live browser walkthrough (Playwright or manual E2E script) verifies every `prd.txt` §18 acceptance criterion (1–12) plus Weekly Planner, DSA/Placement trackers, and AI Mentor fallback.
  - `docker stats` confirms total stack RAM stays within the 2.5 GB container ceiling on Windows 16 GB RAM.

---

## 5. Risks & Mitigations

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| **WSL2 / Docker OOM on 16 GB Windows** | High | High | Single-worker stateless LiteLLM (`--num_workers 1`), `mem_limit` on all containers, documented `.wslconfig` (`memory=4GB`), and optional host Ollama capped at `1B–3B Q4_K_M`. |
| **Free-tier LLM rate limits (Groq 8K TPM, OpenRouter 50 RPD, Gemini RPD)** | High | Medium | Primary Gemini `3.5-flash-lite` (250K TPM), compact context window (`<= 6` turns, `max_tokens=700`), automatic LiteLLM router failover, and instant FastAPI deterministic fallback. |
| **PII leakage to free-tier AI providers** | Medium | High | Strict `MentorContextBuilder` allowlist omits `name`, `email`, `college`, and free-text notes; unit-tested before Phase 5 sign-off. |
| **Prerequisite DAG cycle introduced via Admin CRUD** | Medium | Medium | Cycle-detection validation on Admin prerequisite save (`422 Unprocessable Entity` if cycle detected) + BFS cycle guard fallback inside `dag_sorter.py`. |
| **Stale external URLs or company hiring data** | Medium | Medium | `last_verified_at`, `source_attribution`, and `data_confidence` UI badges; Admin CRUD & periodic link-check hook. |
| **Password recovery without SMTP server** | High | Low | `APP_ENV=development` surfaces single-use hashed reset token/URL safely for local verification plus Admin reset capability; production mode requires SMTP config. |
| **Scope creep into non-MVP ML/scrapers** | Medium | High | Pure-Python rule/DAG engine locked for v1; external job scraping, live coding-platform sync, and ML model training deferred post-v1 per `prd.txt` §14 & §16. |
