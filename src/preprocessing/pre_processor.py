"""
Data Preprocessing Pipeline for Doodle Recruitment.

Handles data cleaning and feature engineering for the GitHub candidate
dataset. The pipeline is organized into modular, composable functions:

    1. ``clean_data``        -- normalizes columns, types, and missing values
    2. ``engineer_features`` -- derives ML-ready features and the target label
    3. ``run_pipeline``      -- orchestrates load -> clean -> engineer -> save
"""

import os

import pandas as pd

from src.data_contract import drop_pii, validate_dataframe


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """Clean all columns in the GitHub candidate dataset.

    Performs the following steps:
        - Standardizes column names (lowercase, snake_case, stripped).
        - Drops rows missing the required ``login`` or ``id`` fields.
        - Strips whitespace in string columns and fills missing or empty
          values with the placeholder ``"unknown"`` (empty strings would
          otherwise round-trip as NaN through CSV).
        - Lowercases ``login``, ``twitter_username``, and ``email``.
        - Drops duplicate GitHub users based on the lowercased ``login``
          (GitHub logins are case-insensitive).
        - Casts boolean columns (``hireable``, ``site_admin``) with a
          ``False`` default.
        - Coerces numeric columns to integers with a ``0`` default.
        - Parses ``created_at`` / ``updated_at`` into UTC datetimes;\n          unparseable or missing dates become the Unix epoch sentinel.
        - Fills any remaining missing values with ``0``.

    Args:
        df: Raw candidate DataFrame as loaded from CSV.

    Returns:
        A cleaned copy of the input DataFrame with a reset index. The
        input DataFrame is not modified.
    """
    df = df.copy()

    # -----------------------------
    # Standardize column names
    # -----------------------------
    df.columns = (
        df.columns.str.strip()
        .str.lower()
        .str.replace(" ", "_")
    )

    # -----------------------------
    # Remove rows without login or id
    # -----------------------------
    required_columns: list[str] = [
        col for col in ["login", "id"] if col in df.columns
    ]
    if required_columns:
        df.dropna(subset=required_columns, inplace=True)

    # -----------------------------
    # String columns
    # -----------------------------
    string_columns: list[str] = [
        "login",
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
        "name",
        "company",
        "blog",
        "location",
        "email",
        "bio",
        "twitter_username",
    ]

    for col in string_columns:
        if col in df.columns:
            df[col] = (
                df[col]
                .fillna("")
                .astype(str)
                .str.strip()
                # Empty strings round-trip as NaN through CSV, so use an
                # explicit placeholder to guarantee a null-free output file.
                .replace("", "unknown")
            )

    # Lowercase selected fields
    for col in ["login", "twitter_username", "email"]:
        if col in df.columns:
            df[col] = df[col].str.lower()

    # -----------------------------
    # Remove duplicate GitHub users
    # (after lowercasing — GitHub logins are case-insensitive)
    # -----------------------------
    if "login" in df.columns:
        df.drop_duplicates(subset="login", inplace=True, keep='last')

    # -----------------------------
    # Boolean columns
    # -----------------------------
    for col in ["hireable", "site_admin"]:
        if col in df.columns:
            df[col] = (
                df[col]
                .fillna(False)
                .astype(bool)
            )

    # -----------------------------
    # Numeric columns
    # -----------------------------
    numeric_columns: list[str] = [
        "id",
        "public_repos",
        "public_gists",
        "followers",
        "following",
    ]

    for col in numeric_columns:
        if col in df.columns:
            df[col] = (
                pd.to_numeric(df[col], errors="coerce")
                .fillna(0)
                .astype(int)
            )

    # -----------------------------
    # Date columns
    # -----------------------------
    for col in ["created_at", "updated_at"]:
        if col in df.columns:
            df[col] = pd.to_datetime(df[col], errors="coerce", utc=True)
            # Unparseable/missing dates become NaT; fill with the Unix
            # epoch sentinel to preserve the no-null guarantee. (fillna(0)
            # on a datetime column raises a TypeError.)
            df[col] = df[col].fillna(pd.Timestamp(0, tz="UTC"))

    # -----------------------------
    # Fill remaining missing values (non-datetime columns only)
    # -----------------------------
    non_datetime = df.columns[
        ~df.dtypes.astype(str).str.startswith("datetime")
    ]
    df[non_datetime] = df[non_datetime].fillna(0)

    df.reset_index(drop=True, inplace=True)

    return df


def engineer_features(df: pd.DataFrame) -> pd.DataFrame:
    """Create engineered features for ML.

    Adds the following columns:
        - ``account_age_days``: days since the GitHub account was
          created (0 for rows whose date was unparseable).
        - ``repo_to_follower_ratio``: ``public_repos`` divided by
          ``followers`` (zero follower counts are treated as 1 to avoid
          division by zero).
        - ``engagement_score``: weighted score,
          ``0.6 * public_repos + 0.4 * followers``.
        - ``is_high_profile``: 1 if ``followers`` > 50, else 0.
        - ``target_label``: simulated binary label; 1 if
          ``engagement_score`` > 20 or the user is hireable, else 0.

    Also encodes existing columns as integers:
        - ``hireable`` / ``site_admin``: bool -> 0/1.
        - ``type``: "User" -> 0, "Organization" -> 1 (unknown -> 0).

    Args:
        df: Cleaned candidate DataFrame (output of :func:`clean_data`).
            Must contain ``public_repos``, ``followers``, and
            ``hireable`` columns.

    Returns:
        A copy of the input DataFrame with engineered feature columns
        appended. The input DataFrame is not modified.
    """
    df = df.copy()

    # -----------------------------
    # Account Age (days)
    # -----------------------------
    # Older accounts carry a longer public track record. Rows whose
    # created_at was unparseable were filled with the Unix epoch
    # sentinel in clean_data; a real age for those would be a fake
    # ~20,000 days, so they are set to 0 instead.
    if "created_at" in df.columns:
        age = (
            pd.Timestamp.now(tz="UTC") - df["created_at"]
        ).dt.days

        epoch_sentinel = df["created_at"] == pd.Timestamp(0, tz="UTC")

        df["account_age_days"] = (
            age.where(~epoch_sentinel, 0)
            .clip(lower=0)
            .astype(int)
        )

    # -----------------------------
    # Repository-to-Follower Ratio
    # -----------------------------
    df["repo_to_follower_ratio"] = (
        df["public_repos"]
        / df["followers"].replace(0, 1)
    )

    # -----------------------------
    # Engagement Score
    # -----------------------------
    df["engagement_score"] = (
        df["public_repos"] * 0.6
        + df["followers"] * 0.4
    )

    # -----------------------------
    # High Profile User
    # -----------------------------
    df["is_high_profile"] = (
        df["followers"] > 50
    ).astype(int)

    # -----------------------------
    # Encode hireable
    # -----------------------------
    if "hireable" in df.columns:
        df["hireable"] = df["hireable"].astype(int)

    # -----------------------------
    # Encode site_admin
    # -----------------------------
    if "site_admin" in df.columns:
        df["site_admin"] = df["site_admin"].astype(int)

    # -----------------------------
    # Encode account type
    # -----------------------------
    if "type" in df.columns:
        df["type"] = (
            df["type"]
            .map({
                "User": 0,
                "Organization": 1,
            })
            .fillna(0)
            .astype(int)
        )

    # -----------------------------
    # Simulated Target Label
    # -----------------------------
    df["target_label"] = (
        (df["engagement_score"] > 20)
        | (df["hireable"] == 1)
    ).astype(int)

    return df


def process_df(df: pd.DataFrame) -> pd.DataFrame:
    """Run cleaning + feature engineering fully in memory.

    Convenience wrapper for single-user / on-demand flows (e.g. a
    DataFrame returned by ``DataCollector.collect(usernames="octocat")``)
    where nothing should be read from or written to disk. Works for
    DataFrames of any size, including a single row.

    Args:
        df: Raw candidate DataFrame (CSV- or API-shaped).

    Returns:
        The processed DataFrame with engineered features and
        ``target_label``.
    """
    return validate_dataframe(
        engineer_features(drop_pii(clean_data(df)))
    )


def run_pipeline(input_path: str, output_path: str) -> None:
    """Execute the full preprocessing pipeline.

    Loads the raw candidate CSV, cleans it, engineers features, and
    writes the processed dataset to ``output_path``. Parent directories
    of ``output_path`` are created if they do not exist.

    Args:
        input_path: Path to the raw candidates CSV file.
        output_path: Destination path for the processed CSV file.

    Returns:
        None. The processed DataFrame is written to disk as a side
        effect.
    """
    print(f"Loading raw data from {input_path}...")
    df: pd.DataFrame = pd.read_csv(input_path)

    print("Cleaning data...")
    df_clean: pd.DataFrame = clean_data(df)

    print("Removing PII columns (data minimization)...")
    df_clean = drop_pii(df_clean)

    print("Engineering features...")
    df_final: pd.DataFrame = engineer_features(df_clean)

    print("Validating against the data contract...")
    validate_dataframe(df_final)

    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    df_final.to_csv(output_path, index=False)

    print(f"Processed data saved to {output_path}")


if __name__ == "__main__":
    INPUT: str = "data/raw/candidates_raw.csv"
    OUTPUT: str = "data/processed/candidates_processed.csv"

    run_pipeline(INPUT, OUTPUT)