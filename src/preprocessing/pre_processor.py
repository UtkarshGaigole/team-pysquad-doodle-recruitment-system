"""
Data Preprocessing Pipeline for Doodle Recruitment.
Handles data cleaning and feature engineering.
"""

import os
import pandas as pd


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """Clean all columns in the GitHub candidate dataset."""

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
    # Remove duplicate GitHub users
    # -----------------------------
    if "login" in df.columns:
        df.drop_duplicates(subset="login", inplace=True)

    # -----------------------------
    # Remove rows without login or id
    # -----------------------------
    required_columns = [col for col in ["login", "id"] if col in df.columns]
    if required_columns:
        df.dropna(subset=required_columns, inplace=True)

    # -----------------------------
    # String columns
    # -----------------------------
    string_columns = [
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
            )

    # Lowercase selected fields
    for col in ["login", "twitter_username", "email"]:
        if col in df.columns:
            df[col] = df[col].str.lower()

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
    numeric_columns = [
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
            df[col] = pd.to_datetime(df[col], errors="coerce")

    # -----------------------------
    # Fill remaining missing values
    # -----------------------------
    df.fillna(0, inplace=True)

    df.reset_index(drop=True, inplace=True)

    return df


def engineer_features(df: pd.DataFrame) -> pd.DataFrame:
    """Creates engineered features for ML."""

    df = df.copy()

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


def run_pipeline(input_path: str, output_path: str):
    """Executes the preprocessing pipeline."""

    print(f"Loading raw data from {input_path}...")
    df = pd.read_csv(input_path)

    print("Cleaning data...")
    df_clean = clean_data(df)

    print("Engineering features...")
    df_final = engineer_features(df_clean)

    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    df_final.to_csv(output_path, index=False)

    print(f"Processed data saved to {output_path}")


if __name__ == "__main__":
    INPUT = "../../data/raw/candidates_raw.csv"
    OUTPUT = "../../data/processed/candidates_processed.csv"

    run_pipeline(INPUT, OUTPUT)