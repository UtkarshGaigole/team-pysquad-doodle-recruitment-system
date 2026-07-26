import sys
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[2]

if str(ROOT) not in sys.path:
    sys.path.append(str(ROOT))

from utils.database import get_all_applications
from utils.database import (
    get_all_applications,
    delete_application,
)

st.set_page_config(
    page_title="Applications",
    page_icon="📋",
    layout="wide",
)

st.title("📋 Recruitment Applications")

st.write(
    "Track candidates from application to final hiring decision."
)

st.divider()

try:

    df = get_all_applications()

except Exception as e:

    st.error(f"Database error: {e}")

    st.stop()

if df.empty:

    st.info("No applications have been submitted yet.")

    st.stop()

total = len(df)

shortlisted = (
    df["screening_status"] == "SHORTLISTED"
).sum()

pending = (
    (df["screening_status"] == "SHORTLISTED")
    &
    (df["coding_score"].isna())
).sum()

hired = (
    df["final_status"] == "HIRE"
).sum()

rejected = (
    (
        df["screening_status"] == "REJECTED"
    ).sum()
    +
    (
        df["final_status"] == "REJECT"
    ).sum()
)

c1, c2, c3, c4, c5 = st.columns(5)

c1.metric(
    "Applications",
    total,
)

c2.metric(
    "Shortlisted",
    int(shortlisted),
)

c3.metric(
    "Pending Coding",
    int(pending),
)

c4.metric(
    "Hired",
    int(hired),
)

c5.metric(
    "Rejected",
    int(rejected),
)

st.divider()

search = st.text_input(
    "Search Username",
    placeholder="e.g. mojombo",
)

if search:

    df = df[
        df["username"]
        .str.contains(
            search,
            case=False,
            na=False,
        )
    ]

display = df.copy()

display["ml_probability"] = display[
    "ml_probability"
].apply(
    lambda x:
    f"{x:.1%}"
    if pd.notna(x)
    else "-"
)

display["coding_score"] = display[
    "coding_score"
].apply(
    lambda x:
    f"{int(x)}/10"
    if pd.notna(x)
    else "Pending"
)

display["final_status"] = display[
    "final_status"
].fillna("Pending")

display = display.rename(
    columns={
        "username": "GitHub Username",
        "screening_status": "ML Screening",
        "ml_probability": "ML Score",
        "coding_score": "Coding Score",
        "final_status": "Final Decision",
        "applied_at": "Applied At",
    }
)

st.subheader("Application Pipeline")

st.dataframe(
    display[
        [
            "id",
            "GitHub Username",
            "ML Screening",
            "ML Score",
            "Coding Score",
            "Final Decision",
            "Applied At",
        ]
    ],
    use_container_width=True,
    hide_index=True,
)

st.divider()

st.subheader("Delete Application")

selected = st.selectbox(
    "Select Application ID",
    df["id"],
)

if st.button(
    "🗑 Delete Application",
    type="primary",
):

    delete_application(selected)

    st.success(
        "Application deleted successfully."
    )

    st.rerun()