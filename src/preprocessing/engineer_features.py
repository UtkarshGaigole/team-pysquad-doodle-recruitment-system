import pandas as pd
import os
def engineer_features(df: pd.DataFrame) -> pd.DataFrame:
    """Creates composite features for the ML model."""
    df = df.copy()
    
    # 1. Composite Feature:
    # Repository to Follower Ratio
    # Prevent division by zero
    df["repo_to_follower_ratio"] = (
        df["public_repos"] /
        df["followers"].replace(0, 1)
    )

    # 2. Composite Feature:
    # Engagement Score
    # Gives importance to both repositories and followers
    df["engagement_score"] = (
        df["public_repos"] * 0.6 +
        df["followers"] * 0.4
    )

    # 3. Encode hireable
    # True -> 1
    # False -> 0
    if "hireable" in df.columns:
        df["hireable"] = df["hireable"].astype(int)

    # 4. Encode site_admin
    if "site_admin" in df.columns:
        df["site_admin"] = df["site_admin"].astype(int)

    # 5. Encode user type
    # User -> 0
    # Organization -> 1
    if "type" in df.columns:
        df["type"] = (
            df["type"]
            .map({
                "User": 0,
                "Organization": 1
            })
            .fillna(0)
            .astype(int)
        )

    return df