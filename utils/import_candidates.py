from pathlib import Path

from utils.database import import_candidate_profiles

PROJECT_ROOT = Path(__file__).resolve().parents[1]

CSV_PATH = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "candidates_processed.csv"
)

if __name__ == "__main__":
    import_candidate_profiles(CSV_PATH)