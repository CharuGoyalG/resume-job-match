"""Keyword matching that needs no API key. It is a rough guide, not an applicant tracking system."""
import re

# canonical name -> ways people write it
SKILLS: dict[str, list[str]] = {
    "JavaScript": ["javascript", "es6"],
    "TypeScript": ["typescript"],
    "React": ["react", "react.js", "reactjs"],
    "Redux": ["redux"],
    "Angular": ["angular", "angularjs"],
    "Vue": ["vue", "vue.js", "vuejs"],
    "Next.js": ["next.js", "nextjs"],
    "Node.js": ["node.js", "nodejs", "node"],
    "Express": ["express.js", "expressjs"],
    "Micro-frontends": ["micro-frontends", "micro-frontend", "microfrontends", "microfrontend", "module federation"],
    "HTML": ["html", "html5"],
    "CSS": ["css", "css3", "sass", "scss"],
    "Python": ["python"],
    "FastAPI": ["fastapi"],
    "Django": ["django"],
    "Java": ["java"],
    "Spring": ["spring boot", "springboot"],
    "SQL": ["sql", "mysql", "postgresql", "postgres"],
    "NoSQL": ["nosql", "mongodb", "dynamodb"],
    "REST APIs": ["rest api", "rest apis", "restful"],
    "GraphQL": ["graphql"],
    "AWS": ["aws", "amazon web services"],
    "Azure": ["azure"],
    "GCP": ["gcp", "google cloud"],
    "Docker": ["docker"],
    "Kubernetes": ["kubernetes", "k8s"],
    "CI/CD": ["ci/cd", "continuous integration", "github actions", "jenkins"],
    "Git": ["git", "github", "gitlab"],
    "Jest": ["jest"],
    "Cypress": ["cypress"],
    "Playwright": ["playwright"],
    "Unit testing": ["unit testing", "unit tests"],
    "System design": ["system design", "architecture"],
    "Leadership": ["leadership", "mentoring", "mentor", "tech lead", "technical lead", "led a team"],
    "Agile": ["agile", "scrum"],
    "Machine learning": ["machine learning"],
    "LLMs": ["llm", "llms", "generative ai", "genai", "large language model", "large language models"],
    "RAG": ["rag", "retrieval augmented generation", "retrieval-augmented generation"],
    "LangChain": ["langchain"],
}

_PATTERNS = {
    name: re.compile(r"(?<![\w+#])(?:" + "|".join(map(re.escape, aliases)) + r")(?![\w+#])", re.IGNORECASE)
    for name, aliases in SKILLS.items()
}
_OPTIONAL = re.compile(r"nice[- ]to[- ]have|good[- ]to[- ]have|preferred|bonus|a plus", re.IGNORECASE)
_REQUIRED = re.compile(r"required|requirements|must[- ]have|responsibilities|qualifications", re.IGNORECASE)


def find_skills(text: str) -> set[str]:
    return {name for name, pattern in _PATTERNS.items() if pattern.search(text)}


def job_skills(job: str) -> tuple[set[str], set[str]]:
    """Split the skills in a job description into required and nice-to-have."""
    required: set[str] = set()
    optional: set[str] = set()
    in_optional_section = False
    for line in job.splitlines():
        found = find_skills(line)
        is_heading = not found and len(line.strip()) < 60
        if is_heading and _OPTIONAL.search(line):
            in_optional_section = True
        elif is_heading and _REQUIRED.search(line):
            in_optional_section = False
        (optional if in_optional_section or _OPTIONAL.search(line) else required).update(found)
    return required, optional - required


def match(resume: str, job: str) -> dict:
    required, optional = job_skills(job)
    have = find_skills(resume)
    total = 2 * len(required) + len(optional)
    got = 2 * len(required & have) + len(optional & have)
    missing = sorted(required - have) + sorted(optional - have)
    return {
        "score": round(100 * got / total) if total else None,
        "matched": sorted((required | optional) & have),
        "missing_required": sorted(required - have),
        "missing_optional": sorted(optional - have),
        "questions": [
            f"The role mentions {skill}. What is the closest experience you have, and how would you get up to speed?"
            for skill in missing[:3]
        ]
        + [f"Describe a hard problem you solved using {skill}." for skill in sorted(required & have)[:3]],
    }
