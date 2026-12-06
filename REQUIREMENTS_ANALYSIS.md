# PathPilot — Requirements Analysis

**Source Documents:** [prd.txt](file:///c:/Users/Galactus/OneDrive/Desktop/Pathpilot/prd.txt) (PRS v1.0, December 2026) & Master Prompt Extensions  
**Status:** Baseline Approved Specification  
**Scope Alignment:** MVP = Phases 1–3 + Adaptive Weekly Planner; Full v1 = Phases 4–5 (Career/Placement Prep, Opportunity Tracker, Context-Aware AI Mentor, Admin AI Provider Config)

---

## 1. Executive Summary, Purpose & Objectives

### 1.1 Purpose
PathPilot is an adaptive AI-assisted career and learning mentorship platform built specifically for undergraduate engineering and computer science (B.Tech) students. Students frequently enter college without structured guidance on programming, data structures and algorithms (DSA), software development, projects, hackathons, internships, resumes, or campus placements, relying instead on fragmented social media advice and informal peer guidance. PathPilot centralizes the four-year college-to-career journey into a semester-aware, prerequisite-driven, progress-adaptive roadmap paired with explainable skill-gap analysis, weekly study planning, placement preparation, and context-aware mentorship.

### 1.2 Primary Objectives (Extracted from `prd.txt` §1.4)
1. Provide personalized four-year (eight-semester) career roadmaps tailored to undergraduate students.
2. Decompose long-term career goals into manageable semester-wise, monthly, and weekly milestones.
3. Quantify skill gaps between a student's current proficiency and target career requirements.
4. Recommend level-appropriate learning topics, external resources, and practical projects.
5. Guide students across programming fundamentals, DSA, software development, projects, internships, hackathons, and campus placements.
6. Track completed activities, projects, and pending milestones over time.
7. Dynamically adapt recommendations and next actions as student progress or profile data changes.
8. Provide transparent, human-readable explanations for every priority recommendation.
9. Help students make informed technical and career decisions without promising guaranteed placements.

### 1.3 Explicit Out-of-Scope Boundaries (`prd.txt` §2.2)
PathPilot will **not** provide:
- Guaranteed internships or job placement.
- Direct recruitment, hiring services, or automated job application submission.
- Official university examinations or accredited grading.
- Guaranteed company interview questions or proprietary hiring leaks.
- Replacement of human teachers, faculty mentors, or placement officers.
- Paid courses or certifications hosted/sold directly.
- Guarantees on the ongoing accuracy or availability of third-party external links/opportunities.

---

## 2. Functional Requirements (FR-01 – FR-15 + Master Prompt Extensions)

All 15 functional requirements from `prd.txt` §4 are preserved with their exact acceptance criteria, followed by the four Master Prompt extensions (`FR-16`–`FR-18` and the extended `FR-14` specification).

### FR-01: User Registration and Authentication (`prd.txt` §4)
- **Description:** Allow students (and administrators) to create accounts using valid registration details, authenticate securely, maintain authenticated sessions, log out, and recover passwords.
- **Capabilities:** Registration and login endpoints/screens; credential validation; secure password hashing; logout/session invalidation; token/session management; password recovery via a supported mechanism (see Section 7.5 for SMTP-less resolution).
- **Acceptance Criteria (`prd.txt`):**
  - A student can register using valid information.
  - Duplicate accounts are handled appropriately (rejected with clear feedback).
  - Invalid credentials are rejected.
  - Unauthenticated users cannot access protected student information.

### FR-02: Student Profile Management (`prd.txt` §4)
- **Description:** Collect and maintain academic, skill, availability, and preference attributes needed to personalize roadmaps and weekly plans.
- **Profile Fields:** Name, email address, college and degree, branch/specialization, current academic year (1–4), current semester (1–8), programming experience, technical skills, areas of interest, career objectives, available learning time (`available_hours_per_week`), preferred learning style.
- **Acceptance Criteria (`prd.txt`):**
  - Students can create and edit their profiles.
  - The system stores profile information.
  - Recommendations reflect updated profile information.

### FR-03: Career Goal Selection (`prd.txt` §4)
- **Description:** Allow students to explore multiple technology career paths and select a primary target career direction.
- **Supported Example Career Goals:** Software Development Engineer (SDE), Full-Stack Developer, Frontend Developer, Backend Developer, Data Analyst, Data Scientist, Machine Learning Engineer, Cybersecurity Engineer, Cloud or DevOps Engineer.
- **Acceptance Criteria (`prd.txt`):**
  - Students can select a career goal.
  - The system retrieves the relevant skill requirements.
  - Students can change their selected goal.
  - The roadmap can be regenerated when the goal changes.

### FR-04: Initial Skill Assessment (`prd.txt` §4)
- **Description:** Evaluate a student's baseline technical proficiency using questionnaires, structured self-evaluation, and objective assessment questions.
- **Assessed Domains:** Programming fundamentals, data structures and algorithms, object-oriented programming (OOP), database management (DBMS), web development, computer networks, operating systems, development tools (e.g., Git), problem-solving ability.
- **Acceptance Criteria (`prd.txt`):**
  - Students can complete an assessment.
  - The system records assessment responses.
  - The system identifies areas of strength and weakness.
  - The assessment results contribute to roadmap generation.

### FR-05: Personalized Roadmap Generation (`prd.txt` §4)
- **Description:** Core feature generating a personalized, non-uniform 4-year / 8-semester roadmap organized into academic years, semesters, milestones, and individual learning tasks based on academic year/semester, career goal, current skills, assessment results, available weekly hours, completed milestones, and pending requirements.
- **Four-Year Progression Pattern:**
  - *Year 1 (Foundation Building):* Programming fundamentals, variables/loops/functions/arrays, basic problem solving, Git & GitHub, domain exploration, small projects.
  - *Year 2 (Technical Development):* DSA, OOP, DBMS/OS/CN, web or app development, practical projects, coding contests.
  - *Year 3 (Industry Preparation):* Advanced DSA, substantial projects, technical portfolio, hackathons, internship applications, technical interview practice, resumes.
  - *Year 4 (Placement Preparation):* Core CS revision, company-specific coding practice, aptitude prep, technical & HR interviews, resume/project refinement, job applications.
- **Acceptance Criteria (`prd.txt`):**
  - A roadmap is generated after sufficient profile information is available.
  - Roadmap activities are relevant to the selected career goal.
  - Prerequisite skills appear before dependent advanced skills.
  - Students can view activities by semester.
  - Completed activities are reflected in roadmap progress.

### FR-06: Skill-Gap Analysis (`prd.txt` §4)
- **Description:** Compare a student's current proficiency per skill against the target proficiency required by their selected career goal, prioritizing the highest-impact gaps.
- **Formula (`prd.txt` §9.2):** `Skill Gap(s) = max(0, Required Level(s) - Current Level(s))` (negative gaps treated as zero; consistent 0–5 scale).
- **Acceptance Criteria (`prd.txt`):**
  - Skill requirements are associated with career goals.
  - Current student skill information is considered.
  - Missing skills are identified.
  - Recommendations are generated for identified gaps.

### FR-07: Learning Resource Recommendation (`prd.txt` §4)
- **Description:** Recommend curated learning materials (documentation, online courses, video tutorials, articles, practice platforms, official docs, technical books — e.g., GeeksforGeeks, LeetCode, HackerRank, freeCodeCamp, MDN Web Docs, official language docs, GitHub resources) tailored to skill level, topic, learning objective, prerequisites, and relevance.
- **Acceptance Criteria (`prd.txt`):**
  - Each learning recommendation is associated with a relevant topic.
  - Students can access the linked resource.
  - Beginner-level students are not directed exclusively to advanced material.

### FR-08: Project Recommendation Module (`prd.txt` §4)
- **Description:** Recommend hands-on practical projects (beginner programming, web apps, full-stack systems, database apps, data analysis, ML projects, open-source contributions) with title, description, difficulty level, required skills, expected outcome, suggested tech stack, and learning objectives.
- **Acceptance Criteria (`prd.txt`):**
  - Project recommendations match the student's current level.
  - Required skills are displayed.
  - Advanced projects identify prerequisite knowledge.
  - Students can mark projects as planned, in progress, or completed.

### FR-09: DSA and Competitive Programming Guidance (`prd.txt` §4)
- **Description:** Guide students through structured algorithmic problem-solving across ordered topics (arrays & strings, searching & sorting, linked lists, stacks & queues, recursion, trees & graphs, hashing, greedy algorithms, dynamic programming) with curated external problem sets.
- **Acceptance Criteria (`prd.txt`):**
  - DSA topics are presented in a logical sequence.
  - Topic completion can be tracked.
  - Students can access relevant practice resources.
  - Recommendations reflect the student's progress.

### FR-10: Internship and Hackathon Guidance (`prd.txt` §4)
- **Description:** Provide preparation checklists, required skill indicators, resume/application preparation, hackathon participation and team collaboration guidance, project presentation tips, and clearly labeled external opportunity links.
- **Acceptance Criteria (`prd.txt`):**
  - Students can view preparation guidance.
  - Relevant prerequisites are displayed.
  - Students can track preparation milestones.
  - External opportunities are clearly identified as external links.

### FR-11: Placement and Company Preparation (`prd.txt` §4)
- **Description:** Provide company-specific preparation guidance (e.g., Google, Microsoft, Amazon, Adobe) covering company profiles, eligibility notes, hiring-process stages, aptitude prep, coding assessment prep, technical/HR interview prep, common topic categories, and resume/portfolio guidance. Must explicitly qualify historical hiring patterns as sourced/approximate rather than guaranteed criteria.
- **Acceptance Criteria (`prd.txt`):**
  - Students can select a company to explore.
  - Relevant preparation topics are displayed.
  - Hiring stages are identified as sourced, approximate, or subject to change.
  - Preparation activities can be tracked.

### FR-12: Progress Tracking (`prd.txt` §4)
- **Description:** Track task-level and milestone-level progress across the roadmap using statuses `Not Started`, `In Progress`, `Completed`, and `Needs Revision`, displaying overall progress, semester-wise progress, topic completion, project completion, skill development progress, and pending milestones.
- **Acceptance Criteria (`prd.txt`):**
  - Students can update task status.
  - Progress is saved.
  - Dashboard indicators update when progress changes.
  - Completed tasks remain visible in the student's history.

### FR-13: Adaptive Recommendation Engine (`prd.txt` §4)
- **Description:** Dynamically recalculate recommended next actions whenever student progress, assessments, or profile parameters change, enforcing prerequisite order and avoiding fixed uniform schedules.
- **Prioritization Formula (`prd.txt` §9.3):**
  `Priority Score = w1 * Career Relevance + w2 * Skill Gap + w3 * Prerequisite Importance + w4 * Academic Relevance + w5 * Time Feasibility`
- **Acceptance Criteria (`prd.txt`):**
  - Recommendations respond to relevant profile and progress updates.
  - Incomplete prerequisites are identified.
  - Recommendations are not limited to a fixed, identical sequence for all students.
  - The system provides a reason for important recommendations.

### FR-14: AI Mentorship Assistant (`prd.txt` §4 + Master Prompt Context-Aware AI Mentor Extension)
- **Description (`prd.txt`):** Conversational assistant answering student learning and career questions grounded in the student's profile, roadmap, and approved knowledge sources while qualifying unverified information.
- **Master Prompt Extension (Context-Aware AI Mentor):**
  - Multi-turn persistent chat sessions grounded in live database state (student profile, active semester, skill gaps, pending/unlocked roadmap tasks, weekly plan, and verified company/opportunity records).
  - Routed through a single LiteLLM gateway supporting configured free-tier cloud providers (Google Gemini, Groq, OpenRouter) and local CPU-friendly Ollama models, with a deterministic no-key local fallback when no LLM provider is configured.
  - PII minimization: user email, full name, and raw credentials are stripped before external LLM calls.
- **Acceptance Criteria (`prd.txt` + Extension):**
  - Students can submit questions and maintain conversation history.
  - Responses are relevant to the student's live profile, skill-gap, and roadmap context.
  - The assistant can explain roadmap activities and recommendation rationale.
  - Unverified company or opportunity information is clearly qualified.
  - System degrades gracefully to deterministic grounded responses if external LLM keys are absent or rate-limited.

### FR-15: Dashboard (`prd.txt` §4)
- **Description:** Centralized landing hub after login showing welcome banner, academic year/semester, selected career goal, roadmap overview, overall progress, current priorities, pending tasks, recommended next actions, upcoming milestones, and skill-gap indicators.
- **Acceptance Criteria (`prd.txt`):**
  - Dashboard data reflects the authenticated student's information.
  - Progress indicators update after task changes.
  - Students can navigate to detailed modules.

### FR-16 (Master Prompt Extension): Adaptive Weekly Planner
- **Description:** Generates and adapts a concrete weekly study schedule from the student's active semester roadmap tasks, unlocked prerequisites, and `available_hours_per_week` budget.
- **Capabilities:** Hour-budgeted task allocation across days/weeks; automatic spillover/rebalancing when tasks are marked `Needs Revision` or delayed; check-in/completion logging that syncs back into roadmap progress (`FR-12`) and adaptive recommendations (`FR-13`); target workload warnings when semester scope exceeds available weekly hours.
- **Acceptance Criteria:**
  - Weekly plan total scheduled hours do not exceed the student's configured `available_hours_per_week` (unless explicitly overridden by the student).
  - Only prerequisite-satisfied or currently unlocked tasks are scheduled into active weekly slots.
  - Completing or deferring a weekly item updates roadmap progress and triggers adaptive next-week replanning.
  - Students can regenerate or adjust weekly focus without losing completed history.

### FR-17 (Master Prompt Extension): Opportunity Tracker
- **Description:** Structured personal tracker enabling students to discover, bookmark, and track status (`Saved`, `Preparing`, `Applied`, `Interviewing`, `Completed`, `Archived`) for internships, hackathons, and placement drives alongside readiness checklists and deadlines.
- **Capabilities:** Curated catalog of opportunities + student-saved entries; prerequisite/skill-match readiness indicator against student's current skill profile; explicit external URL labeling and verification timestamps.
- **Acceptance Criteria:**
  - Students can browse curated opportunities and save/track personal application status and deadlines.
  - Each opportunity displays required skills and highlights missing prerequisites vs. the student's current skills.
  - External links are clearly marked as external third-party URLs with last-verified metadata.

### FR-18 (Master Prompt Extension / `prd.txt` §3.2): Admin Content & User Management
- **Description:** Administrative console operationalizing §3.2 responsibilities for managing users, career paths, skills, roadmap task templates, learning resources, projects, DSA topics, companies, and opportunities, plus reviewing recommendation explanations and system health/audit logs.
- **Acceptance Criteria:**
  - Only users with role `admin` can access admin endpoints and UI views (RBAC enforced).
  - Admins can create, update, and deactivate career paths, skills, tasks, prerequisite links, resources, projects, companies, and opportunities.
  - Admins can view user accounts and perform administrative password resets when SMTP is unconfigured.

### FR-19 (Master Prompt Extension): Admin AI Provider Configuration
- **Description:** Administrative configuration interface and backend settings service for managing AI Mentor routing across LiteLLM-supported providers (Google Gemini free tier, Groq free tier, OpenRouter `:free`, local Ollama CPU-quantized models, or deterministic fallback), model selection, fallback priority order, rate-limit/PII guardrails, and connectivity testing.
- **Acceptance Criteria:**
  - Admins can select active primary and fallback AI providers/models, toggle PII redaction, and test provider health without editing code.
  - API secrets are stored/read via server-side environment or encrypted/masked settings and are never exposed in plaintext to frontend clients.
  - Changes take effect for subsequent AI Mentor requests immediately, with automatic fallback to deterministic mode if all configured providers fail or hit rate limits.

---

## 3. Non-Functional Requirements (NFR-01 – NFR-08)

| ID | Category | Requirements (`prd.txt` §5) | Target Verification / Operational Metric |
|---|---|---|---|
| **NFR-01** | **Performance** | Fast dashboard operations under normal load; reasonable roadmap generation time; optimized DB queries; avoid redundant recommendation recalculation. | Dashboard & roadmap API P95 < 300ms for single-student reads; deterministic roadmap/weekly plan generation < 500ms; eager-loaded SQLAlchemy queries avoiding N+1 loops. |
| **NFR-02** | **Security** | Secure password hashing; secure authentication; unauthorized access protection; API request validation; no sensitive data in logs; role-based permission enforcement. | Argon2/PBKDF2 password hashing; signed JWT auth with short expiry; Pydantic v2 strict validation; RBAC guards on student vs. admin routes; secrets & PII scrubbed from logs and external AI prompts. |
| **NFR-03** | **Usability** | Simple, understandable UI; consistent navigation; beginner-friendly explanations of technical terms; easy-to-follow roadmaps; clear progress indicators. | Guided multi-step onboarding; plain-language tooltips/descriptions on technical terms; color-coded status badges (`Not Started`, `In Progress`, `Completed`, `Needs Revision`); clear progress bars. |
| **NFR-04** | **Scalability** | Support growing student counts; modular architecture; DB schema extensible for new career paths and resources; extensible recommendation logic. | Stateless FastAPI backend + PostgreSQL indexed relational schema; data-driven career/skill/task tables allowing new roles without code changes; pluggable recommendation strategy interface. |
| **NFR-05** | **Reliability** | Consistent progress persistence; meaningful error messages on failure; invalid input handling; backup-ready database deployment. | ACID PostgreSQL transactions on progress & assessment writes; structured JSON error responses (`400`/`401`/`403`/`404`/`422`); LLM fallback to deterministic mentor on 429/timeout. |
| **NFR-06** | **Compatibility** | Modern web browser support; responsive layouts across desktop, tablet, and mobile screens. | Responsive Tailwind CSS grid/flex layouts tested across desktop (1280px+), tablet (768px), and mobile (375px) viewports in modern Chromium/Firefox/Edge browsers. |
| **NFR-07** | **Maintainability** | Modular codebase; consistent REST API conventions; documented DB structures; configurable recommendation rules; structured error logging. | Clean-room layered FastAPI (`routers/`, `services/`, `repositories/`, `models/`, `schemas/`) + Alembic migrations + configurable scoring weights (`w1`–`w5`). |
| **NFR-08** | **Explainability** | Reasons attached to important recommendations; understandable skill gaps; visibility into which profile inputs drove the roadmap; distinction between mandatory prerequisites and optional recommendations. | Every recommended task/action returns `reason`, `target_skill`, `prerequisites`, and `next_step`; roadmap visually separates mandatory/core path vs. optional enrichment tasks. |

---

## 4. User Roles & Core System Workflows

### 4.1 User Roles (`prd.txt` §3)
1. **Student (Primary User):** Registers/logs in, completes profile and skill assessment, selects/changes career goal, views 4-year/8-semester roadmap, tracks task and project progress, uses adaptive weekly planner, tracks DSA/internships/hackathons/company prep, and consults the AI Mentor.
2. **Administrator (Operations & Content Role):** Manages user accounts (including dev/no-SMTP password resets), maintains skills, career paths, prerequisite DAGs, learning resources, projects, DSA topics, companies, and opportunities, monitors audit/recommendation logs, and configures AI Mentor providers/fallback rules.
3. **Mentor (Optional Future Role — Phase 5+):** Reviews assigned students' progress, provides qualitative feedback, suggests roadmap adjustments, and guides career decisions.

### 4.2 Core System Workflows
1. **Student Onboarding (`prd.txt` §8.1):**
   Register & authenticate → Complete academic & availability profile (year, semester, branch, `available_hours_per_week`, learning style) → Select primary career goal (with exploration preview) → Complete initial multi-domain skill assessment → System computes baseline skill levels & skill gaps → System generates initial 8-semester roadmap & first weekly plan → Redirect to Student Dashboard.
2. **Personalized Roadmap Generation (`prd.txt` §8.2):**
   Fetch student profile & career goal → Load `career_skills` requirements & `student_skills` proficiencies → Compute `Skill Gap(s) = max(0, Required - Current)` → Resolve prerequisite DAG via topological ordering (Kahn's algorithm) → Weight candidate tasks using configurable `Priority Score` (`w1`–`w5`) factoring academic semester and weekly hours → Persist `roadmaps` + `roadmap_tasks` (with explanation metadata) → Render semester-by-semester view.
3. **Adaptive Update Workflow (`prd.txt` §8.3):**
   Student updates task status (`Not Started` / `In Progress` / `Completed` / `Needs Revision`) or completes a skill check/project → Persist `student_progress` transactionally → Re-evaluate dependent downstream tasks in DAG (unlocking newly satisfied tasks) → Update skill proficiency **only** upon assessment/evidence/explicit evaluation (never solely from clicking "Completed") → Re-run recommendation prioritization → Refresh Dashboard, Weekly Planner, and Next Actions.
4. **Adaptive Weekly Planning Workflow (Extension):**
   Read active semester unlocked tasks + `Needs Revision` items + `available_hours_per_week` → Select highest-priority tasks fitting the hour budget → Generate `weekly_plans` & `weekly_plan_items` across study blocks → Student logs completed/deferred items during the week → Unfinished items roll forward or trigger workload warning; completions sync to `student_progress`.
5. **Placement Preparation & Opportunity Tracking Workflow (v1 Phase 4):**
   Student accesses DSA tracker, company profiles (with sourced/approximate hiring stage disclaimers), and opportunity board → Reviews skill readiness vs. target company/opportunity prerequisites → Saves opportunities to personal tracker (`Saved` → `Preparing` → `Applied` → `Interviewing`) and links prep tasks/checklists to roadmap progress.
6. **Context-Aware AI Mentorship Workflow (v1 Phase 5):**
   Student submits question in AI Mentor chat → Backend retrieves live context summary (year/semester, career goal, top skill gaps, unlocked/pending tasks, active weekly plan) and strips PII → LiteLLM gateway routes request to primary free-tier provider (e.g., Gemini / Groq / OpenRouter) or local Ollama → If unavailable/rate-limited, falls back down configured chain to deterministic rule-grounded response → Response cites student roadmap context and qualifies unverified external claims → Message pair persisted in `ai_mentor_messages`.

---

## 5. Required Modules & Normalized Database Entities

### 5.1 Logical Modules (20 Core Modules)
1. Authentication & Session Security (`FR-01`)
2. Student Profile & Preferences (`FR-02`)
3. Career Goal Explorer & Selector (`FR-03`)
4. Initial & Periodic Skill Assessment (`FR-04`)
5. Personalized 4-Year Roadmap Generator (`FR-05`)
6. Semester-Wise & Milestone Curriculum View (`FR-05`)
7. Skill-Gap Analysis & Visualization (`FR-06`)
8. Learning Resource Recommendation Engine (`FR-07`)
9. Project Recommendation & Portfolio Tracker (`FR-08`)
10. DSA & Competitive Programming Tracker (`FR-09`)
11. Internship & Hackathon Guidance (`FR-10`)
12. Placement & Company Preparation Hub (`FR-11`)
13. Progress & Activity History Tracker (`FR-12`)
14. Adaptive Rule & Prerequisite DAG Engine (`FR-13`)
15. Centralized Student Dashboard & Charts (`FR-15`)
16. Context-Aware AI Mentorship Assistant (`FR-14`)
17. Adaptive Weekly Study Planner (`FR-16`)
18. Opportunity Tracker (`FR-17`)
19. Admin Content, Catalog & User Management (`FR-18`)
20. Admin AI Provider & LiteLLM Configuration (`FR-19`)

### 5.2 Normalized PostgreSQL Database Entities
Upgrading `prd.txt` §7 (11 logical tables) to a fully normalized relational schema:
- **Core Identity & Profile:** `users` (includes `role`: `student`/`admin`/`mentor`, `is_active`), `password_reset_tokens`, `student_profiles` (FK `career_id` instead of plain text).
- **Skills & Career Taxonomy:** `skills`, `skill_prerequisites` (DAG self-join), `career_paths`, `career_skills` (with `required_level` 0–5, `priority`), `student_skills` (`proficiency_level` 0–5, `evidence_source`, `updated_at`).
- **Assessments:** `assessment_questions`, `skill_assessments` (session header), `assessment_responses`.
- **Roadmaps & DAG Execution:** `roadmap_templates` / `template_tasks` (curated catalog), `template_task_prerequisites` (DAG join table replacing single FK), `roadmaps` (versioned per user/career), `roadmap_tasks` (assigned semester, `estimated_hours`, `is_mandatory`, `explanation_json`), `roadmap_task_prerequisites` (instance DAG edges), `student_progress` (`status`, `completion_date`, `evidence_url`, `notes`), `recommendation_logs` (explainability & audit trail).
- **Resources & Projects:** `learning_resources`, `resource_skills` (normalized join replacing text `topic`), `projects`, `project_skills` (normalized join replacing unnormalized `required_skills`), `student_projects` (`planned`/`in_progress`/`completed`, repo URL).
- **Adaptive Weekly Planner:** `weekly_plans` (`week_start`, `allocated_hours`, `target_hours`), `weekly_plan_items` (`roadmap_task_id`, `planned_hours`, `day_slot`, `status`).
- **Career Prep, DSA & Opportunities (v1 Phase 4):** `dsa_topics` (with prerequisite order), `student_dsa_progress`, `companies`, `company_hiring_stages` (with `source_label`, `is_approximate`, `last_verified_at`), `opportunities` (internships/hackathons with `external_url`, `is_external=true`), `student_opportunity_tracker`.
- **AI Mentor & Admin Operations (v1 Phase 5):** `ai_mentor_sessions`, `ai_mentor_messages`, `ai_provider_configs` (provider, model, priority order, enabled flag, temperature/max_tokens, PII redaction toggle), `admin_audit_logs`.

---

## 6. MVP Scope vs. Full v1 & Future Scope

| Tier | Included Phases / Capabilities | Rationale & Milestone Gate |
|---|---|---|
| **MVP (First Milestone)** | **Phases 1–3 + Adaptive Weekly Planner:**<br>• Auth, RBAC, Dev/Admin Password Reset (`FR-01`)<br>• Student Profile & Onboarding (`FR-02`)<br>• Career Goal Selection (`FR-03`)<br>• Initial Skill Assessment (`FR-04`)<br>• 4-Year / 8-Semester Roadmap + Prerequisite DAG (`FR-05`)<br>• Skill-Gap Analysis (`FR-06`)<br>• Learning Resource & Project Recommendations (`FR-07`, `FR-08`)<br>• Progress Tracking & Adaptive Re-Planning (`FR-12`, `FR-13`)<br>• Student Dashboard & Visualizations (`FR-15`)<br>• **Adaptive Weekly Planner** (`FR-16`)<br>• Core Admin Catalog CRUD & User/Reset Management (`FR-18` subset) | Delivers the complete end-to-end personalized academic roadmap, adaptive progress loop, and immediate weekly execution cadence before introducing external placement catalogs or LLM orchestration. |
| **Full v1 (Second Milestone)** | **Phase 4 (Career Preparation) + Phase 5 Core Extensions:**<br>• DSA & Competitive Programming Tracker (`FR-09`)<br>• Internship & Hackathon Guidance + **Opportunity Tracker** (`FR-10`, `FR-17`)<br>• Placement & Company Preparation Hub (`FR-11`)<br>• **Context-Aware AI Mentor** via LiteLLM gateway (`FR-14` Extended)<br>• **Admin AI Provider Configuration** (`FR-19`) & Full Audit Console (`FR-18`) | Adds placement readiness, live opportunity pipeline tracking, and safe free-tier/local AI mentorship on top of a verified roadmap and progress engine. |
| **Future (Post-v1)** | **PRD §3.3 & §16 Enhancements:**<br>• Human Mentor Role & Mentor Dashboard (`§3.3`)<br>• Resume & GitHub Portfolio Automated Analyzer<br>• Coding-platform API sync (LeetCode/Codeforces)<br>• Calendar/Deadline Push Notifications & Peer Communities<br>• ML-based Collaborative Filtering (`scikit-learn`) once sufficient interaction data exists<br>• Native Mobile App | Explicitly deferred until core adoption generates sufficient longitudinal student data and human mentorship workflows are prioritized. |

---

## 7. Missing/Ambiguous Requirements & PRD vs. Master Prompt Conflicts

1. **Admin AI Provider Configuration (Missing in `prd.txt`)**
   - *Conflict/Gap:* `prd.txt` §3.2 defines general Admin content/system duties and §12.2 mentions an optional AI model/API, but lacks requirements for configuring AI providers, models, fallback chains, or local vs. cloud routing. Master Prompt requires Admin AI Provider Config.
   - *Resolution:* Formalized as `FR-19` with `ai_provider_configs` persistence, server-side secret handling (`.env` / masked config), LiteLLM routing across verified late-2026 free-tier providers (`gemini/gemini-3.5-flash-lite`, `groq/openai/gpt-oss-20b` / `qwen/qwen3.8-27b` respecting 8,000 TPM limits, `openrouter/:free`, local `ollama_chat/qwen2.5:3b` or `llama3.2:1b`), and deterministic no-key fallback.

2. **MVP Phase Timing of AI Mentor & Weekly Planner (Conflict)**
   - *Conflict:* `prd.txt` §14 places Phases 1–3 as MVP, AI Mentorship in Phase 5, and "Personalized weekly study schedules" in §16 Future Enhancements, whereas the Master Prompt highlights Weekly Planner and AI Mentor as flagship differentiators.
   - *Approved Resolution:* **Phases 1–3 + Adaptive Weekly Planner** form the **first MVP milestone** so students get actionable week-by-week schedules immediately; **Placement/Opportunity Prep (Phase 4)** and **Context-Aware AI Mentor + Admin AI Config (Phase 5)** follow in Full v1.

3. **Normalized DAG Prerequisites vs. Single Foreign Key (Schema Conflict)**
   - *Conflict:* `prd.txt` §7.8 defines `Roadmap Tasks.prerequisite_task_id` as a single scalar column, which cannot model tasks with multiple prerequisites (contradicting FR-05, FR-08, and FR-13).
   - *Resolution:* Replace the single FK with normalized many-to-many DAG edge tables (`template_task_prerequisites`, `roadmap_task_prerequisites`, and `skill_prerequisites`), enforced with cycle detection and topological sorting (Kahn's algorithm).

4. **Pure-Python Rule Engine vs. Pandas/Scikit-learn (Architecture Conflict)**
   - *Conflict:* `prd.txt` §6.4 lists Pandas, NumPy, and Scikit-learn in the Recommendation Engine stack, while §9.1–9.4 prescribes a deterministic rule-based and weighted linear formula and §11.7 notes ML requires historical interaction data that does not exist at launch.
   - *Resolution:* Implement the entire MVP/v1 recommendation, skill-gap, DAG ordering, and weekly-planning engine in **pure Python** for zero-overhead, transparent, deterministic execution within a 16GB RAM Windows Docker footprint. Keep Scikit-learn/Pandas out of runtime dependencies until Future ML phases.

5. **Password Recovery Without SMTP (Ambiguity/Gap)**
   - *Conflict:* `prd.txt` FR-01 and §10.2 require password recovery, but no SMTP server or email provider is configured in `prd.txt` §6 or §12.2.
   - *Approved Resolution:* Implement a token-based password reset flow backed by `password_reset_tokens` (hashed expiring tokens). When SMTP is unconfigured (`SMTP_ENABLED=false`), provide a **dev-friendly reset token workflow** (logged securely/returned in dev mode only) alongside an **Administrator-triggered password reset** in the Admin Console, behind an abstract `EmailSender` interface ready for production SMTP.

6. **Undefined Skill Scale & Mastery Update Rule (Ambiguity)**
   - *Gap:* `prd.txt` §9.2 requires a consistent skill scale and §8.3 forbids equating task completion with skill mastery, without specifying concrete mechanics.
   - *Resolution:* Standardize on an integer `0–5` proficiency scale across skills, assessments, and career targets. Require skill level increases to originate from completed assessments, verified project/evidence submissions, or explicit re-evaluation rather than mere task checkbox toggles.

7. **Free-Tier AI Privacy & Quota Constraints (Operational Gap)**
   - *Gap:* `prd.txt` §11.5 warns about AI misinformation, and NFR-02 requires data protection, while late-2026 free-tier APIs impose strict constraints (Google Gemini global free tier allows training on prompts and restricts EEA/UK/CH client serving; Groq free tier caps at 8,000 TPM and retired `llama-3.1-8b-instant` / `llama-3.3-70b-versatile` on 2026-08-16; OpenRouter `:free` defaults to 50 RPD unless `$10+` lifetime credits are loaded).
   - *Resolution:* Enforce PII scrubbing before external AI calls, compact prompt budgets (`< 2,500` tokens context) to fit Groq's 8,000 TPM cap, support local CPU Ollama (`ollama_chat/qwen2.5:3b` or `llama3.2:1b`) for zero external egress, and provide deterministic grounded fallback responses.

---

## 8. Requirement-to-Feature Traceability Mapping

| Requirement ID | Requirement Name | Core Feature / Module | Target Scope | Primary DB Entities |
|---|---|---|---|---|
| **FR-01** | User Registration & Auth | Auth & Session Security (+ Dev/Admin Reset) | MVP | `users`, `password_reset_tokens` |
| **FR-02** | Student Profile Management | Student Profile & Onboarding | MVP | `student_profiles` |
| **FR-03** | Career Goal Selection | Career Explorer & Goal Selector | MVP | `career_paths`, `career_skills`, `student_profiles` |
| **FR-04** | Initial Skill Assessment | Skill Assessment Engine | MVP | `assessment_questions`, `skill_assessments`, `assessment_responses`, `student_skills` |
| **FR-05** | Personalized Roadmap Generation | 4-Year / 8-Semester Roadmap & DAG Engine | MVP | `roadmaps`, `roadmap_tasks`, `roadmap_task_prerequisites` |
| **FR-06** | Skill-Gap Analysis | Skill-Gap Analyzer (`max(0, req - curr)`) | MVP | `skills`, `career_skills`, `student_skills` |
| **FR-07** | Learning Resource Recommendation | Resource Recommender | MVP | `learning_resources`, `resource_skills` |
| **FR-08** | Project Recommendation Module | Project Recommender & Tracker | MVP | `projects`, `project_skills`, `student_projects` |
| **FR-09** | DSA & CP Guidance | DSA Topic Roadmap & Practice Tracker | v1 | `dsa_topics`, `student_dsa_progress` |
| **FR-10** | Internship & Hackathon Guidance | Internship/Hackathon Readiness & Checklists | v1 | `opportunities`, `roadmap_tasks` |
| **FR-11** | Placement & Company Preparation | Company Prep Hub (Sourced/Approx Stages) | v1 | `companies`, `company_hiring_stages` |
| **FR-12** | Progress Tracking | Progress Manager & Learning History | MVP | `student_progress`, `roadmap_tasks` |
| **FR-13** | Adaptive Recommendation Engine | Pure-Python Rule + DAG + Weighted Scorer | MVP | `recommendation_logs`, `student_progress`, `student_skills` |
| **FR-14** | AI Mentorship Assistant (Ext.) | Context-Aware AI Mentor (LiteLLM + Fallback) | v1 | `ai_mentor_sessions`, `ai_mentor_messages` |
| **FR-15** | Dashboard | Centralized Student Dashboard & Charts | MVP | Aggregated read across `roadmaps`, `student_progress`, `student_skills`, `weekly_plans` |
| **FR-16** | Adaptive Weekly Planner | Weekly Study Scheduler & Hour Budgeter | MVP | `weekly_plans`, `weekly_plan_items` |
| **FR-17** | Opportunity Tracker | Internship/Hackathon Personal Pipeline | v1 | `opportunities`, `student_opportunity_tracker` |
| **FR-18** | Admin Content & User Mgmt | Admin Catalog CRUD, Logs & Reset Console | MVP (Core) / v1 (Full) | `users`, `career_paths`, `skills`, `learning_resources`, `projects`, `companies`, `opportunities`, `admin_audit_logs` |
| **FR-19** | Admin AI Provider Config | AI Gateway & Provider Routing Settings | v1 | `ai_provider_configs`, `admin_audit_logs` |
| **NFR-01–08** | Cross-Cutting Quality Attributes | Middleware, Validation, Responsive UI, Explainability Payload, Pure-Python Core | MVP + v1 | Indexed FKs, `recommendation_logs`, `admin_audit_logs` |
