import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def generate_score_chart(results, batch_id=None):
    """
    Generate a bar chart of candidate scores.
    batch_id (if given) keys the output filename so concurrent
    uploads from different users don't overwrite each other's chart.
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

    suffix = batch_id or "latest"
    chart_path = f"static/charts/scores_{suffix}.png"

    plt.tight_layout()
    plt.savefig(chart_path)
    plt.close()

    return chart_path