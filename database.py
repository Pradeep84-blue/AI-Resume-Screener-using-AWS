import os
import sqlite3

DATA_DIR = os.environ.get("DATA_DIR", ".")
os.makedirs(DATA_DIR, exist_ok=True)
DATABASE = os.path.join(DATA_DIR, "resume_screening.db")


def get_connection():
    conn = sqlite3.connect(DATABASE, timeout=10)
    conn.row_factory = sqlite3.Row
    return conn


def create_database():
    conn = get_connection()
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


def _clean_candidate_row(row, split_lists=False):
    d = dict(row)
    try:
        d["score"] = round(float(d["score"]), 2)
    except (TypeError, ValueError):
        d["score"] = 0.0
    try:
        d["skill_percentage"] = round(float(d["skill_percentage"]), 2)
    except (TypeError, ValueError):
        d["skill_percentage"] = 0.0
    if split_lists:
        d["matched_skills"] = d["matched_skills"].split(", ") if d["matched_skills"] else []
        d["missing_skills"] = d["missing_skills"].split(", ") if d["missing_skills"] else []
        d["strengths"] = d["strengths"].split(" | ") if d["strengths"] else []
        d["weaknesses"] = d["weaknesses"].split(" | ") if d["weaknesses"] else []
    return d


def save_candidate(candidate, batch_id=None):
    conn = get_connection()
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
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM candidates
        WHERE batch_id = ?
        ORDER BY score DESC
    """, (batch_id,))

    rows = cursor.fetchall()
    conn.close()

    return [_clean_candidate_row(row, split_lists=True) for row in rows]


def get_all_candidates():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM candidates
        ORDER BY score DESC
    """)

    rows = cursor.fetchall()
    conn.close()

    return [_clean_candidate_row(row) for row in rows]


def create_users_table():
    conn = get_connection()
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


def get_user_by_username(username):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
    user = cursor.fetchone()
    conn.close()
    return user


def create_user(username, password_hash):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT OR IGNORE INTO users (username, password) VALUES (?, ?)",
        (username, password_hash)
    )
    conn.commit()
    conn.close()


def get_candidate_by_id(candidate_id):
    if not candidate_id:
        return None
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM candidates WHERE id = ?",
        (candidate_id,)
    )
    row = cursor.fetchone()
    conn.close()
    return _clean_candidate_row(row) if row else None


def get_dashboard_stats():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM candidates")
    total = cursor.fetchone()[0]

    # Match the actual verdict strings produced by candidate_evaluator.py
    cursor.execute("""
        SELECT COUNT(*) FROM candidates
        WHERE verdict IN ('Highly Recommended for Interview', 'Recommended for Shortlisting', 'Selected')
    """)
    selected = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*) FROM candidates
        WHERE verdict IN ('Not Recommended', 'Rejected')
    """)
    rejected = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*) FROM candidates
        WHERE verdict IN ('Can be Considered', 'Needs Review')
    """)
    review = cursor.fetchone()[0]

    cursor.execute("SELECT AVG(score) FROM candidates")
    avg_score = cursor.fetchone()[0] or 0

    conn.close()

    return {
        "total": total,
        "selected": selected,
        "rejected": rejected,
        "review": review,
        "average_score": round(avg_score, 2)
    }


def get_top_candidates(limit=5):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT name, score, recommendation
        FROM candidates
        ORDER BY score DESC
        LIMIT ?
    """, (limit,))

    rows = cursor.fetchall()
    conn.close()

    return [dict(row) for row in rows]


def delete_candidate_by_id(candidate_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM candidates WHERE id = ?", (candidate_id,))
    conn.commit()
    conn.close()


def clear_all_candidates():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM candidates")
    conn.commit()
    conn.close()