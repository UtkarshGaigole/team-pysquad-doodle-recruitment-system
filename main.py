"""
Main Entry Point for Doodle Recruitment System.

Provides a CLI for evaluating a single GitHub candidate.

Usage:
    python main.py torvalds
"""

import argparse
import sys

import joblib

from src.data_collection.data_collectory import DataCollector
from src.data_collection.sources.github_source import GitHubSource
from src.preprocessing.pre_processor import process_df

MODEL_PATH = "models/rf_model.pkl"


def predict_candidate(username: str) -> dict:
    """
    Run the end-to-end inference pipeline for a single GitHub user.

    Returns
    -------
    dict
        {
            "username": str,
            "prediction": int,
            "recommendation": str,
            "confidence": float | None
        }
    """

    # -----------------------------
    # Fetch candidate data
    # -----------------------------
    source = GitHubSource()
    collector = DataCollector(source)

    raw_df = collector.collect(username)

    if raw_df.empty:
        raise ValueError(f"Could not retrieve GitHub user '{username}'.")

    # -----------------------------
    # Preprocess
    # -----------------------------
    processed_df = process_df(raw_df)

    # -----------------------------
    # Prepare features
    # (Must exactly match classifier.py)
    # -----------------------------
    features = processed_df.select_dtypes(include=["number"])

    features = features.drop(
        columns=[
            "target_label",
            "hireable",
            "engagement_score",
            "id",
        ],
        errors="ignore",
    )

    if features.empty:
        raise ValueError("No valid features available for prediction.")

    # -----------------------------
    # Load trained model
    # -----------------------------
    try:
        model = joblib.load(MODEL_PATH)
    except FileNotFoundError as exc:
        raise FileNotFoundError(
            f"Model not found at '{MODEL_PATH}'. "
            "Train the model first."
        ) from exc

    # -----------------------------
    # Prediction
    # -----------------------------
    prediction = int(model.predict(features)[0])

    confidence = None
    if hasattr(model, "predict_proba"):
        confidence = float(model.predict_proba(features)[0].max())

    recommendation = "HIRE" if prediction == 1 else "REJECT"

    return {
        "username": username,
        "prediction": prediction,
        "recommendation": recommendation,
        "confidence": confidence,
    }


def evaluate_candidate(username: str) -> None:
    """
    Execute the pipeline and print the prediction.
    """

    print(f"\n[*] Fetching data for GitHub user: {username}")
    print("[*] Running preprocessing pipeline...")
    print("[*] Loading trained model...")

    result = predict_candidate(username)

    print("\n" + "=" * 45)
    print(" GitHub Candidate Evaluation")
    print("=" * 45)

    print(f"Candidate      : {result['username']}")
    print(f"Recommendation : {result['recommendation']}")

    if result["confidence"] is not None:
        print(f"Confidence     : {result['confidence']:.2%}")

    print("=" * 45 + "\n")


def main() -> None:
    """CLI entry point."""

    parser = argparse.ArgumentParser(
        description="Evaluate a GitHub candidate using the trained recruitment model."
    )

    parser.add_argument(
        "username",
        type=str,
        help="GitHub username to evaluate",
    )

    args = parser.parse_args()

    try:
        evaluate_candidate(args.username)
    except Exception as exc:
        print(f"\n[!] {exc}")
        sys.exit(1)


if __name__ == "__main__":
    main()