"""Curated free learning resources (30) and portfolio projects (18) with project-skill links."""

# resource_type IN ('documentation', 'course', 'video', 'article', 'practice', 'book')
# difficulty_level IN ('beginner', 'intermediate', 'advanced')
LEARNING_RESOURCES: list[dict] = [
    {
        "skill_slug": "programming-fundamentals",
        "title": "CS50's Introduction to Computer Science",
        "resource_type": "course",
        "url": "https://cs50.harvard.edu/x/",
        "provider_name": "Harvard CS50",
        "difficulty_level": "beginner",
        "is_free": True,
    },
    {
        "skill_slug": "programming-fundamentals",
        "title": "HackerRank Prepare Algorithms & Logic Track",
        "resource_type": "practice",
        "url": "https://www.hackerrank.com/domains/algorithms",
        "provider_name": "HackerRank",
        "difficulty_level": "beginner",
        "is_free": True,
    },
    {
        "skill_slug": "python",
        "title": "Official Python 3 Tutorial",
        "resource_type": "documentation",
        "url": "https://docs.python.org/3/tutorial/",
        "provider_name": "Python Docs",
        "difficulty_level": "beginner",
        "is_free": True,
    },
    {
        "skill_slug": "python",
        "title": "freeCodeCamp Scientific Computing with Python",
        "resource_type": "course",
        "url": "https://www.freecodecamp.org/learn/scientific-computing-with-python/",
        "provider_name": "freeCodeCamp",
        "difficulty_level": "beginner",
        "is_free": True,
    },
    {
        "skill_slug": "cpp-java",
        "title": "cppreference Standard Library & STL Reference",
        "resource_type": "documentation",
        "url": "https://en.cppreference.com/w/",
        "provider_name": "cppreference",
        "difficulty_level": "intermediate",
        "is_free": True,
    },
    {
        "skill_slug": "cpp-java",
        "title": "GeeksforGeeks C++ STL Complete Guide",
        "resource_type": "article",
        "url": "https://www.geeksforgeeks.org/the-c-standard-template-library-stl/",
        "provider_name": "GeeksforGeeks",
        "difficulty_level": "beginner",
        "is_free": True,
    },
    {
        "skill_slug": "git-github",
        "title": "Pro Git Book (Official Free Edition)",
        "resource_type": "book",
        "url": "https://git-scm.com/book/en/v2",
        "provider_name": "Git SCM",
        "difficulty_level": "beginner",
        "is_free": True,
    },
    {
        "skill_slug": "git-github",
        "title": "GitHub Skills Interactive Courses",
        "resource_type": "practice",
        "url": "https://skills.github.com/",
        "provider_name": "GitHub",
        "difficulty_level": "beginner",
        "is_free": True,
    },
    {
        "skill_slug": "oop",
        "title": "Refactoring Guru: Design Patterns & OOP Principles",
        "resource_type": "article",
        "url": "https://refactoring.guru/design-patterns",
        "provider_name": "Refactoring Guru",
        "difficulty_level": "intermediate",
        "is_free": True,
    },
    {
        "skill_slug": "testing-debugging",
        "title": "pytest Official Documentation & Getting Started",
        "resource_type": "documentation",
        "url": "https://docs.pytest.org/en/stable/getting-started.html",
        "provider_name": "pytest Docs",
        "difficulty_level": "beginner",
        "is_free": True,
    },
    {
        "skill_slug": "arrays-strings",
        "title": "LeetCode Explore: Arrays & Strings Card",
        "resource_type": "practice",
        "url": "https://leetcode.com/explore/learn/card/array-and-string/",
        "provider_name": "LeetCode",
        "difficulty_level": "beginner",
        "is_free": True,
    },
    {
        "skill_slug": "linked-lists-stacks-queues",
        "title": "GeeksforGeeks Data Structures: Stacks, Queues & Linked Lists",
        "resource_type": "article",
        "url": "https://www.geeksforgeeks.org/data-structures/",
        "provider_name": "GeeksforGeeks",
        "difficulty_level": "intermediate",
        "is_free": True,
    },
    {
        "skill_slug": "trees-graphs",
        "title": "LeetCode Graph & Tree Explore Modules",
        "resource_type": "practice",
        "url": "https://leetcode.com/explore/learn/card/graph/",
        "provider_name": "LeetCode",
        "difficulty_level": "intermediate",
        "is_free": True,
    },
    {
        "skill_slug": "dynamic-programming",
        "title": "GeeksforGeeks Dynamic Programming Patterns Guide",
        "resource_type": "article",
        "url": "https://www.geeksforgeeks.org/dynamic-programming/",
        "provider_name": "GeeksforGeeks",
        "difficulty_level": "advanced",
        "is_free": True,
    },
    {
        "skill_slug": "sql-dbms",
        "title": "PostgreSQL Tutorial & SQL Practice",
        "resource_type": "documentation",
        "url": "https://www.postgresql.org/docs/current/tutorial.html",
        "provider_name": "PostgreSQL Docs",
        "difficulty_level": "beginner",
        "is_free": True,
    },
    {
        "skill_slug": "sql-dbms",
        "title": "HackerRank SQL Domain Challenges",
        "resource_type": "practice",
        "url": "https://www.hackerrank.com/domains/sql",
        "provider_name": "HackerRank",
        "difficulty_level": "intermediate",
        "is_free": True,
    },
    {
        "skill_slug": "operating-systems",
        "title": "Operating Systems: Three Easy Pieces (OSTEP)",
        "resource_type": "book",
        "url": "https://pages.cs.wisc.edu/~remzi/OSTEP/",
        "provider_name": "OSTEP",
        "difficulty_level": "intermediate",
        "is_free": True,
    },
    {
        "skill_slug": "computer-networks",
        "title": "MDN HTTP & Web Networking Overview",
        "resource_type": "documentation",
        "url": "https://developer.mozilla.org/en-US/docs/Web/HTTP/Overview",
        "provider_name": "MDN Web Docs",
        "difficulty_level": "beginner",
        "is_free": True,
    },
    {
        "skill_slug": "system-design-basics",
        "title": "System Design Primer (Open-Source Guide)",
        "resource_type": "article",
        "url": "https://github.com/donnemartin/system-design-primer",
        "provider_name": "GitHub Open Source",
        "difficulty_level": "advanced",
        "is_free": True,
    },
    {
        "skill_slug": "html-css-js",
        "title": "MDN Learn Web Development (HTML, CSS & JavaScript)",
        "resource_type": "documentation",
        "url": "https://developer.mozilla.org/en-US/docs/Learn",
        "provider_name": "MDN Web Docs",
        "difficulty_level": "beginner",
        "is_free": True,
    },
    {
        "skill_slug": "html-css-js",
        "title": "freeCodeCamp Responsive Web Design & JavaScript",
        "resource_type": "course",
        "url": "https://www.freecodecamp.org/learn/2022/responsive-web-design/",
        "provider_name": "freeCodeCamp",
        "difficulty_level": "beginner",
        "is_free": True,
    },
    {
        "skill_slug": "typescript",
        "title": "TypeScript Official Handbook",
        "resource_type": "documentation",
        "url": "https://www.typescriptlang.org/docs/handbook/intro.html",
        "provider_name": "TypeScript Docs",
        "difficulty_level": "intermediate",
        "is_free": True,
    },
    {
        "skill_slug": "react",
        "title": "React Official Documentation (react.dev Learn)",
        "resource_type": "documentation",
        "url": "https://react.dev/learn",
        "provider_name": "React Docs",
        "difficulty_level": "intermediate",
        "is_free": True,
    },
    {
        "skill_slug": "node-fastapi",
        "title": "FastAPI Official User Guide & Tutorial",
        "resource_type": "documentation",
        "url": "https://fastapi.tiangolo.com/tutorial/",
        "provider_name": "FastAPI Docs",
        "difficulty_level": "intermediate",
        "is_free": True,
    },
    {
        "skill_slug": "pandas-numpy",
        "title": "Kaggle Learn: Pandas & Data Manipulation",
        "resource_type": "course",
        "url": "https://www.kaggle.com/learn/pandas",
        "provider_name": "Kaggle Learn",
        "difficulty_level": "beginner",
        "is_free": True,
    },
    {
        "skill_slug": "ml-basics",
        "title": "Kaggle Learn: Intro to Machine Learning",
        "resource_type": "course",
        "url": "https://www.kaggle.com/learn/intro-to-machine-learning",
        "provider_name": "Kaggle Learn",
        "difficulty_level": "intermediate",
        "is_free": True,
    },
    {
        "skill_slug": "deep-learning",
        "title": "PyTorch Official 60-Minute Blitz Tutorial",
        "resource_type": "documentation",
        "url": "https://pytorch.org/tutorials/beginner/deep_learning_60min_blitz.html",
        "provider_name": "PyTorch Docs",
        "difficulty_level": "advanced",
        "is_free": True,
    },
    {
        "skill_slug": "linux-shell",
        "title": "Linux Journey Interactive Curriculum",
        "resource_type": "course",
        "url": "https://linuxjourney.com/",
        "provider_name": "Linux Journey",
        "difficulty_level": "beginner",
        "is_free": True,
    },
    {
        "skill_slug": "docker-containers",
        "title": "Docker Official Getting Started Guide",
        "resource_type": "documentation",
        "url": "https://docs.docker.com/get-started/",
        "provider_name": "Docker Docs",
        "difficulty_level": "intermediate",
        "is_free": True,
    },
    {
        "skill_slug": "owasp-appsec",
        "title": "PortSwigger Web Security Academy (Free Labs)",
        "resource_type": "practice",
        "url": "https://portswigger.net/web-security",
        "provider_name": "PortSwigger",
        "difficulty_level": "intermediate",
        "is_free": True,
    },
]

# difficulty IN ('beginner', 'intermediate', 'advanced')
PROJECTS: list[dict] = [
    {
        "title": "CLI Habit & Expense Tracker with JSON Persistence",
        "description": (
            "Build an interactive command-line tool that tracks daily coding habits "
            "and student expenses with CSV export and pytest unit coverage."
        ),
        "difficulty": "beginner",
        "category": "CLI & Fundamentals",
        "technology_stack": ["Python", "pytest", "Git", "JSON"],
        "expected_outcome": "Clean modular CLI repository with >85% test coverage and tagged v1.0 release.",
        "learning_objectives": [
            "Separate business logic from CLI argument parsing",
            "Write deterministic unit tests for edge cases",
            "Practice clean Git commits and README documentation",
        ],
        "career_slug": "sde",
        "skill_slugs": ["programming-fundamentals", "python", "git-github", "testing-debugging"],
    },
    {
        "title": "In-Memory Key-Value Store & LRU Cache Engine",
        "description": (
            "Implement an extensible LRU/LFU cache library with thread-safe locking, "
            "TTL expiration, and benchmark suites in C++ or Python."
        ),
        "difficulty": "intermediate",
        "category": "Systems & DSA",
        "technology_stack": ["C++ / Python", "Hash Maps", "Doubly Linked List", "Benchmarks"],
        "expected_outcome": "O(1) get/put cache engine demonstrating OOP and DSA mastery.",
        "learning_objectives": [
            "Combine hash maps with doubly linked lists for O(1) eviction",
            "Design clean interfaces using OOP principles",
            "Benchmark throughput and latency under load",
        ],
        "career_slug": "sde",
        "skill_slugs": ["oop", "linked-lists-stacks-queues", "arrays-strings", "testing-debugging"],
    },
    {
        "title": "Distributed URL Shortener & Analytics Service",
        "description": (
            "Build a high-throughput URL shortener featuring custom aliases, expiration "
            "TTLs, rate limiting, and click analytics backed by PostgreSQL & Docker."
        ),
        "difficulty": "advanced",
        "category": "Backend & System Design",
        "technology_stack": ["FastAPI", "PostgreSQL", "Docker", "REST APIs"],
        "expected_outcome": "Containerized API with Swagger docs, rate limiting, and integration tests.",
        "learning_objectives": [
            "Model indexed relational schemas for fast short-code lookups",
            "Implement token-bucket or sliding-window rate limiting",
            "Package multi-container services with Docker Compose",
        ],
        "career_slug": "backend",
        "skill_slugs": ["node-fastapi", "sql-dbms", "rest-apis", "system-design-basics", "docker-containers"],
    },
    {
        "title": "JWT Auth & Role-Based Task API Boilerplate",
        "description": (
            "Create a production-ready REST API with PBKDF2/Argon2 password hashing, "
            "refresh tokens, RBAC guards, and Alembic migrations."
        ),
        "difficulty": "intermediate",
        "category": "Backend Engineering",
        "technology_stack": ["FastAPI", "SQLAlchemy 2.0", "PostgreSQL", "PyJWT", "pytest"],
        "expected_outcome": "Reusable backend starter passing automated security and RBAC tests.",
        "learning_objectives": [
            "Implement stateless access/refresh JWT flows safely",
            "Enforce role-based authorization dependencies",
            "Write integration tests against an isolated test DB",
        ],
        "career_slug": "backend",
        "skill_slugs": ["node-fastapi", "rest-apis", "sql-dbms", "testing-debugging", "owasp-appsec"],
    },
    {
        "title": "Campus Study Planner & Kanban Board",
        "description": (
            "Develop a full-stack study planner where students organize semester courses, "
            "drag-and-drop weekly tasks, and track study hours."
        ),
        "difficulty": "intermediate",
        "category": "Full-Stack Web",
        "technology_stack": ["React", "TypeScript", "FastAPI", "PostgreSQL", "Tailwind CSS"],
        "expected_outcome": "Live full-stack application with persistent database state and responsive UI.",
        "learning_objectives": [
            "Connect typed React client queries to REST API endpoints",
            "Handle optimistic UI updates and validation errors",
            "Deploy frontend and backend via Docker Compose",
        ],
        "career_slug": "fullstack",
        "skill_slugs": ["react", "typescript", "node-fastapi", "sql-dbms", "rest-apis"],
    },
    {
        "title": "Real-Time Collaborative Markdown Notes App",
        "description": (
            "Build a full-stack workspace supporting tagged notes, instant search, "
            "version history snapshots, and shareable read-only links."
        ),
        "difficulty": "advanced",
        "category": "Full-Stack Web",
        "technology_stack": ["React", "TypeScript", "Node.js / FastAPI", "PostgreSQL", "CI/CD"],
        "expected_outcome": "Production-grade web app with GitHub Actions CI and automated tests.",
        "learning_objectives": [
            "Design full-text search queries in PostgreSQL",
            "Manage complex client state and keyboard shortcuts",
            "Automate lint, build, and test checks in CI",
        ],
        "career_slug": "fullstack",
        "skill_slugs": ["react", "typescript", "state-management-ui", "sql-dbms", "cicd-automation"],
    },
    {
        "title": "Accessible Component Library & Design System",
        "description": (
            "Create a lightweight React + TypeScript UI kit with keyboard-accessible "
            "modals, tabs, toast notifications, and theme tokens."
        ),
        "difficulty": "intermediate",
        "category": "Frontend Engineering",
        "technology_stack": ["React", "TypeScript", "Tailwind CSS", "ARIA"],
        "expected_outcome": "Documented component showcase with 100% keyboard navigability.",
        "learning_objectives": [
            "Apply WAI-ARIA roles, focus traps, and Escape handling",
            "Author reusable generic TypeScript component props",
            "Maintain consistent spacing and color contrast",
        ],
        "career_slug": "frontend",
        "skill_slugs": ["html-css-js", "typescript", "react", "state-management-ui"],
    },
    {
        "title": "Interactive Algorithm & Graph Traversal Visualizer",
        "description": (
            "Build a browser-based visualizer animating BFS, DFS, Dijkstra, and "
            "sorting algorithms step-by-step with speed controls."
        ),
        "difficulty": "beginner",
        "category": "Frontend & DSA",
        "technology_stack": ["HTML5", "CSS Grid", "TypeScript / JavaScript", "React"],
        "expected_outcome": "Interactive web tool useful for explaining DSA intuition in interviews.",
        "learning_objectives": [
            "Model step-by-step algorithm state snapshots",
            "Render smooth animations without blocking the main thread",
            "Reinforce graph and sorting mechanics visually",
        ],
        "career_slug": "frontend",
        "skill_slugs": ["html-css-js", "react", "trees-graphs", "searching-sorting-greedy"],
    },
    {
        "title": "Student Placement & Internship Funnel SQL Analytics",
        "description": (
            "Analyze synthetic multi-year campus placement datasets using PostgreSQL "
            "window functions and build an interactive KPI report."
        ),
        "difficulty": "beginner",
        "category": "Data Analytics",
        "technology_stack": ["PostgreSQL", "SQL", "Python", "Pandas", "Matplotlib"],
        "expected_outcome": "Reproducible analytics notebook and SQL query pack answering 12 business questions.",
        "learning_objectives": [
            "Write CTEs, window rankings, and cohort retention queries",
            "Detect outliers and missing values systematically",
            "Summarize insights into clear executive charts",
        ],
        "career_slug": "data-analyst",
        "skill_slugs": ["sql-dbms", "pandas-numpy", "data-visualization", "statistics-probability"],
    },
    {
        "title": "E-Commerce Cohort Retention & A/B Test Analyzer",
        "description": (
            "Clean transactional order logs, run statistical A/B hypothesis tests, "
            "and visualize customer lifetime value cohorts."
        ),
        "difficulty": "intermediate",
        "category": "Data Analytics & Stats",
        "technology_stack": ["Python", "Pandas", "SciPy", "Seaborn", "SQL"],
        "expected_outcome": "Statistical test report with p-values, confidence intervals, and cohort heatmaps.",
        "learning_objectives": [
            "Choose appropriate t-tests / chi-square / Mann-Whitney tests",
            "Avoid multiple-comparison pitfalls in experiments",
            "Translate statistical outputs into product recommendations",
        ],
        "career_slug": "data-analyst",
        "skill_slugs": ["statistics-probability", "pandas-numpy", "data-visualization", "sql-dbms"],
    },
    {
        "title": "Customer Churn Prediction & Explainability Pipeline",
        "description": (
            "Train gradient-boosted and logistic models on telecom/SaaS churn data "
            "with cross-validation, ROC-AUC tuning, and feature importance plots."
        ),
        "difficulty": "intermediate",
        "category": "Data Science",
        "technology_stack": ["Python", "scikit-learn", "Pandas", "SHAP / Feature Importance"],
        "expected_outcome": "Leakage-free scikit-learn Pipeline achieving strong precision-recall trade-offs.",
        "learning_objectives": [
            "Prevent data leakage using scikit-learn ColumnTransformer & Pipelines",
            "Evaluate imbalanced datasets with PR-AUC and calibration curves",
            "Explain top churn drivers to non-technical stakeholders",
        ],
        "career_slug": "data-scientist",
        "skill_slugs": ["python", "pandas-numpy", "statistics-probability", "ml-basics", "data-visualization"],
    },
    {
        "title": "House Price & Demand Forecasting Workbench",
        "description": (
            "Compare baseline linear regression, ridge/lasso, and random forest "
            "models with residual diagnostics and error slicing."
        ),
        "difficulty": "beginner",
        "category": "Data Science",
        "technology_stack": ["Python", "NumPy", "Pandas", "scikit-learn"],
        "expected_outcome": "Well-documented Jupyter notebook with cross-validated RMSE benchmarks.",
        "learning_objectives": [
            "Engineer domain features and handle skewed numeric targets",
            "Compare bias-variance trade-offs across model families",
            "Communicate error slices clearly",
        ],
        "career_slug": "data-scientist",
        "skill_slugs": ["python", "pandas-numpy", "statistics-probability", "ml-basics"],
    },
    {
        "title": "End-to-End ML Inference Microservice with FastAPI & Docker",
        "description": (
            "Package a trained scikit-learn/PyTorch classifier behind a validated "
            "FastAPI prediction endpoint with healthchecks and latency logging."
        ),
        "difficulty": "intermediate",
        "category": "ML Engineering",
        "technology_stack": ["Python", "FastAPI", "scikit-learn", "Docker", "pytest"],
        "expected_outcome": "Containerized inference service ready for cloud deployment.",
        "learning_objectives": [
            "Validate inference payloads with strict Pydantic schemas",
            "Load model artifacts once at startup without request blocking",
            "Write automated regression tests for model outputs",
        ],
        "career_slug": "ml-engineer",
        "skill_slugs": ["python", "ml-basics", "node-fastapi", "docker-containers", "testing-debugging"],
    },
    {
        "title": "Document Q&A RAG Assistant with Deterministic Fallback",
        "description": (
            "Build a retrieval-augmented assistant over technical PDFs/Markdown "
            "using embeddings, chunking, citation grounding, and evaluation sets."
        ),
        "difficulty": "advanced",
        "category": "Applied AI / ML",
        "technology_stack": ["Python", "PyTorch / Embeddings", "FastAPI", "Evaluation Harness"],
        "expected_outcome": "Grounded Q&A service returning source citations and handling offline mode.",
        "learning_objectives": [
            "Design chunking strategies and hybrid keyword/vector retrieval",
            "Measure retrieval recall and answer faithfulness",
            "Build safe fallbacks when external LLM quotas are unavailable",
        ],
        "career_slug": "ml-engineer",
        "skill_slugs": ["python", "deep-learning", "nlp-llm-basics", "node-fastapi", "rest-apis"],
    },
    {
        "title": "OWASP Vulnerable Web App Lab & Remediation Report",
        "description": (
            "Set up an isolated local vulnerable app, reproduce SQLi/XSS/IDOR flaws "
            "ethically, and write verified code patches + regression tests."
        ),
        "difficulty": "intermediate",
        "category": "Application Security",
        "technology_stack": ["Python / JS", "OWASP ZAP", "SQL", "HTTP Inspection"],
        "expected_outcome": "Detailed remediation report showing before/after patches for 5 OWASP flaws.",
        "learning_objectives": [
            "Identify parameterized-query vs string-concatenation SQLi bugs",
            "Enforce object-level authorization to eliminate IDOR",
            "Apply strict CSP and output encoding against XSS",
        ],
        "career_slug": "cybersecurity",
        "skill_slugs": ["owasp-appsec", "rest-apis", "sql-dbms", "linux-hardening-pentest"],
    },
    {
        "title": "Network Log Anomaly & SSH Intrusion Monitor",
        "description": (
            "Parse Linux auth/nginx logs in Python, detect brute-force spikes, "
            "inspect packet captures, and generate structured security alerts."
        ),
        "difficulty": "beginner",
        "category": "Security Operations",
        "technology_stack": ["Python", "Linux", "tcpdump / Wireshark", "Regex"],
        "expected_outcome": "CLI security log analyzer generating JSON and summary alert reports.",
        "learning_objectives": [
            "Interpret Linux authentication logs and HTTP status anomalies",
            "Analyze TCP/DNS packet headers safely",
            "Automate defensive alerting scripts",
        ],
        "career_slug": "cybersecurity",
        "skill_slugs": ["linux-shell", "computer-networks", "network-security", "python"],
    },
    {
        "title": "Multi-Service CI/CD Pipeline with Docker & Automated Gates",
        "description": (
            "Build a GitHub Actions pipeline that lints, runs unit/integration tests, "
            "scans dependencies, and builds tagged Docker images."
        ),
        "difficulty": "intermediate",
        "category": "DevOps & Automation",
        "technology_stack": ["GitHub Actions", "Docker", "Compose", "Linux"],
        "expected_outcome": "Reproducible CI workflow blocking broken merges automatically.",
        "learning_objectives": [
            "Cache dependencies and optimize multi-stage Docker builds",
            "Run isolated Postgres service containers inside CI",
            "Enforce branch protection and automated quality checks",
        ],
        "career_slug": "cloud-devops",
        "skill_slugs": ["docker-containers", "cicd-automation", "git-github", "linux-shell"],
    },
    {
        "title": "Terraform + Kubernetes Microservice Deployment Blueprint",
        "description": (
            "Provision reproducible cloud/local Kubernetes manifests with health "
            "probes, ConfigMaps, autoscaling, and Terraform state modules."
        ),
        "difficulty": "advanced",
        "category": "Cloud & Infrastructure",
        "technology_stack": ["Kubernetes", "Terraform", "Docker", "Linux", "Cloud IAM"],
        "expected_outcome": "Version-controlled IaC repo deploying a resilient web API + DB.",
        "learning_objectives": [
            "Author declarative Kubernetes Deployments, Services, and Ingress",
            "Separate environment variables and secrets safely",
            "Structure reusable Terraform modules",
        ],
        "career_slug": "cloud-devops",
        "skill_slugs": ["kubernetes-iac", "cloud-platforms", "docker-containers", "linux-shell", "computer-networks"],
    },
]
