"""
Main Entry Point for Doodle Recruitment System.

Provides CLI evaluation and reusable ML screening functionality
for the Streamlit frontend.

Candidate features are loaded from SQLite.
"""

import argparse
import sys
from pathlib import Path

import joblib
import pandas as pd

from utils.database import get_candidate_profile


PROJECT_ROOT = Path(__file__).resolve().parent
MODEL_PATH = PROJECT_ROOT / "models" / "rf_model.pkl"


def load_model():
    """Load the trained Random Forest model."""

    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"Model not found at: {MODEL_PATH}"
        )

    return joblib.load(MODEL_PATH)


def get_candidate(username: str):
    """Retrieve a candidate profile from SQLite."""

    username = username.strip().lower()

    candidate_df = get_candidate_profile(username)

    if candidate_df.empty:
        raise ValueError(
            f"Candidate '{username}' not found in database."
        )

    return candidate_df


def prepare_features(candidate_df: pd.DataFrame):
    """Prepare model features using the same logic as training."""

    X = candidate_df.select_dtypes(include=["number"]).copy()

    X = X.drop(
        columns=[
            "target_label",
            "hireable",
            "engagement_score",
            "id",
        ],
        errors="ignore",
    )

    if X.empty:
        raise ValueError(
            "No valid model features found for this candidate."
        )

    return X


def predict_candidate(username: str) -> dict:
    """Run initial ML screening for a candidate."""

    username = username.strip().lower()

    candidate_df = get_candidate(username)

    X = prepare_features(candidate_df)

    model = load_model()

    if hasattr(model, "feature_names_in_"):
        expected_features = list(model.feature_names_in_)

        missing = [
            feature
            for feature in expected_features
            if feature not in X.columns
        ]

        if missing:
            raise ValueError(
                f"Missing model features: {missing}"
            )

        X = X[expected_features]

    prediction = int(model.predict(X)[0])

    hire_probability = None

    if hasattr(model, "predict_proba"):
        probabilities = model.predict_proba(X)[0]

        classes = list(model.classes_)

        if 1 in classes:
            hire_index = classes.index(1)
            hire_probability = float(
                probabilities[hire_index]
            )

    screening_status = (
        "SHORTLISTED"
        if prediction == 1
        else "REJECTED"
    )

    return {
        "username": username,
        "prediction": prediction,
        "probability": hire_probability,
        "screening_status": screening_status,
        "candidate": candidate_df.iloc[0].to_dict(),
    }


def evaluate_coding_score(score: int) -> str:
    """Convert coding challenge score into final hiring decision."""

    if not 0 <= score <= 10:
        raise ValueError(
            "Coding score must be between 0 and 10."
        )

    if score >= 8:
        return "HIRE"

    if score >= 5:
        return "REVIEW"

    return "REJECT"


def evaluate_candidate(username: str):
    """CLI wrapper for initial ML screening."""

    print("\nDoodle Recruitment System\n")

    print(f"Searching candidate: {username}")

    result = predict_candidate(username)

    print("\nInitial Screening")
    print(f"Candidate        : {result['username']}")
    print(f"Screening Status : {result['screening_status']}")

    if result["probability"] is not None:
        print(
            f"Hire Probability : "
            f"{result['probability']:.2%}"
        )

    print()

    return result


def main():
    parser = argparse.ArgumentParser(
        description="Run initial ML screening for a candidate."
    )

    parser.add_argument(
        "username",
        type=str,
        help="Candidate GitHub username",
    )

    args = parser.parse_args()

    try:
        evaluate_candidate(args.username)

    except Exception as e:
        print(f"\nERROR: {e}")
        sys.exit(1)
        

def evaluate_final_candidate(
    ml_probability: float,
    coding_score: int,
):
    """Combine ML screening and coding challenge performance."""

    ml_score = ml_probability * 100
    coding_percentage = coding_score * 10

    final_score = (
        ml_score * 0.40
        + coding_percentage * 0.60
    )

    if coding_score < 4:
        final_status = "REJECT"

    elif final_score >= 80:
        final_status = "HIRE"

    elif final_score >= 60:
        final_status = "REVIEW"

    else:
        final_status = "REJECT"

    return final_status, final_score


if __name__ == "__main__":
    main()