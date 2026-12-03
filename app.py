import os
import csv
import io
import uuid
from flask import (
    Flask,
    render_template,
    request,
    Response,
    send_from_directory,
    session,
    redirect,
    url_for,
    flash
)
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import (
    LoginManager,
    UserMixin,
    login_user,
    login_required,
    logout_user
)
from resume_analyzer import analyze_resume
from resume_parser import parse_resume
from job_matcher import calculate_match
from skill_matcher import compare_skills
from candidate_evaluator import evaluate_candidate
from database import (
    DATA_DIR,
    create_database,
    get_candidate_by_id,
    create_users_table,
    get_user_by_username,
    create_user,
    save_candidate,
    get_all_candidates,
    get_candidates_by_batch,
    get_dashboard_stats,
    get_top_candidates,
    delete_candidate_by_id,
    clear_all_candidates
)

app = Flask(__name__)

# SECRET_KEY is required for sessions/flash messages to work securely.
# Set a real value via the SECRET_KEY environment variable in production —
# the os.urandom fallback changes on every restart, which would log
# everyone out each time the server bounces.
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", os.urandom(24))

# Cap upload size to 16 MB total per request to stop oversized files from
# stalling the embedding model or exhausting disk space.
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"


class User(UserMixin):
    def __init__(self, id):
        self.id = id


@login_manager.user_loader
def load_user(user_id):
    user = get_user_by_username(user_id)
    if user:
        return User(user["username"])
    return None


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        user = get_user_by_username(username)

        if user and check_password_hash(user["password"], password):
            login_user(User(user["username"]))
            return redirect(url_for("candidates"))

        flash("Invalid username or password")

    return render_template("login.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()

        if not username or not password:
            flash("Username and password are required.")
            return render_template("register.html")

        if get_user_by_username(username):
            flash("Username already taken. Please choose a different one.")
            return render_template("register.html")

        create_user(username, generate_password_hash(password))

        flash("Registration successful! Please login with your credentials.")
        return redirect(url_for("login"))

    return render_template("register.html")


create_database()
create_users_table()

# Seed an admin user only when configured via environment variables
admin_username = os.environ.get("ADMIN_USERNAME")
admin_password = os.environ.get("ADMIN_PASSWORD")
if admin_username and admin_password:
    create_user(admin_username, generate_password_hash(admin_password))

# Folder to store uploaded resumes (respects DATA_DIR when using a persistent volume)
UPLOAD_FOLDER = os.path.join(DATA_DIR, "uploads")
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

ALLOWED_EXTENSIONS = {"pdf", "docx"}


def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )


@app.route("/")
def home():
    stats = get_dashboard_stats()
    top_candidates = get_top_candidates()

    return render_template(
        "index.html",
        stats=stats,
        top_candidates=top_candidates
    )


@app.route("/compare")
@login_required
def compare():
    candidates = get_all_candidates()
    return render_template("compare.html", candidates=candidates)


@app.route("/compare_result")
@login_required
def compare_result():
    candidate1_id = request.args.get("candidate1")
    candidate2_id = request.args.get("candidate2")

    candidate1 = get_candidate_by_id(candidate1_id)
    candidate2 = get_candidate_by_id(candidate2_id)

    if not candidate1 or not candidate2:
        flash("Please select two valid candidates to compare.")
        return redirect(url_for("compare"))

    return render_template(
        "compare_result.html",
        candidate1=candidate1,
        candidate2=candidate2
    )

@app.route("/upload", methods=["POST"])
@login_required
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

        # Each upload gets its own batch_id so results are scoped to this
        # request instead of a shared global that concurrent users would
        # overwrite for each other.
        batch_id = str(uuid.uuid4())

        results = []

        for file in files:
            if file.filename == "":
                continue

            if allowed_file(file.filename):
                original_name = secure_filename(file.filename)
                # Prefix with a short uuid so two candidates named
                # "resume.pdf" don't overwrite each other on disk.
                filename = f"{uuid.uuid4().hex[:8]}_{original_name}"

                filepath = os.path.join(
                    app.config["UPLOAD_FOLDER"],
                    filename
                )

                file.save(filepath)

                resume_text = parse_resume(filepath)

                semantic_score = calculate_match(
                    resume_text,
                    job_description
                )

                skill_result = compare_skills(
                    job_description,
                    resume_text
                )

                skill_pct = skill_result.get("percentage", 0)
                score = round(0.70 * semantic_score + 0.30 * skill_pct, 2)

                analysis = analyze_resume(resume_text, score)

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
                save_candidate(candidate, batch_id=batch_id)

        results.sort(
            key=lambda x: x["score"],
            reverse=True
        )

        # Scoped to this user's session — safe under concurrent uploads
        # and multiple worker processes, unlike the old global variable.
        session["latest_batch_id"] = batch_id

        labels = [str(r["name"]) for r in results]
        scores = [float(r["score"]) for r in results]

        stats = get_dashboard_stats()

        return render_template(
            "index.html",
            results=results,
            labels=labels,
            scores=scores,
            stats=stats
        )
    except Exception as e:
        return f"Error: {str(e)}"


@app.route("/candidates")
@login_required
def candidates():

    data = get_all_candidates()

    total_candidates = len(data)

    if total_candidates:
        average_score = round(
            sum(c["score"] for c in data) / total_candidates,
            2
        )

        highest_score = max(c["score"] for c in data)

        strong_hires = sum(
            1
            for c in data
            if c["recommendation"] == "Strong Hire"
        )
    else:
        average_score = 0
        highest_score = 0
        strong_hires = 0

    return render_template(
        "candidates.html",
        candidates=data,
        total_candidates=total_candidates,
        average_score=average_score,
        highest_score=highest_score,
        strong_hires=strong_hires
    )


@app.route("/view_resume/<filename>")
@login_required
def view_resume(filename):
    return send_from_directory(
        app.config["UPLOAD_FOLDER"],
        filename
    )


@app.route("/download_resume/<filename>")
@login_required
def download_resume(filename):
    return send_from_directory(
        app.config["UPLOAD_FOLDER"],
        filename,
        as_attachment=True
    )


@app.route("/download_csv")
@login_required
def download_csv():
    batch_id = session.get("latest_batch_id")

    if not batch_id:
        return "No results to export yet. Upload resumes first."

    latest_results = get_candidates_by_batch(batch_id)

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
@app.route("/delete/<int:candidate_id>", methods=["POST"])
@login_required
def delete_candidate_route(candidate_id):
    delete_candidate_by_id(candidate_id)
    flash("Candidate deleted successfully.")
    return redirect(request.referrer or url_for("candidates"))


@app.route("/clear_candidates", methods=["POST"])
@login_required
def clear_candidates_route():
    clear_all_candidates()
    flash("All candidates cleared.")
    return redirect(url_for("home"))


@app.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("login"))


if __name__ == "__main__":
    debug_mode = os.environ.get("FLASK_DEBUG", "false").lower() == "true"
    port = int(os.environ.get("PORT", "5000"))
    app.run(host="0.0.0.0", port=port, debug=debug_mode)