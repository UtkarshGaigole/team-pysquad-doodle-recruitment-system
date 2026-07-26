from pathlib import Path
import sqlite3

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]

DB_PATH = (
    PROJECT_ROOT
    / "data"
    / "database"
    / "recruitment.db"
)


def get_connection():
    """Create a connection to SQLite."""

    DB_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    return sqlite3.connect(DB_PATH)


def init_database():
    """Initialize application and candidate profile tables."""

    with get_connection() as conn:

        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS applications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL,
                ml_prediction INTEGER NOT NULL,
                ml_probability REAL,
                screening_status TEXT NOT NULL,
                coding_score INTEGER,
                final_status TEXT,
                applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )

        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS candidate_profiles (
                login TEXT PRIMARY KEY,
                id INTEGER,
                node_id TEXT,
                avatar_url TEXT,
                gravatar_id TEXT,
                url TEXT,
                html_url TEXT,
                followers_url TEXT,
                following_url TEXT,
                gists_url TEXT,
                starred_url TEXT,
                subscriptions_url TEXT,
                organizations_url TEXT,
                repos_url TEXT,
                events_url TEXT,
                received_events_url TEXT,
                type INTEGER,
                user_view_type TEXT,
                site_admin INTEGER,
                name TEXT,
                company TEXT,
                blog TEXT,
                location TEXT,
                email TEXT,
                hireable INTEGER,
                bio TEXT,
                twitter_username TEXT,
                public_repos INTEGER,
                public_gists INTEGER,
                followers INTEGER,
                following INTEGER,
                created_at TEXT,
                updated_at TEXT,
                repo_to_follower_ratio REAL,
                engagement_score REAL,
                is_high_profile INTEGER,
                target_label INTEGER
            )
            """
        )

        conn.commit()


def insert_application(
    username,
    ml_prediction,
    ml_probability,
    screening_status,
):
    """Create a new candidate application."""

    init_database()

    with get_connection() as conn:

        cursor = conn.execute(
            """
            INSERT INTO applications (
                username,
                ml_prediction,
                ml_probability,
                screening_status
            )
            VALUES (?, ?, ?, ?)
            """,
            (
                username,
                ml_prediction,
                ml_probability,
                screening_status,
            ),
        )

        conn.commit()

        return cursor.lastrowid


def update_coding_result(
    application_id,
    coding_score,
    final_status,
):
    """Save coding challenge result and final decision."""

    with get_connection() as conn:

        conn.execute(
            """
            UPDATE applications
            SET coding_score = ?,
                final_status = ?
            WHERE id = ?
            """,
            (
                coding_score,
                final_status,
                application_id,
            ),
        )

        conn.commit()


def get_all_applications():
    """Return all submitted applications."""

    init_database()

    with get_connection() as conn:

        return pd.read_sql_query(
            """
            SELECT *
            FROM applications
            ORDER BY applied_at DESC
            """,
            conn,
        )


def get_pending_challenges():
    """Return shortlisted candidates awaiting coding challenge."""

    init_database()

    with get_connection() as conn:

        return pd.read_sql_query(
            """
            SELECT *
            FROM applications
            WHERE screening_status = 'SHORTLISTED'
              AND coding_score IS NULL
            ORDER BY applied_at ASC
            """,
            conn,
        )


def get_candidate_profile(username):
    """Retrieve a candidate profile by GitHub login."""

    init_database()

    username = username.strip().lower()

    with get_connection() as conn:

        return pd.read_sql_query(
            """
            SELECT *
            FROM candidate_profiles
            WHERE LOWER(login) = ?
            LIMIT 1
            """,
            conn,
            params=(username,),
        )


def get_all_candidate_profiles():
    """Return all candidate profiles."""

    init_database()

    with get_connection() as conn:

        return pd.read_sql_query(
            """
            SELECT *
            FROM candidate_profiles
            ORDER BY followers DESC
            """,
            conn,
        )
        
def import_candidate_profiles(csv_path):
    """Import processed candidate profiles into SQLite."""

    init_database()

    df = pd.read_csv(csv_path)

    with get_connection() as conn:
        df.to_sql(
            "candidate_profiles",
            conn,
            if_exists="replace",
            index=False,
        )

    print(f"Imported {len(df)} candidate profiles into SQLite.")
    
def delete_application(application_id):
    """Delete an application."""

    with get_connection() as conn:

        conn.execute(
            """
            DELETE FROM applications
            WHERE id=?
            """,
            (application_id,),
        )

        conn.commit()
        
def application_exists(username):
    """Check if an application already exists for a username."""

    with get_connection() as conn:

        result = conn.execute(
            """
            SELECT COUNT(*)
            FROM applications
            WHERE LOWER(username)=LOWER(?)
            """,
            (username,),
        ).fetchone()

    return result[0] > 0