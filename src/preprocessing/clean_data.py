import pandas as pd


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """Clean all columns in the GitHub candidate dataset."""

    df = df.copy()

  
    # Standardize column names
   
    df.columns = (
        df.columns.str.strip()
                  .str.lower()
                  .str.replace(" ", "_")
    )

    # Remove duplicate GitHub users
   
    df.drop_duplicates(subset="login", inplace=True)

    # Remove rows without GitHub login or ID
   
    df.dropna(subset=["login", "id"], inplace=True)

   
    # String columns
   
    string_columns = [
        "login", "node_id", "avatar_url", "gravatar_id",
        "url", "html_url", "followers_url", "following_url",
        "gists_url", "starred_url", "subscriptions_url",
        "organizations_url", "repos_url", "events_url",
        "received_events_url", "type", "user_view_type",
        "name", "company", "blog", "location",
        "email", "bio", "twitter_username"
    ]

    for col in string_columns:
        if col in df.columns:
            df[col] = (
                df[col]
                .fillna("")
                .astype(str)
                .str.strip()
            )

    # Lowercase selected columns
    for col in ["login", "twitter_username", "email"]:
        if col in df.columns:
            df[col] = df[col].str.lower()


    # Boolean columns
    
    for col in ["hireable", "site_admin"]:
        if col in df.columns:
            df[col] = (
                df[col]
                .fillna(False)
                .astype(bool)
            )

    # Numeric columns
    
    numeric_columns = [
        "id",
        "public_repos",
        "public_gists",
        "followers",
        "following"
    ]

    for col in numeric_columns:
        if col in df.columns:
            df[col] = (
                pd.to_numeric(df[col], errors="coerce")
                .fillna(0)
                .astype(int)
            )


    # Date columns
    
    for col in ["created_at", "updated_at"]:
        if col in df.columns:
            df[col] = pd.to_datetime(df[col], errors="coerce")

    
    # Final cleanup
   
    df.reset_index(drop=True, inplace=True)

    return df