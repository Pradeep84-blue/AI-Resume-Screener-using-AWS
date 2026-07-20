import re


SKILLS = [
    "Python",
    "Java",
    "C",
    "C++",
    "SQL",
    "Machine Learning",
    "Deep Learning",
    "TensorFlow",
    "PyTorch",
    "FastAPI",
    "Flask",
    "AWS",
    "Azure",
    "Docker",
    "Kubernetes",
    "Git",
    "GitHub",
    "LangChain",
    "RAG",
    "NLP",
    "Pandas",
    "NumPy",
    "Scikit-learn"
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

    for line in lines:

        line = line.strip()

        if len(line.split()) in [2, 3]:

            if len(line) < 40:

                return line

    return "Unknown"


def extract_skills(text):

    found = []

    lower = text.lower()

    for skill in SKILLS:

        if skill.lower() in lower:
            found.append(skill)

    return found


def recommend_candidate(score):

    if score >= 80:
        return "Hire "

    elif score >= 60:
        return "Shortlist "

    elif score >= 40:
        return "Consider "

    else:
        return "Reject "


def analyze_resume(resume_text, score):

    return {

        "name": extract_name(resume_text),

        "email": extract_email(resume_text),

        "phone": extract_phone(resume_text),

        "skills": extract_skills(resume_text),

        "recommendation": recommend_candidate(score)

    }