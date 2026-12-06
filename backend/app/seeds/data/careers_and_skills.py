"""Career paths, skills, aliases, prerequisite DAG, and career-skill weight mappings."""

from decimal import Decimal

CAREER_PATHS: list[dict] = [
    {
        "slug": "sde",
        "name": "Software Development Engineer",
        "description": (
            "Design, build, test, and scale reliable software systems using strong "
            "data structures, algorithms, core CS foundations, and production engineering practices."
        ),
        "typical_roles": [
            "Software Development Engineer (SDE-1)",
            "Software Engineer",
            "Associate Software Engineer",
            "Product Engineer",
        ],
        "is_active": True,
    },
    {
        "slug": "fullstack",
        "name": "Full-Stack Developer",
        "description": (
            "Build end-to-end web applications spanning responsive UI components, "
            "RESTful APIs, relational databases, and containerized deployments."
        ),
        "typical_roles": [
            "Full-Stack Developer",
            "Full-Stack Software Engineer",
            "Web Application Engineer",
        ],
        "is_active": True,
    },
    {
        "slug": "frontend",
        "name": "Frontend Developer",
        "description": (
            "Craft accessible, performant, interactive user interfaces using modern "
            "HTML, CSS, JavaScript, TypeScript, React, and state management patterns."
        ),
        "typical_roles": [
            "Frontend Developer",
            "UI Engineer",
            "React Developer",
            "Design Systems Engineer",
        ],
        "is_active": True,
    },
    {
        "slug": "backend",
        "name": "Backend Developer",
        "description": (
            "Architect high-throughput APIs, data models, authentication flows, "
            "background workers, and resilient distributed services."
        ),
        "typical_roles": [
            "Backend Engineer",
            "API Developer",
            "Platform Software Engineer",
        ],
        "is_active": True,
    },
    {
        "slug": "data-analyst",
        "name": "Data Analyst",
        "description": (
            "Transform raw operational datasets into actionable insights through SQL, "
            "Python data manipulation, statistical reasoning, and clear visualizations."
        ),
        "typical_roles": [
            "Data Analyst",
            "Business Intelligence Analyst",
            "Product Analyst",
        ],
        "is_active": True,
    },
    {
        "slug": "data-scientist",
        "name": "Data Scientist",
        "description": (
            "Formulate hypotheses, run statistical experiments, engineer features, "
            "and build predictive models to solve complex analytical problems."
        ),
        "typical_roles": [
            "Data Scientist",
            "Applied Data Scientist",
            "Decision Scientist",
        ],
        "is_active": True,
    },
    {
        "slug": "ml-engineer",
        "name": "Machine Learning Engineer",
        "description": (
            "Bridge machine learning research and production by building training "
            "pipelines, neural networks, LLM workflows, and scalable model serving APIs."
        ),
        "typical_roles": [
            "Machine Learning Engineer",
            "AI Engineer",
            "Applied ML Engineer",
        ],
        "is_active": True,
    },
    {
        "slug": "cybersecurity",
        "name": "Cybersecurity Engineer",
        "description": (
            "Secure networks, web applications, and cloud infrastructure through "
            "threat modeling, OWASP AppSec auditing, cryptography, and Linux hardening."
        ),
        "typical_roles": [
            "Cybersecurity Engineer",
            "Application Security Engineer",
            "SOC / Security Analyst",
        ],
        "is_active": True,
    },
    {
        "slug": "cloud-devops",
        "name": "Cloud / DevOps Engineer",
        "description": (
            "Automate build, test, and deployment pipelines while operating reliable "
            "Linux, container, Kubernetes, and multi-environment cloud infrastructure."
        ),
        "typical_roles": [
            "DevOps Engineer",
            "Cloud Engineer",
            "Site Reliability Engineer (SRE)",
        ],
        "is_active": True,
    },
]

# Allowed categories:
# programming, dsa, core_cs, web_dev, data_ml, cloud_devops, security, career_soft
SKILLS: list[dict] = [
    # --- programming (6) ---
    {
        "slug": "programming-fundamentals",
        "name": "Programming Fundamentals",
        "category": "programming",
        "description": "Variables, control flow, loops, functions, modular logic, and computational thinking.",
    },
    {
        "slug": "python",
        "name": "Python",
        "category": "programming",
        "description": "Python syntax, built-in collections, comprehensions, virtual environments, and standard library.",
    },
    {
        "slug": "cpp-java",
        "name": "C++ / Java",
        "category": "programming",
        "description": "Strongly typed systems/application programming in C++ (STL) or Java (Collections & JVM).",
    },
    {
        "slug": "git-github",
        "name": "Git & GitHub",
        "category": "programming",
        "description": "Version control, branching, merging, rebasing, pull requests, and collaborative workflows.",
    },
    {
        "slug": "oop",
        "name": "Object-Oriented Programming (OOP)",
        "category": "programming",
        "description": "Classes, encapsulation, inheritance, polymorphism, abstraction, and SOLID design principles.",
    },
    {
        "slug": "testing-debugging",
        "name": "Unit Testing & Debugging",
        "category": "programming",
        "description": "Writing automated unit/integration tests, assertions, mocking, and systematic debugging.",
    },
    # --- dsa (6) ---
    {
        "slug": "arrays-strings",
        "name": "Arrays & Strings",
        "category": "dsa",
        "description": "Two-pointer techniques, sliding windows, prefix sums, hashing, and string manipulation.",
    },
    {
        "slug": "linked-lists-stacks-queues",
        "name": "Linked Lists, Stacks & Queues",
        "category": "dsa",
        "description": "Pointer manipulation, monotonic stacks, deques, and queue-based simulations.",
    },
    {
        "slug": "searching-sorting-greedy",
        "name": "Searching, Sorting & Greedy",
        "category": "dsa",
        "description": "Binary search variants, divide-and-conquer sorting, intervals, and greedy choice proofs.",
    },
    {
        "slug": "recursion-backtracking",
        "name": "Recursion & Backtracking",
        "category": "dsa",
        "description": "Recursive state trees, permutations, combinations, pruning, and constraint search.",
    },
    {
        "slug": "trees-graphs",
        "name": "Trees & Graphs",
        "category": "dsa",
        "description": "Binary trees, BSTs, heaps, BFS, DFS, topological sort, union-find, and shortest paths.",
    },
    {
        "slug": "dynamic-programming",
        "name": "Dynamic Programming",
        "category": "dsa",
        "description": "Memoization, tabulation, 1D/2D DP, knapsack, LIS, and state-transition optimization.",
    },
    # --- core_cs (4) ---
    {
        "slug": "sql-dbms",
        "name": "SQL & DBMS",
        "category": "core_cs",
        "description": "Relational modeling, joins, aggregations, indexing, normalization, and ACID transactions.",
    },
    {
        "slug": "operating-systems",
        "name": "Operating Systems (OS)",
        "category": "core_cs",
        "description": "Processes, threads, CPU scheduling, deadlocks, synchronization, and virtual memory.",
    },
    {
        "slug": "computer-networks",
        "name": "Computer Networks",
        "category": "core_cs",
        "description": "OSI/TCP-IP layers, HTTP/HTTPS, DNS, TLS, routing, sockets, and latency fundamentals.",
    },
    {
        "slug": "system-design-basics",
        "name": "System Design Basics",
        "category": "core_cs",
        "description": "Caching, load balancing, database scaling, queues, rate limiting, and API trade-offs.",
    },
    # --- web_dev (6) ---
    {
        "slug": "html-css-js",
        "name": "HTML, CSS & JavaScript",
        "category": "web_dev",
        "description": "Semantic HTML5, Flexbox/Grid responsive CSS, DOM manipulation, and modern ES6+ JavaScript.",
    },
    {
        "slug": "typescript",
        "name": "TypeScript",
        "category": "web_dev",
        "description": "Static typing, interfaces, generics, discriminated unions, and type-safe frontend/backend code.",
    },
    {
        "slug": "react",
        "name": "React",
        "category": "web_dev",
        "description": "Component composition, hooks, routing, forms, and client-side data fetching in React.",
    },
    {
        "slug": "rest-apis",
        "name": "REST APIs & HTTP",
        "category": "web_dev",
        "description": "Resource modeling, HTTP status codes, pagination, validation, JWT auth, and OpenAPI docs.",
    },
    {
        "slug": "node-fastapi",
        "name": "Node.js / FastAPI",
        "category": "web_dev",
        "description": "Building production backend services with FastAPI or Node.js/Express and ORM persistence.",
    },
    {
        "slug": "state-management-ui",
        "name": "UI Architecture & State Management",
        "category": "web_dev",
        "description": "Accessibility, design systems, async caching, error boundaries, and frontend performance.",
    },
    # --- data_ml (6) ---
    {
        "slug": "statistics-probability",
        "name": "Statistics & Probability",
        "category": "data_ml",
        "description": "Distributions, hypothesis testing, confidence intervals, correlation, and Bayes theorem.",
    },
    {
        "slug": "pandas-numpy",
        "name": "Pandas & NumPy",
        "category": "data_ml",
        "description": "Vectorized array math, DataFrame cleaning, joins, aggregations, and exploratory analysis.",
    },
    {
        "slug": "data-visualization",
        "name": "Data Visualization & BI",
        "category": "data_ml",
        "description": "Matplotlib/Seaborn charts, dashboards, KPI storytelling, and communicating analytical findings.",
    },
    {
        "slug": "ml-basics",
        "name": "Machine Learning Basics",
        "category": "data_ml",
        "description": "Supervised/unsupervised learning, feature engineering, cross-validation, and scikit-learn.",
    },
    {
        "slug": "deep-learning",
        "name": "Deep Learning & Neural Networks",
        "category": "data_ml",
        "description": "Backpropagation, PyTorch/TensorFlow, CNNs, sequence models, and training regularization.",
    },
    {
        "slug": "nlp-llm-basics",
        "name": "NLP & Applied LLM Engineering",
        "category": "data_ml",
        "description": "Embeddings, transformers, RAG pipelines, prompt evaluation, and structured LLM outputs.",
    },
    # --- cloud_devops (5) ---
    {
        "slug": "linux-shell",
        "name": "Linux & Shell Scripting",
        "category": "cloud_devops",
        "description": "CLI navigation, permissions, processes, bash scripting, logs, and systemd fundamentals.",
    },
    {
        "slug": "docker-containers",
        "name": "Docker & Containers",
        "category": "cloud_devops",
        "description": "Dockerfiles, multi-stage builds, Docker Compose, container networking, and volumes.",
    },
    {
        "slug": "cicd-automation",
        "name": "CI/CD & Automation",
        "category": "cloud_devops",
        "description": "GitHub Actions pipelines, automated lint/test gates, artifact builds, and safe deployments.",
    },
    {
        "slug": "cloud-platforms",
        "name": "Cloud Platforms (AWS / GCP / Azure)",
        "category": "cloud_devops",
        "description": "Compute, managed databases, object storage, IAM roles, VPC networking, and cost controls.",
    },
    {
        "slug": "kubernetes-iac",
        "name": "Kubernetes & Infrastructure as Code",
        "category": "cloud_devops",
        "description": "Pods, deployments, services, Terraform modules, observability, and declarative infra.",
    },
    # --- security (4) ---
    {
        "slug": "network-security",
        "name": "Network Security",
        "category": "security",
        "description": "Firewalls, TLS/VPNs, packet inspection, DNS security, and intrusion detection concepts.",
    },
    {
        "slug": "owasp-appsec",
        "name": "OWASP & Application Security",
        "category": "security",
        "description": "Mitigating OWASP Top 10 risks: injection, XSS, CSRF, broken access control, and SSRF.",
    },
    {
        "slug": "cryptography-iam",
        "name": "Cryptography & IAM",
        "category": "security",
        "description": "Symmetric/asymmetric encryption, hashing, PKI, OAuth2/OIDC, RBAC, and secrets hygiene.",
    },
    {
        "slug": "linux-hardening-pentest",
        "name": "Security Auditing & Pentesting Basics",
        "category": "security",
        "description": "Vulnerability scanning, OS hardening, threat modeling, and ethical reconnaissance.",
    },
    # --- career_soft (2) ---
    {
        "slug": "resume-portfolio",
        "name": "Resume & Portfolio",
        "category": "career_soft",
        "description": "Impact-driven technical resume writing, GitHub project READMEs, and portfolio storytelling.",
    },
    {
        "slug": "interview-aptitude",
        "name": "Interview & Aptitude",
        "category": "career_soft",
        "description": "Quantitative/logical aptitude, behavioral STAR storytelling, and live coding communication.",
    },
]

# Aliases mapping common search/resume keywords to skill slugs
SKILL_ALIASES: list[tuple[str, str]] = [
    ("programming-fundamentals", "coding basics"),
    ("programming-fundamentals", "c programming"),
    ("python", "python3"),
    ("python", "py"),
    ("cpp-java", "c++"),
    ("cpp-java", "java"),
    ("cpp-java", "stl"),
    ("git-github", "git"),
    ("git-github", "github"),
    ("git-github", "version control"),
    ("oop", "object oriented programming"),
    ("oop", "solid principles"),
    ("testing-debugging", "pytest"),
    ("testing-debugging", "unit testing"),
    ("arrays-strings", "arrays"),
    ("arrays-strings", "strings"),
    ("arrays-strings", "hashing"),
    ("linked-lists-stacks-queues", "linked list"),
    ("linked-lists-stacks-queues", "stacks and queues"),
    ("searching-sorting-greedy", "binary search"),
    ("searching-sorting-greedy", "greedy algorithms"),
    ("recursion-backtracking", "backtracking"),
    ("trees-graphs", "trees"),
    ("trees-graphs", "graphs"),
    ("trees-graphs", "bfs dfs"),
    ("dynamic-programming", "dp"),
    ("sql-dbms", "sql"),
    ("sql-dbms", "postgresql"),
    ("sql-dbms", "dbms"),
    ("operating-systems", "os"),
    ("computer-networks", "cn"),
    ("computer-networks", "networking"),
    ("system-design-basics", "system design"),
    ("html-css-js", "html css"),
    ("html-css-js", "javascript"),
    ("html-css-js", "js"),
    ("typescript", "ts"),
    ("react", "reactjs"),
    ("rest-apis", "rest"),
    ("rest-apis", "http apis"),
    ("node-fastapi", "fastapi"),
    ("node-fastapi", "nodejs"),
    ("node-fastapi", "express"),
    ("state-management-ui", "tailwind css"),
    ("statistics-probability", "statistics"),
    ("statistics-probability", "probability"),
    ("pandas-numpy", "pandas"),
    ("pandas-numpy", "numpy"),
    ("data-visualization", "matplotlib"),
    ("data-visualization", "power bi"),
    ("ml-basics", "machine learning"),
    ("ml-basics", "scikit-learn"),
    ("deep-learning", "pytorch"),
    ("deep-learning", "neural networks"),
    ("nlp-llm-basics", "llm"),
    ("nlp-llm-basics", "rag"),
    ("linux-shell", "linux"),
    ("linux-shell", "bash"),
    ("docker-containers", "docker"),
    ("cicd-automation", "ci/cd"),
    ("cicd-automation", "github actions"),
    ("cloud-platforms", "aws"),
    ("cloud-platforms", "gcp"),
    ("kubernetes-iac", "kubernetes"),
    ("kubernetes-iac", "terraform"),
    ("network-security", "netsec"),
    ("owasp-appsec", "owasp"),
    ("owasp-appsec", "appsec"),
    ("cryptography-iam", "cryptography"),
    ("linux-hardening-pentest", "pentesting"),
    ("resume-portfolio", "resume"),
    ("interview-aptitude", "aptitude"),
]

# Strictly acyclic DAG: (skill_slug, prerequisite_skill_slug)
# Tier 0 roots: programming-fundamentals, git-github, html-css-js, statistics-probability,
#               linux-shell, resume-portfolio
SKILL_PREREQUISITES: list[tuple[str, str]] = [
    # Tier 1 -> Tier 0
    ("python", "programming-fundamentals"),
    ("cpp-java", "programming-fundamentals"),
    ("oop", "programming-fundamentals"),
    ("testing-debugging", "programming-fundamentals"),
    ("testing-debugging", "git-github"),
    ("arrays-strings", "programming-fundamentals"),
    ("sql-dbms", "programming-fundamentals"),
    ("computer-networks", "linux-shell"),
    ("operating-systems", "linux-shell"),
    ("typescript", "html-css-js"),
    ("rest-apis", "html-css-js"),
    ("pandas-numpy", "python"),
    ("pandas-numpy", "statistics-probability"),
    ("docker-containers", "linux-shell"),
    ("interview-aptitude", "resume-portfolio"),
    # Tier 2 -> Tier 1
    ("linked-lists-stacks-queues", "arrays-strings"),
    ("searching-sorting-greedy", "arrays-strings"),
    ("recursion-backtracking", "arrays-strings"),
    ("react", "html-css-js"),
    ("react", "typescript"),
    ("node-fastapi", "python"),
    ("node-fastapi", "rest-apis"),
    ("node-fastapi", "sql-dbms"),
    ("data-visualization", "pandas-numpy"),
    ("ml-basics", "pandas-numpy"),
    ("ml-basics", "statistics-probability"),
    ("cicd-automation", "git-github"),
    ("cicd-automation", "docker-containers"),
    ("cloud-platforms", "linux-shell"),
    ("cloud-platforms", "computer-networks"),
    ("network-security", "computer-networks"),
    ("cryptography-iam", "computer-networks"),
    ("owasp-appsec", "rest-apis"),
    # Tier 3 -> Tier 2
    ("trees-graphs", "linked-lists-stacks-queues"),
    ("trees-graphs", "recursion-backtracking"),
    ("state-management-ui", "react"),
    ("system-design-basics", "sql-dbms"),
    ("system-design-basics", "computer-networks"),
    ("system-design-basics", "node-fastapi"),
    ("deep-learning", "ml-basics"),
    ("kubernetes-iac", "docker-containers"),
    ("kubernetes-iac", "cloud-platforms"),
    ("linux-hardening-pentest", "linux-shell"),
    ("linux-hardening-pentest", "network-security"),
    # Tier 4 -> Tier 3
    ("dynamic-programming", "trees-graphs"),
    ("dynamic-programming", "searching-sorting-greedy"),
    ("nlp-llm-basics", "deep-learning"),
    ("nlp-llm-basics", "rest-apis"),
]

# Career -> [(skill_slug, required_level, priority_weight, is_mandatory)]
CAREER_SKILLS: dict[str, list[tuple[str, int, str, bool]]] = {
    "sde": [
        ("programming-fundamentals", 85, "0.950", True),
        ("cpp-java", 80, "0.900", True),
        ("python", 70, "0.750", False),
        ("git-github", 80, "0.850", True),
        ("oop", 85, "0.900", True),
        ("arrays-strings", 90, "0.950", True),
        ("linked-lists-stacks-queues", 85, "0.880", True),
        ("searching-sorting-greedy", 85, "0.880", True),
        ("recursion-backtracking", 80, "0.820", True),
        ("trees-graphs", 85, "0.920", True),
        ("dynamic-programming", 75, "0.800", True),
        ("sql-dbms", 75, "0.820", True),
        ("operating-systems", 75, "0.800", True),
        ("computer-networks", 70, "0.760", True),
        ("system-design-basics", 70, "0.780", False),
        ("testing-debugging", 70, "0.720", False),
        ("resume-portfolio", 75, "0.750", True),
        ("interview-aptitude", 85, "0.850", True),
    ],
    "fullstack": [
        ("programming-fundamentals", 80, "0.880", True),
        ("git-github", 85, "0.900", True),
        ("html-css-js", 85, "0.950", True),
        ("typescript", 80, "0.880", True),
        ("react", 85, "0.920", True),
        ("state-management-ui", 75, "0.780", False),
        ("rest-apis", 85, "0.920", True),
        ("node-fastapi", 85, "0.920", True),
        ("sql-dbms", 80, "0.880", True),
        ("arrays-strings", 70, "0.720", True),
        ("oop", 75, "0.760", True),
        ("testing-debugging", 75, "0.780", True),
        ("docker-containers", 70, "0.750", False),
        ("cicd-automation", 65, "0.700", False),
        ("owasp-appsec", 65, "0.720", False),
        ("resume-portfolio", 80, "0.800", True),
    ],
    "frontend": [
        ("programming-fundamentals", 75, "0.850", True),
        ("git-github", 80, "0.850", True),
        ("html-css-js", 90, "0.980", True),
        ("typescript", 85, "0.920", True),
        ("react", 90, "0.960", True),
        ("state-management-ui", 85, "0.900", True),
        ("rest-apis", 75, "0.820", True),
        ("testing-debugging", 75, "0.800", True),
        ("arrays-strings", 65, "0.680", False),
        ("owasp-appsec", 60, "0.650", False),
        ("cicd-automation", 60, "0.620", False),
        ("resume-portfolio", 85, "0.840", True),
        ("interview-aptitude", 70, "0.720", True),
    ],
    "backend": [
        ("programming-fundamentals", 85, "0.920", True),
        ("python", 80, "0.880", True),
        ("cpp-java", 75, "0.750", False),
        ("git-github", 85, "0.880", True),
        ("oop", 85, "0.900", True),
        ("sql-dbms", 90, "0.950", True),
        ("rest-apis", 90, "0.950", True),
        ("node-fastapi", 88, "0.940", True),
        ("operating-systems", 75, "0.800", True),
        ("computer-networks", 80, "0.850", True),
        ("system-design-basics", 80, "0.860", True),
        ("docker-containers", 75, "0.820", True),
        ("testing-debugging", 80, "0.820", True),
        ("arrays-strings", 75, "0.780", True),
        ("trees-graphs", 70, "0.740", False),
        ("owasp-appsec", 70, "0.740", False),
        ("resume-portfolio", 75, "0.760", True),
    ],
    "data-analyst": [
        ("programming-fundamentals", 70, "0.800", True),
        ("python", 80, "0.900", True),
        ("sql-dbms", 90, "0.980", True),
        ("statistics-probability", 85, "0.940", True),
        ("pandas-numpy", 88, "0.950", True),
        ("data-visualization", 90, "0.960", True),
        ("git-github", 65, "0.700", True),
        ("ml-basics", 60, "0.650", False),
        ("rest-apis", 55, "0.550", False),
        ("resume-portfolio", 80, "0.820", True),
        ("interview-aptitude", 80, "0.840", True),
    ],
    "data-scientist": [
        ("programming-fundamentals", 75, "0.840", True),
        ("python", 88, "0.950", True),
        ("sql-dbms", 85, "0.900", True),
        ("statistics-probability", 90, "0.960", True),
        ("pandas-numpy", 90, "0.950", True),
        ("data-visualization", 80, "0.840", True),
        ("ml-basics", 88, "0.950", True),
        ("deep-learning", 70, "0.760", False),
        ("git-github", 70, "0.740", True),
        ("arrays-strings", 65, "0.680", False),
        ("resume-portfolio", 80, "0.800", True),
        ("interview-aptitude", 75, "0.780", True),
    ],
    "ml-engineer": [
        ("programming-fundamentals", 85, "0.900", True),
        ("python", 92, "0.980", True),
        ("git-github", 80, "0.840", True),
        ("oop", 75, "0.780", True),
        ("statistics-probability", 82, "0.880", True),
        ("pandas-numpy", 88, "0.920", True),
        ("ml-basics", 90, "0.960", True),
        ("deep-learning", 88, "0.940", True),
        ("nlp-llm-basics", 80, "0.860", False),
        ("node-fastapi", 75, "0.800", True),
        ("docker-containers", 75, "0.800", True),
        ("sql-dbms", 70, "0.720", False),
        ("arrays-strings", 75, "0.760", True),
        ("trees-graphs", 70, "0.700", False),
        ("resume-portfolio", 80, "0.800", True),
    ],
    "cybersecurity": [
        ("programming-fundamentals", 75, "0.820", True),
        ("python", 75, "0.840", True),
        ("linux-shell", 90, "0.960", True),
        ("computer-networks", 90, "0.960", True),
        ("operating-systems", 82, "0.880", True),
        ("network-security", 90, "0.960", True),
        ("owasp-appsec", 90, "0.960", True),
        ("cryptography-iam", 82, "0.880", True),
        ("linux-hardening-pentest", 85, "0.900", True),
        ("rest-apis", 70, "0.760", True),
        ("sql-dbms", 70, "0.750", True),
        ("docker-containers", 65, "0.680", False),
        ("git-github", 70, "0.720", True),
        ("resume-portfolio", 75, "0.780", True),
    ],
    "cloud-devops": [
        ("programming-fundamentals", 75, "0.800", True),
        ("python", 75, "0.820", True),
        ("git-github", 88, "0.920", True),
        ("linux-shell", 92, "0.980", True),
        ("computer-networks", 85, "0.900", True),
        ("operating-systems", 80, "0.850", True),
        ("docker-containers", 92, "0.960", True),
        ("cicd-automation", 90, "0.950", True),
        ("cloud-platforms", 90, "0.960", True),
        ("kubernetes-iac", 82, "0.880", True),
        ("sql-dbms", 65, "0.680", False),
        ("network-security", 70, "0.740", False),
        ("rest-apis", 65, "0.680", False),
        ("resume-portfolio", 75, "0.760", True),
    ],
}


def validate_career_skill_weights() -> None:
    """Ensure every career skill weight parses cleanly into [0, 1]."""
    for career_slug, entries in CAREER_SKILLS.items():
        for skill_slug, req_level, weight_str, _ in entries:
            w = Decimal(weight_str)
            if not (Decimal("0") <= w <= Decimal("1")):
                raise ValueError(f"Invalid weight for {career_slug}/{skill_slug}: {weight_str}")
            if not (1 <= req_level <= 100):
                raise ValueError(f"Invalid required_level for {career_slug}/{skill_slug}: {req_level}")
