import sys
from pathlib import Path

import streamlit as st


ROOT = Path(__file__).resolve().parents[2]

if str(ROOT) not in sys.path:
    sys.path.append(str(ROOT))

from utils.database import get_all_candidate_profiles


st.set_page_config(
    page_title="All Candidates | HushHush Recruiter",
    page_icon="👥",
    layout="wide",
)

st.title("👥 All Candidates")

st.write(
    "Browse candidate profiles available in the recruitment database."
)

st.divider()

try:
    df = get_all_candidate_profiles()

except Exception as e:
    st.error(f"Could not load candidates: {e}")
    st.stop()


if df.empty:
    st.info("No candidate profiles are available.")
    st.stop()


total_candidates = len(df)
high_profile = int(df["is_high_profile"].sum())
avg_followers = df["followers"].mean()
avg_repos = df["public_repos"].mean()


col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "Total Candidates",
        f"{total_candidates:,}",
    )

with col2:
    st.metric(
        "High Profile",
        f"{high_profile:,}",
    )

with col3:
    st.metric(
        "Avg Followers",
        f"{avg_followers:,.0f}",
    )

with col4:
    st.metric(
        "Avg Repositories",
        f"{avg_repos:.1f}",
    )


st.divider()

st.subheader("Search Candidates")

col1, col2 = st.columns(2)

with col1:
    search = st.text_input(
        "Search Username",
        placeholder="e.g. mojombo",
    )

with col2:
    profile_filter = st.selectbox(
        "Profile Type",
        [
            "All",
            "High Profile",
            "Standard",
        ],
    )


filtered_df = df.copy()


if search:
    filtered_df = filtered_df[
        filtered_df["login"]
        .astype(str)
        .str.contains(
            search,
            case=False,
            na=False,
        )
    ]


if profile_filter == "High Profile":
    filtered_df = filtered_df[
        filtered_df["is_high_profile"] == 1
    ]

elif profile_filter == "Standard":
    filtered_df = filtered_df[
        filtered_df["is_high_profile"] == 0
    ]


st.divider()

st.subheader("Candidate Database")


display_columns = [
    "login",
    "name",
    "location",
    "public_repos",
    "public_gists",
    "followers",
    "following",
    "is_high_profile",
]


available_columns = [
    column
    for column in display_columns
    if column in filtered_df.columns
]


display_df = filtered_df[
    available_columns
].copy()


display_df = display_df.rename(
    columns={
        "login": "Username",
        "name": "Name",
        "location": "Location",
        "public_repos": "Repositories",
        "public_gists": "Gists",
        "followers": "Followers",
        "following": "Following",
        "is_high_profile": "High Profile",
    }
)


if "High Profile" in display_df.columns:
    display_df["High Profile"] = display_df[
        "High Profile"
    ].map(
        {
            1: "Yes",
            0: "No",
        }
    )


st.dataframe(
    display_df,
    use_container_width=True,
    hide_index=True,
)


st.caption(
    f"Showing {len(filtered_df):,} "
    f"of {total_candidates:,} candidates."
)