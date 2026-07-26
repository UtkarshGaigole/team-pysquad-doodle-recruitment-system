import streamlit as st

st.set_page_config(
    page_title="HushHush Recruiter",
    page_icon="💼",
    layout="wide",
)

dashboard = st.Page(
    "views/Dashboard.py",
    title="Dashboard",
    icon="🏠",
)

analytics = st.Page(
    "views/Analytics.py",
    title="Analytics",
    icon="📊",
)

all_candidates = st.Page(
    "views/All_Candidates.py",
    title="All Candidates",
    icon="👥",
)

applications = st.Page(
    "views/Candidates.py",
    title="Applications",
    icon="📋",
)

candidate_portal = st.Page(
    "views/Predict.py",
    title="Candidate Portal",
    icon="💼",
)

coding_challenge = st.Page(
    "views/Challenge.py",
    title="Coding Challenge",
    icon="💻",
)

about = st.Page(
    "views/About.py",
    title="About",
    icon="ℹ️",
)

navigation = st.navigation(
    [
        dashboard,
        analytics,
        all_candidates,
        applications,
        candidate_portal,
        coding_challenge,
        about,
    ]
)

navigation.run()