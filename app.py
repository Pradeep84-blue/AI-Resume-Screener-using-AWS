import os
import csv
import io
from flask import Flask, render_template, request, Response
from werkzeug.utils import secure_filename
import database
from resume_analyzer import analyze_resume
from resume_parser import parse_resume
from job_matcher import calculate_match
from skill_matcher import compare_skills
from candidate_evaluator import evaluate_candidate
from analytics import generate_score_chart
from database import (
    create_database,
    save_candidate,
    get_all_candidates
)

app = Flask(__name__)
create_database()
latest_results = []

# Folder to store uploaded resumes
UPLOAD_FOLDER = "uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

# Create uploads folder if it doesn't exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Allowed file types
ALLOWED_EXTENSIONS = {"pdf", "docx"}


def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )


@app.route("/")
def index():
    return render_template(
        "index.html",
        results=[],
        labels=[],
        scores=[]
    )

@app.route("/upload", methods=["POST"])
def upload():
    try:
        if "resumes" not in request.files:
            return "No files uploaded."

        files = request.files.getlist("resumes")

        if len(files) == 0:
            return "No files selected."

        job_description = request.form.get("job_description", "").strip()

        if not job_description:
            return "Please enter a job description."

        results = []

        for file in files:
            if file.filename == "":
                continue

            if allowed_file(file.filename):
                filename = secure_filename(file.filename)

                filepath = os.path.join(
                    app.config["UPLOAD_FOLDER"],
                    filename
                )

                file.save(filepath)

                resume_text = parse_resume(filepath)

                score = calculate_match(
                    resume_text,
                    job_description
                )

                analysis = analyze_resume(resume_text, score)

                skill_result = compare_skills(
                    job_description,
                    resume_text
                )
                evaluation = evaluate_candidate(
                    score,
                    skill_result["matched"],
                    skill_result["missing"]
                )

                candidate = {
                    "filename": filename,
                    "score": score,
                    "name": analysis["name"],
                    "email": analysis["email"],
                    "phone": analysis["phone"],
                    "skills": analysis["skills"],
                    "recommendation": analysis["recommendation"],
                    "matched_skills": skill_result["matched"],
                    "missing_skills": skill_result["missing"],
                    "skill_percentage": skill_result["percentage"],
                    "strengths": evaluation["strengths"],
                    "weaknesses": evaluation["weaknesses"],
                    "verdict": evaluation["verdict"]
                }

                results.append(candidate)
                save_candidate(candidate)

        results.sort(
            key=lambda x: x["score"],
            reverse=True
        )
        global latest_results
        latest_results = results
        chart = generate_score_chart(results)

        labels = [str(r["name"]) for r in results]
        scores = [float(r["score"]) for r in results]

        return render_template(
            "index.html",
            results=results,
            labels=labels,
            scores=scores
        )
    except Exception as e:
        return f"Error: {str(e)}"


@app.route("/candidates")
def candidates():

    data = get_all_candidates()

    return render_template(
        "candidates.html",
        candidates=data


    )


@app.route("/download_csv")
def download_csv():
    global latest_results

    output = io.StringIO()

    writer = csv.writer(output)

    writer.writerow([
    "Rank",
    "Candidate Name",
    "Resume",
    "Email",
    "Phone",
    "Match Score",
    "Skill Match %",
    "Matched Skills",
    "Missing Skills",
    "Strengths",
    "Weaknesses",
    "Recommendation",
    "Verdict"
])

    for index, candidate in enumerate(latest_results, start=1):
       writer.writerow([
    index,
    candidate["name"],
    candidate["filename"],
    candidate["email"],
    candidate["phone"],
    candidate["score"],
    candidate["skill_percentage"],
    ", ".join(candidate["matched_skills"]),
    ", ".join(candidate["missing_skills"]),
    " | ".join(candidate["strengths"]),
    " | ".join(candidate["weaknesses"]),
    candidate["recommendation"],
    candidate["verdict"]
])


    output.seek(0)

    return Response(
        output,
        mimetype="text/csv",
        headers={
            "Content-Disposition":
            "attachment; filename=resume_results.csv"
        }
    )


if __name__ == "__main__":
    app.run(debug=True)