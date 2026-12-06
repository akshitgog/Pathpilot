# PathPilot

**PathPilot** is an adaptive, local-first, 4-year (8-semester) academic and career mentorship platform for undergraduate engineering (B.Tech) students. It converts fragmented college-to-career advice into a structured, prerequisite-ordered, hour-budgeted roadmap backed by explainable skill-gap analysis, placement preparation trackers, and a context-aware AI mentor with zero-key deterministic fallback.

---

## Key Distinctive Features

1. **4-Year / 8-Semester Adaptive Roadmap:** Generates a semester-by-semester plan tailored to the student's current academic year (1–4), current semester (1–8), target career path (9 seeded tracks), baseline skills, and weekly study hours—preventing catch-up tasks for upper-year students from being buried in past semesters.
2. **Normalized Prerequisite DAG & Kahn's Topological Ordering:** Models skill and task dependencies as Directed Acyclic Graphs (DAGs) sorted via Kahn's BFS topological sort with deterministic priority tie-breaking and cycle-detection fallback so advanced milestones remain locked until prerequisites are completed.
3. **Explainable Skill-Gap Analysis & 5-Factor Priority Scoring:** Computes $\text{SkillGap}(s) = \max(0, \text{RequiredLevel} - \text{CurrentLevel})$, explicitly distinguishes **Not Assessed** from a verified **0%** proficiency, and scores every task across 5 weighted factors (Career Relevance `0.30`, Skill Gap `0.25`, Prerequisite Importance `0.20`, Academic Relevance `0.15`, Time Feasibility `0.10`) with human-readable structured explanations.
4. **Adaptive Weekly Study Planner & Overload Detection:** Packs top unlocked tasks into 0.5-hour increments within the student's `available_hours_per_week` budget across day slots (`mon`–`sun`, `flexible`) and flags workload overload when mandatory catch-up or semester pace exceeds capacity.
5. **Evidence-Based Progress & Mastery Guard:** Task completion updates roadmap progress and unlocks downstream tasks *without* inflating verified skill proficiencies; skill scores update only through diagnostic/reassessment submissions.
6. **Unified Career & Placement Readiness Hub:** Connects ordered DSA topic & problem sheets, beginner-friendly learning resources, portfolio project tracking, internship/hackathon checklists with readiness match indicators, and company placement profiles (with explicit sourced/approximate disclaimers).
7. **Context-Aware AI Mentor with Free-Tier LiteLLM & Zero-Key Fallback:** Routes mentor chats through a stateless LiteLLM gateway (Gemini, Groq, OpenRouter free tiers, or optional local Ollama) using strictly **PII-stripped** live academic context, and seamlessly degrades to `DeterministicMentorFallback` when offline or when no API keys are configured.

---

## Tech Stack

| Layer | Technology | Details |
|---|---|---|
| **Frontend** | React 19, TypeScript 5.8, Vite 6.3, Tailwind CSS 4.1 | React Router 7, Recharts 3, Lucide React, typed `fetch` API client with JWT refresh |
| **Backend** | Python 3.12, FastAPI, Pydantic v2, SQLAlchemy 2.0, Alembic | Modular monolith (`/api/v1`), PyJWT (HS256), PBKDF2-HMAC-SHA256, `httpx`, `pytest` |
| **Database** | PostgreSQL 16 (`postgres:16-alpine`) | 36 normalized tables across 8 domains via `psycopg[binary]` (v3) |
| **Engine** | Pure Python stdlib (`heapq`, `collections`, `math`) | Deterministic Skill-Gap, Kahn's DAG Sort, 5-Factor Scorer, Roadmap Builder, Weekly Planner |
| **AI Gateway** | LiteLLM Proxy (`ghcr.io/berriai/litellm:latest`) | Stateless single-worker proxy (`--num_workers 1`) + built-in FastAPI deterministic fallback |
| **Containers** | Docker Compose + Nginx (`nginx:alpine`) | Core stack capped near ~2.5 GB container RAM; optimized for 16 GB Windows/WSL2 hosts |

---

## Quick Start (Docker Compose)

> **Zero-Key Ready:** All core features—including authentication, onboarding, diagnostic assessment, 8-semester roadmap, weekly planner, skill-gap analysis, DSA/project/opportunity/placement trackers, Admin Console, and the offline deterministic AI Mentor—work out of the box with **no external API keys**.

1. **Create your environment file:**
   ```bash
   cp .env.example .env
   ```
   *(Optional)* Add a free-tier `GEMINI_API_KEY`, `GROQ_API_KEY`, or `OPENROUTER_API_KEY` to `.env` if you want live cloud LLM responses in the AI Mentor.

2. **Build and start the stack:**
   ```bash
   docker compose up -d --build
   ```
   On startup, `backend/entrypoint.sh` automatically runs `alembic upgrade head`, executes the idempotent seeder (`python -m app.seeds.seed_runner`), and launches Uvicorn on port `8000`.

3. **Open the application:**
   - **Frontend Web App (Nginx):** [http://localhost:3000](http://localhost:3000) *(proxies `/api/*` to `backend:8000`)*
   - **Backend Swagger UI (Dev mode):** [http://localhost:8000/docs](http://localhost:8000/docs)
   - **Backend Health Check:** [http://localhost:8000/api/v1/health](http://localhost:8000/api/v1/health)
   - **LiteLLM Gateway:** `http://localhost:4000`

4. **Stop the stack:**
   ```bash
   docker compose down
   ```

For manual local Python + Vite setup, Windows `.wslconfig` memory tuning, and troubleshooting, see [SETUP_GUIDE.md](file:///c:/Users/Galactus/OneDrive/Desktop/Pathpilot/SETUP_GUIDE.md).

---

## Demo Accounts

In development mode (`APP_ENV=development` or `SEED_DEMO_USERS=true`), `python -m app.seeds.seed_runner` seeds two ready-to-use demo accounts:

| Role | Email | Password | Seeded State |
|---|---|---|---|
| **Student (Demo)** | `student.demo@pathpilot.dev` | `DemoStudent@2026` | Year 2 / Semester 3 B.Tech CSE targeting **SDE** (`14 hrs/week`), 8 baseline skills, onboarding complete |
| **Admin (Demo)** | `admin.demo@pathpilot.dev` | `DemoAdmin@2026` | Full Admin Console access (`/admin`) for AI provider routing, user management, and catalog CRUD |

> **Security Note:** Demo user seeding is automatically disabled when `APP_ENV=production` unless `SEED_DEMO_USERS=true` is explicitly set.

---

## Optional Local AI (Ollama)

To run a lightweight local LLM instead of cloud free-tier APIs on a 16 GB RAM machine:

- **Option A — Native Host Ollama (Recommended on Windows 16 GB RAM):**
  1. Install Ollama natively on your host and pull a compact `Q4_K_M` model:
     ```bash
     ollama pull qwen2.5:3b
     # or smaller (~2-2.5 GB RAM):
     ollama pull llama3.2:1b
     ```
  2. Uncomment the `mentor-ollama` entry in [litellm/config.yaml](file:///c:/Users/Galactus/OneDrive/Desktop/Pathpilot/litellm/config.yaml) (which targets `http://host.docker.internal:11434`).
  3. Restart LiteLLM (`docker compose up -d litellm`), sign in as Admin (`admin.demo@pathpilot.dev`), and set **AI Routing Mode** to `local_ollama` in `/admin`.

- **Option B — Containerized Ollama Profile:**
  ```bash
  docker compose --profile local-ai up -d
  ```
  Update `OLLAMA_API_BASE=http://ollama:11434` in `.env` and `api_base` in [litellm/config.yaml](file:///c:/Users/Galactus/OneDrive/Desktop/Pathpilot/litellm/config.yaml) if running Ollama inside Docker (`3072m` memory limit).

---

## Repository & Deliverables Index

| Document / Directory | Purpose |
|---|---|
| [SETUP_GUIDE.md](file:///c:/Users/Galactus/OneDrive/Desktop/Pathpilot/SETUP_GUIDE.md) | Windows/Linux/macOS Docker & manual local setup, `.env` keys, `.wslconfig`, migrations, and troubleshooting |
| [ARCHITECTURE.md](file:///c:/Users/Galactus/OneDrive/Desktop/Pathpilot/ARCHITECTURE.md) | Modular monolith design, 36-table PostgreSQL schema, deterministic algorithms, LiteLLM & PII design, RBAC |
| [PROJECT_DOCUMENTATION.md](file:///c:/Users/Galactus/OneDrive/Desktop/Pathpilot/PROJECT_DOCUMENTATION.md) | Comprehensive B.Tech final-year project report (Problem Statement, Objectives, Design, 20 Modules, Testing, Future Scope) |
| [prd.txt](file:///c:/Users/Galactus/OneDrive/Desktop/Pathpilot/prd.txt) | Original Project Requirements Specification (PRS v1.0) |
| [REQUIREMENTS_ANALYSIS.md](file:///c:/Users/Galactus/OneDrive/Desktop/Pathpilot/REQUIREMENTS_ANALYSIS.md) | Detailed functional (`FR-01`–`FR-19`) and non-functional (`NFR-01`–`NFR-08`) analysis |
| [FEATURE_MATRIX.md](file:///c:/Users/Galactus/OneDrive/Desktop/Pathpilot/FEATURE_MATRIX.md) | Requirement-to-module traceability matrix (20 core modules & 7 distinctive features) |
| [TECH_STACK.md](file:///c:/Users/Galactus/OneDrive/Desktop/Pathpilot/TECH_STACK.md) | Phase 1 technology stack justification & free-tier AI routing rationale |
| [OPEN_SOURCE_COMPARISON.md](file:///c:/Users/Galactus/OneDrive/Desktop/Pathpilot/OPEN_SOURCE_COMPARISON.md) | Clean-room evaluation of 6 public career-guidance repositories |
| [IMPLEMENTATION_PLAN.md](file:///c:/Users/Galactus/OneDrive/Desktop/Pathpilot/IMPLEMENTATION_PLAN.md) | Phased engineering execution plan (Phases 1–6) |
| [backend/](file:///c:/Users/Galactus/OneDrive/Desktop/Pathpilot/backend) | FastAPI application, SQLAlchemy models, Alembic migrations, pure-Python engine, seeds, and `pytest` suites |
| [frontend/](file:///c:/Users/Galactus/OneDrive/Desktop/Pathpilot/frontend) | React + TypeScript + Vite SPA and Nginx production container config |
| [litellm/](file:///c:/Users/Galactus/OneDrive/Desktop/Pathpilot/litellm) | Stateless LiteLLM router configuration ([litellm/config.yaml](file:///c:/Users/Galactus/OneDrive/Desktop/Pathpilot/litellm/config.yaml)) |
