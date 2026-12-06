"""Onboarding diagnostic assessment and 15 calibrated questions."""

from decimal import Decimal

ONBOARDING_ASSESSMENT: dict = {
    "slug": "onboarding-diagnostic",
    "title": "PathPilot Onboarding Technical & Readiness Diagnostic",
    "description": (
        "15-question baseline assessment mixing objective technical checks and "
        "confidence self-ratings across programming, DSA, core CS, web, and tools."
    ),
    "assessment_type": "onboarding_diagnostic",
    "is_active": True,
}

ONBOARDING_QUESTIONS: list[dict] = [
    {
        "order_index": 1,
        "skill_slug": "programming-fundamentals",
        "question_type": "mcq",
        "difficulty": "beginner",
        "weight": Decimal("1.00"),
        "prompt": (
            "What is the time complexity of looking up a key in a well-distributed "
            "hash table (Python dict / Java HashMap) on average?"
        ),
        "options_json": [
            {"id": "a", "label": "O(1) average time"},
            {"id": "b", "label": "O(log n) average time"},
            {"id": "c", "label": "O(n) average time"},
            {"id": "d", "label": "O(n log n) average time"},
        ],
        "correct_answer_json": {"selected": "a"},
    },
    {
        "order_index": 2,
        "skill_slug": "python",
        "question_type": "mcq",
        "difficulty": "beginner",
        "weight": Decimal("1.00"),
        "prompt": (
            "In Python, which data structure is immutable and can safely be used "
            "as a dictionary key?"
        ),
        "options_json": [
            {"id": "a", "label": "list"},
            {"id": "b", "label": "set"},
            {"id": "c", "label": "tuple (containing immutable elements)"},
            {"id": "d", "label": "dict"},
        ],
        "correct_answer_json": {"selected": "c"},
    },
    {
        "order_index": 3,
        "skill_slug": "arrays-strings",
        "question_type": "mcq",
        "difficulty": "beginner",
        "weight": Decimal("1.20"),
        "prompt": (
            "You need to find the maximum sum of any contiguous subarray of fixed "
            "length k in an array of n integers. Which pattern solves this in O(n)?"
        ),
        "options_json": [
            {"id": "a", "label": "Nested brute-force loops over all subarrays"},
            {"id": "b", "label": "Fixed-size sliding window"},
            {"id": "c", "label": "Sorting the array first"},
            {"id": "d", "label": "Depth-first search"},
        ],
        "correct_answer_json": {"selected": "b"},
    },
    {
        "order_index": 4,
        "skill_slug": "trees-graphs",
        "question_type": "mcq",
        "difficulty": "intermediate",
        "weight": Decimal("1.25"),
        "prompt": (
            "Which graph traversal guarantees finding the shortest path (minimum "
            "number of edges) in an unweighted graph?"
        ),
        "options_json": [
            {"id": "a", "label": "Depth-First Search (DFS)"},
            {"id": "b", "label": "Breadth-First Search (BFS)"},
            {"id": "c", "label": "Inorder Tree Traversal"},
            {"id": "d", "label": "Topological Sort only"},
        ],
        "correct_answer_json": {"selected": "b"},
    },
    {
        "order_index": 5,
        "skill_slug": "oop",
        "question_type": "multi_select",
        "difficulty": "beginner",
        "weight": Decimal("1.00"),
        "prompt": (
            "Select ALL statements that accurately describe core Object-Oriented "
            "Programming (OOP) principles:"
        ),
        "options_json": [
            {
                "id": "a",
                "label": "Encapsulation bundles data and methods while restricting direct internal state access.",
            },
            {
                "id": "b",
                "label": "Polymorphism allows a shared interface to represent different concrete implementations.",
            },
            {
                "id": "c",
                "label": "OOP requires every function in a codebase to be inside an inherited subclass.",
            },
            {
                "id": "d",
                "label": "Composition lets classes reuse behavior by holding instances of other classes.",
            },
        ],
        "correct_answer_json": {"selected": ["a", "b", "d"]},
    },
    {
        "order_index": 6,
        "skill_slug": "sql-dbms",
        "question_type": "mcq",
        "difficulty": "intermediate",
        "weight": Decimal("1.10"),
        "prompt": (
            "In relational databases, what is the primary purpose of adding a B-tree "
            "index on a frequently queried column?"
        ),
        "options_json": [
            {"id": "a", "label": "Automatically encrypt all values in the table"},
            {"id": "b", "label": "Speed up SELECT lookups and WHERE filtering at the cost of extra write overhead"},
            {"id": "c", "label": "Remove the need for primary or foreign keys"},
            {"id": "d", "label": "Allow duplicate rows in a UNIQUE constraint"},
        ],
        "correct_answer_json": {"selected": "b"},
    },
    {
        "order_index": 7,
        "skill_slug": "html-css-js",
        "question_type": "multi_select",
        "difficulty": "beginner",
        "weight": Decimal("1.00"),
        "prompt": (
            "Select ALL accurate practices when building modern accessible web interfaces:"
        ),
        "options_json": [
            {"id": "a", "label": "Use semantic elements (<main>, <nav>, <button>) instead of clickable <div> tags."},
            {"id": "b", "label": "Use Flexbox or CSS Grid for responsive layouts instead of fixed pixel widths everywhere."},
            {"id": "c", "label": "Store unencrypted user passwords in browser localStorage for convenience."},
            {"id": "d", "label": "Handle loading and error states cleanly when awaiting fetch() API calls."},
        ],
        "correct_answer_json": {"selected": ["a", "b", "d"]},
    },
    {
        "order_index": 8,
        "skill_slug": "rest-apis",
        "question_type": "mcq",
        "difficulty": "intermediate",
        "weight": Decimal("1.10"),
        "prompt": (
            "When a client sends a valid request to create a new resource via POST "
            "and a database record is created, which HTTP status code is most appropriate?"
        ),
        "options_json": [
            {"id": "a", "label": "201 Created"},
            {"id": "b", "label": "304 Not Modified"},
            {"id": "c", "label": "401 Unauthorized"},
            {"id": "d", "label": "422 Unprocessable Entity"},
        ],
        "correct_answer_json": {"selected": "a"},
    },
    {
        "order_index": 9,
        "skill_slug": "computer-networks",
        "question_type": "multi_select",
        "difficulty": "intermediate",
        "weight": Decimal("1.10"),
        "prompt": (
            "Select ALL accurate statements about how HTTPS web requests work:"
        ),
        "options_json": [
            {"id": "a", "label": "DNS resolves a domain name (like api.example.com) into an IP address."},
            {"id": "b", "label": "TLS encrypts traffic in transit and verifies server identity via certificates."},
            {"id": "c", "label": "TCP guarantees ordered, reliable packet delivery using acknowledgments."},
            {"id": "d", "label": "HTTPS removes the need for server-side authentication or authorization checks."},
        ],
        "correct_answer_json": {"selected": ["a", "b", "c"]},
    },
    {
        "order_index": 10,
        "skill_slug": "operating-systems",
        "question_type": "mcq",
        "difficulty": "intermediate",
        "weight": Decimal("1.15"),
        "prompt": (
            "What is the key difference between a process and a thread within an "
            "operating system?"
        ),
        "options_json": [
            {"id": "a", "label": "Threads within the same process share virtual address space/heap, while processes have isolated memory."},
            {"id": "b", "label": "Processes cannot be scheduled by the OS kernel."},
            {"id": "c", "label": "Threads never suffer from race conditions or deadlocks."},
            {"id": "d", "label": "Each thread gets its own completely separate OS virtual memory table."},
        ],
        "correct_answer_json": {"selected": "a"},
    },
    {
        "order_index": 11,
        "skill_slug": "git-github",
        "question_type": "multi_select",
        "difficulty": "beginner",
        "weight": Decimal("1.00"),
        "prompt": (
            "Select ALL commands or practices that belong to a clean collaborative Git workflow:"
        ),
        "options_json": [
            {"id": "a", "label": "Creating feature branches (`git checkout -b feat/...`) before opening a Pull Request."},
            {"id": "b", "label": "Committing `.env` files containing production API secrets directly to GitHub."},
            {"id": "c", "label": "Writing descriptive commit messages explaining what changed and why."},
            {"id": "d", "label": "Pulling and rebasing/merging main before resolving conflicts locally."},
        ],
        "correct_answer_json": {"selected": ["a", "c", "d"]},
    },
    {
        "order_index": 12,
        "skill_slug": "linux-shell",
        "question_type": "self_rating",
        "difficulty": "beginner",
        "weight": Decimal("1.00"),
        "prompt": (
            "Rate your current comfort using the Linux/Unix terminal (navigation, "
            "pipes, file permissions, SSH, and basic shell scripts)."
        ),
        "options_json": {
            "min": 0,
            "max": 5,
            "labels": {
                "0": "Never used a terminal",
                "1": "Know basic cd/ls commands",
                "2": "Comfortable running dev commands",
                "3": "Can use grep, pipes, permissions & SSH",
                "4": "Write bash scripts and inspect logs/processes",
                "5": "Confident configuring servers & containers",
            },
        },
        "correct_answer_json": {"min": 0, "max": 5},
    },
    {
        "order_index": 13,
        "skill_slug": "dynamic-programming",
        "question_type": "self_rating",
        "difficulty": "advanced",
        "weight": Decimal("1.00"),
        "prompt": (
            "Rate your current confidence solving Dynamic Programming problems "
            "(identifying overlapping subproblems, memoization, and state tables)."
        ),
        "options_json": {
            "min": 0,
            "max": 5,
            "labels": {
                "0": "Not familiar with DP yet",
                "1": "Seen Fibonacci / basic recursion",
                "2": "Can follow 1D DP editorials",
                "3": "Can solve standard 1D/grid DP independently",
                "4": "Comfortable with Knapsack, LIS & 2D DP",
                "5": "Solve unseen medium/hard DP under time limits",
            },
        },
        "correct_answer_json": {"min": 0, "max": 5},
    },
    {
        "order_index": 14,
        "skill_slug": "ml-basics",
        "question_type": "self_rating",
        "difficulty": "intermediate",
        "weight": Decimal("1.00"),
        "prompt": (
            "Rate your experience with Data Analysis & Machine Learning (NumPy, "
            "Pandas, train/test splits, and scikit-learn models)."
        ),
        "options_json": {
            "min": 0,
            "max": 5,
            "labels": {
                "0": "No experience yet",
                "1": "Basic awareness of data science terms",
                "2": "Loaded CSVs and plotted charts in Python",
                "3": "Built EDA notebooks and baseline ML models",
                "4": "Tuned cross-validated pipelines & metrics",
                "5": "Deployed ML models or deep learning workflows",
            },
        },
        "correct_answer_json": {"min": 0, "max": 5},
    },
    {
        "order_index": 15,
        "skill_slug": "interview-aptitude",
        "question_type": "self_rating",
        "difficulty": "beginner",
        "weight": Decimal("1.00"),
        "prompt": (
            "Rate your readiness for technical interviews & problem-solving "
            "(thinking aloud, dry-running edge cases, and explaining complexity)."
        ),
        "options_json": {
            "min": 0,
            "max": 5,
            "labels": {
                "0": "Haven't practiced interviews yet",
                "1": "Solved a few introductory problems",
                "2": "Can code solutions silently with hints",
                "3": "Can explain approach & Big-O step-by-step",
                "4": "Completed multiple timed OAs or mocks",
                "5": "Interview-ready for internships/placements",
            },
        },
        "correct_answer_json": {"min": 0, "max": 5},
    },
]
