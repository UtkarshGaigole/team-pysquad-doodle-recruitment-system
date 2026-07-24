"""
data_contract.py

Shared Data Contract between Stream A (Data Collection)
and Stream B (Machine Learning).

Stream A:
- Collect GitHub data from the GitHub API.
- Convert each candidate into a CandidateFeatureSet object.

Stream B:
- Receive CandidateFeatureSet objects.
- Train and evaluate the Machine Learning model.

Both teams should use this file to ensure the same
data structure is used throughout the project.
"""

from datetime import datetime, timezone
from typing import List

from pydantic import BaseModel, Field, field_validator


class CandidateFeatureSet(BaseModel):
    """Represents one GitHub candidate."""

  
    # Required fields

    username: str

    account_age_days: int = Field(ge=0,
        description="Number of days since the GitHub account was created."
    )

    # Missing values automatically become 0

    public_repos_count: int = Field(default=0,ge=0)

    followers_count: int = Field(default=0,ge=0)

    total_stars_received: int = Field(default=0,ge=0)

    unique_languages_count: int = Field(default=0,ge=0)

  
    # Machine Learning Target:
    # -1 = Unknown
    #  0 = Reject
    #  1 = Shortlisted
   
    is_shortlisted: int = -1


    # Validate target label
    
    @field_validator("is_shortlisted")
    @classmethod
    def validate_label(cls, value):

        if value not in (-1, 0, 1):
            raise ValueError(
                "is_shortlisted must be -1, 0 or 1."
            )

        return value

   
    # Convert GitHub created_at timestamp
    # into account age (days)
    

    @staticmethod
    def calculate_age_days(created_at: str) -> int:
        """
        Convert a GitHub account creation date
        into account age in days.

        Supports:
        - GitHub API format:
        2011-01-25T18:44:36Z

        - CSV/Pandas format:
        2011-01-25 18:44:36+00:00
        """

        try:
            # Handle GitHub API timestamps ending with Z
            created_at = created_at.replace("Z", "+00:00")

            created_date = datetime.fromisoformat(created_at)

            today = datetime.now(timezone.utc)

            return (today - created_date).days

        except ValueError:
            raise ValueError(
                "created_at must be a valid ISO-8601 date."
            )




# Validate one candidate

def validate_candidate(data: dict) -> CandidateFeatureSet:
    """
    Validate one GitHub candidate.

    Edge Cases:
    1. Missing optional fields -> become 0 automatically.
    2. Zero repositories -> stars and languages become 0.
    """

   
    # Edge Case:
    # Candidate has zero repositories.
    # Force stars and languages to zero.

    if data.get("public_repos_count", 0) == 0:
        data["total_stars_received"] = 0
        data["unique_languages_count"] = 0

    return CandidateFeatureSet(**data)



# Validate multiple candidates

def validate_candidates(records: List[dict]) -> List[CandidateFeatureSet]:
    """
    Validate a list of GitHub candidates.
    """

    validated_candidates = []

    for record in records:
        validated_candidates.append(
            validate_candidate(record)
        )

    return validated_candidates


