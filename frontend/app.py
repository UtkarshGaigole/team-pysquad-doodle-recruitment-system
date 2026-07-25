import streamlit as st


st.set_page_config(
    page_title="HushHush Recruiter",
    page_icon="🤖",
    layout="wide",
)


dashboard = st.Page(
    "views/Dashboard.py",
    title="Dashboard",
    icon="🏠",
    default=True,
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

prediction = st.Page(
    "views/Predict.py",
    title="ML Prediction",
    icon="🤖",
)

about = st.Page(
    "views/About.py",
    title="About",
    icon="ℹ️",
)


pg = st.navigation(
    [
        dashboard,
        analytics,
        all_candidates,
        applications,
        prediction,
        about,
    ]
)

pg.run()