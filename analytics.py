import os
import matplotlib.pyplot as plt


def generate_score_chart(results):
    """
    Generate a bar chart of candidate scores.
    """

    if not results:
        return

    names = [r["name"] for r in results]
    scores = [r["score"] for r in results]

    plt.figure(figsize=(10, 5))

    plt.bar(names, scores)

    plt.title("Candidate Match Scores")
    plt.xlabel("Candidates")
    plt.ylabel("Match Score (%)")

    plt.ylim(0, 100)

    os.makedirs("static/charts", exist_ok=True)

    chart_path = "static/charts/scores.png"

    plt.tight_layout()
    plt.savefig(chart_path)
    plt.close()

    return chart_path