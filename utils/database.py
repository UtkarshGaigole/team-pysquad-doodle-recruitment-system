from pathlib import Path
import sqlite3
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DB_PATH = PROJECT_ROOT / "data" / "database" / "recruitment.db"

PROCESSED_CSV = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "candidates_processed.csv"
)


def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(DB_PATH)


def init_database():
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS applications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL,
                coding_score INTEGER NOT NULL,
                recommendation TEXT NOT NULL,
                confidence REAL,
                applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )

        conn.commit()


def insert_candidate(
    username,
    coding_score,
    recommendation,
    confidence
):
    init_database()

    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO applications (
                username,
                coding_score,
                recommendation,
                confidence
            )
            VALUES (?, ?, ?, ?)
            """,
            (
                username,
                coding_score,
                recommendation,
                confidence,
            ),
        )

        conn.commit()


def get_all_candidates():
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


def import_candidate_profiles():
    if not PROCESSED_CSV.exists():
        raise FileNotFoundError(
            f"Processed dataset not found: {PROCESSED_CSV}"
        )

    df = pd.read_csv(PROCESSED_CSV)

    with get_connection() as conn:
        df.to_sql(
            "candidate_profiles",
            conn,
            if_exists="replace",
            index=False,
        )

    print(
        f"Imported {len(df)} candidate profiles into SQLite."
    )


def get_candidate_profile(username):
    with get_connection() as conn:
        df = pd.read_sql_query(
            """
            SELECT *
            FROM candidate_profiles
            WHERE LOWER(login) = LOWER(?)
            LIMIT 1
            """,
            conn,
            params=(username,),
        )

    return df


def get_all_candidate_profiles():
    with get_connection() as conn:
        return pd.read_sql_query(
            """
            SELECT *
            FROM candidate_profiles
            ORDER BY login
            """,
            conn,
        )