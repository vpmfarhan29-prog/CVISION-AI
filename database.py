
import sqlite3

DATABASE_NAME = "talentai.db"


def get_connection():
    return sqlite3.connect(DATABASE_NAME)


def create_tables():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS candidates (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            filename TEXT,
            resume_text TEXT,
            skills TEXT,
            education TEXT,
            experience TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS screening_results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            candidate_id INTEGER,
            job_title TEXT,
            match_score REAL,
            matched_skills TEXT,
            missing_skills TEXT,
            FOREIGN KEY(candidate_id) REFERENCES candidates(id)
        )
    """)

    conn.commit()
    conn.close()


def save_candidate(profile):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO candidates
        (name, filename, resume_text, skills, education, experience)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        profile.get("name", "Candidate"),
        profile.get("filename", ""),
        profile.get("resume_text", ""),
        ", ".join(profile.get("skills", [])),
        profile.get("education", ""),
        profile.get("experience", "")
    ))

    candidate_id = cursor.lastrowid

    conn.commit()
    conn.close()

    return candidate_id


def save_screening_result(candidate_id, job_title, result):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO screening_results
        (candidate_id, job_title, match_score, matched_skills, missing_skills)
        VALUES (?, ?, ?, ?, ?)
    """, (
        candidate_id,
        job_title,
        result.get("final_score", 0),
        ", ".join(result.get("matched_skills", [])),
        ", ".join(result.get("missing_skills", []))
    ))

    conn.commit()
    conn.close()


def get_dashboard_data():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            candidates.id,
            candidates.name,
            candidates.filename,
            screening_results.job_title,
            screening_results.match_score,
            screening_results.matched_skills,
            screening_results.missing_skills
        FROM screening_results
        JOIN candidates
        ON screening_results.candidate_id = candidates.id
        ORDER BY screening_results.id DESC
    """)

    rows = cursor.fetchall()
    conn.close()

    dashboard_data = []

    for row in rows:
        dashboard_data.append({
            "Candidate ID": row[0],
            "Candidate": row[1],
            "Filename": row[2],
            "Job Title": row[3],
            "Match Score": row[4],
            "Matched Skills": row[5],
            "Missing Skills": row[6]
        })

    return dashboard_data
