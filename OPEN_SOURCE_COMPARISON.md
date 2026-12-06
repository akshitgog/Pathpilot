# Open-Source Repository Comparison & Clean-Room Architecture Justification for PathPilot

> **Scope & Purpose:** This document evaluates six public GitHub career-guidance and placement-readiness repositories against the **PathPilot** Project Requirements Specification ([prd.txt](file:///c:/Users/Galactus/OneDrive/Desktop/Pathpilot/prd.txt)). Every finding below is verified directly against cloned source files, package manifests, database schemas, and git histories.
>
> **Licensing & Clean-Room Policy:** **None of the six evaluated repositories carry an OSI-approved open-source license** (five contain no `LICENSE` file at all, making them "all rights reserved" by default, and `CareerPath` explicitly specifies `"license": "UNLICENSED"` and `"private": true` in `backend/package.json`). Accordingly, **zero source code, schemas, datasets, or prompts may be copied** from any of these repositories. Only high-level architectural patterns and domain concepts are referenced for clean-room design in PathPilot.

---

## 1. Side-by-Side Comparison Matrix

| Dimension | 1. Career Navigator | 2. AI-Powered Career Guidance System | 3. Trellis | 4. Smart Placement Readiness Analyser | 5. Career Catalyst | 6. CareerPath | **PathPilot (Target PRS)** |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **GitHub Repo** | `pratiksijapati/ai-career-recommendation-system` | `CDAC-PROJECT-PGCP-AC-015/AI-POWERED-CAREER-GUIDANCE-SYSTEM` | `AgSpades/trellis` | `Anilbirada/Smart-Placement-Readiness-Analyser` | `taqiyaDevHub/Career_Catalyst` | `SamayGandhi/CareerPath` | Clean-room build |
| **Last Commit** | `d705c5b` (`2026-10-06`) | `8a838c6` (`2026-11-05`) | `01db5100` (`2026-11-15`) | `9a1a0654` (`2026-10-12`) | `f0f98a5` (`2026-06-27`) | `ad7e43f` (`2026-08-15`) | N/A |
| **License Status** | **No LICENSE file** (Not OSI) | **No LICENSE file** (Not OSI; README confirms none) | **No LICENSE file** (Not OSI) | **No LICENSE file** (Not OSI) | **No LICENSE file** (Not OSI) | **No LICENSE file; `UNLICENSED` / `private: true`** | Clean-room proprietary / project-owned |
| **Frontend Stack** | React `^19.2.8`, Vite `^8.2.2`, Tailwind `^4.3.3`, Recharts `^3.10.1` | React `^19.2.0`, TanStack Start `^1.168.26`, TS `^5.8.3`, Tailwind `^4.2.1`, Recharts `^2.15.4` | React `^19.2.0`, TS `~5.9.3`, Vite `^7.2.4`, Tailwind `^4.1.18`, Appwrite `^21.5.0` | React `^18.3.1`, TS `^5.6.2`, Vite `^5.4.10`, plain CSS | Streamlit (Python), Plotly | React `^18.3.1`, Vite `^5.2.11`, Tailwind `^4.0.0`, Redux Toolkit `^2.2.5`, Recharts `^2.12.7` | React, TypeScript, Vite, Tailwind CSS, Recharts |
| **Backend Stack** | FastAPI `0.111.0`, scikit-learn `1.5.0`, pandas `2.2.2` | Express `^4.21.0` (TS) + Drizzle ORM + FastAPI (`>=0.111`) ML svc | FastAPI, SQLAlchemy 2.0, Alembic, LangChain/LangGraph (unpinned) | FastAPI `0.115.0`, SQLAlchemy `2.0.35`, Pydantic `2.9.2` | Python CLI + Streamlit | Express `^4.19.2` (JS) + Mongoose `^8.3.2` + FastAPI `0.111.0` AI svc | **Python FastAPI** (modular monolith + rule/ML engine) |
| **Database & Persistence** | None (in-memory CSV `career_data.csv`) | PostgreSQL (`pg` + Drizzle ORM) | PostgreSQL 17 (`pgvector` image, SQLAlchemy) + Appwrite Auth | SQLite (auto-bootstrapped) | None (in-memory CSV `skills_data.csv`) | MongoDB (Mongoose) | **PostgreSQL** |
| **4-Year / 8-Sem B.Tech Roadmap** | No (generic 6-phase stage roadmap) | No (generic 5-phase checklist) | No (role milestone DAG) | No | No | No (4 generic difficulty stages) | **Yes (FR-05)** |
| **Prerequisite DAG / Ordering** | No | No | Yes (DAG + topological sort) | No | No | Yes (Kahn's BFS topological sort) | **Yes (FR-05, Sec 9.3)** |
| **Weekly Planner / Time Feasibility** | No | No | Coarse milestone dates from `weekly_hours` | Prioritization using weekly hours | No | Coarse `estimatedDurationWeeks` | **Yes (FR-02, FR-05, Sec 9.3)** |
| **Placement / Internship / Hackathon / DSA Trackers** | No | Boolean `has_internship` + Tavily job links only | Basic `Application` & 3-question mock interview only | Generic practice duration logging only | No | Generic interview mock tests & course progress only | **Yes (FR-09, FR-10, FR-11)** |
| **AI Mentor / Assistant** | No | OpenRouter/Groq LLM extraction + human mentor chat | Bounded context chat (`ENABLE_AI_CHAT=false` by default) | Unused AI stub (`AI_API_KEY` unwired) | No | Stateless single-shot explanations (`ai-service`) | **Yes, context-aware AI mentor (FR-14)** |
| **Auth & User Accounts** | No | Yes (JWT + bcrypt, 3 roles) | Yes (external Appwrite required) | Yes (PBKDF2+HMAC + `X-Student-ID` local mode) | No | Yes (JWT access/refresh + bcrypt) | **Yes (FR-01)** |

---

## 2. Detailed Repository Evaluations

### 2.1 Career Navigator
- **Repository URL:** `https://github.com/pratiksijapati/ai-career-recommendation-system`
- **Last Commit:** `d705c5b409435cb091513f953ecd2edb78481010` (`2026-10-06`, *"chore: tidy ignore rules"*)
- **License Status:** **No license** (no `LICENSE` file in the repository; not OSI-licensed). Source code cannot be copied.
- **Frontend & Backend Stack (with verified versions):**
  - **Backend (`backend/requirements.txt`):** Python, FastAPI `0.111.0`, Uvicorn `0.29.0`, Pydantic `2.7.1`, `pandas` `2.2.2`, `numpy` `1.26.4`, `scikit-learn` `1.5.0`, `python-multipart` `0.0.9`. Modules: `main.py`, `routes/` (`explorer_routes.py`, `recommend_routes.py`, `eda_routes.py`, `ml_routes.py`), `modules/` (`data_loader.py`, `ml_models.py`, `hybrid_scoring.py`, `skill_gap.py`, `roadmap.py`), `data/` (`career_taxonomy.py`, `interest_taxonomy.py`, `career_knowledge.py`, `generate_data.py`, `career_data.csv` with 2,835 rows).
  - **Frontend (`frontend/package.json`):** React `^19.2.8`, Vite `^8.2.2`, `react-router-dom` `^7.18.3`, Axios `^1.20.0`, Tailwind CSS `^4.3.3`, Recharts `^3.10.1`. Pages: `Home.jsx`, `Explorer.jsx`, `Recommend.jsx`, `DataAnalysis.jsx`, `ModelPerformance.jsx`.
- **Implemented Modules vs. README Discrepancies & Bugs:**
  - All 5 UI routes (`/`, `/explore`, `/recommend`, `/data`, `/models`) and all FastAPI route groups (`/api/explorer/*`, `/api/recommend/*`, `/api/eda/*`, `/api/ml/*`, `/api/health`) are implemented. Taxonomy covers 13 domains, 61 roles, 25 top-level specializations (with specialization/tech depth concentrated in 3 domains), and 78 interest tags.
  - **Discrepancy 1 (Domain Model Blending):** The README and `/api/ml/domain-model` describe a blended domain classifier (full-profile Random Forest + interest-only Random Forest with `INTEREST_BLEND_WEIGHT = 0.45`), and `ml_models.py` trains both. However, `recommend_routes.py:recommend_domain` intentionally bypasses `interest_model` and uses only the full-profile RF (`dm["model"]`) to avoid double-counting interests already scored in `hybrid_scoring.py`.
  - **Discrepancy 2 (Custom Interests):** Free-text custom interests in `Recommend.jsx` are not wired into backend scoring (acknowledged in the README).
- **Runnability & Setup Findings:**
  - Straightforward local launch (`pip install -r requirements.txt` and `python -m uvicorn main:app --reload --port 8010`; `npm install && npm run dev` for frontend). Requires no database or `.env` file; models train in-memory on startup from `career_data.csv`.
  - Setup caveats: `axiosConfig.js` hardcodes `http://localhost:8010`, `main.py` CORS only matches `http://localhost:\d+`, and pinned 2024 ML wheels (`numpy==1.26.4`, `scikit-learn==1.5.0`) may fail to build on Python 3.13+.
- **Reusable Architectural Patterns (Concepts Only):**
  - **Explainable hybrid scoring (`hybrid_scoring.py`):** Combining ML probability with deterministic interest, skill, preference, academic fit, and contradiction-penalty terms.
  - **Priority-bucketed skill gaps (`skill_gap.py`):** Grouping missing skills into actionable tiers (`strengths`, `focus_first`, `helpful_later`).
  - **Hierarchical career taxonomy explorer:** Structured domain → specialization → role exploration.
- **Missing Features vs. PathPilot:**
  - No user authentication or database persistence.
  - No 4-year / 8-semester B.Tech roadmap (only a generic 6-phase stage-aware roadmap).
  - No prerequisite DAG ordering or weekly time-budget planner.
  - No placement, internship, hackathon, or DSA/competitive programming trackers.
  - No adaptive progress loop or AI mentorship assistant.

---

### 2.2 AI-Powered Career Guidance System
- **Repository URL:** `https://github.com/CDAC-PROJECT-PGCP-AC-015/AI-POWERED-CAREER-GUIDANCE-SYSTEM`
- **Last Commit:** `8a838c6e76ce0474ba45022888356ff61a68cddf` (`2026-11-05`, *"Add files via upload"*)
- **License Status:** **No license** (no `LICENSE` file; README explicitly states no license is attached). Source code cannot be copied.
- **Frontend & Backend Stack (with verified versions):**
  - **Frontend (`frontend/`):** React `^19.2.0`, TanStack Start `^1.168.26`, TanStack Router `^1.170.16`, TanStack Query `^5.101.1`, Vite `^8.0.16`, Nitro `3.0.260603-beta`, TypeScript `^5.8.3`, Tailwind CSS `^4.2.1`, Radix UI, Recharts `^2.15.4`, React Hook Form `^7.71.2`, Zod `^3.24.2`. Includes 21 routes across Student, Mentor, and Admin views plus server-only functions (`src/lib/career-engine.server.ts`, `career.functions.ts`).
  - **Backend (`backend/`):** Node.js + Express `^4.21.0`, TypeScript `^5.6.2`, Drizzle ORM `^0.36.0`, `pg` `^8.13.0` (PostgreSQL), `jsonwebtoken` `^9.0.2`, `bcryptjs` `^2.4.3`, `zod` `^3.23.8`, `helmet`, `cors`, `morgan`. Covers 12 API route groups (`auth`, `profile`, `assessments`, `predict`, `mentors`, `courses`, `jobs`, `discover` via Tavily, `connections`, `messages`, `reports`, `admin`) and 10 Drizzle tables.
  - **ML Service (`ml-service/`):** FastAPI `>=0.111`, Uvicorn `>=0.30`, XGBoost `>=2.0`, `scikit-learn` `>=1.4`, `pandas` `>=2.2`, `numpy` `>=1.26`, Pydantic `>=2.7`. Serves `/health`, `/logs`, `/vocab`, `/predict`, `/reload` backed by `career_xgboost_model.pkl` (9.88 MB; a separate 11.53 MB pickle exists in `Datasets/`).
- **Implemented Modules vs. README Discrepancies & Bugs:**
  - Three-role platform (Student/Mentor/Admin), Postgres persistence, human mentor booking/messaging, Tavily live search, OpenRouter → Groq LLM failover, and XGBoost top-3 prediction are implemented with fallback paths.
  - **Discrepancy 1 (Model & Dataset Metrics):** README claims "31 tech roles", "~500 features", "~15,500 profiles", and "~98% accuracy". `Datasets/model_summary.json` actually records **35 classes** (including non-tech roles such as Doctor, Clerk, Teacher, Journalist), **266 features**, **21,628 rows**, and **99.4% accuracy**.
  - **Discrepancy 2 (Assessment Interview & Voice UI):** `assessment.tsx` metadata advertises an "adaptive AI interview" and renders a `<Mic>` icon, but uses a fixed 15-question array (`ASSESSMENT_QUESTIONS`) where the LLM only acknowledges answers and `<Mic>` has no speech handler.
  - **Discrepancy 3 (PDF Reports):** Backend `/api/reports` implements share-token report persistence (`reports.ts`), whereas frontend `downloadCareerReport` (`lib/report.ts`) only invokes `window.print()`.
- **Runnability & Setup Findings:**
  - Uses `docker-compose.yml` (Postgres + `ml-service` + `backend`), Drizzle schema push/seed, and Vite dev server on `:3000`.
  - **Verified Bugs:**
    1. **CORS Mismatch:** `docker-compose.yml` sets `CORS_ORIGIN: http://localhost:8080`, which blocks the `:3000` frontend dev server unless edited.
    2. **Migration Command Mismatch:** `docker-compose.yml` comments reference `npm run db:migrate`, whereas `README.md` specifies `npm run db:push`.
    3. **ML Service Auth Bug:** `ml-service/app.py:predict` declares `x_api_key: str | None = None` without `Header(...)` (making FastAPI treat it as a query parameter), while `backend/routes/predict.ts` sends an `x-api-key` header and `career-engine.server.ts` sends `Authorization: Bearer ...`. Setting `CAREER_MODEL_KEY` causes HTTP 401 failures from both callers.
    4. **Packaging & Reproducibility Gaps:** `ml-service/app.py` imports `joblib` without listing it in `ml-service/requirements.txt`; the training notebook (`career_guidance_model.ipynb`) is missing; two differently sized `.pkl` artifacts exist.
- **Reusable Architectural Patterns (Concepts Only):**
  - **Primary-to-fallback LLM wrapper (`callLlm()`):** Seamless provider failover across OpenAI-compatible endpoints.
  - **Vocabulary-constrained structured extraction:** Querying `/vocab` so LLM-extracted features strictly conform to valid downstream taxonomy values.
  - **Anti-hallucination DB-ID grounding:** Grounding mentor/resource responses to verified database IDs rather than free-form LLM generation.
- **Missing Features vs. PathPilot:**
  - No 4-year / 8-semester B.Tech curriculum roadmap (only a 5-phase career checklist).
  - No prerequisite-ordered recommendation engine or weekly study planner.
  - No dedicated DSA, hackathon, internship, or company placement trackers (only a boolean `has_internship` profile flag and external job links).
  - No persistent context-aware AI mentor chat (focuses on human mentor booking/messaging).

---

### 2.3 Trellis
- **Repository URL:** `https://github.com/AgSpades/trellis`
- **Last Commit:** `01db51000506d2e82f0be450052d1421d19f8b19` (`2026-11-15`, *"chore: update API port for compose in production"*)
- **License Status:** **No license** (no `LICENSE` file; not OSI-licensed). Source code cannot be copied.
- **Frontend & Backend Stack (with verified versions):**
  - **Frontend (`client/`):** React `^19.2.0`, `react-dom` `^19.2.0`, `react-router-dom` `^7.11.0`, TypeScript `~5.9.3`, Vite `^7.2.4`, Tailwind CSS `^4.1.18` (`@tailwindcss/vite`), `appwrite` `^21.5.0`, `react-markdown` `^10.1.0`, `@google/generative-ai` `^0.24.1`; tested with Vitest `^4.1.6` and Playwright `^1.61.0`.
  - **Backend (`server/`):** FastAPI, Uvicorn, Pydantic v2, SQLAlchemy 2.0, Alembic (6 migrations `0001`–`0006`), `langchain`, `langgraph`, `langchain-groq`, `langchain-google-genai`, `google-genai`, `voyageai`, `pypdf`, `python-docx`, `opentelemetry-*` (**all unpinned** in `server/requirements.txt`). Infrastructure uses Docker `pgvector/pgvector:pg17` and a background `resource_worker` polling PostgreSQL via `FOR UPDATE SKIP LOCKED`.
- **Implemented Modules vs. README Discrepancies & Bugs:**
  - Full `/v1/*` API surface implemented across `profile_api.py`, `learning_history_api.py`, `catalog_api.py`, `roadmap_api.py`, `assessment_api.py`, `adaptation_api.py`, `dashboard_api.py`, `chat_api.py`, `career_api.py`, and `operations_api.py`, paired with 10 React pages (`LandingPage`, `Login`, `Register`, `Onboarding`, `Profile`, `Roadmap`, `Jobs`, `Chat`, `InterviewPrep`, `AdminCatalog`).
  - **Discrepancy 1 (Groq Transcript Analysis):** Not implemented; `resource_vetting.py` (v3) and `config.py` explicitly run deterministic metadata-only scoring (`transcript_available=False`).
  - **Discrepancy 2 (`pgvector` Skill Canonicalization):** Despite using the `pgvector` Docker image and listing `pgvector` in `requirements.txt`, `goal_skill_planner.py` and `roadmap_engine.py` rely on SQL `SkillAlias` and a static `ALIASES` dict; `pgvector` is not imported or migrated.
  - **Discrepancy 3 (AI Features & Mock Interviews):** `ENABLE_AI_CHAT` and `ENABLE_AI_PROJECT_GRADING` default to `false` (deterministic fallbacks active). `career_api.py` mock interviews use a deterministic 3-question template + keyword scorer rather than `interview_agent.py` (which, along with `graph/*`, `services.py`, and `memory.py`, is unwired legacy code). Furthermore, `InterviewPrep.tsx` expects `MAX_QUESTIONS = 5` while the backend ends at 3, and `Jobs.tsx` calls `Math.round(job.match_score)` on a `0.55–0.95` float, rendering `1%`.
  - **Discrepancy 4 (Stack/Port Docs & Role Templates):** README cites React 18, Vanilla CSS/CSS Modules, Lucide React, and prod API port `8088`, whereas actual code uses React 19, Tailwind v4, no `lucide-react`, and port `8888:8000` in `compose.yaml`. `goal_skill_planner.py` only has hardcoded DAG templates for Java Backend and Generic Backend (other roles fall back to 2 generic milestones).
- **Runnability & Setup Findings:**
  - Requires Docker Compose **plus an external Appwrite instance** (all `/v1/*` routes return `503` without Appwrite endpoint/project configuration).
  - **Import-Time Hazard:** `job_recommender.py` and `resume_parser.py` instantiate `ChatGroq` and `GoogleGenerativeAIEmbeddings` at module import time (`tests/conftest.py` injects dummy env vars to prevent import failures).
  - Unpinned `server/requirements.txt` and inclusion of `python-magic` (unused in `server/*.py`) can cause build/runtime issues on Windows without `libmagic`.
- **Reusable Architectural Patterns (Concepts Only):**
  - **Versioned Roadmap + Human-in-the-Loop Adaptation Proposals (`roadmap_engine.py`, `adaptation_service.py`):** Immutable `RoadmapVersion` snapshots paired with evidence-thresholded `AdaptationProposal` diffs (`remediation` vs. `acceleration`) that learners explicitly accept or reject.
  - **Weighted `SkillEvidence` Model:** Aggregating skill proficiency from multiple weighted evidence sources (assessments, projects, learning history).
  - **PostgreSQL `FOR UPDATE SKIP LOCKED` Worker Queue:** Running async background enrichment/vetting without adding Redis/Celery operational overhead.
  - **Deterministic Resource Vetting & Bounded Context Chat:** Quality-scored resource curation (`resource_vetting.py`) and context-scoped mentor chat (`chat_service.py`) with safe deterministic fallbacks.
- **Missing Features vs. PathPilot:**
  - No 4-year / 8-semester B.Tech academic roadmap structure.
  - No granular weekly planner/calendar (only coarse milestone start/deadline dates derived from `weekly_hours`).
  - No DSA sheet/problem tracker, hackathon tracker, or company-specific placement drive pipeline (only basic `Application` records).
  - No multi-domain B.Tech prerequisite taxonomy across 9+ engineering career tracks (only 2 hardcoded backend DAG templates).

---

### 2.4 Smart Placement Readiness Analyser
- **Repository URL:** `https://github.com/Anilbirada/Smart-Placement-Readiness-Analyser`
- **Last Commit:** `9a1a0654dd74dea3cca03e77c81209683d46d759` (`2026-10-12`, *"chore: exclude local SQLite database files from repository"*)
- **License Status:** **No license** (no `LICENSE` file; not OSI-licensed). Source code cannot be copied.
- **Frontend & Backend Stack (with verified versions):**
  - **Frontend (`frontend/`):** React `^18.3.1`, `react-dom` `^18.3.1`, TypeScript `^5.6.2`, Vite `^5.4.10`, plain CSS (`styles.css`); implemented largely inside a single 1,823-line `App.tsx` with 8 tabs and an auth modal.
  - **Backend (`backend/`):** Python `>=3.11`, FastAPI `0.115.0`, Uvicorn `0.30.6`, Pydantic `2.9.2`, `pydantic-settings` `2.3.4`, SQLAlchemy `2.0.35`, `httpx` `0.27.2`, `pytest` `8.3.3`, `joblib` `1.4.2`, `numpy` `2.1.2`, `pandas` `2.2.3`, `scikit-learn` `1.5.2`. Uses SQLite (`backend/data/placement_readiness.db`), auto-created and seeded on startup.
- **Implemented Modules vs. README Discrepancies & Bugs:**
  - Implements `/api/v1/*` routes (`health`, `auth/register`, `auth/login`, `roles`, `skills`, `profile`, `assessments` & attempts/results, `dashboard`, `recommendations`, `progress`, `progress/practice`) across 6 active seeded roles and 10 seeded skills.
  - **Discrepancy 1 (Unwired Optional AI Tips):** `backend/app/recommendations/engine.py` defines `validate_ai_recommendation_payload()` and `enrich_with_optional_ai()`, including forbidden-phrase filtering (blocking placement guarantee claims), **but no LLM client is implemented or wired** (`ai_provider_callable` is never passed; `AI_API_KEY` in `config.py` is unused).
  - **Discrepancy 2 (Leftover Phishing/URL Classifier Code):** `ml/scripts/train_model.py`, `backend/app/features/url_features.py`, `model_service.py`, and `/api/v1/analyze` are unrelated URL-risk detector scaffolding left in the repo (running in rule-based fallback with no `.joblib` artifact in `ml/data`).
- **Runnability & Setup Findings:**
  - Manual local startup is very smooth (`pip install`, `uvicorn`, `npm install`, `npm run dev`), requiring no Docker or external API keys.
  - **Broken Launch Script:** `run_app.ps1` hardcodes `$ProjectRoot = "C:\Users\anilb\OneDrive\Attachments\Desktop\DAYANADA SAGAR CLG PROJECTS"`, causing immediate failure on any other machine unless edited.
- **Reusable Architectural Patterns (Concepts Only):**
  - **Strict `Not Assessed` vs. `0%` Policy:** Separating unassessed skills from low-scoring skills so readiness scores remain honest and explainable.
  - **Multi-Format Deterministic Assessment Engine (`assessments/engine.py`):** Supporting `mcq`, `multi_select` (with partial credit), and `short_text` grading alongside role-weight validation (`sum == 1.0`).
  - **AI Output Guardrail & Disclaimer Enforcement (`recommendations/engine.py`):** Schema validation + prohibited-claim filtering on optional AI guidance so the platform never promises guaranteed placement (directly matching PathPilot PRD Sec 2.2).
  - **Dual-Mode Auth / Local Workspace Pattern (`core/security.py`):** PBKDF2 + HMAC-SHA256 authentication cleanly separated from optional local dev mode.
- **Missing Features vs. PathPilot:**
  - No 4-year / 8-semester B.Tech roadmap or prerequisite DAGs.
  - No weekly planner or semester milestone breakdown.
  - No dedicated internship, hackathon, DSA sheet, or company-specific hiring prep trackers (only generic practice-duration logging).
  - No live AI mentorship chat or project recommendation module.

---

### 2.5 Career Catalyst
- **Repository URL:** `https://github.com/taqiyaDevHub/Career_Catalyst`
- **Last Commit:** `f0f98a5826407cf464208577eae8fe795926cf03` (`2026-06-27`, *"Add README.md"*)
- **License Status:** **No license** (no `LICENSE` file; not OSI-licensed). Source code cannot be copied.
- **Frontend & Backend Stack (with verified versions):**
  - 9 files total (`app.py`, `main.py`, `data_loader.py`, `gap_analyzer.py`, `roadmap.py`, `skills_data.csv`, `requirements.txt`, `README.md`, `.gitignore`).
  - Pure Python + Streamlit + Pandas + NumPy + Plotly (all **unpinned** in `requirements.txt`).
- **Implemented Modules vs. README Discrepancies & Bugs:**
  - `data_loader.py` loads `skills_data.csv` (100 rows covering 20 careers × 5 skills each with `required_level`, `weight`, `resource`).
  - `gap_analyzer.py` computes weighted readiness (`np.average`) and vector subtraction (`required - user`) for per-skill, average, and max gaps.
  - `roadmap.py` filters `gap > 0`, sorts by `(gap, weight)` descending, assigns High/Medium priority, attaches CSV resource links, and supports CSV export.
  - `app.py` (Streamlit UI with sidebar sliders and Plotly radar/gauge/bar charts) and `main.py` (CLI) implement all claims made in the README.
- **Runnability & Setup Findings:**
  - Self-contained (`pip install -r requirements.txt` then `streamlit run app.py`), no DB or `.env` needed.
  - Minor caveats: `data_loader.py` uses a relative `"skills_data.csv"` path (must run from repo root) and dependencies are unpinned.
- **Reusable Architectural Patterns (Concepts Only):**
  - Minimalist weighted readiness & gap calculation visual layout (radar + gauge KPI summary).
- **Missing Features vs. PathPilot:**
  - Prototype-grade only: no REST API, no database or user auth, no 4-year B.Tech 8-semester roadmap, no prerequisite DAG, no weekly planner, no placement/internship/hackathon/DSA trackers, and no AI mentor.

---

### 2.6 CareerPath
- **Repository URL:** `https://github.com/SamayGandhi/CareerPath`
- **Last Commit:** `ad7e43fdcf966eed8579b2827a1738773574dbc8` (`2026-08-15`, *"Create README.md"*)
- **License Status:** **No license (`UNLICENSED`)** — no `LICENSE` file, and `backend/package.json` explicitly declares `"license": "UNLICENSED"` and `"private": true`. Source code **must not** be copied.
- **Frontend & Backend Stack (with verified versions):**
  - **Frontend (`Frontend/package.json`):** React `^18.3.1`, Vite `^5.2.11`, Tailwind CSS `^4.0.0` (`@tailwindcss/vite` `^4.0.0`), Redux Toolkit `^2.2.5`, React Router DOM `^6.23.1`, Axios `^1.7.2`, Recharts `^2.12.7`, React Hook Form `^7.51.5`, Zod `^3.23.4`, Lucide React `^0.383.0`. Implements 22+ SPA pages.
  - **Backend (`backend/package.json`):** Node `>=18`, Express `^4.19.2`, Mongoose `^8.3.2` (MongoDB), `jsonwebtoken` `^9.0.2`, `bcryptjs` `^2.4.3`, `zod` `^3.23.4`, `helmet` `^7.1.0`, `express-rate-limit` `^7.2.0`, `express-mongo-sanitize` `^2.2.0`, `xss-clean` `^0.1.4` (deprecated), `hpp` `^0.2.3`, `multer` `^1.4.5-lts.1`, `pdf-parse` `^1.1.1`, `mammoth` `^1.7.2`, `cheerio` `^1.0.0`, `csv-parse` `^5.5.6`, `nodemailer` `^6.9.13`, `winston` `^3.13.0`, Jest `^29.7.0` / Supertest `^7.0.0`. Exposes 21 route modules under `/api/v1/*` with modular rule engines (`skill-gap-engine`, `recommendation-engine`, `roadmap-engine`, `resume-analyzer`, `github-analyzer`, `portfolio-analyzer`, `interview-prep`, `admin`).
  - **AI Service (`ai-service/requirements.txt`):** Python, FastAPI `0.111.0`, Uvicorn `0.29.0`, Pydantic `2.7.1`, `pydantic-settings` `2.2.1`, `httpx` `0.27.0`, `openai` `1.30.1`, `tenacity` `8.3.0`. Provides 5 stateless explanation/analysis endpoints (`/explain/skill-gap`, `/explain/recommendation`, `/analyze/resume-suggestions`, `/analyze/github-summary`, `/analyze/portfolio-feedback`), gated by `backend/src/ai/ai.gateway.js`.
- **Implemented Modules vs. README Discrepancies & Bugs:**
  - **Discrepancy 1 (Missing `.env.example`):** READMEs and `env.config.js` instruct users to copy `.env.example`, but **no `.env.example` files exist** in `backend/`, `Frontend/`, or `ai-service/`.
  - **Discrepancy 2 (Zero Tests):** `backend/package.json` configures Jest, **but zero test files exist** in the repository.
  - **Discrepancy 3 (Broken Email Verification Route):** `routeConfig.js` defines `VERIFY_EMAIL: '/verify-email'` and `email.util.js` sends `/verify-email?token=...` links, **but `AppRouter.jsx` never mounts `/verify-email`**, causing verification links to hit `NotFoundPage`.
  - **Discrepancy 4 (Outdated Comment):** `backend/src/routes/index.js` retains a comment stating AI Phase 11 is deferred even though the AI service and gateway are implemented.
- **Runnability & Setup Findings:**
  - Requires Node `>=18`, MongoDB, and optionally Python. Includes database seeders (18 skills, 4 career paths, assessment questions, courses/platforms, interview questions).
  - `backend/src/config/env.config.js` calls `process.exit(1)` immediately unless `NODE_ENV`, `PORT`, `MONGO_URI`, `JWT_ACCESS_SECRET`, and `JWT_REFRESH_SECRET` are all present in `.env`.
- **Reusable Architectural Patterns (Concepts Only):**
  - **Topological Prerequisite Sequencing with Cycle Fallback (`roadmap.sequencer.js`):** Using Kahn's BFS topological sort over skill prerequisites, plus deterministic cycle-breaking fallback so malformed graphs never hang roadmap generation.
  - **Multi-Rule Explainable Scorer (`recommendation.scorer.js`):** Combining 6 weighted scoring rules with user-persona strategies (including `collegeStudent`) and explicit `"Why this?"` rationale fields (aligning with PathPilot PRD Sec 9.3–9.4).
  - **Resilient AI Gateway (`ai.gateway.js`):** Wrapping optional LLM calls in a circuit breaker + live database feature flag so core deterministic features remain fast and reliable if the AI provider fails or is disabled.
- **Missing Features vs. PathPilot:**
  - No 4-year / 8-semester B.Tech academic roadmap (buckets into 4 generic difficulty stages instead).
  - No weekly task/timeblock planner (only coarse `estimatedDurationWeeks`).
  - No dedicated placement drive, internship, hackathon, or DSA problem/sheet trackers (only generic interview mock tests and course progress).
  - No context-aware conversational AI mentor (`ai-service` only performs stateless single-shot explanations).

---

## 3. Clean-Room Architectural Justification for PathPilot

### 3.1 Why None of the Six Repositories Can Be Forked or Adopted Directly
1. **Legal Incompatibility:** None of the six repositories carry an OSI-approved license (and `CareerPath` is explicitly `UNLICENSED` / `private: true`). Forking, vendoring, or copying modules creates immediate copyright and academic/commercial compliance risk.
2. **Domain & Scope Gaps:** None of the six platforms deliver PathPilot's core value proposition defined in [prd.txt](file:///c:/Users/Galactus/OneDrive/Desktop/Pathpilot/prd.txt):
   - A **semester-aware 4-year / 8-semester B.Tech curriculum roadmap** tailored to 1st-year through final-year engineering students (FR-02, FR-05).
   - **Prerequisite-enforced ordering + weekly time-feasibility planning** across programming, DSA, software development, and projects (FR-05, FR-08, FR-09, Sec 9.3).
   - **Undergraduate career execution trackers** for DSA/competitive programming, hackathons, internships, and company-specific placement preparation (FR-09, FR-10, FR-11).
   - **Adaptive progress-driven updates** paired with a **persistent, context-aware AI mentor** (FR-12, FR-13, FR-14).
3. **Operational & Quality Issues in Existing Repos:** Several repos exhibit coupling to external proprietary auth (Trellis → Appwrite), broken local scripts/configs (Repo #2 CORS & ML auth header bugs; Repo #4 hardcoded `run_app.ps1`), unpinned dependency manifests (Trellis, Career Catalyst), or zero automated tests (CareerPath).

### 3.2 Why FastAPI + PostgreSQL + React / TypeScript / Vite / Tailwind CSS Is Optimal
Aligning directly with **Section 6 (Proposed System Architecture)** of [prd.txt](file:///c:/Users/Galactus/OneDrive/Desktop/Pathpilot/prd.txt):
- **Python FastAPI (Backend + Recommendation Engine):** Keeps the API layer, deterministic rule/DAG engines, skill-gap math (`pandas`/`numpy`), and optional AI mentorship orchestration in a single cohesive Python service—eliminating the Node-to-Python IPC bugs and deployment friction observed in Repo #2 (`ml-service` auth mismatch) and Repo #6 (`CareerPath` dual backend + AI service). Supports strict Pydantic v2 schema validation, async I/O, and clean OpenAPI generation.
- **PostgreSQL (Relational Database):** PathPilot's domain model (Section 7 of `prd.txt`: `Users`, `Student Profiles`, `Skills`, `Career Paths`, `Career Skills`, `Roadmaps`, `Roadmap Tasks`, `Student Progress`, `Learning Resources`, `Projects`, plus placement/DSA/hackathon tracking) is inherently relational with foreign-key integrity, prerequisite graphs, and transactional progress updates. Using PostgreSQL avoids MongoDB schema drift (Repo #6) and SQLite concurrency limits (Repo #4) while supporting Alembic migrations and optional background task queues (`FOR UPDATE SKIP LOCKED`) without extra broker infrastructure.
- **React + TypeScript + Vite + Tailwind CSS (+ Recharts):** Proven across the strongest evaluated frontends (`Trellis`, `CareerPath`, `AI-Powered Career Guidance System`). TypeScript catches API contract mismatches at compile time (avoiding bugs like Trellis's `Math.round(0.55..0.95)` rendering `1%`), Vite enables fast builds and clean dev proxying, Tailwind CSS enables rapid consistent UI iteration, and Recharts delivers crisp skill-radar and readiness visualizations.

### 3.3 Verified Architectural Patterns Adopted Clean-Room
While writing 100% original code, PathPilot should adopt the following battle-tested architectural patterns observed across the top three reference architectures:

1. **From Trellis (Clean-Room Concept Adoption):**
   - **Versioned Roadmaps & Evidence-Triggered Adaptation Proposals:** Store immutable roadmap snapshots and generate explicit remediation/acceleration diffs triggered by verified assessment/progress evidence, letting students review and apply adaptations without losing history.
   - **Weighted `SkillEvidence` Aggregation:** Combine quiz scores, project milestones, and self-reported/logged practice with explicit confidence weights rather than treating all skill signals equally.
   - **Postgres `FOR UPDATE SKIP LOCKED` Background Jobs:** Handle async tasks (e.g., resource verification or AI mentorship summaries) cleanly inside PostgreSQL without introducing Celery/Redis complexity in v1.
2. **From CareerPath (Clean-Room Concept Adoption):**
   - **Kahn's Topological Sort with Cycle Fallback:** Guarantee valid prerequisite ordering across skills and B.Tech semester tasks while gracefully breaking cycles if admin-edited prerequisite data introduces one.
   - **Multi-Rule Explainable Recommendation Scorer:** Implement PathPilot's PRD Section 9.3–9.4 formula (`Career Relevance`, `Skill Gap`, `Prerequisite Importance`, `Academic Relevance`, `Time Feasibility`) with structured *"What / Why / Prerequisites / Next Step"* explanations attached to every recommendation.
   - **Circuit-Breaker & Feature-Flagged AI Gateway:** Isolate LLM mentor/explanation calls behind timeouts, retries, and DB-backed toggles so deterministic roadmap and skill-gap workflows never degrade when AI keys are absent or providers rate-limit.
3. **From Smart Placement Readiness Analyser (Clean-Room Concept Adoption):**
   - **`Not Assessed` vs. `0%` Separation Policy:** Explicitly distinguish unassessed skills from zero-proficiency skills on dashboards and readiness calculations so new students receive accurate diagnostic prompts instead of misleading `0%` penalties.
   - **Multi-Format Deterministic Assessments & Role-Weight Invariants:** Support MCQ, partial-credit multi-select, and structured checks alongside strict validation that role skill weights sum to `1.0`.
   - **Strict AI Output Validation & Disclaimer Guardrails:** Validate every AI-generated tip against a strict JSON schema and block prohibited guarantee phrases (e.g., *"guaranteed placement"*), enforcing PathPilot PRD Section 2.2 out-of-scope boundaries by design.
