# PathPilot — Setup & Deployment Guide

This guide covers running **PathPilot** across **Windows 11**, **Linux**, and **macOS** using either **Docker Compose** (recommended) or a **manual local Python + Vite** environment.

---

## 1. Prerequisites

### Option A: Docker Compose (Recommended)
- **Docker Desktop** (Windows/macOS) or **Docker Engine + Docker Compose v2** (Linux)
- At least **8 GB free RAM** (tuned for **16 GB Windows 11** systems)
- **Git**

### Option B: Manual Local Development
- **Python 3.12+** (`python --version`)
- **Node.js 20 LTS or 22 LTS** + `npm`
- **PostgreSQL 16** running locally on port `5432`

---

## 2. Windows 11 (16 GB RAM) `.wslconfig` Tuning

Docker Desktop on Windows runs inside WSL2. To prevent WSL2 from exhausting system memory alongside your browser and IDE, cap WSL2 RAM before starting the stack:

1. Create or edit `C:\Users\<YourUsername>\.wslconfig`:
   ```ini
   [wsl2]
   memory=6GB
   processors=4
   swap=2GB
   ```
2. Restart WSL2 from PowerShell so the limits take effect:
   ```powershell
   wsl --shutdown
   ```
3. Re-open Docker Desktop.

PathPilot's core Docker Compose stack enforces strict `mem_limit` ceilings totaling **~2.5 GB**:
- `postgres`: `512m` (`shared_buffers=128MB`, `max_connections=50`)
- `litellm`: `1024m` (`--num_workers 1 --max_requests_before_restart 5000`)
- `backend`: `512m`
- `frontend`: `512m`

---

## 3. Environment Configuration (`.env`)

Copy [`.env.example`](file:///c:/Users/Galactus/OneDrive/Desktop/Pathpilot/.env.example) to `.env` in the repository root:

```bash
# Linux / macOS / Git Bash
cp .env.example .env
```

```powershell
# Windows PowerShell
Copy-Item .env.example .env
```

### Key Variables in `.env`

| Variable | Default (`.env.example`) | Description |
|---|---|---|
| `APP_ENV` | `development` | `development` enables Swagger `/docs` and dev-mode password reset token previews |
| `CORS_ORIGINS` | `["http://localhost:3000","http://localhost:5173"]` | Allowed frontend origins for FastAPI CORS middleware |
| `POSTGRES_USER` | `pathpilot` | PostgreSQL username |
| `POSTGRES_PASSWORD` | `pathpilot_dev_password` | PostgreSQL password |
| `POSTGRES_DB` | `pathpilot` | PostgreSQL database name |
| `DATABASE_URL` | `postgresql+psycopg://pathpilot:pathpilot_dev_password@postgres:5432/pathpilot` | SQLAlchemy 2.0 (`psycopg` v3) URI. Use host `postgres` in Docker; `localhost` locally |
| `JWT_SECRET_KEY` | `change-this-to-a-strong-random-secret-at-least-32-chars` | HS256 signing secret (replace in production: `python -c "import secrets; print(secrets.token_urlsafe(48))"`) |
| `JWT_ALGORITHM` | `HS256` | JWT signing algorithm |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `30` | Short-lived access token lifetime |
| `REFRESH_TOKEN_EXPIRE_DAYS` | `7` | Refresh token lifetime |
| `LITELLM_URL` | `http://litellm:4000` | LiteLLM proxy URL (`http://litellm:4000` in Docker; `http://localhost:4000` locally) |
| `LITELLM_MASTER_KEY` | `sk-pathpilot-local-master-key` | Shared master key between FastAPI backend and LiteLLM |
| `OLLAMA_API_BASE` | `http://host.docker.internal:11434` | Host Ollama URL (`http://ollama:11434` if using `--profile local-ai`; also uncomment `mentor-ollama` in [litellm/config.yaml](file:///c:/Users/Galactus/OneDrive/Desktop/Pathpilot/litellm/config.yaml)) |

### Optional Free-Tier Cloud LLM Keys (Zero-Key Fallback Included)

Leave all three API keys blank to run PathPilot purely with the built-in `DeterministicMentorFallback`. To enable live LLM mentor responses via [litellm/config.yaml](file:///c:/Users/Galactus/OneDrive/Desktop/Pathpilot/litellm/config.yaml):

1. **Google Gemini (Primary — `GEMINI_API_KEY`):**
   - Configured model: `gemini/gemini-3.5-flash-lite` (Google AI Studio free tier: ~15 RPM, 250K TPM).
2. **Groq (Fast Backup — `GROQ_API_KEY`):**
   - Configured fallback models: `groq/openai/gpt-oss-20b` (`mentor-groq-oss`) and `groq/qwen/qwen3.8-27b` (`mentor-groq-qwen`).
3. **OpenRouter (Tertiary Cloud — `OPENROUTER_API_KEY`):**
   - Configured fallback model: `openrouter/free` (`mentor-openrouter`) with `drop_params: true`.

> **Privacy Note:** `MentorContextBuilder` strips `name`, `email`, `college`, `career_objectives`, and personal task `notes` before sending prompts to LiteLLM.

---

## 4. Method 1: Docker Compose Setup (Recommended)

1. **Build and start all core containers (`postgres`, `litellm`, `backend`, `frontend`):**
   ```bash
   docker compose up -d --build
   ```

2. **Watch startup logs** to verify Alembic migrations and idempotent seeding complete cleanly:
   ```bash
   docker compose logs -f backend
   ```
   [backend/entrypoint.sh](file:///c:/Users/Galactus/OneDrive/Desktop/Pathpilot/backend/entrypoint.sh) automatically executes:
   1. `alembic upgrade head`
   2. `python -m app.seeds.seed_runner`
   3. `uvicorn app.main:app --host 0.0.0.0 --port 8000`

3. **Verify service health:**
   - Backend health JSON: `curl http://localhost:8000/api/v1/health` -> `{"status":"ok","database":"connected","environment":"development"}`
   - Frontend UI (Nginx): [http://localhost:3000](http://localhost:3000)
   - Swagger API Docs: [http://localhost:8000/docs](http://localhost:8000/docs)
   - LiteLLM Liveliness: `curl http://localhost:4000/health/liveliness`

4. **Sign in with seeded demo credentials:**
   - **Student:** `student.demo@pathpilot.dev` / `DemoStudent@2026`
   - **Admin:** `admin.demo@pathpilot.dev` / `DemoAdmin@2026`

---

## 5. Method 2: Manual Local Setup (Python + Vite)

Use this method if you prefer running FastAPI and Vite directly on your host OS.

### 5.1 Start PostgreSQL 16
Ensure a local PostgreSQL 16 instance is running on `localhost:5432` with user `pathpilot`, password `pathpilot_dev_password`, and database `pathpilot` (or start only Postgres from Docker):
```bash
docker compose up -d postgres
```

In `.env`, update `DATABASE_URL` and `LITELLM_URL` for host execution (the backend settings loader automatically reads `.env` and falls back to the repository root `../.env` when running commands from `backend/`):
```env
DATABASE_URL=postgresql+psycopg://pathpilot:pathpilot_dev_password@localhost:5432/pathpilot
LITELLM_URL=http://localhost:4000
```

### 5.2 Backend Setup (Python 3.12)
```bash
cd backend
python -m venv .venv
```

Activate the virtual environment:
- **Windows PowerShell:** `.\.venv\Scripts\Activate.ps1`
- **Linux/macOS:** `source .venv/bin/activate`

Install dependencies and run migrations + seeds:
```bash
pip install -r requirements.txt
# Or with dev/lint tools (pytest, pytest-asyncio, ruff):
# pip install -e ".[dev]"

alembic upgrade head
python -m app.seeds.seed_runner
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 5.3 Frontend Setup (Node.js + Vite)
In a second terminal:
```bash
cd frontend
npm install
npm run dev
```
Vite serves the SPA at [http://localhost:5173](http://localhost:5173) and proxies `/api/*` requests to `http://localhost:8000` (configured in [frontend/vite.config.ts](file:///c:/Users/Galactus/OneDrive/Desktop/Pathpilot/frontend/vite.config.ts)).

*(Optional)* Start only LiteLLM in Docker if you want cloud LLM routing during local dev:
```bash
docker compose up -d litellm
```

---

## 6. Database Migrations, Seeding & Verification

### Migrations & Idempotent Seeding
```bash
# Inside backend/ (or via `docker compose exec backend ...`)
alembic upgrade head
python -m app.seeds.seed_runner
```
`seed_runner.py` validates DAG acyclicity on skills and task templates via Kahn's algorithm before upserting 9 career paths, 39 skills, 72 aliases, 48 skill prerequisites, 130 career-skill mappings, 56 task templates, 70 task prerequisites, 15 onboarding questions, 30 learning resources, 18 projects, 9 DSA topics, 48 DSA problems, 10 opportunities, 6 company profiles, default AI config, and (in development mode or when `SEED_DEMO_USERS=true`) the 2 demo users.

### Running Automated Tests & Builds
```bash
# Backend unit & integration suite (uses isolated SQLite in-memory DB via tests/conftest.py)
cd backend
pytest

# Frontend TypeScript check & production bundle
cd frontend
npx tsc --noEmit
npm run build
```

---

## 7. Startup, Shutdown & Clean Reset Commands

| Action | Command |
|---|---|
| Start core stack in background | `docker compose up -d --build` |
| Start with containerized Ollama profile | `docker compose --profile local-ai up -d --build` *(set `OLLAMA_API_BASE=http://ollama:11434` in `.env` and uncomment `mentor-ollama` in `litellm/config.yaml`)* |
| View container status | `docker compose ps` |
| Tail logs | `docker compose logs -f backend litellm` |
| Stop containers (preserve DB volume) | `docker compose down` |
| Full reset (wipe `pgdata` & `ollama_data` volumes) | `docker compose down -v` |

---

## 8. Troubleshooting

| Symptom | Cause & Resolution |
|---|---|
| **Port `3000`, `5432`, `8000`, or `4000` already in use** | Stop conflicting local Postgres/Node/Python services or adjust the host port mapping in [docker-compose.yml](file:///c:/Users/Galactus/OneDrive/Desktop/Pathpilot/docker-compose.yml). |
| **WSL2 / Docker Desktop OOM or sluggish host on 16 GB Windows** | Ensure `%UserProfile%\.wslconfig` caps `memory=6GB` and run `wsl --shutdown`. Avoid running 7B+ Ollama models concurrently with Docker + browser. |
| **Backend fails on startup with DB connection error** | Wait for `postgres` healthcheck (`pg_isready`) or verify `DATABASE_URL` matches `postgres:5432` (Docker) vs `localhost:5432` (local host). |
| **CORS blocked in browser** | Check `CORS_ORIGINS` in `.env` includes your active frontend URL (`http://localhost:3000` for Nginx or `http://localhost:5173` for Vite dev). |
| **AI Mentor responds with `deterministic_fallback`** | Normal when no cloud API keys are set or when `LITELLM_URL` is unreachable/rate-limited. Check `GET /api/v1/admin/ai-health` as Admin to inspect LiteLLM connectivity. |
| **Forgot Password shows no email sent** | Local deployments do not require SMTP. In `APP_ENV=development`, `POST /api/v1/auth/forgot-password` returns a `reset_token` directly in the response/UI for testing. |
| **Container `entrypoint.sh` line-ending error on Windows** | [backend/Dockerfile](file:///c:/Users/Galactus/OneDrive/Desktop/Pathpilot/backend/Dockerfile) strips `\r` via `sed -i 's/\r$//' /app/entrypoint.sh`; rebuild with `docker compose build --no-cache backend` if edited locally. |
