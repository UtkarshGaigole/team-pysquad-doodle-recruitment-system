import sys
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[2]

if str(ROOT) not in sys.path:
    sys.path.append(str(ROOT))

from utils.database import get_all_candidates


st.set_page_config(
    page_title="Candidates | HushHush Recruiter",
    page_icon="👥",
    layout="wide",
)

st.title("👥 Candidate Applications")

st.write(
    "Review candidate applications, coding challenge scores, "
    "ML recommendations, and prediction confidence."
)

st.divider()

try:
    df = get_all_candidates()
except Exception as e:
    st.error(f"Could not load candidate applications: {e}")
    st.stop()

if df.empty:
    st.info("No candidate applications have been submitted yet.")
    st.stop()

total_candidates = len(df)
hire_count = (df["recommendation"] == "HIRE").sum()
reject_count = (df["recommendation"] == "REJECT").sum()
avg_score = df["coding_score"].mean()

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "Total Applications",
        total_candidates,
    )

with col2:
    st.metric(
        "Hire",
        int(hire_count),
    )

with col3:
    st.metric(
        "Reject",
        int(reject_count),
    )

with col4:
    st.metric(
        "Avg. Coding Score",
        f"{avg_score:.1f}/10",
    )

st.divider()

st.subheader("Filter Applications")

col1, col2 = st.columns(2)

with col1:
    recommendation_filter = st.selectbox(
        "Recommendation",
        ["All", "HIRE", "REJECT"],
    )

with col2:
    search_username = st.text_input(
        "Search GitHub Username",
        placeholder="Enter username...",
    )

filtered_df = df.copy()

if recommendation_filter != "All":
    filtered_df = filtered_df[
        filtered_df["recommendation"] == recommendation_filter
    ]

if search_username:
    filtered_df = filtered_df[
        filtered_df["username"]
        .astype(str)
        .str.contains(search_username, case=False, na=False)
    ]

st.divider()

st.subheader("Applications")

if filtered_df.empty:
    st.warning("No applications match the selected filters.")
else:
    display_df = filtered_df.copy()

    display_df["confidence"] = (
        pd.to_numeric(
            display_df["confidence"],
            errors="coerce",
        )
        .mul(100)
        .round(1)
    )

    display_df = display_df.rename(
        columns={
            "id": "ID",
            "username": "GitHub Username",
            "coding_score": "Coding Score",
            "recommendation": "Recommendation",
            "confidence": "Confidence (%)",
            "applied_at": "Applied At",
        }
    )

    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "ID": st.column_config.NumberColumn(
                "ID",
                format="%d",
            ),
            "Coding Score": st.column_config.NumberColumn(
                "Coding Score",
                format="%d / 10",
            ),
            "Confidence (%)": st.column_config.NumberColumn(
                "Confidence",
                format="%.1f%%",
            ),
        },
    )

    st.caption(
        f"Showing {len(filtered_df)} of {total_candidates} applications."
    )