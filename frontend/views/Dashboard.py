import sys
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parents[2]

if str(ROOT) not in sys.path:
    sys.path.append(str(ROOT))

from src.data_collection.data_collectory import DataCollector
from src.data_collection.sources.github_source import GitHubSource
from src.preprocessing.pre_processor import process_df

from utils.database import (
    get_all_applications,
    get_all_candidate_profiles,
    get_max_candidate_github_id,
    get_pending_challenges,
    upsert_candidate_profiles,
)


st.set_page_config(
    page_title="Recruitment Dashboard",
    page_icon="🏠",
    layout="wide",
)

st.title("🏠 Recruitment Dashboard")

st.write(
    "Monitor candidate profiles, applications, ML screening "
    "and recruitment decisions."
)

st.divider()


# Load database data

try:
    candidates_df = get_all_candidate_profiles()
    applications_df = get_all_applications()
    pending_df = get_pending_challenges()

except Exception as e:
    st.error(f"Could not load dashboard data: {e}")
    st.stop()


# Recruitment overview

st.subheader("Recruitment Overview")

total_candidates = len(candidates_df)
total_applications = len(applications_df)
pending_coding = len(pending_df)

shortlisted = 0
hired = 0
rejected = 0

if not applications_df.empty:

    if "screening_status" in applications_df.columns:
        shortlisted = int(
            (
                applications_df["screening_status"]
                == "SHORTLISTED"
            ).sum()
        )

    if "final_status" in applications_df.columns:
        hired = int(
            (
                applications_df["final_status"]
                == "HIRE"
            ).sum()
        )

        final_rejected = int(
            (
                applications_df["final_status"]
                == "REJECT"
            ).sum()
        )

    else:
        final_rejected = 0

    if "screening_status" in applications_df.columns:
        screening_rejected = int(
            (
                applications_df["screening_status"]
                == "REJECTED"
            ).sum()
        )
    else:
        screening_rejected = 0

    rejected = screening_rejected + final_rejected


row1_col1, row1_col2, row1_col3 = st.columns(3)

with row1_col1:
    st.metric(
        "Candidate Profiles",
        f"{total_candidates:,}",
    )

with row1_col2:
    st.metric(
        "Applications",
        f"{total_applications:,}",
    )

with row1_col3:
    st.metric(
        "Shortlisted",
        f"{shortlisted:,}",
    )


row2_col1, row2_col2, row2_col3 = st.columns(3)

with row2_col1:
    st.metric(
        "Pending Coding",
        f"{pending_coding:,}",
    )

with row2_col2:
    st.metric(
        "Hired",
        f"{hired:,}",
    )

with row2_col3:
    st.metric(
        "Rejected",
        f"{rejected:,}",
    )


st.divider()


# Candidate collection

st.subheader("🧑‍💼 Candidate Data Collection")

st.write(
    "Collect additional GitHub candidate profiles, preprocess "
    "them and add them directly to the recruitment database."
)


try:
    max_github_id = get_max_candidate_github_id()

except Exception as e:
    st.error(
        f"Could not determine the latest GitHub user ID: {e}"
    )
    max_github_id = 0


collection_col, database_col = st.columns(
    [3, 1]
)

with collection_col:

    num_candidates = st.number_input(
        "Number of candidates to collect",
        min_value=1,
        max_value=100,
        value=10,
        step=1,
    )

with database_col:

    st.metric(
        "Current Database",
        f"{total_candidates:,}",
    )


st.caption(
    f"Next collection will continue after GitHub user ID "
    f"{max_github_id:,}."
)


collect_button = st.button(
    "🚀 Collect New Candidates",
    use_container_width=True,
)


if collect_button:

    try:

        st.info(
            f"Starting collection after GitHub user ID "
            f"{max_github_id:,}."
        )

        source = GitHubSource(
            total_users=int(num_candidates),
            per_page=min(
                int(num_candidates),
                100,
            ),
            since=max_github_id,
        )

        collector = DataCollector(source)

        with st.spinner(
            "Collecting candidate profiles from GitHub..."
        ):

            raw_df = collector.collect()


        if raw_df is None or raw_df.empty:

            st.warning(
                "No candidate profiles were collected."
            )

        else:

            st.success(
                f"Collected {len(raw_df):,} candidate "
                f"profile(s) from GitHub."
            )


            with st.spinner(
                "Cleaning and preprocessing candidate profiles..."
            ):

                processed_df = process_df(raw_df)


            if processed_df is None or processed_df.empty:

                st.warning(
                    "Candidate profiles were collected, but "
                    "no valid profiles remained after preprocessing."
                )

            else:

                st.success(
                    f"Preprocessed {len(processed_df):,} "
                    f"candidate profile(s)."
                )


                with st.expander(
                    "Preview Processed Candidates"
                ):

                    preview_columns = [
                        "login",
                        "id",
                        "public_repos",
                        "public_gists",
                        "followers",
                        "following",
                        "repo_to_follower_ratio",
                        "engagement_score",
                        "is_high_profile",
                        "target_label",
                    ]

                    available_columns = [
                        column
                        for column in preview_columns
                        if column in processed_df.columns
                    ]

                    st.dataframe(
                        processed_df[
                            available_columns
                        ],
                        use_container_width=True,
                        hide_index=True,
                    )


                with st.spinner(
                    "Saving candidates to recruitment database..."
                ):

                    affected = upsert_candidate_profiles(
                        processed_df
                    )


                st.success(
                    f"Successfully added or updated "
                    f"{affected:,} candidate profile(s)."
                )


                updated_candidates = (
                    get_all_candidate_profiles()
                )

                updated_max_id = (
                    get_max_candidate_github_id()
                )


                col1, col2, col3 = st.columns(3)

                with col1:

                    st.metric(
                        "Before",
                        f"{total_candidates:,}",
                    )

                with col2:

                    st.metric(
                        "After",
                        f"{len(updated_candidates):,}",
                    )

                with col3:

                    difference = (
                        len(updated_candidates)
                        - total_candidates
                    )

                    st.metric(
                        "New Profiles",
                        f"{difference:,}",
                    )


                st.info(
                    f"Next collection will start after "
                    f"GitHub user ID {updated_max_id:,}."
                )


                if st.button(
                    "🔄 Refresh Dashboard",
                    use_container_width=True,
                ):

                    st.rerun()


    except Exception as e:

        st.error(
            f"Candidate collection failed: {e}"
        )