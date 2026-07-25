import sys
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parents[2]

if str(ROOT) not in sys.path:
    sys.path.append(str(ROOT))

from components.metric_card import metric_card
from utils.database import get_all_candidate_profiles


st.set_page_config(
    page_title="TeamPySquad x HushHush Rec",
    page_icon="🏠",
    layout="wide",
)

st.title("🏠 Dashboard")

try:
    df = get_all_candidate_profiles()

except Exception as e:
    st.error(f"Could not load candidate data: {e}")
    st.stop()


if df.empty:
    st.warning("No candidate profiles are available.")
    st.stop()


total_candidates = len(df)

average_followers = df["followers"].mean()

average_repos = df["public_repos"].mean()

hire_ready = int(df["target_label"].sum())


col1, col2 = st.columns(2)

with col1:
    metric_card(
        "Total Candidates",
        f"{total_candidates:,}",
        "Candidate profiles in database",
        "👥",
    )

with col2:
    metric_card(
        "Average Followers",
        f"{average_followers:,.0f}",
        "Average GitHub followers",
        "⭐",
    )


col3, col4 = st.columns(2)

with col3:
    metric_card(
        "Average Repositories",
        f"{average_repos:.1f}",
        "Average public repositories",
        "📁",
    )

with col4:
    metric_card(
        "Hire Ready",
        f"{hire_ready:,}",
        "Candidates with positive target label",
        "✅",
    )