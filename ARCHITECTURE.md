# PathPilot — System Architecture

PathPilot is designed as a **local-first, client-server modular monolith** optimized for reliability, explainability, strict relational integrity, and low memory overhead (~2.5 GB container RAM on a 16 GB Windows/WSL2 host).

---

## 1. High-Level System Topology

```mermaid
flowchart TB
    Browser["Browser (React 19 + Vite + Tailwind + Recharts)"]
    Nginx["frontend: Nginx Static + Reverse Proxy (:3000 -> :80)"]
    API["backend: FastAPI Modular Monolith (:8000 /api/v1)"]
    Engine["Pure-Python Deterministic Engine (Skill-Gap, Kahn DAG, 5-Factor Scorer, Roadmap, Weekly Planner)"]
    PG["postgres: PostgreSQL 16 Alpine (:5432, 36 Tables)"]
    LiteLLM["litellm: Stateless AI Gateway (:4000, 1 Worker)"]
    Cloud["Free-Tier Cloud LLMs (Gemini 3.5 Flash-Lite / Groq / OpenRouter)"]
    Ollama["Optional Local Ollama (:11434 Host or local-ai Profile)"]

    Browser -->|"HTTP :3000"| Nginx
    Nginx -->|"Static dist/ SPA"| Browser
    Nginx -->|"/api/* proxy_pass"| API
    API --> Engine
    API -->|"SQLAlchemy 2.0 + psycopg v3"| PG
    API -->|"/v1/chat/completions (PII-stripped)"| LiteLLM
    LiteLLM -->|"Primary -> Fallbacks"| Cloud
    LiteLLM -.->|"Optional local_ollama mode"| Ollama
    API -.->|"Always-on Zero-Key Fallback"| Engine
```

### Architectural Rationale
1. **Modular Monolith over Microservices:** Keeps deployment, transactional consistency, and local debugging simple while enforcing strict internal boundaries (`api/v1` → `services` → `engine` / `models`).
2. **Local-First Deterministic Core:** All core student workflows (assessments, skill-gap math, 8-semester roadmap generation, prerequisite locking, and weekly study planning) execute deterministically in pure Python with zero external API dependencies.
3. **Stateless AI Gateway:** Isolates volatile external LLM APIs behind a single-worker LiteLLM proxy (`litellm/config.yaml`) backed by an always-available `DeterministicMentorFallback` inside FastAPI.

---

## 2. Backend Layered Architecture (`backend/app/`)

| Layer | Directory / Files | Responsibility |
|---|---|---|
| **API Transport** | `app/api/v1/*.py`, `app/api/v1/router.py` | 15 domain routers mounted under `/api/v1`, OpenAPI docs (`/docs` in dev), dependency injection |
| **Contracts (DTOs)** | `app/schemas/*.py` | Strict Pydantic v2 request/response validation and serialization |
| **Service Layer** | `app/services/*.py` | Transactional business workflows (`auth`, `profile`, `assessment`, `roadmap`, `planner`, `dashboard`, `tracker`, `mentor`, `admin`) |
| **Deterministic Engine** | `app/engine/*.py` | Pure-Python domain algorithms decoupled from SQLAlchemy ORM models |
| **Persistence (ORM)** | `app/models/*.py`, `alembic/` | 36 SQLAlchemy 2.0 `Mapped[]` tables across 8 modules; versioned migrations via Alembic |
| **Core Infrastructure** | `app/core/` (`config.py`, `database.py`, `security.py`, `exceptions.py`) | Pydantic `BaseSettings`, SQLAlchemy engine/session factory, PBKDF2/JWT/RBAC, uniform error payloads |
| **Seed & Validation** | `app/seeds/seed_runner.py`, `app/seeds/data/` | Idempotent catalog/demo seeders with Kahn DAG acyclicity and career weight sum assertions |

### API v1 Route Surface (`backend/app/api/v1/`)
- **Health (`main.py`):** `GET /api/v1/health`, `GET /health`
- **Auth (`auth.py`):** `/api/v1/auth/{register,login,refresh,logout,me,forgot-password,reset-password}`
- **Profiles & Catalog (`profiles.py`, `careers.py`):** `GET|PUT /api/v1/profiles/me`, `GET /api/v1/careers`, `GET /api/v1/careers/{slug_or_id}`, `GET /api/v1/skills`
- **Assessments (`assessments.py`):** `GET /api/v1/assessments/onboarding`, `GET /api/v1/assessments/latest`, `POST /api/v1/assessments/{assessment_id}/submit`
- **Skills, Roadmaps & Dashboard (`skills.py`, `roadmaps.py`, `planner.py`, `dashboard.py`):**
  - `GET /api/v1/skills/analysis`
  - `POST /api/v1/roadmaps/generate`, `GET /api/v1/roadmaps/current`, `PATCH /api/v1/roadmaps/tasks/{task_id}/progress`
  - `GET /api/v1/planner/weekly`, `POST /api/v1/planner/weekly/generate`, `PATCH /api/v1/planner/weekly/items/{item_id}`
  - `GET /api/v1/dashboard`
- **Career Prep Trackers (`resources.py`, `projects.py`, `dsa.py`, `opportunities.py`, `placements.py`):**
  - `GET /api/v1/resources`
  - `GET /api/v1/projects`, `PATCH /api/v1/projects/{project_id}/status`
  - `GET /api/v1/dsa/topics`, `PATCH /api/v1/dsa/problems/{problem_id}/status`
  - `GET /api/v1/opportunities`, `PATCH /api/v1/opportunities/{opportunity_id}/progress`
  - `GET /api/v1/placements/companies`, `PATCH /api/v1/placements/companies/{company_id}/prep`
- **AI Mentor & Admin (`mentor.py`, `admin.py`):**
  - `GET|POST /api/v1/mentor/sessions`, `GET|POST /api/v1/mentor/sessions/{session_id}/messages`
  - `GET|PUT /api/v1/admin/ai-config`, `GET /api/v1/admin/ai-health`, `GET /api/v1/admin/metrics`, `GET /api/v1/admin/users`, `PATCH /api/v1/admin/users/{user_id}`, plus CRUD (`POST`/`PUT`/`DELETE`) for `resources`, `projects`, `companies`, and `careers`

---

## 3. Database Architecture (8 Domains, 36 PostgreSQL Tables)

PathPilot uses **PostgreSQL 16** (`postgres:16-alpine`) rather than MongoDB or `pgvector`. Relational foreign keys enforce prerequisite DAG integrity, composite uniqueness, and transactional progress updates, while `skill_aliases` provides exact deterministic skill canonicalization without vector index RAM overhead.

| Domain Module (`backend/app/models/`) | Tables (`__tablename__`) | Count | Core Responsibility |
|---|---|---|---|
| **1. Users & Auth** (`user.py`) | `users`, `password_reset_tokens`, `student_profiles` | 3 | Accounts, roles (`student`/`admin`), single-use SHA-256 reset tokens, academic year/sem & capacity |
| **2. Taxonomy** (`taxonomy.py`) | `career_paths`, `skills`, `skill_aliases`, `career_skills`, `skill_prerequisites` | 5 | Career tracks, canonical skills, aliases, weighted career requirements, skill prerequisite DAG |
| **3. Assessments** (`assessment.py`) | `student_skills`, `assessments`, `assessment_questions`, `assessment_attempts`, `assessment_responses` | 5 | Diagnostic quizzes (MCQ, multi-select, self-rating), attempt grading, verified vs. unassessed skill state |
| **4. Roadmaps & Progress** (`roadmap.py`) | `task_templates`, `task_prerequisites`, `roadmaps`, `roadmap_tasks`, `roadmap_task_dependencies`, `student_progress` | 6 | Master task catalog & DAG, versioned student roadmaps, per-task dependencies, task status/hours/notes |
| **5. Weekly Planner** (`planner.py`) | `weekly_plans`, `weekly_plan_items` | 2 | Weekly hour budgets, overload flags, day-slotted (`mon`–`sun`, `flexible`) scheduled items |
| **6. Resources & Projects** (`resources.py`) | `learning_resources`, `projects`, `project_skills`, `student_projects` | 4 | Curated free/paid resources, capstone projects, project-skill mappings, student portfolio tracking |
| **7. Career Prep** (`career_prep.py`) | `dsa_topics`, `dsa_problems`, `student_dsa_progress`, `opportunities`, `student_opportunity_progress`, `company_profiles`, `student_company_prep` | 7 | Ordered DSA roadmap & problems, internship/hackathon checklists, sourced company hiring profiles |
| **8. AI Mentor & Telemetry** (`mentor.py`) | `ai_chat_sessions`, `ai_chat_messages`, `ai_provider_configs`, `recommendation_logs` | 4 | Chat sessions, grounded messages (`provider_used`, `mode`), runtime AI config, recommendation snapshots |

**Total:** **36 tables** across **8 domain modules**, managed via [backend/alembic/versions/0001_initial_schema.py](file:///c:/Users/Galactus/OneDrive/Desktop/Pathpilot/backend/alembic/versions/0001_initial_schema.py).

---

## 4. Local-First Deterministic Engine (`backend/app/engine/`)

```mermaid
flowchart LR
    Profile["StudentProfile + StudentSkills"] --> Gap["1. skill_gap.py: compute_skill_analysis()"]
    Catalog["TaskTemplates + TaskPrerequisites"] --> Scorer["2. scorer.py: 5-Factor score_task()"]
    Gap --> Scorer
    Scorer --> DAG["3. dag_sorter.py: Kahn BFS Topological Sort"]
    DAG --> Builder["4. roadmap_builder.py: 8-Semester Allocation"]
    Builder --> Unlock["compute_unlocked_and_next_actions()"]
    Unlock --> Planner["5. weekly_planner.py: Greedy Hour-Budget Packer"]
```

### 4.1 Skill-Gap Analyzer (`skill_gap.py`)
- **Formula:** $\text{SkillGap}(s) = \max(0,\ \text{RequiredLevel}(s, c) - \text{CurrentLevel}(s))$ on a `0–100` scale.
- **Not Assessed vs. 0% Policy:** When `assessment_status == "not_assessed"` or `proficiency_level is None`, `current_level` stays `None`, `needs_assessment = True`, and the skill gap equals `required_level`—preventing unassessed skills from masquerading as verified `0%` scores.
- **Priority Buckets (`_classify_bucket`):** Classifies each skill into `critical_gap`, `focus_next`, `on_track`, or `exceeds`.
- **Weighted Readiness:** Computes `overall_readiness_percent` weighted by `CareerSkill.priority_weight` and evaluates `prerequisites_met` against `SkillPrerequisite` edges (`prereq_min_proficiency = 50`).

### 4.2 Kahn's DAG Topological Sorter (`dag_sorter.py`)
- Uses a `heapq` min-heap keyed by `(recommended_semester_min, -priority_score, slug, id)` so unlocked tasks appear in academic order with higher-priority items scheduled earlier.
- **Cycle Resilience:** If seed or admin-edited edges introduce a cycle or self-loop, `_find_cycle_participants()` isolates cyclic nodes and deterministically breaks incoming edges (`cycle_broken=True`), guaranteeing roadmap generation never deadlocks.

### 4.3 5-Factor Priority Scorer & Structured Explanations (`scorer.py`)
Computes normalized `[0.0, 1.0]` factors combined using configurable weights (`ScoringWeights`, validated to sum to `1.0`):

$$\text{PriorityScore} = 0.30 \cdot \text{CareerRelevance} + 0.25 \cdot \text{SkillGap} + 0.20 \cdot \text{PrerequisiteImportance} + 0.15 \cdot \text{AcademicRelevance} + 0.10 \cdot \text{TimeFeasibility}$$

Every task receives a deterministic `StructuredExplanation` containing `what_to_do`, `why_recommended`, `skill_developed`, `prerequisites_needed`, `estimated_effort`, `what_next`, and `score_breakdown`.

### 4.4 8-Semester Roadmap Builder & Mastery Guard (`roadmap_builder.py`)
- Expands career-aligned tasks with the transitive closure of their `TaskPrerequisite` ancestors so no dependency is orphaned.
- Marks a task `is_mandatory=True` if it maps to a mandatory career skill or is a transitive prerequisite of one.
- Computes balanced per-semester capacity:
  $$\text{target\_sem\_budget} = \max\Bigl(40,\ \text{available\_hours\_per\_week} \times 14,\ \Bigl\lceil \frac{\text{remaining\_hours}}{\text{remaining\_semesters}} \Bigr\rceil\Bigr)$$
- Schedules incomplete tasks into semesters `current_semester..8` while enforcing `task.semester >= max(prereq.semester)`, keeping catch-up prerequisites actionable in the student's active semester rather than buried in Semester 1.
- **Mastery Guard:** `compute_unlocked_and_next_actions()` recalculates `is_unlocked` and top-5 `next_actions` on task status updates with `skill_proficiency_mutated=False`—completing a task checkbox never inflates verified skill proficiencies.

### 4.5 Weekly Hour-Budgeted Planner (`weekly_planner.py`)
- Filters exclusively to `is_unlocked=True` and `status != "completed"` tasks from `semester <= current_semester` (falling back to future semesters once current tasks are complete).
- Sorts by urgency (`needs_revision`, `is_urgent`, `in_progress`, `is_mandatory`, `-priority_score`).
- Performs a **two-pass greedy allocation** in `0.5`-hour increments across `_SLOT_ROTATION` (`mon`, `wed`, `fri`, `sat`, `tue`, `thu`, `sun`, `flexible`) within `budget_hours`.
- Sets `is_overloaded=True` with a descriptive `overload_warning` when either `urgent_mandatory_hours > budget_hours` or `current_sem_mandatory_hours / semester_weeks > budget_hours`.

---

## 5. LiteLLM Gateway, PII Minimization & Fallback (`mentor_service.py`)

### Routing Chain ([litellm/config.yaml](file:///c:/Users/Galactus/OneDrive/Desktop/Pathpilot/litellm/config.yaml))
1. **Primary:** `mentor-chat` → `gemini/gemini-3.5-flash-lite` (`GEMINI_API_KEY`)
2. **Fast Backup:** `mentor-groq-oss` → `groq/openai/gpt-oss-20b` (`GROQ_API_KEY`)
3. **Secondary Groq:** `mentor-groq-qwen` → `groq/qwen/qwen3.8-27b` (`GROQ_API_KEY`)
4. **Tertiary Cloud:** `mentor-openrouter` → `openrouter/free` (`OPENROUTER_API_KEY`, `drop_params: true`)
5. **Optional Local:** `mentor-ollama` → `ollama_chat/qwen2.5:3b` (configurable via `routing_mode="local_ollama"`)
6. **Always-On Fallback:** `DeterministicMentorFallback` in FastAPI (`mode="deterministic_fallback"`, `provider_used="deterministic"`)

### Strict PII Stripping (`MentorContextBuilder`)
Before calling LiteLLM, `MentorContextBuilder.build()` intentionally **omits** `user.name`, `user.email`, `profile.college`, `profile.career_objectives`, and `student_progress.notes`. Outbound prompts contain only anonymized academic stage (`academic_year`, `current_semester`, `programming_experience`, `available_hours_per_week`), `target_career_name`, top 5 `top_skill_gaps`, top 5 `top_unlocked_tasks`, up to 4 `recommended_resources`, and bounded `recent_turns` (`max_context_turns`, default `6`).

---

## 6. Security, Authentication & RBAC (`core/security.py`, `core/exceptions.py`)

- **Password Hashing:** `PBKDF2-HMAC-SHA256` (`260,000` iterations, 16-byte random salt, constant-time `hmac.compare_digest` verification).
- **JWT Tokens:** PyJWT HS256 access tokens (`30 min` default, `type="access"`) and refresh tokens (`7 days` default, `type="refresh"`) carrying `sub`, `role`, `iat`, `exp`, and `jti`.
- **Password Recovery:** Cryptographic single-use tokens stored as `SHA-256` digests in `password_reset_tokens` with expiry enforcement and automatic invalidation of prior unused tokens upon reset.
- **RBAC Enforcement:** `get_current_user` validates active users from Bearer JWTs (`401`/`403`); `require_admin` and `require_roles(...)` guard `/api/v1/admin/*` endpoints.
- **Uniform Error Envelope:** `register_exception_handlers` formats `AppException`, `HTTPException`, `RequestValidationError`, and `500` errors consistently as `{"detail": ..., "error": {"code": ..., "message": ..., "details": ...}}`.

---

## 7. Frontend Architecture (`frontend/src/`)

- **Router & Guards (`App.tsx`):** Public routes (`/`, `/auth`) and authenticated `RequireAuth` routes (`/onboarding`, `/profile`, `/dashboard`, `/roadmap`, `/planner`, `/skills`, `/progress`, `/projects-resources`, `/dsa`, `/opportunities`, `/placements`, `/mentor`, plus admin-only `/admin`). Incomplete student profiles automatically redirect to `/onboarding`.
- **Auth State & Token Refresh (`AuthContext.tsx`, `api/client.ts`):** Stores JWT pair in `localStorage` and transparently deduplicates concurrent refresh calls (`refreshPromise`) on HTTP `401`.
- **Layout & Explainability (`AppShell.tsx`, `TaskExplanationPanel.tsx`):** Responsive sidebar/mobile drawer navigation displaying academic stage, target career, and weekly hour budget, plus interactive task explanation drawers showing the 5-factor score breakdown.
- **Visualizations:** Built with **Recharts** (`RadarChart`, `BarChart`, progress indicators) across Dashboard, Skill Analysis, and Progress views.
