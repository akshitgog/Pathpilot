"""Phase 4 career-prep seed data: 9 DSA topics, 48 problems, 10 opportunities, 6 company profiles."""

DSA_TOPICS: list[dict] = [
    {
        "slug": "arrays-hashing",
        "name": "Arrays & Hashing",
        "order_index": 1,
        "prerequisite_slug": None,
        "practice_guide_url": "https://leetcode.com/explore/learn/card/array-and-string/",
    },
    {
        "slug": "two-pointers-sliding-window",
        "name": "Two Pointers & Sliding Window",
        "order_index": 2,
        "prerequisite_slug": "arrays-hashing",
        "practice_guide_url": "https://www.geeksforgeeks.org/window-sliding-technique/",
    },
    {
        "slug": "stacks-queues",
        "name": "Stacks & Queues",
        "order_index": 3,
        "prerequisite_slug": "arrays-hashing",
        "practice_guide_url": "https://www.geeksforgeeks.org/stack-data-structure/",
    },
    {
        "slug": "binary-search",
        "name": "Binary Search",
        "order_index": 4,
        "prerequisite_slug": "arrays-hashing",
        "practice_guide_url": "https://leetcode.com/explore/learn/card/binary-search/",
    },
    {
        "slug": "linked-lists",
        "name": "Linked Lists",
        "order_index": 5,
        "prerequisite_slug": "two-pointers-sliding-window",
        "practice_guide_url": "https://leetcode.com/explore/learn/card/linked-list/",
    },
    {
        "slug": "trees-bst",
        "name": "Trees & Binary Search Trees",
        "order_index": 6,
        "prerequisite_slug": "stacks-queues",
        "practice_guide_url": "https://leetcode.com/explore/learn/card/data-structure-tree/",
    },
    {
        "slug": "heaps-greedy",
        "name": "Heaps & Greedy Algorithms",
        "order_index": 7,
        "prerequisite_slug": "binary-search",
        "practice_guide_url": "https://www.geeksforgeeks.org/heap-data-structure/",
    },
    {
        "slug": "graphs-bfs-dfs",
        "name": "Graphs (BFS, DFS & Shortest Path)",
        "order_index": 8,
        "prerequisite_slug": "trees-bst",
        "practice_guide_url": "https://leetcode.com/explore/learn/card/graph/",
    },
    {
        "slug": "dynamic-programming",
        "name": "Dynamic Programming",
        "order_index": 9,
        "prerequisite_slug": "graphs-bfs-dfs",
        "practice_guide_url": "https://www.geeksforgeeks.org/dynamic-programming/",
    },
]

# 48 curated classic problems (5-6 per topic)
DSA_PROBLEMS: list[dict] = [
    # 1. Arrays & Hashing (6)
    {
        "topic_slug": "arrays-hashing",
        "title": "Two Sum",
        "difficulty": "easy",
        "platform_name": "LeetCode",
        "external_url": "https://leetcode.com/problems/two-sum/",
        "is_core_sheet": True,
    },
    {
        "topic_slug": "arrays-hashing",
        "title": "Contains Duplicate",
        "difficulty": "easy",
        "platform_name": "LeetCode",
        "external_url": "https://leetcode.com/problems/contains-duplicate/",
        "is_core_sheet": True,
    },
    {
        "topic_slug": "arrays-hashing",
        "title": "Valid Anagram",
        "difficulty": "easy",
        "platform_name": "LeetCode",
        "external_url": "https://leetcode.com/problems/valid-anagram/",
        "is_core_sheet": True,
    },
    {
        "topic_slug": "arrays-hashing",
        "title": "Group Anagrams",
        "difficulty": "medium",
        "platform_name": "LeetCode",
        "external_url": "https://leetcode.com/problems/group-anagrams/",
        "is_core_sheet": True,
    },
    {
        "topic_slug": "arrays-hashing",
        "title": "Top K Frequent Elements",
        "difficulty": "medium",
        "platform_name": "LeetCode",
        "external_url": "https://leetcode.com/problems/top-k-frequent-elements/",
        "is_core_sheet": True,
    },
    {
        "topic_slug": "arrays-hashing",
        "title": "Product of Array Except Self",
        "difficulty": "medium",
        "platform_name": "LeetCode",
        "external_url": "https://leetcode.com/problems/product-of-array-except-self/",
        "is_core_sheet": True,
    },
    # 2. Two Pointers & Sliding Window (6)
    {
        "topic_slug": "two-pointers-sliding-window",
        "title": "Valid Palindrome",
        "difficulty": "easy",
        "platform_name": "LeetCode",
        "external_url": "https://leetcode.com/problems/valid-palindrome/",
        "is_core_sheet": True,
    },
    {
        "topic_slug": "two-pointers-sliding-window",
        "title": "Best Time to Buy and Sell Stock",
        "difficulty": "easy",
        "platform_name": "LeetCode",
        "external_url": "https://leetcode.com/problems/best-time-to-buy-and-sell-stock/",
        "is_core_sheet": True,
    },
    {
        "topic_slug": "two-pointers-sliding-window",
        "title": "3Sum",
        "difficulty": "medium",
        "platform_name": "LeetCode",
        "external_url": "https://leetcode.com/problems/3sum/",
        "is_core_sheet": True,
    },
    {
        "topic_slug": "two-pointers-sliding-window",
        "title": "Container With Most Water",
        "difficulty": "medium",
        "platform_name": "LeetCode",
        "external_url": "https://leetcode.com/problems/container-with-most-water/",
        "is_core_sheet": True,
    },
    {
        "topic_slug": "two-pointers-sliding-window",
        "title": "Longest Substring Without Repeating Characters",
        "difficulty": "medium",
        "platform_name": "LeetCode",
        "external_url": "https://leetcode.com/problems/longest-substring-without-repeating-characters/",
        "is_core_sheet": True,
    },
    {
        "topic_slug": "two-pointers-sliding-window",
        "title": "Minimum Window Substring",
        "difficulty": "hard",
        "platform_name": "LeetCode",
        "external_url": "https://leetcode.com/problems/minimum-window-substring/",
        "is_core_sheet": True,
    },
    # 3. Stacks & Queues (5)
    {
        "topic_slug": "stacks-queues",
        "title": "Valid Parentheses",
        "difficulty": "easy",
        "platform_name": "LeetCode",
        "external_url": "https://leetcode.com/problems/valid-parentheses/",
        "is_core_sheet": True,
    },
    {
        "topic_slug": "stacks-queues",
        "title": "Min Stack",
        "difficulty": "medium",
        "platform_name": "LeetCode",
        "external_url": "https://leetcode.com/problems/min-stack/",
        "is_core_sheet": True,
    },
    {
        "topic_slug": "stacks-queues",
        "title": "Evaluate Reverse Polish Notation",
        "difficulty": "medium",
        "platform_name": "LeetCode",
        "external_url": "https://leetcode.com/problems/evaluate-reverse-polish-notation/",
        "is_core_sheet": True,
    },
    {
        "topic_slug": "stacks-queues",
        "title": "Daily Temperatures",
        "difficulty": "medium",
        "platform_name": "LeetCode",
        "external_url": "https://leetcode.com/problems/daily-temperatures/",
        "is_core_sheet": True,
    },
    {
        "topic_slug": "stacks-queues",
        "title": "Largest Rectangle in Histogram",
        "difficulty": "hard",
        "platform_name": "LeetCode",
        "external_url": "https://leetcode.com/problems/largest-rectangle-in-histogram/",
        "is_core_sheet": True,
    },
    # 4. Binary Search (5)
    {
        "topic_slug": "binary-search",
        "title": "Binary Search",
        "difficulty": "easy",
        "platform_name": "LeetCode",
        "external_url": "https://leetcode.com/problems/binary-search/",
        "is_core_sheet": True,
    },
    {
        "topic_slug": "binary-search",
        "title": "Search a 2D Matrix",
        "difficulty": "medium",
        "platform_name": "LeetCode",
        "external_url": "https://leetcode.com/problems/search-a-2d-matrix/",
        "is_core_sheet": True,
    },
    {
        "topic_slug": "binary-search",
        "title": "Koko Eating Bananas",
        "difficulty": "medium",
        "platform_name": "LeetCode",
        "external_url": "https://leetcode.com/problems/koko-eating-bananas/",
        "is_core_sheet": True,
    },
    {
        "topic_slug": "binary-search",
        "title": "Search in Rotated Sorted Array",
        "difficulty": "medium",
        "platform_name": "LeetCode",
        "external_url": "https://leetcode.com/problems/search-in-rotated-sorted-array/",
        "is_core_sheet": True,
    },
    {
        "topic_slug": "binary-search",
        "title": "Median of Two Sorted Arrays",
        "difficulty": "hard",
        "platform_name": "LeetCode",
        "external_url": "https://leetcode.com/problems/median-of-two-sorted-arrays/",
        "is_core_sheet": False,
    },
    # 5. Linked Lists (5)
    {
        "topic_slug": "linked-lists",
        "title": "Reverse Linked List",
        "difficulty": "easy",
        "platform_name": "LeetCode",
        "external_url": "https://leetcode.com/problems/reverse-linked-list/",
        "is_core_sheet": True,
    },
    {
        "topic_slug": "linked-lists",
        "title": "Merge Two Sorted Lists",
        "difficulty": "easy",
        "platform_name": "LeetCode",
        "external_url": "https://leetcode.com/problems/merge-two-sorted-lists/",
        "is_core_sheet": True,
    },
    {
        "topic_slug": "linked-lists",
        "title": "Linked List Cycle",
        "difficulty": "easy",
        "platform_name": "LeetCode",
        "external_url": "https://leetcode.com/problems/linked-list-cycle/",
        "is_core_sheet": True,
    },
    {
        "topic_slug": "linked-lists",
        "title": "Remove Nth Node From End of List",
        "difficulty": "medium",
        "platform_name": "LeetCode",
        "external_url": "https://leetcode.com/problems/remove-nth-node-from-end-of-list/",
        "is_core_sheet": True,
    },
    {
        "topic_slug": "linked-lists",
        "title": "LRU Cache",
        "difficulty": "medium",
        "platform_name": "LeetCode",
        "external_url": "https://leetcode.com/problems/lru-cache/",
        "is_core_sheet": True,
    },
    # 6. Trees & BST (6)
    {
        "topic_slug": "trees-bst",
        "title": "Invert Binary Tree",
        "difficulty": "easy",
        "platform_name": "LeetCode",
        "external_url": "https://leetcode.com/problems/invert-binary-tree/",
        "is_core_sheet": True,
    },
    {
        "topic_slug": "trees-bst",
        "title": "Maximum Depth of Binary Tree",
        "difficulty": "easy",
        "platform_name": "LeetCode",
        "external_url": "https://leetcode.com/problems/maximum-depth-of-binary-tree/",
        "is_core_sheet": True,
    },
    {
        "topic_slug": "trees-bst",
        "title": "Binary Tree Level Order Traversal",
        "difficulty": "medium",
        "platform_name": "LeetCode",
        "external_url": "https://leetcode.com/problems/binary-tree-level-order-traversal/",
        "is_core_sheet": True,
    },
    {
        "topic_slug": "trees-bst",
        "title": "Validate Binary Search Tree",
        "difficulty": "medium",
        "platform_name": "LeetCode",
        "external_url": "https://leetcode.com/problems/validate-binary-search-tree/",
        "is_core_sheet": True,
    },
    {
        "topic_slug": "trees-bst",
        "title": "Lowest Common Ancestor of a Binary Search Tree",
        "difficulty": "medium",
        "platform_name": "LeetCode",
        "external_url": "https://leetcode.com/problems/lowest-common-ancestor-of-a-binary-search-tree/",
        "is_core_sheet": True,
    },
    {
        "topic_slug": "trees-bst",
        "title": "Serialize and Deserialize Binary Tree",
        "difficulty": "hard",
        "platform_name": "LeetCode",
        "external_url": "https://leetcode.com/problems/serialize-and-deserialize-binary-tree/",
        "is_core_sheet": True,
    },
    # 7. Heaps & Greedy (5)
    {
        "topic_slug": "heaps-greedy",
        "title": "Kth Largest Element in an Array",
        "difficulty": "medium",
        "platform_name": "LeetCode",
        "external_url": "https://leetcode.com/problems/kth-largest-element-in-an-array/",
        "is_core_sheet": True,
    },
    {
        "topic_slug": "heaps-greedy",
        "title": "Task Scheduler",
        "difficulty": "medium",
        "platform_name": "LeetCode",
        "external_url": "https://leetcode.com/problems/task-scheduler/",
        "is_core_sheet": True,
    },
    {
        "topic_slug": "heaps-greedy",
        "title": "Jump Game",
        "difficulty": "medium",
        "platform_name": "LeetCode",
        "external_url": "https://leetcode.com/problems/jump-game/",
        "is_core_sheet": True,
    },
    {
        "topic_slug": "heaps-greedy",
        "title": "Merge Intervals",
        "difficulty": "medium",
        "platform_name": "LeetCode",
        "external_url": "https://leetcode.com/problems/merge-intervals/",
        "is_core_sheet": True,
    },
    {
        "topic_slug": "heaps-greedy",
        "title": "Find Median from Data Stream",
        "difficulty": "hard",
        "platform_name": "LeetCode",
        "external_url": "https://leetcode.com/problems/find-median-from-data-stream/",
        "is_core_sheet": True,
    },
    # 8. Graphs (BFS, DFS & Shortest Path) (5)
    {
        "topic_slug": "graphs-bfs-dfs",
        "title": "Number of Islands",
        "difficulty": "medium",
        "platform_name": "LeetCode",
        "external_url": "https://leetcode.com/problems/number-of-islands/",
        "is_core_sheet": True,
    },
    {
        "topic_slug": "graphs-bfs-dfs",
        "title": "Clone Graph",
        "difficulty": "medium",
        "platform_name": "LeetCode",
        "external_url": "https://leetcode.com/problems/clone-graph/",
        "is_core_sheet": True,
    },
    {
        "topic_slug": "graphs-bfs-dfs",
        "title": "Course Schedule",
        "difficulty": "medium",
        "platform_name": "LeetCode",
        "external_url": "https://leetcode.com/problems/course-schedule/",
        "is_core_sheet": True,
    },
    {
        "topic_slug": "graphs-bfs-dfs",
        "title": "Rotting Oranges",
        "difficulty": "medium",
        "platform_name": "LeetCode",
        "external_url": "https://leetcode.com/problems/rotting-oranges/",
        "is_core_sheet": True,
    },
    {
        "topic_slug": "graphs-bfs-dfs",
        "title": "Word Ladder",
        "difficulty": "hard",
        "platform_name": "LeetCode",
        "external_url": "https://leetcode.com/problems/word-ladder/",
        "is_core_sheet": True,
    },
    # 9. Dynamic Programming (5)
    {
        "topic_slug": "dynamic-programming",
        "title": "Climbing Stairs",
        "difficulty": "easy",
        "platform_name": "LeetCode",
        "external_url": "https://leetcode.com/problems/climbing-stairs/",
        "is_core_sheet": True,
    },
    {
        "topic_slug": "dynamic-programming",
        "title": "House Robber",
        "difficulty": "medium",
        "platform_name": "LeetCode",
        "external_url": "https://leetcode.com/problems/house-robber/",
        "is_core_sheet": True,
    },
    {
        "topic_slug": "dynamic-programming",
        "title": "Coin Change",
        "difficulty": "medium",
        "platform_name": "LeetCode",
        "external_url": "https://leetcode.com/problems/coin-change/",
        "is_core_sheet": True,
    },
    {
        "topic_slug": "dynamic-programming",
        "title": "Longest Increasing Subsequence",
        "difficulty": "medium",
        "platform_name": "LeetCode",
        "external_url": "https://leetcode.com/problems/longest-increasing-subsequence/",
        "is_core_sheet": True,
    },
    {
        "topic_slug": "dynamic-programming",
        "title": "Edit Distance",
        "difficulty": "medium",
        "platform_name": "LeetCode",
        "external_url": "https://leetcode.com/problems/edit-distance/",
        "is_core_sheet": True,
    },
]

# opportunity_type IN ('internship_guide', 'hackathon_guide', 'external_listing')
OPPORTUNITIES: list[dict] = [
    {
        "opportunity_type": "internship_guide",
        "title": "Year 2 Early-Career & STEP-Style Internship Readiness Guide",
        "description": (
            "Structured preparation guide for second-year exploratory SWE internships: "
            "solidifying fundamentals, 2 clean GitHub projects, and timed easy-medium DSA."
        ),
        "target_semester_min": 3,
        "required_skill_slugs": ["programming-fundamentals", "arrays-strings", "git-github", "resume-portfolio"],
        "checklist_json": [
            {"id": "step-1", "label": "Publish 2 clean GitHub projects with READMEs and screenshots"},
            {"id": "step-2", "label": "Solve 50+ Array, String, and Hashing problems"},
            {"id": "step-3", "label": "Craft a 1-page ATS-friendly resume reviewed by a peer"},
            {"id": "step-4", "label": "Prepare 2 short essays on motivation and technical curiosity"},
        ],
        "external_url": None,
        "is_external": False,
    },
    {
        "opportunity_type": "internship_guide",
        "title": "Year 3 Summer SWE Internship Playbook (Pre-Placement Offer Track)",
        "description": (
            "End-to-end roadmap for Semester 5-6 summer internship recruiting: "
            "trees/graphs/DP mastery, core CS interviews, and online assessment speed."
        ),
        "target_semester_min": 5,
        "required_skill_slugs": ["trees-graphs", "dynamic-programming", "sql-dbms", "operating-systems", "interview-aptitude"],
        "checklist_json": [
            {"id": "swe-1", "label": "Complete core DSA sheet through Trees, Graphs, and 1D/2D DP"},
            {"id": "swe-2", "label": "Ship 1 deployed full-stack or backend project with tests"},
            {"id": "swe-3", "label": "Complete 5 timed 90-minute OA simulations"},
            {"id": "swe-4", "label": "Apply early (Aug-Oct) across campus + off-campus referrals"},
        ],
        "external_url": None,
        "is_external": False,
    },
    {
        "opportunity_type": "internship_guide",
        "title": "Data Science & Analytics Internship Prep Checklist",
        "description": (
            "Focused prep for Data Analyst / Data Scientist internships covering SQL "
            "window functions, Pandas EDA, A/B testing stats, and business storytelling."
        ),
        "target_semester_min": 4,
        "required_skill_slugs": ["sql-dbms", "pandas-numpy", "statistics-probability", "data-visualization", "ml-basics"],
        "checklist_json": [
            {"id": "ds-1", "label": "Master SQL JOINs, CTEs, and window functions"},
            {"id": "ds-2", "label": "Publish 2 end-to-end EDA / ML notebooks on real datasets"},
            {"id": "ds-3", "label": "Practice case-study metric debugging & A/B test interpretation"},
        ],
        "external_url": None,
        "is_external": False,
    },
    {
        "opportunity_type": "internship_guide",
        "title": "Open-Source Fellowship & GSoC Proposal Preparation Guide",
        "description": (
            "Step-by-step playbook for contributing to open-source organizations, "
            "picking active issue trackers, and writing strong mentorship proposals."
        ),
        "target_semester_min": 3,
        "required_skill_slugs": ["git-github", "python", "testing-debugging", "resume-portfolio"],
        "checklist_json": [
            {"id": "oss-1", "label": "Shortlist 2 active open-source orgs matching your stack"},
            {"id": "oss-2", "label": "Land 2-3 merged pull requests (bug fixes, tests, or docs)"},
            {"id": "oss-3", "label": "Draft technical architecture & milestone timeline for proposal"},
        ],
        "external_url": "https://summerofcode.withgoogle.com/",
        "is_external": True,
    },
    {
        "opportunity_type": "hackathon_guide",
        "title": "First 24-Hour College Hackathon Survival & MVP Guide",
        "description": (
            "How to form balanced 3-4 person teams, scope an achievable demo in 24 "
            "hours, avoid integration bottlenecks, and deliver a crisp 3-minute pitch."
        ),
        "target_semester_min": 1,
        "required_skill_slugs": ["git-github", "html-css-js", "rest-apis"],
        "checklist_json": [
            {"id": "hack-1", "label": "Freeze MVP feature scope within the first 2 hours"},
            {"id": "hack-2", "label": "Agree on API JSON contracts early so frontend/backend work in parallel"},
            {"id": "hack-3", "label": "Record a backup demo video 2 hours before submission deadline"},
        ],
        "external_url": None,
        "is_external": False,
    },
    {
        "opportunity_type": "hackathon_guide",
        "title": "National Innovation & AI Hackathon Execution Blueprint",
        "description": (
            "Winning strategies for multi-stage hackathons (like Smart India Hackathon): "
            "problem validation, architecture diagrams, fallback reliability, and Q&A defense."
        ),
        "target_semester_min": 3,
        "required_skill_slugs": ["react", "node-fastapi", "docker-containers", "resume-portfolio"],
        "checklist_json": [
            {"id": "nat-1", "label": "Prepare clear problem-solution-impact architecture slide deck"},
            {"id": "nat-2", "label": "Include deterministic fallback if external AI/API keys fail live"},
            {"id": "nat-3", "label": "Deploy working prototype URL + clean GitHub repo before judging"},
        ],
        "external_url": None,
        "is_external": False,
    },
    {
        "opportunity_type": "hackathon_guide",
        "title": "Security & CTF Competition Starter Playbook",
        "description": (
            "Beginner-friendly guide for Capture The Flag (CTF) competitions covering "
            "web exploitation, cryptography basics, Linux forensics, and team writeups."
        ),
        "target_semester_min": 2,
        "required_skill_slugs": ["linux-shell", "computer-networks", "owasp-appsec", "cryptography-iam"],
        "checklist_json": [
            {"id": "ctf-1", "label": "Set up Kali/Ubuntu VM with curl, Python pwntools, and Wireshark"},
            {"id": "ctf-2", "label": "Practice 10 introductory Web & Crypto challenges on PortSwigger/picoCTF"},
            {"id": "ctf-3", "label": "Publish clear post-event CTF writeups on your portfolio"},
        ],
        "external_url": None,
        "is_external": False,
    },
    {
        "opportunity_type": "external_listing",
        "title": "Major League Hacking (MLH) Global Hackathon Season Directory",
        "description": (
            "External resource link: Official MLH directory of upcoming student "
            "online and in-person weekend hackathons worldwide."
        ),
        "target_semester_min": 1,
        "required_skill_slugs": ["git-github", "programming-fundamentals"],
        "checklist_json": [
            {"id": "mlh-1", "label": "Filter upcoming student hackathons by weekend & format"},
            {"id": "mlh-2", "label": "Register team and review hackathon code of conduct & rules"},
        ],
        "external_url": "https://mlh.io/seasons/2026/events",
        "is_external": True,
    },
    {
        "opportunity_type": "external_listing",
        "title": "Smart India Hackathon (SIH) Official Portal & Problem Statements",
        "description": (
            "External resource link: Official portal listing ministry/industry "
            "problem statements, team guidelines, and annual timeline."
        ),
        "target_semester_min": 2,
        "required_skill_slugs": ["git-github", "react", "node-fastapi"],
        "checklist_json": [
            {"id": "sih-1", "label": "Review active software & hardware problem statements"},
            {"id": "sih-2", "label": "Coordinate internal college SPOC nomination & 6-member team"},
        ],
        "external_url": "https://www.sih.gov.in/",
        "is_external": True,
    },
    {
        "opportunity_type": "external_listing",
        "title": "GitHub Education & Student Developer Pack Portal",
        "description": (
            "External resource link: Free developer tools, cloud credits, and learning "
            "resources verified via student academic email."
        ),
        "target_semester_min": 1,
        "required_skill_slugs": ["git-github", "cloud-platforms"],
        "checklist_json": [
            {"id": "gh-1", "label": "Verify student status with college ID or academic email"},
            {"id": "gh-2", "label": "Activate free cloud/domain/CI benefits for portfolio projects"},
        ],
        "external_url": "https://education.github.com/pack",
        "is_external": True,
    },
]

COMPANY_PROFILES: list[dict] = [
    {
        "slug": "google",
        "name": "Google",
        "role_focus": "Software Engineer (University Grad / STEP & SWE Intern)",
        "eligibility_summary": (
            "Typically open to CS/IT and allied engineering students with strong "
            "coding fundamentals; specific CGPA or graduation-year rules vary by campus/program."
        ),
        "hiring_stages_json": [
            {
                "stage": 1,
                "name": "Resume Screening & Online Assessment",
                "details": "2 algorithmic coding problems (60-90 mins) emphasizing clean edge-case handling.",
            },
            {
                "stage": 2,
                "name": "Technical Coding Rounds (2-3 rounds)",
                "details": "45-min live coding on graphs, trees, DP, intervals, strings, and complexity analysis.",
            },
            {
                "stage": 3,
                "name": "Googleyness & Leadership Evaluation",
                "details": "Behavioral questions assessing collaboration, ambiguity handling, and user focus.",
            },
        ],
        "frequent_topics": [
            "Graphs & Shortest Paths",
            "Trees & Tries",
            "Dynamic Programming",
            "Sliding Window & Binary Search",
            "Time/Space Complexity Trade-offs",
        ],
        "source_attribution": "Google Careers public hiring guides & student interview reports",
        "data_confidence": "approximate_subject_to_change",
    },
    {
        "slug": "microsoft",
        "name": "Microsoft",
        "role_focus": "Software Engineer (SDE Intern & New Grad)",
        "eligibility_summary": (
            "Open to B.Tech/B.E./M.Tech students across eligible branches; campus "
            "shortlists commonly look for solid CS coursework and clean project experience."
        ),
        "hiring_stages_json": [
            {
                "stage": 1,
                "name": "Codility / Online Coding Assessment",
                "details": "2-3 DSA problems testing arrays, strings, recursion, and clean bug-free code.",
            },
            {
                "stage": 2,
                "name": "Technical Interviews (2 rounds)",
                "details": "DSA problem solving plus OOP/LLD, OS/DBMS concepts, and project deep-dive.",
            },
            {
                "stage": 3,
                "name": "As Appropriate (AA) / Hiring Manager Round",
                "details": "System design intuition, ownership mindset, and behavioral discussion.",
            },
        ],
        "frequent_topics": [
            "Trees & Linked Lists",
            "Arrays, Strings & Hashing",
            "Object-Oriented Design (LLD)",
            "Operating Systems & Concurrency",
            "SQL & Relational Modeling",
        ],
        "source_attribution": "Microsoft University Recruiting overview & campus reports",
        "data_confidence": "approximate_subject_to_change",
    },
    {
        "slug": "amazon",
        "name": "Amazon",
        "role_focus": "SDE-1 & SDE Intern (6-Month / Summer)",
        "eligibility_summary": (
            "Open to engineering undergraduates and graduates; emphasizes problem "
            "solving, scalable engineering fundamentals, and Leadership Principles."
        ),
        "hiring_stages_json": [
            {
                "stage": 1,
                "name": "Online Assessment (OA)",
                "details": "2 timed coding problems + work-style / Leadership Principles behavioral survey.",
            },
            {
                "stage": 2,
                "name": "Technical Loops (2-3 rounds)",
                "details": "Medium/hard DSA (trees, graphs, greedy, heaps, DP) + 15-min LP behavioral probe each.",
            },
            {
                "stage": 3,
                "name": "Bar Raiser / Hiring Manager Review",
                "details": "Deep dive on Ownership, Dive Deep, and scalable code structure.",
            },
        ],
        "frequent_topics": [
            "Trees, BFS/DFS & Graphs",
            "Heaps & Priority Queues",
            "Greedy & Intervals",
            "Dynamic Programming",
            "Amazon Leadership Principles (STAR)",
        ],
        "source_attribution": "Amazon Jobs interview prep docs & public candidate experiences",
        "data_confidence": "approximate_subject_to_change",
    },
    {
        "slug": "adobe",
        "name": "Adobe",
        "role_focus": "Member of Technical Staff / Product & Engineering Intern",
        "eligibility_summary": (
            "Recruits via campus drives, SheCodes/product programs, and off-campus "
            "applications; typically looks for strong CS core, DSA, and clean coding."
        ),
        "hiring_stages_json": [
            {
                "stage": 1,
                "name": "Online Aptitude + Coding Test",
                "details": "CS fundamentals MCQs (OS, DBMS, CN, OOP) alongside 2-3 DSA coding questions.",
            },
            {
                "stage": 2,
                "name": "Technical Interviews (2 rounds)",
                "details": "DSA, C++/Java/Python internals, OS/memory concepts, and project architecture.",
            },
            {
                "stage": 3,
                "name": "HR & Director Alignment",
                "details": "Culture fit, career goals, and engineering curiosity.",
            },
        ],
        "frequent_topics": [
            "Arrays, Bit Manipulation & Strings",
            "Trees & Dynamic Programming",
            "C++ / Java OOP Internals",
            "Operating Systems & Virtual Memory",
            "DBMS & Computer Networks",
        ],
        "source_attribution": "Adobe University Talent pages & campus placement archives",
        "data_confidence": "approximate_subject_to_change",
    },
    {
        "slug": "atlassian",
        "name": "Atlassian",
        "role_focus": "Associate Software Engineer / SWE Intern",
        "eligibility_summary": (
            "Recruits strong engineers who combine clean modular code design with "
            "collaborative communication and practical product engineering."
        ),
        "hiring_stages_json": [
            {
                "stage": 1,
                "name": "HackerRank Online Coding Assessment",
                "details": "3 practical algorithmic/data-structure problems in 90 minutes.",
            },
            {
                "stage": 2,
                "name": "Code Design / Data Structures Round",
                "details": "Practical low-level design + clean modular code (e.g. rate limiter, router, voting).",
            },
            {
                "stage": 3,
                "name": "System Design (High-Level) & Values Round",
                "details": "API/data-flow trade-offs for new grads + Atlassian Values behavioral interview.",
            },
        ],
        "frequent_topics": [
            "Modular Code Design (LLD)",
            "Hash Maps, Heaps & Graphs",
            "REST API & System Design Basics",
            "Unit Testing & Edge Cases",
            "Collaborative Behavioral Stories",
        ],
        "source_attribution": "Atlassian Engineering interview guides & campus summaries",
        "data_confidence": "approximate_subject_to_change",
    },
    {
        "slug": "tcs-prime-digital",
        "name": "TCS Prime / Digital",
        "role_focus": "Software Developer (Prime & Digital Cadres via NQT)",
        "eligibility_summary": (
            "Open to B.Tech/B.E./M.Tech/MCA final-year students meeting active "
            "backlog and academic percentage criteria specified in the annual NQT notice."
        ),
        "hiring_stages_json": [
            {
                "stage": 1,
                "name": "TCS NQT Foundation + Advanced Section",
                "details": "Quantitative aptitude, verbal/logical reasoning, and 2 timed coding problems.",
            },
            {
                "stage": 2,
                "name": "Technical + Managerial Interview",
                "details": "Programming fundamentals, SQL/DBMS queries, OOP, OS/CN basics, and project walkthrough.",
            },
            {
                "stage": 3,
                "name": "HR Interview",
                "details": "Communication clarity, relocation flexibility, and behavioral readiness.",
            },
        ],
        "frequent_topics": [
            "Quantitative & Logical Aptitude",
            "Arrays, Strings & Basic Recursion",
            "SQL Queries & DBMS Normalization",
            "OOP & Core CS Fundamentals",
            "Final-Year Project Walkthrough",
        ],
        "source_attribution": "TCS NextStep / NQT public guidelines & campus reports",
        "data_confidence": "approximate_subject_to_change",
    },
]
