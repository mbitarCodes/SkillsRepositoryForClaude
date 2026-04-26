#!/usr/bin/env python3
"""
extract_jd.py — Parse a job description into structured JSON.

Usage:
    python extract_jd.py <path-to-jd.txt>
    cat jd.txt | python extract_jd.py -

Output:
    JSON to stdout with: role_title, must_have_skills, nice_to_have_skills,
    keywords (ranked), seniority, domain, action_verbs_expected.

This is a best-effort heuristic parser. It doesn't call an LLM — Claude will
read the JSON and make final judgement calls. The goal is to surface signal,
not replace reasoning.
"""

import json
import re
import sys
from collections import Counter
from pathlib import Path

# Curated seed lists. Extend over time as new tech emerges.
TECH_KEYWORDS = {
    # Languages
    "python", "javascript", "typescript", "java", "c++", "c#", "go", "rust",
    "ruby", "php", "swift", "kotlin", "scala", "r", "matlab", "sql", "bash",
    "shell", "perl", "objective-c", "dart", "elixir", "haskell", "lua",
    # Web / frontend
    "react", "vue", "angular", "svelte", "next.js", "nuxt", "remix", "astro",
    "redux", "tailwind", "css", "html", "sass", "webpack", "vite", "jquery",
    # Backend / frameworks
    "django", "flask", "fastapi", "spring", "spring boot", "express",
    "node.js", "nestjs", "rails", "ruby on rails", "laravel", ".net", "asp.net",
    "graphql", "rest", "grpc", "websocket",
    # Data / ML
    "pandas", "numpy", "scipy", "scikit-learn", "tensorflow", "pytorch",
    "keras", "xgboost", "huggingface", "transformers", "langchain", "llamaindex",
    "spark", "hadoop", "kafka", "airflow", "dbt", "snowflake", "databricks",
    "bigquery", "redshift", "looker", "tableau", "power bi", "jupyter",
    # Databases
    "postgresql", "mysql", "mariadb", "sqlite", "mongodb", "redis", "cassandra",
    "dynamodb", "elasticsearch", "neo4j", "oracle", "sql server",
    # Cloud / devops
    "aws", "gcp", "azure", "kubernetes", "docker", "terraform", "ansible",
    "jenkins", "circleci", "github actions", "gitlab ci", "prometheus",
    "grafana", "datadog", "new relic", "pagerduty", "sentry", "ci/cd",
    "linux", "nginx", "apache",
    # Methodologies
    "agile", "scrum", "kanban", "tdd", "bdd", "pair programming", "xp",
    "waterfall", "safe", "devops", "sre", "microservices", "monolith",
    "event-driven", "serverless", "api design", "system design",
    # Soft / business
    "stakeholder management", "project management", "mentoring", "leadership",
    "communication", "presentation", "documentation", "roadmap", "okrs",
    "kpis", "product strategy", "customer success", "user research",
}

# Action verbs that tend to appear in JDs. If we see "own X," "drive Y,"
# "lead Z" — the resume should use the same verb register.
ACTION_VERBS = {
    "own", "drive", "lead", "build", "design", "architect", "develop",
    "implement", "deliver", "ship", "launch", "scale", "optimize", "improve",
    "mentor", "coach", "partner", "collaborate", "define", "establish",
    "create", "research", "analyze", "evaluate", "automate", "integrate",
    "deploy", "maintain", "migrate", "refactor", "reduce", "increase",
    "manage", "coordinate", "facilitate", "influence", "negotiate",
}

SENIORITY_MARKERS = {
    "intern": [r"\bintern\b", r"\binternship\b"],
    "junior": [r"\bjunior\b", r"\bentry.?level\b", r"\bassociate\b", r"\bgraduate\b", r"\btrainee\b"],
    "mid": [r"\bmid.?level\b", r"\bengineer ii\b"],
    "senior": [r"\bsenior\b", r"\bsr\.?\b", r"\blead\b", r"\bstaff\b", r"\bprincipal\b"],
    # "manager" must be a role-title use, not "product managers"; we check that
    # the word is surrounded by likely title context (engineering manager,
    # hiring manager, etc. would be matched via title detection, not seniority).
    "manager": [r"\bhead of\b", r"\bdirector\b", r"\bvp\b", r"\bvice president\b", r"\bchief\b", r"\bengineering manager\b"],
}

REQUIRED_SECTION_HINTS = [
    "required", "must have", "must-have", "qualifications",
    "minimum qualifications", "what you'll need", "you have", "requirements",
]
NICE_TO_HAVE_HINTS = [
    "nice to have", "nice-to-have", "preferred", "bonus", "plus", "ideally",
    "preferred qualifications", "would be great", "desirable",
]


def normalize(text: str) -> str:
    """Lowercase, collapse whitespace, normalize dashes."""
    text = text.replace("\u2013", "-").replace("\u2014", "-")
    text = text.replace("\u2018", "'").replace("\u2019", "'")
    text = text.replace("\u201c", '"').replace("\u201d", '"')
    return re.sub(r"\s+", " ", text).strip()


def split_sections(text: str) -> dict:
    """
    Split JD into sections by common headers. Returns a dict with
    'required', 'nice_to_have', 'other' — values are lists of lines.
    """
    lines = [l.strip() for l in text.splitlines()]
    required, nice, other = [], [], []
    current = other

    for line in lines:
        low = line.lower().rstrip(":")
        if not line:
            continue
        if any(h in low for h in REQUIRED_SECTION_HINTS) and len(line) < 80:
            current = required
            continue
        if any(h in low for h in NICE_TO_HAVE_HINTS) and len(line) < 80:
            current = nice
            continue
        current.append(line)

    return {"required": required, "nice_to_have": nice, "other": other}


def find_keywords(text: str, vocabulary: set) -> Counter:
    """Count occurrences of known keywords in text (case-insensitive, word-boundary)."""
    counts: Counter = Counter()
    low = text.lower()
    for kw in vocabulary:
        # Escape for regex; allow word boundaries that work for "c++" and ".net"
        pattern = r"(?<![a-z0-9])" + re.escape(kw) + r"(?![a-z0-9])"
        matches = re.findall(pattern, low)
        if matches:
            counts[kw] = len(matches)
    return counts


def detect_role_title(text: str) -> str:
    """Grab the first line that looks like a role title."""
    for line in text.splitlines()[:15]:
        line = line.strip()
        if not line:
            continue
        # Headers / titles tend to be short and title-cased
        if 3 <= len(line.split()) <= 10 and not line.endswith("."):
            return line
    return "Unknown Role"


def detect_seniority(text: str) -> str:
    low = text.lower()
    # Check in order of specificity
    for level in ["manager", "senior", "mid", "junior", "intern"]:
        if any(re.search(marker, low) for marker in SENIORITY_MARKERS[level]):
            return level
    return "unknown"


def detect_domain(text: str) -> str:
    """Rough domain classification based on keyword density."""
    low = text.lower()
    scores = {
        "ml/ai": len(re.findall(r"\b(machine learning|ml|ai|llm|nlp|computer vision|model|training)\b", low)),
        "data": len(re.findall(r"\b(data engineer|etl|pipeline|warehouse|analytics|sql)\b", low)),
        "backend": len(re.findall(r"\b(backend|api|microservice|server|database)\b", low)),
        "frontend": len(re.findall(r"\b(frontend|react|ui|ux|design system|css)\b", low)),
        "devops": len(re.findall(r"\b(devops|sre|kubernetes|infrastructure|ci/cd)\b", low)),
        "fullstack": len(re.findall(r"\b(full.?stack|end-to-end)\b", low)),
        "mobile": len(re.findall(r"\b(ios|android|mobile|swift|kotlin|react native)\b", low)),
        "product": len(re.findall(r"\b(product manager|product management|roadmap|okrs)\b", low)),
        "security": len(re.findall(r"\b(security|appsec|infosec|penetration|vulnerability)\b", low)),
    }
    top = max(scores, key=scores.get)
    return top if scores[top] > 0 else "general"


def extract(text: str) -> dict:
    norm = normalize(text)
    sections = split_sections(text)

    required_text = " ".join(sections["required"])
    nice_text = " ".join(sections["nice_to_have"])
    full_text = text

    must_have = find_keywords(required_text, TECH_KEYWORDS)
    nice_to_have = find_keywords(nice_text, TECH_KEYWORDS)
    all_keywords = find_keywords(full_text, TECH_KEYWORDS)

    # Anything found in must-have is authoritative. Remove from nice-to-have
    # if it appears in both (must-have wins).
    for k in list(nice_to_have):
        if k in must_have:
            del nice_to_have[k]

    # If must_have parsing found nothing (poorly-structured JD), fall back:
    # treat the most frequent keywords overall as must-haves.
    if not must_have and all_keywords:
        fallback = dict(all_keywords.most_common(8))
        must_have = Counter(fallback)

    verbs_found = find_keywords(full_text, ACTION_VERBS)

    return {
        "role_title": detect_role_title(text),
        "seniority": detect_seniority(text),
        "domain": detect_domain(text),
        "must_have_skills": [k for k, _ in must_have.most_common()],
        "nice_to_have_skills": [k for k, _ in nice_to_have.most_common()],
        "keywords_ranked": [
            {"term": k, "count": c} for k, c in all_keywords.most_common(30)
        ],
        "action_verbs_expected": [v for v, _ in verbs_found.most_common(15)],
        "sections_detected": {
            "required_lines": len(sections["required"]),
            "nice_to_have_lines": len(sections["nice_to_have"]),
            "other_lines": len(sections["other"]),
        },
    }


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: python extract_jd.py <path-to-jd-file-or-dash-for-stdin>", file=sys.stderr)
        return 1

    arg = sys.argv[1]
    if arg == "-":
        text = sys.stdin.read()
    else:
        path = Path(arg)
        if not path.exists():
            print(f"File not found: {path}", file=sys.stderr)
            return 1
        text = path.read_text(encoding="utf-8", errors="replace")

    if not text.strip():
        print("Empty input.", file=sys.stderr)
        return 1

    result = extract(text)
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
