import re
from resume_analyzer import extract_skills


def extract_keywords(text):
    """
    Fallback keyword extraction when a job description has no
    matches in our predefined tech skills list.
    """
    text = text.lower()
    words = re.findall(r"\b[a-zA-Z][a-zA-Z0-9+#.-]*\b", text)
    words = list(set(words))

    stop_words = {
        "the", "and", "or", "to", "of", "in", "for", "with",
        "a", "an", "is", "are", "on", "at", "by", "as",
        "will", "be", "should", "must", "from", "using",
        "experience", "years", "year", "candidate",
        "skills", "responsibilities", "requirements"
    }

    return [
        word for word in words
        if word not in stop_words and len(word) > 2
    ]


def compare_skills(job_description, resume_text):
    # Prefer curated tech skills so normal prose words don't skew the score
    jd_skills = extract_skills(job_description)

    if jd_skills:
        resume_skills = extract_skills(resume_text)
        jd_set = set(jd_skills)
        resume_set = set(resume_skills)
    else:
        jd_set = set(extract_keywords(job_description))
        resume_set = set(extract_keywords(resume_text))

    matched = sorted(jd_set & resume_set)
    missing = sorted(jd_set - resume_set)

    if len(jd_set) == 0:
        percentage = 0
    else:
        percentage = round((len(matched) / len(jd_set)) * 100, 2)

    return {
        "matched": matched,
        "missing": missing,
        "percentage": percentage
    }