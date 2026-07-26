from pathlib import Path
import sqlite3

import pandas as pd

from src.data_contract import PII_COLUMNS


PROJECT_ROOT = Path(__file__).resolve().parents[1]

DB_PATH = (
    PROJECT_ROOT
    / "data"
    / "database"
    / "recruitment.db"
)


CANDIDATE_COLUMNS = [
    "login",
    "id",
    "node_id",
    "avatar_url",
    "gravatar_id",
    "url",
    "html_url",
    "followers_url",
    "following_url",
    "gists_url",
    "starred_url",
    "subscriptions_url",
    "organizations_url",
    "repos_url",
    "events_url",
    "received_events_url",
    "type",
    "user_view_type",
    "site_admin",
    "blog",
    "hireable",
    "public_repos",
    "public_gists",
    "followers",
    "following",
    "created_at",
    "updated_at",
    "account_age_days",
    "repo_to_follower_ratio",
    "engagement_score",
    "is_high_profile",
    "target_label",
]


def get_connection():
    """Create a connection to the project's SQLite database."""

    DB_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    return sqlite3.connect(DB_PATH)


def _create_candidate_table(conn):
    """Create candidate_profiles with proper constraints."""

    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS candidate_profiles (
            login TEXT PRIMARY KEY,
            id INTEGER UNIQUE,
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
            blog TEXT,
            hireable INTEGER,
            public_repos INTEGER,
            public_gists INTEGER,
            followers INTEGER,
            following INTEGER,
            created_at TEXT,
            updated_at TEXT,
            account_age_days INTEGER,
            repo_to_follower_ratio REAL,
            engagement_score REAL,
            is_high_profile INTEGER,
            target_label INTEGER
        )
        """
    )


def _candidate_table_needs_migration(conn):
    """Check whether candidate_profiles lost its constraints."""

    table_info = conn.execute(
        "PRAGMA table_info(candidate_profiles)"
    ).fetchall()

    if not table_info:
        return False

    login_info = next(
        (
            row
            for row in table_info
            if row[1] == "login"
        ),
        None,
    )

    if login_info is None:
        return True

    login_is_primary_key = login_info[5] == 1

    if not login_is_primary_key:
        return True

    # Also migrate when the schema is missing newer columns
    # (e.g. account_age_days added after the DB was first created).
    existing_columns = {row[1] for row in table_info}

    missing_columns = set(CANDIDATE_COLUMNS) - existing_columns

    if missing_columns:
        return True

    # Also migrate when the table still carries PII columns from
    # before the data-minimization change; rebuilding the table
    # scrubs them (GDPR data minimization).
    if existing_columns & set(PII_COLUMNS):
        return True

    return False


def _migrate_candidate_table(conn):
    """Repair candidate_profiles while preserving existing data."""

    existing_count = conn.execute(
        """
        SELECT COUNT(*)
        FROM candidate_profiles
        """
    ).fetchone()[0]

    print(
        "Repairing candidate_profiles database schema..."
    )

    print(
        f"Preserving {existing_count} existing candidate(s)."
    )

    conn.execute(
        """
        DROP TABLE IF EXISTS candidate_profiles_new
        """
    )

    conn.execute(
        """
        CREATE TABLE candidate_profiles_new (
            login TEXT PRIMARY KEY,
            id INTEGER UNIQUE,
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
            blog TEXT,
            hireable INTEGER,
            public_repos INTEGER,
            public_gists INTEGER,
            followers INTEGER,
            following INTEGER,
            created_at TEXT,
            updated_at TEXT,
            account_age_days INTEGER,
            repo_to_follower_ratio REAL,
            engagement_score REAL,
            is_high_profile INTEGER,
            target_label INTEGER
        )
        """
    )

    old_columns = {
        row[1]
        for row in conn.execute(
            "PRAGMA table_info(candidate_profiles)"
        ).fetchall()
    }

    copy_columns = [
        column
        for column in CANDIDATE_COLUMNS
        if column in old_columns
    ]

    column_sql = ", ".join(
        f'"{column}"'
        for column in copy_columns
    )

    conn.execute(
        f"""
        INSERT OR IGNORE INTO candidate_profiles_new (
            {column_sql}
        )
        SELECT
            {column_sql}
        FROM candidate_profiles
        WHERE login IS NOT NULL
          AND TRIM(login) != ''
        """
    )

    conn.execute(
        """
        DROP TABLE candidate_profiles
        """
    )

    conn.execute(
        """
        ALTER TABLE candidate_profiles_new
        RENAME TO candidate_profiles
        """
    )

    new_count = conn.execute(
        """
        SELECT COUNT(*)
        FROM candidate_profiles
        """
    ).fetchone()[0]

    # Backfill account_age_days for rows migrated from a schema
    # that predates the column. created_at is stored as an ISO
    # string, which SQLite's julianday() parses directly.
    conn.execute(
        """
        UPDATE candidate_profiles
        SET account_age_days = MAX(
            CAST(
                julianday('now') - julianday(created_at)
                AS INTEGER
            ),
            0
        )
        WHERE account_age_days IS NULL
          AND created_at IS NOT NULL
          AND julianday(created_at) IS NOT NULL
        """
    )

    conn.execute(
        """
        UPDATE candidate_profiles
        SET account_age_days = 0
        WHERE account_age_days IS NULL
        """
    )

    print(
        f"Schema repaired. {new_count} candidate(s) preserved."
    )


def init_database():
    """Initialize and repair the recruitment database."""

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

        table_exists = conn.execute(
            """
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
              AND name = 'candidate_profiles'
            """
        ).fetchone()

        if table_exists is None:

            _create_candidate_table(conn)

        elif _candidate_table_needs_migration(conn):

            _migrate_candidate_table(conn)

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

    init_database()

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
    """Import processed candidate profiles without replacing the table."""

    init_database()

    df = pd.read_csv(csv_path)

    affected = upsert_candidate_profiles(df)

    print(
        f"Imported {affected} candidate profiles into SQLite."
    )

    return affected


def delete_application(application_id):
    """Delete an application."""

    init_database()

    with get_connection() as conn:

        conn.execute(
            """
            DELETE FROM applications
            WHERE id = ?
            """,
            (application_id,),
        )

        conn.commit()


def application_exists(username):
    """Check if an application already exists for a username."""

    init_database()

    username = username.strip().lower()

    with get_connection() as conn:

        result = conn.execute(
            """
            SELECT COUNT(*)
            FROM applications
            WHERE LOWER(username) = ?
            """,
            (username,),
        ).fetchone()

    return result[0] > 0


def upsert_candidate_profiles(df):
    """Insert new candidates and update existing candidates."""

    if df is None or df.empty:
        return 0

    init_database()

    if "login" not in df.columns:
        raise ValueError(
            "Candidate data must contain a 'login' column."
        )

    df = df.copy()

    df["login"] = (
        df["login"]
        .astype(str)
        .str.strip()
        .str.lower()
    )

    df = df[
        (df["login"] != "")
        & (df["login"] != "nan")
        & (df["login"] != "none")
    ]

    df = df.drop_duplicates(
        subset=["login"],
        keep="last",
    )

    if "id" in df.columns:

        df["id"] = pd.to_numeric(
            df["id"],
            errors="coerce",
        )

        df = df.dropna(
            subset=["id"],
        )

        df["id"] = df["id"].astype(int)

        df = df.drop_duplicates(
            subset=["id"],
            keep="last",
        )

    if df.empty:
        return 0

    with get_connection() as conn:

        table_info = conn.execute(
            """
            PRAGMA table_info(candidate_profiles)
            """
        ).fetchall()

        db_columns = [
            row[1]
            for row in table_info
        ]

        columns = [
            column
            for column in CANDIDATE_COLUMNS
            if (
                column in df.columns
                and column in db_columns
            )
        ]

        if "login" not in columns:
            raise ValueError(
                "Candidate data must contain a valid login."
            )

        clean_df = df[columns].copy()

        for column in clean_df.columns:

            if pd.api.types.is_datetime64_any_dtype(
                clean_df[column]
            ):

                clean_df[column] = (
                    clean_df[column]
                    .astype(str)
                )

        clean_df = clean_df.astype(object).where(
            pd.notnull(clean_df),
            None,
        )

        placeholders = ", ".join(
            ["?"] * len(columns)
        )

        column_names = ", ".join(
            f'"{column}"'
            for column in columns
        )

        update_columns = [
            column
            for column in columns
            if column not in {
                "login",
                "id",
            }
        ]

        update_clause = ", ".join(
            f'"{column}" = excluded."{column}"'
            for column in update_columns
        )

        if update_clause:

            sql = f"""
                INSERT INTO candidate_profiles (
                    {column_names}
                )
                VALUES (
                    {placeholders}
                )
                ON CONFLICT(login)
                DO UPDATE SET
                    {update_clause}
            """

        else:

            sql = f"""
                INSERT INTO candidate_profiles (
                    {column_names}
                )
                VALUES (
                    {placeholders}
                )
                ON CONFLICT(login)
                DO NOTHING
            """

        records = [
            tuple(row)
            for row in clean_df.itertuples(
                index=False,
                name=None,
            )
        ]

        conn.executemany(
            sql,
            records,
        )

        conn.commit()

    return len(records)


def get_max_candidate_github_id():
    """Return the highest GitHub user ID in the database."""

    init_database()

    with get_connection() as conn:

        result = conn.execute(
            """
            SELECT MAX(id)
            FROM candidate_profiles
            """
        ).fetchone()

    if result is None or result[0] is None:
        return 0

    return int(result[0])