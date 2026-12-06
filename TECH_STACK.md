# PathPilot — Technology Stack & Architecture Specification

**Status:** Approved Baseline (Phase 1 Architecture)  
**Target Platform:** Local-first Dockerized Web Application (optimized for Windows 11 with 16 GB RAM, Intel i5 / Ryzen 5, integrated GPU, ~5 concurrent demo users)  
**Reference Specification:** [prd.txt](file:///c:/Users/Galactus/OneDrive/Desktop/Pathpilot/prd.txt)

---

## 1. Stack Summary

| Layer | Selected Technology | Key Libraries / Versions | Primary Role |
|---|---|---|---|
| **Frontend** | React + TypeScript + Vite | React 19, TypeScript 5.x, Vite 6+, Tailwind CSS 4.x, React Router 7, Recharts 2.x/3.x, Lucide React | Responsive SPA, onboarding wizard, 8-semester roadmap UI, weekly planner, skill-gap charts, placement & DSA trackers, AI mentor chat |
| **Backend** | Python 3.12 + FastAPI | FastAPI 0.115+, Uvicorn, Pydantic v2, SQLAlchemy 2.0, Alembic, PyJWT, Argon2 (`pwdlib[argon2]` / `argon2-cffi`) or PBKDF2-HMAC, `httpx`, `pytest` | REST API (`/api/v1`), auth & RBAC, deterministic recommendation/DAG engine, AI gateway client, background-free synchronous/async persistence |
| **Database** | PostgreSQL 16 | `postgres:16-alpine`, `psycopg[binary]` (v3) | Normalized relational storage (36 tables), ACID progress & roadmap versioning, DAG prerequisite integrity |
| **Recommendation Engine** | Pure Python (No heavy ML runtime) | Python stdlib (`collections.deque`, `heapq`, `dataclasses`, `math`) | Deterministic rule engine, Kahn's topological sort, skill-gap calculation, weighted priority scoring, weekly hour budgeting |
| **AI Gateway** | LiteLLM Proxy (Stateless) | `ghcr.io/berriai/litellm:latest` (`--num_workers 1`) | Unified OpenAI-compatible proxy with automatic failover across free-tier cloud providers, optional local Ollama, and zero-key deterministic fallback |
| **Containerization** | Docker Compose + WSL2 | Docker Desktop on Windows (`.wslconfig` capped) | Reproducible multi-service orchestration with strict memory budgets |

---

## 2. Frontend Layer

- **Core Framework (`React` + `TypeScript`):** Strict TypeScript (`strict: true`) enforces shared API DTO contracts aligned with FastAPI Pydantic v2 schemas, eliminating runtime shape mismatches across the 10+ UI pages.
- **Build Tool (`Vite`):** Fast HMR in local development (`vite`) and compact static bundle output (`vite build`) served via Nginx or lightweight static container in production-like demo mode.
- **Styling (`Tailwind CSS`):** Utility-first responsive layout system supporting desktop, tablet, and mobile viewports (NFR-06) with a clean, low-bundle CSS footprint and zero runtime CSS-in-JS overhead.
- **Routing (`React Router`):** Declarative client-side routing with protected-route guards (`Student` vs `Admin`), explicit onboarding redirect when profile/assessment is incomplete, and dedicated routes for Dashboard, 8-Semester Roadmap, Weekly Planner, Skill Analysis, Projects & Resources, DSA Tracker, Internships & Hackathons, Placement Prep, Progress History, AI Mentor, and Admin Console.
- **Data Visualization (`Recharts`):** Composable SVG charts (RadarChart for skill-gap proficiency vs. target, BarChart/AreaChart for semester-wise completion and weekly study-hour allocation, Progress radial/bar indicators) matching `prd.txt` §6.1.
- **HTTP Client:** Lightweight typed `fetch` wrapper (no Axios dependency needed) with automatic bearer token attachment, silent refresh/401 handling, and structured RFC-like API error parsing.

---

## 3. Backend Layer

- **Runtime (`Python 3.12`):** Modern typing (`X | Y`, `typing.Self`), improved performance, and full compatibility with current `pydantic-core` and `psycopg` binary wheels (avoiding legacy 2024 `numpy`/`scikit-learn` wheel issues observed on newer Python versions).
- **Web Framework (`FastAPI` + `Pydantic v2`):** Automatic OpenAPI 3.1 contract generation, strict request/response schema validation (NFR-02), dependency-injected auth/DB sessions, and native `async` support for non-blocking `httpx` calls to LiteLLM.
- **ORM & Migrations (`SQLAlchemy 2.0` + `Alembic`):** Typed `Mapped[]` declarative models, explicit relationship loading (`selectinload` / `joinedload`) to prevent N+1 queries (NFR-01), and deterministic versioned schema migrations (`alembic upgrade head`) instead of ad-hoc `create_all()` or schema-push shortcuts.
- **Authentication & Password Hashing (`PyJWT` + `Argon2` / `PBKDF2`):**
  - **Tokens:** `PyJWT` issuing short-lived HS256 access tokens (e.g., 30 min) and refresh tokens (7 days) with role claims (`student`, `admin`).
  - **Password Hashing:** `pwdlib[argon2]` (wrapping `argon2-cffi`) or Python stdlib `hashlib.pbkdf2_hmac("sha256", ...)` with per-user cryptographic salt. *Rationale:* Classic `passlib` is unmaintained and suffers `bcrypt` ≥4.1 compatibility errors on Python 3.12; `pwdlib[argon2]` (OWASP-recommended Argon2id) or stdlib PBKDF2 avoids this cleanly.
  - **Password Recovery (No-SMTP Dev Mode):** Because local/academic demos typically lack an SMTP server, password reset issues a time-limited single-use hashed token stored in `password_reset_tokens`. When `SMTP_HOST` is unconfigured, the backend exposes an explicit dev-mode reset link/token response (only when `APP_ENV=development`) plus an Admin password-reset action, rather than silently failing email delivery.
- **HTTP Client (`httpx`):** Async pooled client with strict connect/read timeouts (e.g., 5s connect, 25s read) for calling LiteLLM (`/v1/chat/completions`), ensuring AI latency never blocks FastAPI's event loop.
- **Testing (`pytest`):** Unit tests for pure-Python recommendation/DAG/skill-gap logic, integration tests using FastAPI `TestClient` / `httpx.AsyncClient` against an isolated PostgreSQL test schema or rollback transaction, and mocked LiteLLM failure/fallback tests.

---

## 4. Database Layer: PostgreSQL 16

PathPilot uses **PostgreSQL 16** (`postgres:16-alpine`) with a **normalized relational schema** (36 core tables).

### Why PostgreSQL 16 (and why NOT `pgvector` or MongoDB)
1. **Relational Integrity for Academic Roadmaps & DAGs:** Prerequisites (`skill_prerequisites`, `task_prerequisites`), 4-year / 8-semester milestones, career-to-skill weightings, and user progress states require strict foreign-key constraints, composite uniqueness, and transactional consistency.
2. **Why No MongoDB:** MongoDB lacks multi-collection relational joins and strict schema/FK enforcement across 20+ interconnected entities (skills, prerequisites, roadmap versions, tasks, assessments, DSA problems, company drives), which leads to data drift and duplicated reference updates.
3. **Why No `pgvector`:** PathPilot's curated taxonomy (career paths, skills, aliases, tasks, resources, companies) is structured and bounded in size (tens of careers/skills, hundreds of tasks/resources). Exact relational joins plus normalized `skill_aliases` handle skill canonicalization deterministically with zero embedding-model API cost, zero vector index RAM overhead, and 100% explainable matching (NFR-08).
4. **Selective `JSONB`:** Used strictly for inherently variable payload metadata (e.g., assessment question options, AI mentor context snapshots, or rubric breakdown metadata) while keeping all queryable keys, weights, and foreign references first-class columns.

---

## 5. Local-First Recommendation Engine (Pure Python)

In accordance with `prd.txt` §6.4 and §9, PathPilot's MVP recommendation engine is **100% deterministic, transparent, and local-first** (pure Python, zero external API calls, zero Pandas/Scikit-learn dependency overhead). Every recommendation produces a structured human-readable explanation answering *what to do, why, which skill it improves, prerequisites, and next step* (NFR-08).

### 5.1 Skill-Gap Math & Missing-Evidence Policy
Using a consistent normalized proficiency scale of `0.0` to `100.0` (mapped from 0–5 rubric levels: `0 = Not Assessed`, `1 = Awareness (20)`, `2 = Beginner (40)`, `3 = Intermediate (60)`, `4 = Proficient (80)`, `5 = Job-Ready (100)`):

$$\text{SkillGap}(s) = \max\bigl(0,\ \text{RequiredLevel}(s, c) - \text{CurrentLevel}(s)\bigr)$$

- **Evidence Separation:** `student_skills` tracks `assessment_status` (`not_assessed`, `self_reported`, `verified_quiz`). Unassessed required skills are explicitly flagged as `"Not Assessed (Diagnostic Needed)"` rather than conflated with a verified `0%` score.
- **Mastery Guard (`prd.txt` §8.3):** Marking a roadmap task `completed` updates task progress and unlocks dependent tasks, **not** automatic skill mastery; skill proficiency increases only via quiz/assessment submission or explicit evidence verification.

### 5.2 Prerequisite DAG Ordering (Kahn's Topological Sort)
- Skills and roadmap task templates form a Directed Acyclic Graph (DAG) via `task_prerequisites(task_id, prerequisite_task_id)`.
- **Kahn's Algorithm (BFS Topological Sort):**
  1. Compute in-degree for all candidate tasks relevant to the student's target career and remaining semesters.
  2. Seed a priority queue (heap) with zero-in-degree tasks (or tasks whose prerequisites are already `completed`).
  3. Pop the highest-priority unlocked task, assign it to the earliest feasible semester (`>= student.current_semester` respecting task `recommended_semester_min/max`), and decrement dependents' in-degrees.
  4. **Cycle Guard:** If a cycle exists in admin-edited seed data (`processed < total`), emit a diagnostic warning log and fall back to `(recommended_semester, priority_score)` ordering so generation never deadlocks.

### 5.3 Weighted Priority Scoring
Candidate tasks are ranked using the configurable weighted formula from `prd.txt` §9.3:

$$\text{PriorityScore} = w_1 \cdot \text{CareerRelevance} + w_2 \cdot \text{SkillGap} + w_3 \cdot \text{PrerequisiteImportance} + w_4 \cdot \text{AcademicRelevance} + w_5 \cdot \text{TimeFeasibility}$$

- Default configurable weights (`config/scoring_weights.py`, exposed read-only in explanations and tunable by Admin):
  - $w_1 = 0.30$ (**Career Relevance:** target career-skill priority weight)
  - $w_2 = 0.25$ (**Skill Gap:** normalized gap $\text{SkillGap}(s) / 100$)
  - $w_3 = 0.20$ (**Prerequisite Importance:** normalized out-degree / downstream tasks unlocked)
  - $w_4 = 0.15$ (**Academic Relevance:** proximity between `student.current_semester` and task target semester, plus internship/placement season urgency in Sems 5–8)
  - $w_5 = 0.10$ (**Time Feasibility:** penalty if `estimated_hours` exceeds 2 weeks of `available_hours_per_week`)

### 5.4 Weekly Hour Budgeting (Adaptive Weekly Planner)
- Takes the student's `available_hours_per_week` (e.g., 10 hrs/week) and active/unlocked tasks from the current semester.
- Greedily packs highest-priority unlocked tasks (and/or fractional task chunks of 1–3 hours) into weekly `weekly_plan_items` without exceeding `available_hours_per_week`.
- Automatically flags **overload** if mandatory semester coursework/prerequisites exceed remaining weekly capacity, recommending scope deferral or hour adjustment (mitigating excessive workload risk in `prd.txt` §17).

---

## 6. AI Gateway & Free-Tier Provider Strategy

PathPilot decouples conversational AI mentorship and optional explanation enrichment from core roadmap functionality via a stateless **LiteLLM Proxy** container.

### 6.1 LiteLLM Proxy Configuration (Windows 16 GB RAM)
- **Container Image:** `ghcr.io/berriai/litellm:latest` (or pinned semver tag e.g. `1.84.0`; runs non-root UID/GID `65532:65532` by default; deprecated `main-stable` and `litellm-non_root` tags are avoided).
- **Stateless Mode:** Mounted read-only `litellm/config.yaml` (`/app/config.yaml:ro`) using `LITELLM_MASTER_KEY` only—**no extra Postgres or Redis instance** needed for ~5 demo users (virtual keys and DB spend tracking are intentionally omitted to save RAM).
- **Single-Worker Bounds:** Launched with `--num_workers 1 --max_requests_before_restart 5000` (each additional worker consumes ~1.5–2 GB RAM).

### 6.2 Verified Free-Tier Provider Routing & Fallbacks
Providers are ordered in a LiteLLM router group (`mentor-chat`) with automatic fallback on HTTP 429/5xx/timeout:

| Priority | Provider & LiteLLM Model ID | Verified Late-2026 Free-Tier Limits | Notes & Constraints |
|---|---|---|---|
| **1 (Primary)** | **Google Gemini:** `gemini/gemini-3.5-flash-lite` (fallback: `gemini/gemini-2.5-flash-lite`) | ~15 RPM, 250,000 TPM, 500 RPD (`2.5-flash-lite`: ~1,000 RPD) | 1M context. `gemini-2.5-flash` is deprecated (auto-routes to `3.5-flash-lite`). High TPM prevents truncation on context-rich mentor prompts. Global free tier permits Google training use—strict PII minimization required. |
| **2 (Fast Backup)** | **Groq:** `groq/openai/gpt-oss-20b` (alt: `groq/qwen/qwen3.8-27b`) | 30 RPM, 1,000 RPD, **8,000 TPM**, 200,000 TPD | ~1,000 tps, 131K ctx. `llama-3.1-8b-instant` & `llama-3.3-70b-versatile` were retired from free/dev tiers on **2026-08-16**. Because 8,000 TPM fills quickly across ~5 users, cap prompt history (`<= 6` recent turns) and `max_tokens: 700`. Does not train on customer prompts. |
| **3 (Tertiary Cloud)** | **OpenRouter:** `openrouter/free` (or `openrouter/qwen/qwen3.8-27b:free`, `openrouter/google/gemma-4-31b-it:free`) | 20 RPM, 50 RPD (<$10 lifetime credits) or 1,000 RPD (>=$10 credits) | **Must set `drop_params: true`** in `litellm/config.yaml` to accommodate upstream free-provider parameter variance. Enable OpenRouter ZDR/no-training privacy filters on account. |
| **4 (Optional Local)** | **Ollama (Host CPU):** `ollama_chat/qwen2.5:3b` or `ollama_chat/llama3.2:1b` (`Q4_K_M`) | Unlimited local (CPU speed: ~10–40 tok/s) | Use `ollama_chat/` (supports `/api/chat` & streaming) with `api_base: http://host.docker.internal:11434` and 4K–8K context cap. `llama3.2:1b` (~2.0–2.5 GB RAM) or `qwen2.5:3b` (~3.0–4.0 GB RAM). **Do not run 7B+ models** concurrently with Docker + browser on 16 GB RAM. |
| **5 (Always-On)** | **No-Key Deterministic Fallback** (in FastAPI) | Unlimited, 0 ms network dependency | If all LiteLLM providers fail, time out, or no API keys are configured, FastAPI's `MentorService` returns structured, grounded answers directly from the student's DB roadmap, top skill gaps, next unlocked tasks, and curated FAQ templates—explicitly labeled `mode: "deterministic_fallback"`. |

### 6.3 Grounding & PII Minimization Policy
- **PII Stripping:** Before sending any payload to LiteLLM, `MentorContextBuilder` **excludes** student `name`, `email`, `college`, and free-text personal `notes`. Only anonymized academic stage (`year`, `semester`), `career_goal`, top 5 `skill_gaps`, current `next_unlocked_tasks`, and bounded recent conversation turns are included.
- **Anti-Hallucination Grounding (`prd.txt` FR-14 & §11):** Prompts inject approved DB task/resource IDs and instruct the model to qualify unverified company hiring details as approximate/subject to change.
- **Runtime Admin Config:** Administrators can toggle AI enabled/disabled, inspect active provider health, and select preferred routing mode (`cloud_auto`, `local_ollama`, `deterministic_only`) stored in `ai_provider_configs` (API keys themselves remain in `.env` / environment variables, never exposed in plaintext GET responses).

---

## 7. Docker & Windows 16 GB RAM Optimization

Running Windows 11 + browser + Docker Desktop (WSL2) + 4 containers on 16 GB physical RAM requires explicit memory caps.

### 7.1 Recommended Host `.wslconfig` (`C:\Users\<username>\.wslconfig`)
```ini
[wsl2]
memory=4GB
swap=1GB
processors=4
autoMemoryReclaim=gradual
```
*(Caps the entire `vmmemWSL` VM at 4 GB RAM instead of Windows' default 50%–80%, leaving ~12 GB for Windows OS, IDE/browser, and optional host Ollama `llama3.2:1b`.)*

### 7.2 Container Resource Budget (`docker-compose.yml`)

| Service | Image / Base | Memory Limit (`mem_limit`) | Expected Idle / Active RAM |
|---|---|---|---|
| `postgres` | `postgres:16-alpine` | `512m` | ~60–150 MB (`shared_buffers=128MB`) |
| `backend` | `python:3.12-slim` (FastAPI) | `512m` | ~90–180 MB |
| `frontend` | `node:20-alpine` (dev) / `nginx:alpine` (prod) | `512m` | ~40 MB (prod) / ~250 MB (Vite dev) |
| `litellm` | `ghcr.io/berriai/litellm:latest` (`--num_workers 1`) | `1024m` | ~180–350 MB (headroom for streaming spikes) |
| **Total Docker Stack** | — | **~2.5 GB ceiling** | **~400–930 MB typical active** |
| **Optional Host Ollama** | Native Windows Ollama (`llama3.2:1b` or `qwen2.5:3b`) | Host-managed | ~2.0–4.0 GB only when loaded |

- **No-Docker Fallback:** Developers on constrained laptops can also run PostgreSQL locally (or SQLite only if needed, though PostgreSQL 16 is primary) and launch `uvicorn` + `vite` natively without Docker, using the built-in deterministic AI fallback with zero extra RAM overhead.
