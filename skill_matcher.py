import re


def extract_keywords(text):
    """
    Extract important keywords from text.
    """

    # Convert to lowercase
    text = text.lower()

    # Keep only words
    words = re.findall(r"\b[a-zA-Z][a-zA-Z0-9+#.-]*\b", text)

    # Remove duplicates
    words = list(set(words))

    # Ignore common words
    stop_words = {
        "the","and","or","to","of","in","for","with",
        "a","an","is","are","on","at","by","as",
        "will","be","should","must","from","using",
        "experience","years","year","candidate",
        "skills","responsibilities","requirements"
    }

    keywords = [
        word for word in words
        if word not in stop_words and len(word) > 2
    ]

    return keywords


def compare_skills(job_description, resume_text):

    jd_skills = extract_keywords(job_description)

    resume_skills = extract_keywords(resume_text)

    matched = sorted(list(set(jd_skills) & set(resume_skills)))

    missing = sorted(list(set(jd_skills) - set(resume_skills)))

    if len(jd_skills) == 0:
        percentage = 0
    else:
        percentage = round(
            (len(matched) / len(jd_skills)) * 100,
            2
        )

    return {
        "matched": matched,
        "missing": missing,
        "percentage": percentage
    }