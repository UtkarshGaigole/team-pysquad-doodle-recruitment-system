"""
Main Entry Point for Doodle Recruitment System.

Provides CLI evaluation and reusable prediction functionality
for the Streamlit frontend.

Candidate features are loaded from the SQLite database.

Usage:
    python main.py mojombo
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


def get_candidate(username: str) -> pd.DataFrame:
    """Retrieve a candidate profile from SQLite."""

    username = username.strip()

    if not username:
        raise ValueError("Username cannot be empty.")

    candidate_df = get_candidate_profile(username)

    if candidate_df.empty:
        raise ValueError(
            f"Candidate '{username}' not found in database."
        )

    return candidate_df


def prepare_features(candidate_df: pd.DataFrame) -> pd.DataFrame:
    """Prepare candidate features for the trained model."""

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
            "No valid model features were found for this candidate."
        )

    return X


def predict_candidate(username: str) -> dict:
    """Run the ML prediction for a candidate stored in SQLite."""

    candidate_df = get_candidate(username)

    X = prepare_features(candidate_df)

    model = load_model()

    if hasattr(model, "feature_names_in_"):
        expected_features = list(model.feature_names_in_)

        missing_features = [
            feature
            for feature in expected_features
            if feature not in X.columns
        ]

        if missing_features:
            raise ValueError(
                "Missing model features: "
                + ", ".join(missing_features)
            )

        X = X[expected_features]

    prediction = int(model.predict(X)[0])

    confidence = None

    if hasattr(model, "predict_proba"):
        probabilities = model.predict_proba(X)[0]
        confidence = float(max(probabilities))

    recommendation = "HIRE" if prediction == 1 else "REJECT"

    candidate = candidate_df.iloc[0]

    return {
        "username": str(candidate["login"]),
        "prediction": prediction,
        "recommendation": recommendation,
        "confidence": confidence,
        "candidate": candidate.to_dict(),
    }


def evaluate_candidate(username: str) -> dict:
    """Display the candidate prediction in the CLI."""

    print("\nDoodle Recruitment System\n")
    print(f"Searching candidate: {username}")

    result = predict_candidate(username)

    print("\nResult")
    print(f"Candidate      : {result['username']}")
    print(f"Recommendation : {result['recommendation']}")

    if result["confidence"] is not None:
        print(f"Confidence     : {result['confidence']:.2%}")

    print()

    return result


def main():
    """Run the command-line interface."""

    parser = argparse.ArgumentParser(
        description="Evaluate a candidate."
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


if __name__ == "__main__":
    main()