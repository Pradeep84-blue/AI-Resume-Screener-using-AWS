import sqlite3

DATABASE = "resume_screening.db"


def create_database():
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS candidates (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            batch_id TEXT,
            name TEXT,
            email TEXT,
            phone TEXT,
            filename TEXT,
            score REAL,
            skill_percentage REAL,
            recommendation TEXT,
            verdict TEXT,
            matched_skills TEXT,
            missing_skills TEXT,
            strengths TEXT,
            weaknesses TEXT
        )
    """)

    cursor.execute("CREATE INDEX IF NOT EXISTS idx_candidates_batch ON candidates(batch_id)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_candidates_score ON candidates(score DESC)")

    conn.commit()
    conn.close()


def save_candidate(candidate, batch_id=None):
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO candidates
    (
        batch_id,
        name,
        email,
        phone,
        filename,
        score,
        skill_percentage,
        recommendation,
        verdict,
        matched_skills,
        missing_skills,
        strengths,
        weaknesses
    )
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
    batch_id,
    candidate["name"],
    candidate["email"],
    candidate["phone"],
    candidate["filename"],
    # Use Python built-in float (not numpy float32) to avoid BLOB storage
    round(float(candidate["score"]), 2),
    round(float(candidate["skill_percentage"]), 2),
    candidate["recommendation"],
    candidate["verdict"],
    ", ".join(candidate.get("matched_skills", [])),
    ", ".join(candidate.get("missing_skills", [])),
    " | ".join(candidate.get("strengths", [])),
    " | ".join(candidate.get("weaknesses", []))
    ))

    conn.commit()
    conn.close()


def get_candidates_by_batch(batch_id):
    """
    Fetch only the candidates from a specific upload batch —
    used so /download_csv and the results page reflect the
    current user's own upload instead of a shared global list.
    """
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row

    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM candidates
        WHERE batch_id = ?
        ORDER BY score DESC
    """, (batch_id,))

    rows = cursor.fetchall()
    conn.close()

    candidates = []
    for row in rows:
        d = dict(row)
        try:
            d["score"] = round(float(d["score"]), 2)
        except (TypeError, ValueError):
            d["score"] = 0.0
        try:
            d["skill_percentage"] = round(float(d["skill_percentage"]), 2)
        except (TypeError, ValueError):
            d["skill_percentage"] = 0.0
        d["matched_skills"] = d["matched_skills"].split(", ") if d["matched_skills"] else []
        d["missing_skills"] = d["missing_skills"].split(", ") if d["missing_skills"] else []
        d["strengths"] = d["strengths"].split(" | ") if d["strengths"] else []
        d["weaknesses"] = d["weaknesses"].split(" | ") if d["weaknesses"] else []
        candidates.append(d)

    return candidates

def get_all_candidates():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row

    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM candidates
        ORDER BY score DESC
    """)

    rows = cursor.fetchall()
    conn.close()

    # Convert sqlite3.Row objects to plain dicts so Jinja2 renders
    # score as a number (not raw bytes from a numpy-float BLOB).
    candidates = []
    for row in rows:
        d = dict(row)
        # Safely convert score/skill_percentage to a clean Python float
        try:
            d["score"] = round(float(d["score"]), 2)
        except (TypeError, ValueError):
            d["score"] = 0.0
        try:
            d["skill_percentage"] = round(float(d["skill_percentage"]), 2)
        except (TypeError, ValueError):
            d["skill_percentage"] = 0.0
        candidates.append(d)

    return candidates

def create_users_table():
    conn = sqlite3.connect("resume_screening.db")
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users(

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        username TEXT UNIQUE,

        password TEXT

    )
    """)

    conn.commit()
    conn.close()
    
def get_candidate_by_id(candidate_id):

    conn = sqlite3.connect("resume_screening.db")
    conn.row_factory = sqlite3.Row

    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM candidates WHERE id = ?",
        (candidate_id,)
    )

    candidate = cursor.fetchone()

    conn.close()

    return candidate
def get_dashboard_stats():

    conn = sqlite3.connect("resume_screening.db")
    conn.row_factory = sqlite3.Row

    cursor = conn.cursor()

    # Total candidates
    cursor.execute("SELECT COUNT(*) FROM candidates")
    total = cursor.fetchone()[0]

    # Selected candidates
    cursor.execute(
        "SELECT COUNT(*) FROM candidates WHERE verdict='Selected'"
    )
    selected = cursor.fetchone()[0]

    # Rejected candidates
    cursor.execute(
        "SELECT COUNT(*) FROM candidates WHERE verdict='Rejected'"
    )
    rejected = cursor.fetchone()[0]

    # Review candidates
    cursor.execute(
        "SELECT COUNT(*) FROM candidates WHERE verdict='Needs Review'"
    )
    review = cursor.fetchone()[0]

    # Average score
    cursor.execute(
        "SELECT AVG(score) FROM candidates"
    )

    avg_score = cursor.fetchone()[0]

    if avg_score is None:
        avg_score = 0

    conn.close()

    return {
        "total": total,
        "selected": selected,
        "rejected": rejected,
        "review": review,
        "average_score": round(avg_score, 2)
    }
def get_top_candidates(limit=5):

    conn = sqlite3.connect("resume_screening.db")
    conn.row_factory = sqlite3.Row

    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            name,
            score,
            recommendation
        FROM candidates
        ORDER BY score DESC
        LIMIT ?
    """, (limit,))

    candidates = cursor.fetchall()

    conn.close()

    return candidates


def delete_candidate_by_id(candidate_id):
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM candidates WHERE id = ?", (candidate_id,))
    conn.commit()
    conn.close()


def clear_all_candidates():
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM candidates")
    conn.commit()
    conn.close()