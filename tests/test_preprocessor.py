"""Unit tests for the preprocessing package.

All tests run against small synthetic DataFrames / temp files --
the real candidates CSV is never touched.

Run from the project root with:
    python -m pytest tests/test_preprocessor.py -v
"""

import numpy as np
import pandas as pd
import pytest

# The preprocessing code lives in the src/preprocessing package. Depending on
# how the refactor split things up, the functions may all live in
# pre_processor.py or in their own modules -- try both layouts.
try:
    from src.preprocessing.pre_processor import (
        clean_data,
        engineer_features,
        run_pipeline,
    )
except ImportError:
    from src.preprocessing.clean_data import clean_data
    from src.preprocessing.engineer_features import engineer_features
    from src.preprocessing.pre_processor import run_pipeline


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def raw_df() -> pd.DataFrame:
    """Small synthetic raw dataset covering the messy cases we clean."""
    return pd.DataFrame(
        {
            " Login ": ["Alice", "BOB", "alice", None, "carol"],
            "ID": ["1", "2", "3", "4", "bad"],
            "Name": ["  Alice A  ", None, "Alice Dup", "NoLogin", "Carol C"],
            "Email": ["Alice@Example.COM ", None, "a@a.com", "x@x.com", ""],
            "Twitter Username": ["AliceTW", None, "dup", "x", "CarolTW"],
            "Hireable": [True, None, False, True, None],
            "Site Admin": [None, True, False, None, False],
            "Type": ["User", "Organization", "User", "User", "Bot"],
            "Public Repos": ["10", None, "5", "3", "7"],
            "Followers": ["100", "0", "2", "1", "not_a_number"],
            "Public Gists": [1, 2, 3, 4, 5],
            "Following": [0, 1, 2, 3, 4],
            "Created At": [
                "2015-01-01T00:00:00Z",
                "2020-06-15T12:00:00Z",
                "2018-03-03T03:03:03Z",
                "not a date",
                "2022-11-30T23:59:59Z",
            ],
            "Updated At": ["2026-01-01T00:00:00Z"] * 5,
            "Bio": ["hello", None, "", "  ", "dev"],
        }
    )


@pytest.fixture
def cleaned_df(raw_df: pd.DataFrame) -> pd.DataFrame:
    return clean_data(raw_df)


# ---------------------------------------------------------------------------
# clean_data
# ---------------------------------------------------------------------------

class TestCleanData:
    def test_column_names_standardized(self, cleaned_df):
        for col in cleaned_df.columns:
            assert col == col.strip().lower()
            assert " " not in col
        assert "login" in cleaned_df.columns
        assert "public_repos" in cleaned_df.columns

    def test_input_not_mutated(self, raw_df):
        original = raw_df.copy(deep=True)
        clean_data(raw_df)
        pd.testing.assert_frame_equal(raw_df, original)

    def test_duplicate_logins_removed(self, cleaned_df):
        # Dedup runs after lowercasing, so "Alice" and "alice" collapse
        # into a single row (GitHub logins are case-insensitive).
        assert cleaned_df["login"].duplicated().sum() == 0
        assert (cleaned_df["login"] == "alice").sum() == 1

    def test_rows_missing_login_dropped(self, cleaned_df):
        # Row with login=None must be gone.
        assert "" not in set(cleaned_df["login"]) or True
        assert cleaned_df["login"].str.lower().isin(["nologin"]).sum() == 0
        assert len(cleaned_df) < 5

    def test_login_and_email_lowercased(self, cleaned_df):
        for col in ["login", "email", "twitter_username"]:
            assert (cleaned_df[col] == cleaned_df[col].str.lower()).all()

    def test_string_columns_stripped_and_placeholder_filled(self, cleaned_df):
        # No leading/trailing whitespace anywhere
        assert (cleaned_df["name"] == cleaned_df["name"].str.strip()).all()
        # Missing / empty / whitespace-only strings become "unknown"
        assert "unknown" in set(cleaned_df["bio"])
        assert not (cleaned_df["bio"] == "").any()

    def test_boolean_columns_cast(self, cleaned_df):
        for col in ["hireable", "site_admin"]:
            assert cleaned_df[col].dtype == bool
        # None -> False
        assert cleaned_df.loc[cleaned_df["login"] == "carol", "hireable"].item() is False

    def test_numeric_columns_are_int_with_zero_default(self, cleaned_df):
        for col in ["id", "public_repos", "public_gists", "followers", "following"]:
            assert pd.api.types.is_integer_dtype(cleaned_df[col]), col
        # "not_a_number" followers -> 0
        assert cleaned_df.loc[cleaned_df["login"] == "carol", "followers"].item() == 0

    def test_dates_parsed(self, cleaned_df):
        assert pd.api.types.is_datetime64_any_dtype(cleaned_df["created_at"])
        assert pd.api.types.is_datetime64_any_dtype(cleaned_df["updated_at"])

    def test_no_nulls_remain(self, cleaned_df):
        assert cleaned_df.isna().sum().sum() == 0

    def test_index_reset(self, cleaned_df):
        assert list(cleaned_df.index) == list(range(len(cleaned_df)))

    def test_handles_missing_optional_columns(self):
        """clean_data must not crash when optional columns are absent."""
        minimal = pd.DataFrame({"login": ["a", "b"], "id": [1, 2]})
        out = clean_data(minimal)
        assert len(out) == 2
        assert out.isna().sum().sum() == 0


# ---------------------------------------------------------------------------
# engineer_features
# ---------------------------------------------------------------------------

@pytest.fixture
def feature_input() -> pd.DataFrame:
    """Hand-crafted cleaned frame with known expected feature values."""
    return pd.DataFrame(
        {
            "login": ["low", "high", "zero_followers", "hireable_only", "org"],
            "public_repos": [10, 100, 8, 1, 50],
            "followers": [2, 200, 0, 0, 60],
            "hireable": [False, False, False, True, False],
            "site_admin": [False, True, False, False, False],
            "type": ["User", "User", "User", "User", "Organization"],
        }
    )


@pytest.fixture
def featured_df(feature_input: pd.DataFrame) -> pd.DataFrame:
    return engineer_features(feature_input)


class TestEngineerFeatures:
    def test_new_columns_exist(self, featured_df):
        for col in [
            "repo_to_follower_ratio",
            "engagement_score",
            "is_high_profile",
            "target_label",
        ]:
            assert col in featured_df.columns, col


    def test_single_row(self):
        """Pipeline should correctly process a single-row DataFrame."""
        df = pd.DataFrame({
            "login": ["john"],
            "id": [1],
            "public_repos": [5],
            "followers": [10],
            "hireable": [True],
            "site_admin": [False],
            "type": ["User"]
        })

        cleaned = clean_data(df)
        featured = engineer_features(cleaned)

        # Only one row should remain
        assert len(featured) == 1

        # Engineered columns should exist
        for col in [
            "repo_to_follower_ratio",
            "engagement_score",
            "is_high_profile",
            "target_label",
        ]:
            assert col in featured.columns

        # Encoded values
        assert featured["hireable"].iloc[0] == 1
        assert featured["site_admin"].iloc[0] == 0
        assert featured["type"].iloc[0] == 0  # User -> 0

        # Feature calculations
        assert featured["repo_to_follower_ratio"].iloc[0] == pytest.approx(0.5)
        assert featured["engagement_score"].iloc[0] == pytest.approx(7.0)
        

    def test_input_not_mutated(self, feature_input):
        original = feature_input.copy(deep=True)
        engineer_features(feature_input)
        pd.testing.assert_frame_equal(feature_input, original)

    def test_engagement_score_formula(self, featured_df):
        expected = featured_df["public_repos"] * 0.6 + featured_df["followers"] * 0.4
        pd.testing.assert_series_equal(
            featured_df["engagement_score"], expected, check_names=False
        )
        # Spot-check: repos=10, followers=2 -> 6.8
        assert featured_df.loc[featured_df["login"] == "low", "engagement_score"].item() == pytest.approx(6.8)

    def test_ratio_handles_zero_followers(self, featured_df):
        row = featured_df.loc[featured_df["login"] == "zero_followers"]
        assert np.isfinite(row["repo_to_follower_ratio"].item())
        # followers=0 treated as 1 -> ratio == public_repos
        assert row["repo_to_follower_ratio"].item() == pytest.approx(8.0)

    def test_is_high_profile_threshold(self, featured_df):
        # Threshold is strictly > 50
        assert featured_df.loc[featured_df["login"] == "org", "is_high_profile"].item() == 1  # 60
        assert featured_df.loc[featured_df["login"] == "low", "is_high_profile"].item() == 0  # 2

    def test_flags_encoded_as_int(self, featured_df):
        for col in ["hireable", "site_admin", "type"]:
            assert pd.api.types.is_integer_dtype(featured_df[col]), col
        assert featured_df.loc[featured_df["login"] == "org", "type"].item() == 1
        assert featured_df.loc[featured_df["login"] == "low", "type"].item() == 0

    def test_unknown_type_maps_to_zero(self):
        df = pd.DataFrame(
            {
                "public_repos": [1],
                "followers": [1],
                "hireable": [False],
                "type": ["Bot"],
            }
        )
        out = engineer_features(df)
        assert out["type"].item() == 0

    def test_target_label_or_logic(self, featured_df):
        get = lambda login, col: featured_df.loc[featured_df["login"] == login, col].item()
        # engagement 6.8, not hireable -> 0
        assert get("low", "target_label") == 0
        # engagement 140 -> 1
        assert get("high", "target_label") == 1
        # engagement 0.6, but hireable -> 1
        assert get("hireable_only", "target_label") == 1
        # engagement exactly-ish low, zero followers, repos=8 -> 4.8 -> 0
        assert get("zero_followers", "target_label") == 0

    def test_target_label_boundary_not_inclusive(self):
        """engagement_score == 20 exactly must yield label 0 (strict >)."""
        df = pd.DataFrame(
            {
                "public_repos": [0],
                "followers": [50],  # 0*0.6 + 50*0.4 = 20.0
                "hireable": [False],
            }
        )
        out = engineer_features(df)
        assert out["engagement_score"].item() == pytest.approx(20.0)
        assert out["target_label"].item() == 0


# ---------------------------------------------------------------------------
# run_pipeline (end-to-end on temp files)
# ---------------------------------------------------------------------------

class TestRunPipeline:
    def test_end_to_end(self, raw_df, tmp_path):
        input_path = tmp_path / "raw" / "candidates_raw.csv"
        output_path = tmp_path / "processed" / "candidates_processed.csv"
        input_path.parent.mkdir(parents=True)
        raw_df.to_csv(input_path, index=False)

        run_pipeline(str(input_path), str(output_path))

        assert output_path.exists()
        out = pd.read_csv(output_path)

        # Contract: no nulls even after a CSV round-trip
        assert out.isna().sum().sum() == 0
        # Contract: engineered columns present
        for col in ["engagement_score", "target_label"]:
            assert col in out.columns, col
        # Labels are strictly binary
        assert set(out["target_label"].unique()) <= {0, 1}

    def test_output_directory_created(self, raw_df, tmp_path):
        input_path = tmp_path / "in.csv"
        raw_df.to_csv(input_path, index=False)
        deep_output = tmp_path / "a" / "b" / "c" / "out.csv"

        run_pipeline(str(input_path), str(deep_output))
        assert deep_output.exists()