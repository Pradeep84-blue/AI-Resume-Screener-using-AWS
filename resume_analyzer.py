import re


HEADER_BLACKLIST = {
    "curriculum vitae", "resume", "cv", "summary", "profile", "contact",
    "experience", "education", "skills", "projects", "software engineer",
    "developer", "data scientist", "data analyst", "full stack", "frontend",
    "backend", "machine learning", "personal information", "about me"
}

SKILLS = [
    "Python", "Java", "C", "C++", "C#", "SQL", "JavaScript", "TypeScript",
    "HTML", "CSS", "React", "Node.js", "Machine Learning", "Deep Learning",
    "TensorFlow", "PyTorch", "FastAPI", "Flask", "AWS", "Azure", "GCP",
    "Docker", "Kubernetes", "Git", "GitHub", "LangChain", "RAG", "NLP",
    "Pandas", "NumPy", "Scikit-learn"
]


def extract_email(text):
    match = re.search(
        r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
        text
    )
    if match:
        return match.group()
    return "Not Found"


def extract_phone(text):
    match = re.search(
        r"(\+?\d[\d\s\-]{8,}\d)",
        text
    )
    if match:
        return match.group()
    return "Not Found"


def extract_name(text):
    lines = text.split("\n")
    for line in lines[:10]:  # Inspect first 10 lines
        cleaned = line.strip()
        if not cleaned:
            continue
        lower_line = cleaned.lower()
        if any(blacklisted in lower_line for blacklisted in HEADER_BLACKLIST):
            continue
        words = cleaned.split()
        if 2 <= len(words) <= 3 and len(cleaned) < 40:
            if all(w.isalpha() or '.' in w for w in words):
                return cleaned
    return "Unknown Candidate"


def extract_skills(text):
    found = []
    for skill in SKILLS:
        # Use regex word boundaries while handling special characters like C++, C#
        escaped_skill = re.escape(skill)
        pattern = r'(?i)(?<![A-Za-z0-9])' + escaped_skill + r'(?![A-Za-z0-9])'
        if re.search(pattern, text):
            found.append(skill)
    return found


def recommend_candidate(score):
    if score >= 80:
        return "Strong Hire"
    elif score >= 60:
        return "Shortlist"
    elif score >= 40:
        return "Consider"
    else:
        return "Reject"


def analyze_resume(resume_text, score):
    return {
        "name": extract_name(resume_text),
        "email": extract_email(resume_text),
        "phone": extract_phone(resume_text),
        "skills": extract_skills(resume_text),
        "recommendation": recommend_candidate(score)
    }