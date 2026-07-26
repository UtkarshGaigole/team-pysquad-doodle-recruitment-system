import sys
from pathlib import Path

import plotly.express as px
import streamlit as st


ROOT = Path(__file__).resolve().parents[2]

if str(ROOT) not in sys.path:
    sys.path.append(str(ROOT))

from utils.database import get_all_candidate_profiles


st.set_page_config(
    page_title="Analytics",
    page_icon="📊",
    layout="wide",
)

st.title("📊 Recruitment Analytics")

st.write(
    "Explore insights from candidate profiles available "
    "in the recruitment database."
)

st.divider()


try:
    df = get_all_candidate_profiles()

except Exception as e:
    st.error(f"Could not load candidate data: {e}")
    st.stop()


if df.empty:
    st.info("No candidate profiles are available.")
    st.stop()


total_candidates = len(df)

avg_followers = df["followers"].mean()

avg_repos = df["public_repos"].mean()

high_profile_count = int(
    df["is_high_profile"].sum()
)

hire_ready_count = int(
    df["target_label"].sum()
)


c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "Candidates",
    f"{total_candidates:,}",
)

c2.metric(
    "Avg Followers",
    f"{avg_followers:,.0f}",
)

c3.metric(
    "Avg Repositories",
    f"{avg_repos:.1f}",
)

c4.metric(
    "Hire Ready",
    f"{hire_ready_count:,}",
)


st.divider()


left, right = st.columns(2)


with left:

    st.subheader("Followers Distribution")

    fig = px.histogram(
        df,
        x="followers",
        nbins=30,
        labels={
            "followers": "Followers",
        },
    )

    fig.update_layout(
        height=400,
        showlegend=False,
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
    )


with right:

    st.subheader("Repository Distribution")

    fig = px.histogram(
        df,
        x="public_repos",
        nbins=30,
        labels={
            "public_repos": "Public Repositories",
        },
    )

    fig.update_layout(
        height=400,
        showlegend=False,
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
    )


st.divider()


left, right = st.columns(2)


with left:

    st.subheader("Engagement Score Distribution")

    fig = px.histogram(
        df,
        x="engagement_score",
        nbins=30,
        labels={
            "engagement_score": "Engagement Score",
        },
    )

    fig.update_layout(
        height=400,
        showlegend=False,
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
    )


with right:

    st.subheader("Candidate Profile Categories")

    profile_counts = (
        df["is_high_profile"]
        .map(
            {
                1: "High Profile",
                0: "Standard Profile",
            }
        )
        .value_counts()
        .reset_index()
    )

    profile_counts.columns = [
        "Profile Type",
        "Candidates",
    ]

    fig = px.pie(
        profile_counts,
        names="Profile Type",
        values="Candidates",
        hole=0.4,
    )

    fig.update_layout(
        height=400,
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
    )


st.divider()


st.subheader("Followers vs Public Repositories")

fig = px.scatter(
    df,
    x="followers",
    y="public_repos",
    hover_name="login",
    size="public_gists",
    color="engagement_score",
    labels={
        "followers": "Followers",
        "public_repos": "Public Repositories",
        "public_gists": "Public Gists",
        "engagement_score": "Engagement Score",
        "login": "Username",
    },
)

fig.update_layout(
    height=500,
)

st.plotly_chart(
    fig,
    use_container_width=True,
)


st.divider()


st.subheader("Top Candidates by Followers")

top_candidates = (
    df[
        [
            "login",
            "public_repos",
            "public_gists",
            "followers",
            "following",
            "engagement_score",
        ]
    ]
    .sort_values(
        "followers",
        ascending=False,
    )
    .head(10)
    .copy()
)


top_candidates = top_candidates.rename(
    columns={
        "login": "Username",
        "public_repos": "Repositories",
        "public_gists": "Gists",
        "followers": "Followers",
        "following": "Following",
        "engagement_score": "Engagement Score",
    }
)


st.dataframe(
    top_candidates,
    use_container_width=True,
    hide_index=True,
)


st.divider()





