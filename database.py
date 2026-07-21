import sqlite3

DATABASE = "resume_screening.db"


def create_database():
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS candidates (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            email TEXT,
            phone TEXT,
            filename TEXT,
            score REAL,
            skill_percentage REAL,
            recommendation TEXT,
            verdict TEXT
        )
    """)

    conn.commit()
    conn.close()


def save_candidate(candidate):
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO candidates
    (
        name,
        email,
        phone,
        filename,
        score,
        skill_percentage,
        recommendation,
        verdict
    )
    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
    candidate["name"],
    candidate["email"],
    candidate["phone"],
    candidate["filename"],
    # Use Python built-in float (not numpy float32) to avoid BLOB storage
    round(float(candidate["score"]), 2),
    round(float(candidate["skill_percentage"]), 2),
    candidate["recommendation"],
    candidate["verdict"]
    ))

    conn.commit()
    conn.close()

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