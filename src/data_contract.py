"""
data_contract.py

Shared Data Contract between Stream A (Data Collection /
Preprocessing) and Stream B (Machine Learning).

Stream A produces candidate rows via the preprocessing pipeline
(``src.preprocessing.pre_processor``). Stream B consumes them for
model training and screening (``src.models.classifier`` / ``main``).

This contract is enforced at the pipeline boundary:
``process_df`` and ``run_pipeline`` validate their output against
``CandidateFeatureSet`` before handing data downstream, so a schema
drift (renamed column, negative count, invalid label) fails fast
with a clear error instead of silently corrupting the model.
"""

from datetime import datetime, timezone

import pandas as pd
from pydantic import BaseModel, Field, field_validator


# ---------------------------------------------------------------
# Data privacy (GDPR data minimization, Art. 5(1)(c))
#
# These columns contain personal data that the screening model
# never uses. They are stripped at every persistence boundary
# (raw CSV, processed CSV, SQLite) so PII is never stored at
# rest. The GitHub login is retained because it is required to
# identify, screen, and contact the candidate (and any profile
# URL can be derived from it on demand).
# ---------------------------------------------------------------
PII_COLUMNS: list[str] = [
    "name",
    "email",
    "location",
    "bio",
    "twitter_username",
    "company",
]


def drop_pii(df: pd.DataFrame) -> pd.DataFrame:
    """Remove PII columns that the recruitment model does not need.

    Returns a copy; columns that are absent are ignored, so the
    function is safe to call on raw API data, CSV data, or
    already-minimized DataFrames alike.
    """
    return df.drop(columns=PII_COLUMNS, errors="ignore")


class CandidateFeatureSet(BaseModel):
    """One processed GitHub candidate, as consumed by the ML stream."""

    # Identity
    login: str = Field(min_length=1)
    id: int = Field(ge=0)

    # Raw profile counts (missing values default to 0 upstream)
    public_repos: int = Field(default=0, ge=0)
    public_gists: int = Field(default=0, ge=0)
    followers: int = Field(default=0, ge=0)
    following: int = Field(default=0, ge=0)

    # Engineered features
    account_age_days: int = Field(
        default=0,
        ge=0,
        description="Days since the GitHub account was created.",
    )
    repo_to_follower_ratio: float = Field(default=0.0, ge=0.0)
    engagement_score: float = Field(default=0.0, ge=0.0)
    is_high_profile: int = 0

    # Machine Learning target:
    # -1 = unknown, 0 = reject, 1 = shortlisted
    target_label: int = -1

    @field_validator("is_high_profile")
    @classmethod
    def validate_high_profile(cls, value: int) -> int:
        if value not in (0, 1):
            raise ValueError("is_high_profile must be 0 or 1.")
        return value

    @field_validator("target_label")
    @classmethod
    def validate_label(cls, value: int) -> int:
        if value not in (-1, 0, 1):
            raise ValueError("target_label must be -1, 0 or 1.")
        return value

    @staticmethod
    def calculate_age_days(created_at: str) -> int:
        """Convert a GitHub account creation date into age in days.

        Supports both the GitHub API format (``2011-01-25T18:44:36Z``)
        and the CSV/pandas format (``2011-01-25 18:44:36+00:00``).
        """
        try:
            created_at = created_at.replace("Z", "+00:00")
            created_date = datetime.fromisoformat(created_at)
            today = datetime.now(timezone.utc)
            return max((today - created_date).days, 0)
        except ValueError:
            raise ValueError(
                "created_at must be a valid ISO-8601 date."
            )


def validate_candidate(data: dict) -> CandidateFeatureSet:
    """Validate a single candidate record against the contract."""
    return CandidateFeatureSet(**data)


def validate_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """Validate every row of a processed candidate DataFrame.

    Raises
    ------
    ValueError
        If any row violates the contract, with the offending
        login and reason.

    Returns
    -------
    pd.DataFrame
        The input DataFrame, unchanged, so the call can be chained.
    """
    contract_columns = [
        column
        for column in CandidateFeatureSet.model_fields
        if column in df.columns
    ]

    for record in df[contract_columns].to_dict(orient="records"):
        try:
            validate_candidate(record)
        except Exception as error:
            login = record.get("login", "<unknown>")
            raise ValueError(
                f"Candidate '{login}' violates the data "
                f"contract: {error}"
            ) from error

    return df