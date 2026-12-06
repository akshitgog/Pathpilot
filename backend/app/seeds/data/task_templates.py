"""8-semester task templates (56) and strictly acyclic prerequisite DAG."""

# Categories allowed:
# 'fundamentals', 'dsa', 'core_cs', 'development', 'project', 'internship_prep', 'placement_prep'
# Difficulties allowed:
# 'beginner', 'intermediate', 'advanced'

TASK_TEMPLATES: list[dict] = [
    # =========================================================================
    # SEMESTER 1 (Year 1: Programming Foundations, Git, Linux, Web Basics)
    # =========================================================================
    {
        "slug": "sem1-prog-syntax-logic",
        "title": "Master Variables, Loops, Functions & Problem Breakdown",
        "description": (
            "Write 30+ small console programs covering conditionals, loops, functions, "
            "and input/output edge cases without relying on copy-paste."
        ),
        "primary_skill_slug": "programming-fundamentals",
        "category": "fundamentals",
        "difficulty": "beginner",
        "recommended_semester_min": 1,
        "recommended_semester_max": 2,
        "estimated_hours": 14,
        "is_active": True,
    },
    {
        "slug": "sem1-python-core-fluency",
        "title": "Build Fluency in Python Data Types & Standard Library",
        "description": (
            "Practice lists, dicts, sets, tuples, list comprehensions, file I/O, "
            "and virtual environments (venv) in Python 3."
        ),
        "primary_skill_slug": "python",
        "category": "fundamentals",
        "difficulty": "beginner",
        "recommended_semester_min": 1,
        "recommended_semester_max": 3,
        "estimated_hours": 12,
        "is_active": True,
    },
    {
        "slug": "sem1-cpp-java-basics",
        "title": "Learn Strongly Typed Programming in C++ or Java",
        "description": (
            "Understand compilation, memory types, pointers/references, and core "
            "standard containers (C++ STL vectors/maps or Java Collections)."
        ),
        "primary_skill_slug": "cpp-java",
        "category": "fundamentals",
        "difficulty": "beginner",
        "recommended_semester_min": 1,
        "recommended_semester_max": 3,
        "estimated_hours": 14,
        "is_active": True,
    },
    {
        "slug": "sem1-git-github-workflow",
        "title": "Set Up Git & GitHub Branching Workflow",
        "description": (
            "Initialize repositories, write clean commit messages, resolve merge "
            "conflicts, and publish a well-documented profile README."
        ),
        "primary_skill_slug": "git-github",
        "category": "fundamentals",
        "difficulty": "beginner",
        "recommended_semester_min": 1,
        "recommended_semester_max": 2,
        "estimated_hours": 6,
        "is_active": True,
    },
    {
        "slug": "sem1-linux-cli-essentials",
        "title": "Navigate Linux Terminal, Permissions & Shell Scripting",
        "description": (
            "Practice grep, find, pipes, chmod/chown, SSH keys, and basic bash "
            "automation scripts in Ubuntu/WSL."
        ),
        "primary_skill_slug": "linux-shell",
        "category": "fundamentals",
        "difficulty": "beginner",
        "recommended_semester_min": 1,
        "recommended_semester_max": 3,
        "estimated_hours": 8,
        "is_active": True,
    },
    {
        "slug": "sem1-html-css-foundations",
        "title": "Build Responsive Static Pages with Semantic HTML & CSS",
        "description": (
            "Create accessible multi-section layouts using Flexbox, CSS Grid, "
            "media queries, and clean typography."
        ),
        "primary_skill_slug": "html-css-js",
        "category": "development",
        "difficulty": "beginner",
        "recommended_semester_min": 1,
        "recommended_semester_max": 2,
        "estimated_hours": 10,
        "is_active": True,
    },
    {
        "slug": "sem1-cli-starter-project",
        "title": "Ship Your First CLI Utility Project on GitHub",
        "description": (
            "Build a tested command-line expense tracker or study timer with JSON "
            "persistence, clean README, and tagged v1.0 release."
        ),
        "primary_skill_slug": "programming-fundamentals",
        "category": "project",
        "difficulty": "beginner",
        "recommended_semester_min": 1,
        "recommended_semester_max": 2,
        "estimated_hours": 10,
        "is_active": True,
    },
    # =========================================================================
    # SEMESTER 2 (Year 1: OOP, JS, Math/Stats, Intro Arrays, Portfolio v1)
    # =========================================================================
    {
        "slug": "sem2-oop-pillars-design",
        "title": "Apply Object-Oriented Programming & SOLID Principles",
        "description": (
            "Implement encapsulation, inheritance, polymorphism, composition over "
            "inheritance, and clean class hierarchies in Python, Java, or C++."
        ),
        "primary_skill_slug": "oop",
        "category": "fundamentals",
        "difficulty": "beginner",
        "recommended_semester_min": 2,
        "recommended_semester_max": 3,
        "estimated_hours": 12,
        "is_active": True,
    },
    {
        "slug": "sem2-arrays-strings-hashing",
        "title": "Solve 35 Core Arrays, Strings & HashMap Problems",
        "description": (
            "Master frequency counting, prefix sums, two-pointer scans, and sliding "
            "windows with Big-O time and space analysis."
        ),
        "primary_skill_slug": "arrays-strings",
        "category": "dsa",
        "difficulty": "beginner",
        "recommended_semester_min": 2,
        "recommended_semester_max": 4,
        "estimated_hours": 16,
        "is_active": True,
    },
    {
        "slug": "sem2-javascript-dom-async",
        "title": "Master Modern ES6+ JavaScript, DOM Events & Fetch API",
        "description": (
            "Build interactive browser features using closures, array methods, "
            "promises, async/await, and REST API consumption."
        ),
        "primary_skill_slug": "html-css-js",
        "category": "development",
        "difficulty": "beginner",
        "recommended_semester_min": 2,
        "recommended_semester_max": 3,
        "estimated_hours": 12,
        "is_active": True,
    },
    {
        "slug": "sem2-stats-probability-core",
        "title": "Study Descriptive Statistics, Probability & Distributions",
        "description": (
            "Cover mean/variance, conditional probability, Bayes theorem, normal/binomial "
            "distributions, and hypothesis testing basics."
        ),
        "primary_skill_slug": "statistics-probability",
        "category": "fundamentals",
        "difficulty": "beginner",
        "recommended_semester_min": 2,
        "recommended_semester_max": 4,
        "estimated_hours": 10,
        "is_active": True,
    },
    {
        "slug": "sem2-unit-testing-debugging",
        "title": "Write Automated Unit Tests & Master Debugger Breakpoints",
        "description": (
            "Use pytest/Jest/JUnit to write unit tests covering happy paths and edge "
            "cases, and inspect call stacks with an IDE debugger."
        ),
        "primary_skill_slug": "testing-debugging",
        "category": "fundamentals",
        "difficulty": "beginner",
        "recommended_semester_min": 2,
        "recommended_semester_max": 4,
        "estimated_hours": 8,
        "is_active": True,
    },
    {
        "slug": "sem2-portfolio-website-v1",
        "title": "Deploy Personal Portfolio Website & Technical Resume v1",
        "description": (
            "Create a clean 1-page technical resume and live portfolio site hosted "
            "on GitHub Pages, Netlify, or Vercel."
        ),
        "primary_skill_slug": "resume-portfolio",
        "category": "internship_prep",
        "difficulty": "beginner",
        "recommended_semester_min": 2,
        "recommended_semester_max": 4,
        "estimated_hours": 8,
        "is_active": True,
    },
    {
        "slug": "sem2-interactive-web-project",
        "title": "Build an Interactive Frontend Mini-App with Public API",
        "description": (
            "Develop a responsive task board or weather/analytics dashboard using "
            "vanilla JS or TypeScript and persistent localStorage."
        ),
        "primary_skill_slug": "html-css-js",
        "category": "project",
        "difficulty": "beginner",
        "recommended_semester_min": 2,
        "recommended_semester_max": 3,
        "estimated_hours": 12,
        "is_active": True,
    },
    # =========================================================================
    # SEMESTER 3 (Year 2: Linear DSA, SQL/DBMS, TypeScript, Pandas, Intro Dev)
    # =========================================================================
    {
        "slug": "sem3-linked-lists-stacks-queues",
        "title": "Master Linked Lists, Stacks, Queues & Monotonic Patterns",
        "description": (
            "Implement singly/doubly linked lists, fast-slow pointers, next-greater "
            "element stacks, and BFS queue simulations."
        ),
        "primary_skill_slug": "linked-lists-stacks-queues",
        "category": "dsa",
        "difficulty": "intermediate",
        "recommended_semester_min": 3,
        "recommended_semester_max": 5,
        "estimated_hours": 14,
        "is_active": True,
    },
    {
        "slug": "sem3-searching-sorting-greedy",
        "title": "Master Binary Search on Answer, Sorting & Greedy Proofs",
        "description": (
            "Solve rotated array search, allocation problems, merge intervals, "
            "and activity-selection greedy strategies."
        ),
        "primary_skill_slug": "searching-sorting-greedy",
        "category": "dsa",
        "difficulty": "intermediate",
        "recommended_semester_min": 3,
        "recommended_semester_max": 5,
        "estimated_hours": 14,
        "is_active": True,
    },
    {
        "slug": "sem3-sql-relational-dbms",
        "title": "Design Normalized Relational Schemas & Write Complex SQL",
        "description": (
            "Practice JOINs, CTEs, window functions, B-tree indexing, 3NF normalization, "
            "and ACID transaction isolation levels in PostgreSQL."
        ),
        "primary_skill_slug": "sql-dbms",
        "category": "core_cs",
        "difficulty": "intermediate",
        "recommended_semester_min": 3,
        "recommended_semester_max": 5,
        "estimated_hours": 14,
        "is_active": True,
    },
    {
        "slug": "sem3-typescript-react-basics",
        "title": "Build Type-Safe UI Components with TypeScript & React",
        "description": (
            "Learn React hooks (useState, useEffect, useMemo), props typing, "
            "client-side routing, and form validation."
        ),
        "primary_skill_slug": "react",
        "category": "development",
        "difficulty": "intermediate",
        "recommended_semester_min": 3,
        "recommended_semester_max": 5,
        "estimated_hours": 16,
        "is_active": True,
    },
    {
        "slug": "sem3-rest-api-principles",
        "title": "Design & Document RESTful HTTP APIs with OpenAPI",
        "description": (
            "Master HTTP verbs, status codes, pagination, DTO validation, JWT "
            "authentication, and consistent error envelopes."
        ),
        "primary_skill_slug": "rest-apis",
        "category": "development",
        "difficulty": "intermediate",
        "recommended_semester_min": 3,
        "recommended_semester_max": 5,
        "estimated_hours": 10,
        "is_active": True,
    },
    {
        "slug": "sem3-pandas-numpy-eda",
        "title": "Perform Exploratory Data Analysis with NumPy & Pandas",
        "description": (
            "Clean messy CSV/JSON datasets, handle missing values, compute groupbys, "
            "and summarize metrics using vectorized operations."
        ),
        "primary_skill_slug": "pandas-numpy",
        "category": "development",
        "difficulty": "intermediate",
        "recommended_semester_min": 3,
        "recommended_semester_max": 5,
        "estimated_hours": 12,
        "is_active": True,
    },
    {
        "slug": "sem3-db-backed-crud-project",
        "title": "Build a Database-Backed REST Service Project",
        "description": (
            "Create a full CRUD backend with migrations, authentication, and "
            "automated API integration tests."
        ),
        "primary_skill_slug": "node-fastapi",
        "category": "project",
        "difficulty": "intermediate",
        "recommended_semester_min": 3,
        "recommended_semester_max": 5,
        "estimated_hours": 16,
        "is_active": True,
    },
    # =========================================================================
    # SEMESTER 4 (Year 2: Trees/Graphs, OS, CN, Backend/Data/Security Core)
    # =========================================================================
    {
        "slug": "sem4-recursion-backtracking",
        "title": "Master Recursion Trees & Backtracking Templates",
        "description": (
            "Solve subsets, permutations, combination sum, N-Queens, and grid "
            "search problems with clean pruning."
        ),
        "primary_skill_slug": "recursion-backtracking",
        "category": "dsa",
        "difficulty": "intermediate",
        "recommended_semester_min": 4,
        "recommended_semester_max": 6,
        "estimated_hours": 12,
        "is_active": True,
    },
    {
        "slug": "sem4-trees-graphs-traversal",
        "title": "Solve 35 Tree, BST, Heap & Graph Traversal Problems",
        "description": (
            "Master DFS/BFS, tree recursion, lowest common ancestor, topological "
            "sort, Union-Find, and Dijkstra's shortest path."
        ),
        "primary_skill_slug": "trees-graphs",
        "category": "dsa",
        "difficulty": "intermediate",
        "recommended_semester_min": 4,
        "recommended_semester_max": 6,
        "estimated_hours": 20,
        "is_active": True,
    },
    {
        "slug": "sem4-operating-systems-core",
        "title": "Master Operating Systems: Processes, Threads & Memory",
        "description": (
            "Understand context switching, mutexes/semaphores, deadlock conditions, "
            "CPU scheduling, paging, and virtual memory."
        ),
        "primary_skill_slug": "operating-systems",
        "category": "core_cs",
        "difficulty": "intermediate",
        "recommended_semester_min": 4,
        "recommended_semester_max": 6,
        "estimated_hours": 14,
        "is_active": True,
    },
    {
        "slug": "sem4-computer-networks-core",
        "title": "Master Computer Networks: TCP/IP, DNS, HTTP & TLS",
        "description": (
            "Trace packet flow from DNS lookup and TCP 3-way handshake through TLS "
            "encryption, HTTP caching, and load balancing."
        ),
        "primary_skill_slug": "computer-networks",
        "category": "core_cs",
        "difficulty": "intermediate",
        "recommended_semester_min": 4,
        "recommended_semester_max": 6,
        "estimated_hours": 12,
        "is_active": True,
    },
    {
        "slug": "sem4-fastapi-node-production",
        "title": "Build Production Backend Architecture with FastAPI or Node",
        "description": (
            "Implement layered services, dependency injection, RBAC guards, "
            "pagination, and structured logging."
        ),
        "primary_skill_slug": "node-fastapi",
        "category": "development",
        "difficulty": "intermediate",
        "recommended_semester_min": 4,
        "recommended_semester_max": 6,
        "estimated_hours": 14,
        "is_active": True,
    },
    {
        "slug": "sem4-data-viz-ml-foundations",
        "title": "Train & Evaluate First ML Models with Scikit-Learn",
        "description": (
            "Build reproducible EDA notebooks and train regression, classification, "
            "and cross-validated tree models with proper metrics."
        ),
        "primary_skill_slug": "ml-basics",
        "category": "development",
        "difficulty": "intermediate",
        "recommended_semester_min": 4,
        "recommended_semester_max": 6,
        "estimated_hours": 14,
        "is_active": True,
    },
    {
        "slug": "sem4-fullstack-capstone-v1",
        "title": "Ship a Deployed Full-Stack Web Application",
        "description": (
            "Connect a React + TypeScript frontend to a relational backend API with "
            "authentication and live deployment."
        ),
        "primary_skill_slug": "react",
        "category": "project",
        "difficulty": "intermediate",
        "recommended_semester_min": 4,
        "recommended_semester_max": 6,
        "estimated_hours": 20,
        "is_active": True,
    },
    # =========================================================================
    # SEMESTER 5 (Year 3: DP, Docker/CI-CD, Track Depth, Hackathons, Resume)
    # =========================================================================
    {
        "slug": "sem5-dynamic-programming-core",
        "title": "Master 1D/2D Dynamic Programming & State Transitions",
        "description": (
            "Convert recursive solutions to memoized and bottom-up DP tables across "
            "knapsack, LCS, grid paths, and interval DP."
        ),
        "primary_skill_slug": "dynamic-programming",
        "category": "dsa",
        "difficulty": "advanced",
        "recommended_semester_min": 5,
        "recommended_semester_max": 7,
        "estimated_hours": 18,
        "is_active": True,
    },
    {
        "slug": "sem5-docker-compose-workflows",
        "title": "Containerize Multi-Service Apps with Docker & Compose",
        "description": (
            "Write lean multi-stage Dockerfiles, configure PostgreSQL/Redis healthchecks, "
            "and manage local dev stacks with Docker Compose."
        ),
        "primary_skill_slug": "docker-containers",
        "category": "development",
        "difficulty": "intermediate",
        "recommended_semester_min": 5,
        "recommended_semester_max": 7,
        "estimated_hours": 10,
        "is_active": True,
    },
    {
        "slug": "sem5-cicd-github-actions",
        "title": "Automate Linting, Testing & Builds with GitHub Actions",
        "description": (
            "Configure CI workflows that run pytest, TypeScript checks, and Docker "
            "builds automatically on every pull request."
        ),
        "primary_skill_slug": "cicd-automation",
        "category": "development",
        "difficulty": "intermediate",
        "recommended_semester_min": 5,
        "recommended_semester_max": 7,
        "estimated_hours": 8,
        "is_active": True,
    },
    {
        "slug": "sem5-owasp-appsec-audit",
        "title": "Audit Web Apps Against the OWASP Top 10 Checklist",
        "description": (
            "Identify and remediate SQL injection, XSS, CSRF, broken access control, "
            "and insecure JWT/secret handling."
        ),
        "primary_skill_slug": "owasp-appsec",
        "category": "core_cs",
        "difficulty": "intermediate",
        "recommended_semester_min": 5,
        "recommended_semester_max": 7,
        "estimated_hours": 10,
        "is_active": True,
    },
    {
        "slug": "sem5-deep-learning-pytorch",
        "title": "Build & Train Neural Networks with PyTorch",
        "description": (
            "Implement training loops, loss functions, dropout, batch norm, and "
            "transfer learning on image or tabular datasets."
        ),
        "primary_skill_slug": "deep-learning",
        "category": "development",
        "difficulty": "advanced",
        "recommended_semester_min": 5,
        "recommended_semester_max": 7,
        "estimated_hours": 16,
        "is_active": True,
    },
    {
        "slug": "sem5-hackathon-team-sprint",
        "title": "Participate in a 24-48 Hour Hackathon & Ship a Demo",
        "description": (
            "Collaborate in a team to scope an MVP, ship working code under time "
            "constraints, and record a 3-minute product pitch."
        ),
        "primary_skill_slug": "git-github",
        "category": "project",
        "difficulty": "intermediate",
        "recommended_semester_min": 5,
        "recommended_semester_max": 7,
        "estimated_hours": 18,
        "is_active": True,
    },
    {
        "slug": "sem5-ats-resume-impact-bullets",
        "title": "Upgrade Resume with Quantified XYZ Impact Bullets",
        "description": (
            "Rewrite project and coursework bullets using measurable metrics, "
            "ATS-friendly formatting, and peer/mentor review."
        ),
        "primary_skill_slug": "resume-portfolio",
        "category": "internship_prep",
        "difficulty": "intermediate",
        "recommended_semester_min": 5,
        "recommended_semester_max": 7,
        "estimated_hours": 6,
        "is_active": True,
    },
    # =========================================================================
    # SEMESTER 6 (Year 3: System Design, Cloud, Internships, Track Projects)
    # =========================================================================
    {
        "slug": "sem6-system-design-fundamentals",
        "title": "Learn Scalable System Design: Caching, Sharding & Queues",
        "description": (
            "Design URL shorteners, rate limiters, and notification feeds covering "
            "Redis caching, CDNs, read replicas, and async workers."
        ),
        "primary_skill_slug": "system-design-basics",
        "category": "core_cs",
        "difficulty": "advanced",
        "recommended_semester_min": 6,
        "recommended_semester_max": 8,
        "estimated_hours": 14,
        "is_active": True,
    },
    {
        "slug": "sem6-cloud-deployment-aws-gcp",
        "title": "Deploy Cloud Services with Managed DB, Storage & IAM",
        "description": (
            "Provision least-privilege IAM roles, object storage, and containerized "
            "web services on AWS/GCP/Azure free tiers."
        ),
        "primary_skill_slug": "cloud-platforms",
        "category": "development",
        "difficulty": "intermediate",
        "recommended_semester_min": 6,
        "recommended_semester_max": 8,
        "estimated_hours": 14,
        "is_active": True,
    },
    {
        "slug": "sem6-ui-architecture-performance",
        "title": "Optimize Frontend State, Accessibility & Core Web Vitals",
        "description": (
            "Audit bundle size, ARIA keyboard navigation, optimistic updates, "
            "and error boundaries in production React apps."
        ),
        "primary_skill_slug": "state-management-ui",
        "category": "development",
        "difficulty": "advanced",
        "recommended_semester_min": 6,
        "recommended_semester_max": 8,
        "estimated_hours": 12,
        "is_active": True,
    },
    {
        "slug": "sem6-nlp-rag-project",
        "title": "Build an Applied AI / RAG Assistant with Evaluation",
        "description": (
            "Create a document Q&A pipeline using embeddings, retrieval chunking, "
            "deterministic fallbacks, and latency/quality checks."
        ),
        "primary_skill_slug": "nlp-llm-basics",
        "category": "project",
        "difficulty": "advanced",
        "recommended_semester_min": 6,
        "recommended_semester_max": 8,
        "estimated_hours": 18,
        "is_active": True,
    },
    {
        "slug": "sem6-network-security-hardening",
        "title": "Practice Network Packet Analysis & Linux Server Hardening",
        "description": (
            "Inspect traffic with Wireshark/tcpdump, configure UFW firewalls, "
            "disable weak SSH auth, and review audit logs."
        ),
        "primary_skill_slug": "network-security",
        "category": "core_cs",
        "difficulty": "intermediate",
        "recommended_semester_min": 6,
        "recommended_semester_max": 8,
        "estimated_hours": 12,
        "is_active": True,
    },
    {
        "slug": "sem6-internship-application-sprint",
        "title": "Execute Summer Internship Application & Outreach Pipeline",
        "description": (
            "Target 25+ curated internship roles, tailor resumes per track, track "
            "online assessments, and complete 5 timed mock OAs."
        ),
        "primary_skill_slug": "interview-aptitude",
        "category": "internship_prep",
        "difficulty": "intermediate",
        "recommended_semester_min": 6,
        "recommended_semester_max": 7,
        "estimated_hours": 12,
        "is_active": True,
    },
    {
        "slug": "sem6-timed-dsa-oa-drills",
        "title": "Complete 10 Timed 90-Minute Online Assessment DSA Drills",
        "description": (
            "Simulate real OA pressure by solving 2-3 unseen medium/hard problems "
            "in 90 minutes without editorial hints."
        ),
        "primary_skill_slug": "trees-graphs",
        "category": "internship_prep",
        "difficulty": "advanced",
        "recommended_semester_min": 6,
        "recommended_semester_max": 8,
        "estimated_hours": 15,
        "is_active": True,
    },
    # =========================================================================
    # SEMESTER 7 (Year 4: Capstone, K8s/IaC, Company Prep, Mock Interviews)
    # =========================================================================
    {
        "slug": "sem7-kubernetes-terraform-lab",
        "title": "Orchestrate Containers with Kubernetes & Terraform IaC",
        "description": (
            "Author Deployment/Service manifests, liveness probes, and modular "
            "Terraform configurations for reproducible environments."
        ),
        "primary_skill_slug": "kubernetes-iac",
        "category": "development",
        "difficulty": "advanced",
        "recommended_semester_min": 7,
        "recommended_semester_max": 8,
        "estimated_hours": 14,
        "is_active": True,
    },
    {
        "slug": "sem7-cryptography-iam-architecture",
        "title": "Implement Zero-Trust IAM, OAuth2 & Secrets Rotation",
        "description": (
            "Apply symmetric/asymmetric crypto primitives, PKI certificates, OAuth2 "
            "PKCE flows, and principle-of-least-privilege policies."
        ),
        "primary_skill_slug": "cryptography-iam",
        "category": "core_cs",
        "difficulty": "advanced",
        "recommended_semester_min": 7,
        "recommended_semester_max": 8,
        "estimated_hours": 12,
        "is_active": True,
    },
    {
        "slug": "sem7-bi-analytics-dashboard-project",
        "title": "Deliver an End-to-End KPI Analytics & BI Dashboard",
        "description": (
            "Combine SQL warehouse modeling, Python statistical cohort analysis, "
            "and interactive executive charts with clear business insights."
        ),
        "primary_skill_slug": "data-visualization",
        "category": "project",
        "difficulty": "intermediate",
        "recommended_semester_min": 7,
        "recommended_semester_max": 8,
        "estimated_hours": 14,
        "is_active": True,
    },
    {
        "slug": "sem7-capstone-architecture-milestone",
        "title": "Build & Document Flagship Final-Year Capstone Project",
        "description": (
            "Architect a multi-component capstone with ADRs, CI/CD tests, metrics, "
            "and a live architecture walkthrough video."
        ),
        "primary_skill_slug": "system-design-basics",
        "category": "project",
        "difficulty": "advanced",
        "recommended_semester_min": 7,
        "recommended_semester_max": 8,
        "estimated_hours": 24,
        "is_active": True,
    },
    {
        "slug": "sem7-cs-core-interview-revision",
        "title": "Rapid Revision of OS, DBMS, CN & OOP Interview Questions",
        "description": (
            "Consolidate concise cheat sheets and practice explaining indexing, "
            "deadlocks, TLS handshakes, and SOLID aloud."
        ),
        "primary_skill_slug": "sql-dbms",
        "category": "placement_prep",
        "difficulty": "intermediate",
        "recommended_semester_min": 7,
        "recommended_semester_max": 8,
        "estimated_hours": 12,
        "is_active": True,
    },
    {
        "slug": "sem7-company-specific-dsa-sheet",
        "title": "Complete Target Company DSA Revision Sheet (50 Problems)",
        "description": (
            "Re-solve high-frequency arrays, trees, graphs, and DP patterns while "
            "narrating complexity trade-offs cleanly."
        ),
        "primary_skill_slug": "dynamic-programming",
        "category": "placement_prep",
        "difficulty": "advanced",
        "recommended_semester_min": 7,
        "recommended_semester_max": 8,
        "estimated_hours": 20,
        "is_active": True,
    },
    {
        "slug": "sem7-aptitude-reasoning-sprints",
        "title": "Practice Quantitative Aptitude & Logical Reasoning Tests",
        "description": (
            "Complete 12 timed aptitude sets covering probability, combinatorics, "
            "speed-distance, and data interpretation for campus OAs."
        ),
        "primary_skill_slug": "interview-aptitude",
        "category": "placement_prep",
        "difficulty": "intermediate",
        "recommended_semester_min": 7,
        "recommended_semester_max": 8,
        "estimated_hours": 10,
        "is_active": True,
    },
    # =========================================================================
    # SEMESTER 8 (Year 4: Final Placement Polish, Behavioral, Security/Offer Prep)
    # =========================================================================
    {
        "slug": "sem8-behavioral-star-storybank",
        "title": "Prepare 10 STAR Behavioral Stories & Leadership Examples",
        "description": (
            "Craft structured stories for conflict resolution, ownership, failure "
            "recovery, and tight-deadline execution."
        ),
        "primary_skill_slug": "interview-aptitude",
        "category": "placement_prep",
        "difficulty": "beginner",
        "recommended_semester_min": 8,
        "recommended_semester_max": 8,
        "estimated_hours": 6,
        "is_active": True,
    },
    {
        "slug": "sem8-mock-technical-interviews",
        "title": "Complete 6 Peer or Mentor Live Mock Technical Interviews",
        "description": (
            "Run 45-minute live coding + project deep-dive simulations with "
            "written feedback on clarity and edge-case testing."
        ),
        "primary_skill_slug": "interview-aptitude",
        "category": "placement_prep",
        "difficulty": "advanced",
        "recommended_semester_min": 8,
        "recommended_semester_max": 8,
        "estimated_hours": 10,
        "is_active": True,
    },
    {
        "slug": "sem8-lld-machine-coding-drills",
        "title": "Solve 5 Low-Level Design (LLD) Machine Coding Prompts",
        "description": (
            "Design clean extensible code for Parking Lot, Splitwise, Rate Limiter, "
            "and Cache Eviction within 75-minute timeboxes."
        ),
        "primary_skill_slug": "oop",
        "category": "placement_prep",
        "difficulty": "advanced",
        "recommended_semester_min": 8,
        "recommended_semester_max": 8,
        "estimated_hours": 12,
        "is_active": True,
    },
    {
        "slug": "sem8-security-auditing-capstone-check",
        "title": "Run Security Hardening & Threat Model Review on Capstone",
        "description": (
            "Perform dependency scanning, secret scanning, and threat modeling "
            "before publishing your flagship portfolio project."
        ),
        "primary_skill_slug": "linux-hardening-pentest",
        "category": "core_cs",
        "difficulty": "advanced",
        "recommended_semester_min": 8,
        "recommended_semester_max": 8,
        "estimated_hours": 8,
        "is_active": True,
    },
    {
        "slug": "sem8-portfolio-github-polish",
        "title": "Finalize GitHub Showcase, Architecture Diagrams & Live Links",
        "description": (
            "Verify every pinned repository has working setup instructions, tests, "
            "screenshots, and zero broken demo links."
        ),
        "primary_skill_slug": "resume-portfolio",
        "category": "placement_prep",
        "difficulty": "beginner",
        "recommended_semester_min": 8,
        "recommended_semester_max": 8,
        "estimated_hours": 6,
        "is_active": True,
    },
    {
        "slug": "sem8-open-source-contribution",
        "title": "Submit a Meaningful Open-Source PR with Tests & Docs",
        "description": (
            "Triage a good-first-issue in a real repository, adhere to style guides, "
            "and collaborate through code review."
        ),
        "primary_skill_slug": "git-github",
        "category": "project",
        "difficulty": "intermediate",
        "recommended_semester_min": 8,
        "recommended_semester_max": 8,
        "estimated_hours": 10,
        "is_active": True,
    },
    {
        "slug": "sem8-offer-readiness-transition-plan",
        "title": "Build First-90-Days Engineering Onboarding Playbook",
        "description": (
            "Review production debugging habits, code review etiquette, and role-specific "
            "ramp-up goals ahead of full-time joining."
        ),
        "primary_skill_slug": "testing-debugging",
        "category": "placement_prep",
        "difficulty": "beginner",
        "recommended_semester_min": 8,
        "recommended_semester_max": 8,
        "estimated_hours": 5,
        "is_active": True,
    },
]

# Strictly acyclic DAG: (task_slug, prerequisite_task_slug)
# Always satisfies prereq.recommended_semester_min <= task.recommended_semester_min
TASK_PREREQUISITES: list[tuple[str, str]] = [
    # Sem 1 internal
    ("sem1-python-core-fluency", "sem1-prog-syntax-logic"),
    ("sem1-cpp-java-basics", "sem1-prog-syntax-logic"),
    ("sem1-cli-starter-project", "sem1-prog-syntax-logic"),
    ("sem1-cli-starter-project", "sem1-git-github-workflow"),
    # Sem 2 -> Sem 1
    ("sem2-oop-pillars-design", "sem1-prog-syntax-logic"),
    ("sem2-arrays-strings-hashing", "sem1-prog-syntax-logic"),
    ("sem2-javascript-dom-async", "sem1-html-css-foundations"),
    ("sem2-unit-testing-debugging", "sem1-prog-syntax-logic"),
    ("sem2-unit-testing-debugging", "sem1-git-github-workflow"),
    ("sem2-portfolio-website-v1", "sem1-git-github-workflow"),
    ("sem2-portfolio-website-v1", "sem1-html-css-foundations"),
    ("sem2-interactive-web-project", "sem2-javascript-dom-async"),
    # Sem 3 -> Sem 1/2
    ("sem3-linked-lists-stacks-queues", "sem2-arrays-strings-hashing"),
    ("sem3-searching-sorting-greedy", "sem2-arrays-strings-hashing"),
    ("sem3-sql-relational-dbms", "sem1-prog-syntax-logic"),
    ("sem3-typescript-react-basics", "sem2-javascript-dom-async"),
    ("sem3-rest-api-principles", "sem2-javascript-dom-async"),
    ("sem3-pandas-numpy-eda", "sem1-python-core-fluency"),
    ("sem3-pandas-numpy-eda", "sem2-stats-probability-core"),
    ("sem3-db-backed-crud-project", "sem3-sql-relational-dbms"),
    ("sem3-db-backed-crud-project", "sem3-rest-api-principles"),
    # Sem 4 -> Sem 2/3
    ("sem4-recursion-backtracking", "sem2-arrays-strings-hashing"),
    ("sem4-trees-graphs-traversal", "sem3-linked-lists-stacks-queues"),
    ("sem4-trees-graphs-traversal", "sem4-recursion-backtracking"),
    ("sem4-operating-systems-core", "sem1-linux-cli-essentials"),
    ("sem4-computer-networks-core", "sem1-linux-cli-essentials"),
    ("sem4-fastapi-node-production", "sem3-db-backed-crud-project"),
    ("sem4-fastapi-node-production", "sem2-oop-pillars-design"),
    ("sem4-data-viz-ml-foundations", "sem3-pandas-numpy-eda"),
    ("sem4-fullstack-capstone-v1", "sem3-typescript-react-basics"),
    ("sem4-fullstack-capstone-v1", "sem3-db-backed-crud-project"),
    # Sem 5 -> Sem 3/4
    ("sem5-dynamic-programming-core", "sem4-trees-graphs-traversal"),
    ("sem5-dynamic-programming-core", "sem3-searching-sorting-greedy"),
    ("sem5-docker-compose-workflows", "sem1-linux-cli-essentials"),
    ("sem5-docker-compose-workflows", "sem4-fastapi-node-production"),
    ("sem5-cicd-github-actions", "sem5-docker-compose-workflows"),
    ("sem5-cicd-github-actions", "sem2-unit-testing-debugging"),
    ("sem5-owasp-appsec-audit", "sem3-rest-api-principles"),
    ("sem5-deep-learning-pytorch", "sem4-data-viz-ml-foundations"),
    ("sem5-hackathon-team-sprint", "sem4-fullstack-capstone-v1"),
    ("sem5-ats-resume-impact-bullets", "sem2-portfolio-website-v1"),
    # Sem 6 -> Sem 4/5
    ("sem6-system-design-fundamentals", "sem4-computer-networks-core"),
    ("sem6-system-design-fundamentals", "sem4-fastapi-node-production"),
    ("sem6-cloud-deployment-aws-gcp", "sem5-docker-compose-workflows"),
    ("sem6-cloud-deployment-aws-gcp", "sem4-computer-networks-core"),
    ("sem6-ui-architecture-performance", "sem3-typescript-react-basics"),
    ("sem6-nlp-rag-project", "sem5-deep-learning-pytorch"),
    ("sem6-network-security-hardening", "sem4-computer-networks-core"),
    ("sem6-internship-application-sprint", "sem5-ats-resume-impact-bullets"),
    ("sem6-timed-dsa-oa-drills", "sem4-trees-graphs-traversal"),
    # Sem 7 -> Sem 5/6
    ("sem7-kubernetes-terraform-lab", "sem6-cloud-deployment-aws-gcp"),
    ("sem7-cryptography-iam-architecture", "sem6-network-security-hardening"),
    ("sem7-bi-analytics-dashboard-project", "sem3-pandas-numpy-eda"),
    ("sem7-bi-analytics-dashboard-project", "sem3-sql-relational-dbms"),
    ("sem7-capstone-architecture-milestone", "sem6-system-design-fundamentals"),
    ("sem7-capstone-architecture-milestone", "sem5-cicd-github-actions"),
    ("sem7-cs-core-interview-revision", "sem4-operating-systems-core"),
    ("sem7-cs-core-interview-revision", "sem4-computer-networks-core"),
    ("sem7-cs-core-interview-revision", "sem3-sql-relational-dbms"),
    ("sem7-company-specific-dsa-sheet", "sem5-dynamic-programming-core"),
    ("sem7-company-specific-dsa-sheet", "sem6-timed-dsa-oa-drills"),
    # Sem 8 -> Sem 7
    ("sem8-mock-technical-interviews", "sem7-company-specific-dsa-sheet"),
    ("sem8-mock-technical-interviews", "sem7-cs-core-interview-revision"),
    ("sem8-lld-machine-coding-drills", "sem2-oop-pillars-design"),
    ("sem8-lld-machine-coding-drills", "sem7-cs-core-interview-revision"),
    ("sem8-security-auditing-capstone-check", "sem5-owasp-appsec-audit"),
    ("sem8-security-auditing-capstone-check", "sem7-capstone-architecture-milestone"),
    ("sem8-portfolio-github-polish", "sem7-capstone-architecture-milestone"),
    ("sem8-open-source-contribution", "sem5-cicd-github-actions"),
    ("sem8-offer-readiness-transition-plan", "sem8-mock-technical-interviews"),
]
