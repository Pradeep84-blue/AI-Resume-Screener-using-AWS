def evaluate_candidate(score, matched_skills, missing_skills):

    strengths = []

    weaknesses = []

    if score >= 80:
        verdict = "Highly Recommended for Interview"

    elif score >= 60:
        verdict = "Recommended for Shortlisting"

    elif score >= 40:
        verdict = "Can be Considered"

    else:
        verdict = "Not Recommended"

    # Strengths

    if len(matched_skills) > 0:
        strengths.append(
            f"Matches {len(matched_skills)} required skills."
        )

    if score >= 75:
        strengths.append(
            "Strong overall resume-job similarity."
        )

    if score >= 60:
        strengths.append(
            "Relevant technical profile."
        )

    # Weaknesses

    if len(missing_skills) > 0:
        weaknesses.append(
            f"Missing {len(missing_skills)} required skills."
        )

    if score < 50:
        weaknesses.append(
            "Overall profile has a low job match."
        )

    return {
        "strengths": strengths,
        "weaknesses": weaknesses,
        "verdict": verdict
    }