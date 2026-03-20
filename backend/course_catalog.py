# course_catalog.py
# ---------------------------------------------------------------------------
# Static course catalog. Keeping this as plain data (not a DB) for now since
# the hackathon scope doesn't need persistence. Easy to swap for a real DB later.
#
# Each course has:
#   id          - unique slug, used as a reference key throughout the app
#   title       - display name
#   skill_tags  - list of skills this course covers (match against gap engine output)
#   level       - beginner / intermediate / advanced
#   domain      - broad category (used for cross-domain scoring)
#   duration_hr - estimated hours to complete
#   prereqs     - list of course ids that should come before this one
#   description - one line shown on the roadmap card
# ---------------------------------------------------------------------------


COURSES = [

    # ── Python & Programming Fundamentals ─────────────────────────────────────
    {
        "id": "py_basics",
        "title": "Python Programming Fundamentals",
        "skill_tags": ["python", "programming", "scripting"],
        "level": "beginner",
        "domain": "software engineering",
        "duration_hr": 12,
        "prereqs": [],
        "description": "Variables, loops, functions, and basic OOP in Python."
    },
    {
        "id": "py_advanced",
        "title": "Advanced Python Patterns",
        "skill_tags": ["python", "decorators", "generators", "async python"],
        "level": "advanced",
        "domain": "software engineering",
        "duration_hr": 10,
        "prereqs": ["py_basics"],
        "description": "Generators, decorators, async/await, and Pythonic design patterns."
    },
    {
        "id": "git_basics",
        "title": "Version Control with Git",
        "skill_tags": ["git", "github", "version control"],
        "level": "beginner",
        "domain": "software engineering",
        "duration_hr": 5,
        "prereqs": [],
        "description": "Branching, merging, pull requests, and collaborative workflows."
    },

    # ── Web & API Development ──────────────────────────────────────────────────
    {
        "id": "rest_api_design",
        "title": "REST API Design Principles",
        "skill_tags": ["rest api", "api design", "http", "web services"],
        "level": "intermediate",
        "domain": "software engineering",
        "duration_hr": 8,
        "prereqs": ["py_basics"],
        "description": "Designing clean, versioned REST APIs with proper status codes and auth."
    },
    {
        "id": "fastapi",
        "title": "Building APIs with FastAPI",
        "skill_tags": ["fastapi", "python", "rest api", "pydantic"],
        "level": "intermediate",
        "domain": "software engineering",
        "duration_hr": 9,
        "prereqs": ["py_basics", "rest_api_design"],
        "description": "Build production-grade APIs using FastAPI, Pydantic validation, and OpenAPI docs."
    },
    {
        "id": "django",
        "title": "Web Development with Django",
        "skill_tags": ["django", "python", "web development", "orm"],
        "level": "intermediate",
        "domain": "software engineering",
        "duration_hr": 14,
        "prereqs": ["py_basics"],
        "description": "Full-stack web apps with Django — models, views, templates, and the ORM."
    },
    {
        "id": "react_basics",
        "title": "React.js Fundamentals",
        "skill_tags": ["react", "javascript", "frontend", "jsx"],
        "level": "beginner",
        "domain": "software engineering",
        "duration_hr": 10,
        "prereqs": [],
        "description": "Components, props, state, hooks, and building interactive UIs."
    },

    # ── Databases ─────────────────────────────────────────────────────────────
    {
        "id": "sql_basics",
        "title": "SQL & Relational Databases",
        "skill_tags": ["sql", "database", "postgresql", "mysql", "relational database"],
        "level": "beginner",
        "domain": "data",
        "duration_hr": 8,
        "prereqs": [],
        "description": "Queries, joins, indexes, and schema design with PostgreSQL."
    },
    {
        "id": "nosql",
        "title": "NoSQL with MongoDB",
        "skill_tags": ["mongodb", "nosql", "database", "document store"],
        "level": "intermediate",
        "domain": "data",
        "duration_hr": 7,
        "prereqs": [],
        "description": "Document modeling, aggregation pipelines, and indexing in MongoDB."
    },
    {
        "id": "redis",
        "title": "Caching with Redis",
        "skill_tags": ["redis", "caching", "in-memory database"],
        "level": "intermediate",
        "domain": "software engineering",
        "duration_hr": 5,
        "prereqs": [],
        "description": "Key-value storage, pub/sub, session caching, and TTL strategies."
    },

    # ── DevOps & Infrastructure ────────────────────────────────────────────────
    {
        "id": "docker_basics",
        "title": "Containerization with Docker",
        "skill_tags": ["docker", "containers", "devops", "containerization"],
        "level": "intermediate",
        "domain": "devops",
        "duration_hr": 8,
        "prereqs": [],
        "description": "Writing Dockerfiles, building images, and running multi-container apps."
    },
    {
        "id": "kubernetes",
        "title": "Kubernetes for Developers",
        "skill_tags": ["kubernetes", "k8s", "orchestration", "devops"],
        "level": "advanced",
        "domain": "devops",
        "duration_hr": 12,
        "prereqs": ["docker_basics"],
        "description": "Pods, deployments, services, and managing workloads on Kubernetes clusters."
    },
    {
        "id": "cicd",
        "title": "CI/CD Pipelines",
        "skill_tags": ["ci/cd", "github actions", "jenkins", "devops", "automation"],
        "level": "intermediate",
        "domain": "devops",
        "duration_hr": 7,
        "prereqs": ["git_basics"],
        "description": "Automating build, test, and deploy workflows using GitHub Actions or Jenkins."
    },
    {
        "id": "linux_basics",
        "title": "Linux & Shell Scripting",
        "skill_tags": ["linux", "bash", "shell scripting", "command line"],
        "level": "beginner",
        "domain": "devops",
        "duration_hr": 6,
        "prereqs": [],
        "description": "File system navigation, bash scripting, process management, and cron jobs."
    },

    # ── Data Science & ML ──────────────────────────────────────────────────────
    {
        "id": "python_data",
        "title": "Data Analysis with Python",
        "skill_tags": ["pandas", "numpy", "data analysis", "data manipulation"],
        "level": "beginner",
        "domain": "data science",
        "duration_hr": 10,
        "prereqs": ["py_basics"],
        "description": "Pandas DataFrames, NumPy arrays, and exploratory data analysis."
    },
    {
        "id": "data_viz",
        "title": "Data Visualization",
        "skill_tags": ["matplotlib", "seaborn", "plotly", "data visualization", "tableau"],
        "level": "beginner",
        "domain": "data science",
        "duration_hr": 6,
        "prereqs": ["python_data"],
        "description": "Building charts, plots, and dashboards to communicate data insights."
    },
    {
        "id": "ml_fundamentals",
        "title": "Machine Learning Fundamentals",
        "skill_tags": ["machine learning", "scikit-learn", "supervised learning", "ml"],
        "level": "intermediate",
        "domain": "data science",
        "duration_hr": 15,
        "prereqs": ["python_data"],
        "description": "Regression, classification, clustering, and model evaluation with scikit-learn."
    },
    {
        "id": "deep_learning",
        "title": "Deep Learning with PyTorch",
        "skill_tags": ["deep learning", "pytorch", "neural networks", "tensorflow"],
        "level": "advanced",
        "domain": "data science",
        "duration_hr": 18,
        "prereqs": ["ml_fundamentals"],
        "description": "Neural network architectures, training loops, and deploying DL models."
    },
    {
        "id": "nlp_basics",
        "title": "Natural Language Processing",
        "skill_tags": ["nlp", "natural language processing", "text processing", "transformers", "bert"],
        "level": "advanced",
        "domain": "data science",
        "duration_hr": 14,
        "prereqs": ["ml_fundamentals"],
        "description": "Text classification, named entity recognition, and transformer-based models."
    },

    # ── Cloud ──────────────────────────────────────────────────────────────────
    {
        "id": "aws_basics",
        "title": "AWS Cloud Fundamentals",
        "skill_tags": ["aws", "cloud", "amazon web services", "s3", "ec2"],
        "level": "beginner",
        "domain": "cloud",
        "duration_hr": 10,
        "prereqs": [],
        "description": "Core AWS services — EC2, S3, IAM, VPC, and the shared responsibility model."
    },
    {
        "id": "aws_advanced",
        "title": "AWS Solutions Architecture",
        "skill_tags": ["aws", "cloud architecture", "lambda", "rds", "cloudformation"],
        "level": "advanced",
        "domain": "cloud",
        "duration_hr": 14,
        "prereqs": ["aws_basics"],
        "description": "Designing fault-tolerant, scalable systems on AWS."
    },
    {
        "id": "gcp_basics",
        "title": "Google Cloud Platform Essentials",
        "skill_tags": ["gcp", "google cloud", "bigquery", "cloud storage"],
        "level": "beginner",
        "domain": "cloud",
        "duration_hr": 10,
        "prereqs": [],
        "description": "GCP core services, IAM, Compute Engine, and BigQuery basics."
    },

    # ── Security ───────────────────────────────────────────────────────────────
    {
        "id": "web_security",
        "title": "Web Application Security",
        "skill_tags": ["security", "owasp", "xss", "sql injection", "authentication"],
        "level": "intermediate",
        "domain": "security",
        "duration_hr": 8,
        "prereqs": [],
        "description": "OWASP Top 10, secure coding practices, and common vulnerability patterns."
    },

    # ── Project Management & Soft Skills (Desk roles) ─────────────────────────
    {
        "id": "agile_scrum",
        "title": "Agile & Scrum Fundamentals",
        "skill_tags": ["agile", "scrum", "project management", "jira", "sprint planning"],
        "level": "beginner",
        "domain": "management",
        "duration_hr": 5,
        "prereqs": [],
        "description": "Sprint cycles, ceremonies, backlogs, and working in cross-functional teams."
    },
    {
        "id": "communication",
        "title": "Professional Communication & Reporting",
        "skill_tags": ["communication", "documentation", "reporting", "presentation"],
        "level": "beginner",
        "domain": "soft skills",
        "duration_hr": 4,
        "prereqs": [],
        "description": "Writing clear reports, stakeholder updates, and presenting technical ideas."
    },
    {
        "id": "excel_analytics",
        "title": "Excel & Data Analytics for Business",
        "skill_tags": ["excel", "spreadsheets", "data analysis", "pivot tables", "business analysis"],
        "level": "beginner",
        "domain": "business",
        "duration_hr": 6,
        "prereqs": [],
        "description": "Pivot tables, VLOOKUP, dashboards, and basic statistical analysis in Excel."
    },

    # ── Operational / Labor Roles ──────────────────────────────────────────────
    {
        "id": "warehouse_ops",
        "title": "Warehouse Operations & Safety",
        "skill_tags": ["warehouse", "inventory management", "logistics", "safety protocols", "wms"],
        "level": "beginner",
        "domain": "operations",
        "duration_hr": 6,
        "prereqs": [],
        "description": "Receiving, picking, packing, WMS basics, and workplace safety compliance."
    },
    {
        "id": "supply_chain",
        "title": "Supply Chain Management Fundamentals",
        "skill_tags": ["supply chain", "procurement", "logistics", "inventory", "erp"],
        "level": "intermediate",
        "domain": "operations",
        "duration_hr": 10,
        "prereqs": [],
        "description": "End-to-end supply chain visibility, procurement cycles, and ERP basics."
    },
    {
        "id": "quality_control",
        "title": "Quality Control & Compliance",
        "skill_tags": ["quality control", "qc", "compliance", "iso", "auditing"],
        "level": "intermediate",
        "domain": "operations",
        "duration_hr": 7,
        "prereqs": [],
        "description": "QC processes, ISO standards, audit preparation, and corrective action workflows."
    },
    {
        "id": "health_safety",
        "title": "Workplace Health & Safety (EHS)",
        "skill_tags": ["health and safety", "ehs", "osha", "risk assessment", "first aid"],
        "level": "beginner",
        "domain": "operations",
        "duration_hr": 5,
        "prereqs": [],
        "description": "Hazard identification, risk assessment, emergency procedures, and EHS compliance."
    },

    # ── HR & People roles ──────────────────────────────────────────────────────
    {
        "id": "hr_fundamentals",
        "title": "HR Management Fundamentals",
        "skill_tags": ["hr", "human resources", "recruitment", "talent management", "hris"],
        "level": "beginner",
        "domain": "hr",
        "duration_hr": 7,
        "prereqs": [],
        "description": "Recruitment lifecycle, onboarding frameworks, performance management basics."
    },
    {
        "id": "labour_law",
        "title": "Employment Law & Compliance",
        "skill_tags": ["labour law", "employment law", "compliance", "hr", "contracts"],
        "level": "intermediate",
        "domain": "hr",
        "duration_hr": 6,
        "prereqs": ["hr_fundamentals"],
        "description": "Key employment regulations, contract types, and HR compliance obligations."
    },

    # ── Finance & Accounting ───────────────────────────────────────────────────
    {
        "id": "accounting_basics",
        "title": "Accounting & Financial Reporting",
        "skill_tags": ["accounting", "finance", "bookkeeping", "financial statements", "tally"],
        "level": "beginner",
        "domain": "finance",
        "duration_hr": 8,
        "prereqs": [],
        "description": "P&L statements, balance sheets, cash flow, and basic bookkeeping."
    },
    {
        "id": "financial_analysis",
        "title": "Financial Analysis & Modelling",
        "skill_tags": ["financial analysis", "financial modelling", "valuation", "excel", "finance"],
        "level": "intermediate",
        "domain": "finance",
        "duration_hr": 10,
        "prereqs": ["accounting_basics", "excel_analytics"],
        "description": "Building financial models, DCF valuation, and scenario analysis."
    },
]


# ── lookup helpers used by pathway_builder ────────────────────────────────────

def get_course_by_id(course_id: str) -> dict | None:
    for c in COURSES:
        if c["id"] == course_id:
            return c
    return None


def get_all_skill_tags() -> list[str]:
    """Flat list of every skill tag in the catalog — used for fuzzy matching."""
    tags = []
    for c in COURSES:
        tags.extend(c["skill_tags"])
    return list(set(tags))


def get_courses_by_domain(domain: str) -> list[dict]:
    return [c for c in COURSES if c["domain"].lower() == domain.lower()]


if __name__ == "__main__":
    print(f"Total courses in catalog: {len(COURSES)}")
    print(f"Unique skill tags: {len(get_all_skill_tags())}")
    domains = set(c["domain"] for c in COURSES)
    print(f"Domains covered: {', '.join(sorted(domains))}")
