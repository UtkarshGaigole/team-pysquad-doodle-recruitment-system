import sys
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parents[2]

if str(ROOT) not in sys.path:
    sys.path.append(str(ROOT))

from main import evaluate_coding_score
from utils.database import (
    get_pending_challenges,
    update_coding_result,
)

st.set_page_config(
    page_title="Coding Challenge Simulation",
    page_icon="💻",
    layout="wide",
)

st.title("💻 Coding Challenge Simulation")

st.write(
    """
    This page simulates the technical interview stage.

    Candidates who successfully pass the Machine Learning screening
    are invited to complete a coding challenge.

    The recruiter evaluates the candidate and records the final hiring
    decision based on the coding assessment.
    """
)

st.divider()

applications = get_pending_challenges()

if applications.empty:

    st.success("🎉 No candidates are waiting for coding assessment.")
    st.stop()

candidate_id = st.selectbox(
    "Select Candidate",
    applications["id"],
    format_func=lambda x: applications.loc[
        applications["id"] == x,
        "username",
    ].iloc[0],
)

candidate = applications[
    applications["id"] == candidate_id
].iloc[0]

st.subheader("👤 Candidate Summary")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "GitHub Username",
        candidate["username"],
    )

with col2:
    st.metric(
        "ML Screening",
        candidate["screening_status"],
    )

with col3:
    st.metric(
        "ML Hire Probability",
        f"{candidate['ml_probability']:.1%}",
    )

st.success(
    "Candidate successfully passed the Machine Learning screening."
)

st.divider()

st.subheader("📝 Technical Interview")

st.info(
    """
The coding challenge simulates a technical interview.

Suggested evaluation:

• Code correctness

• Algorithm efficiency

• Problem solving

• Code readability

• Communication
"""
)

coding_score = st.slider(
    "Overall Coding Score",
    min_value=0,
    max_value=10,
    value=7,
)

st.progress(coding_score / 10)

if coding_score >= 8:

    predicted = "✅ HIRE"

elif coding_score >= 5:

    predicted = "🟨 REVIEW"

else:

    predicted = "❌ REJECT"

st.subheader("Predicted Decision")

st.info(predicted)

st.divider()

submit = st.button(
    "Finalize Recruitment Decision",
    use_container_width=True,
)

if submit:

    try:

        final_status = evaluate_coding_score(
            coding_score
        )

        update_coding_result(
            application_id=int(candidate_id),
            coding_score=coding_score,
            final_status=final_status,
        )

        st.success(
            "Recruitment database updated successfully."
        )

        st.subheader("📄 Final Assessment")

        c1, c2 = st.columns(2)

        with c1:

            st.metric(
                "Coding Score",
                f"{coding_score}/10",
            )

        with c2:

            st.metric(
                "Final Decision",
                final_status,
            )

        if final_status == "HIRE":

            st.success(
                """
Congratulations!

The candidate successfully completed
the recruitment process.
"""
            )

        elif final_status == "REVIEW":

            st.warning(
                """
Candidate requires additional review
or another interview round.
"""
            )

        else:

            st.error(
                """
Candidate did not meet the minimum
technical requirements.
"""
            )

        st.divider()

        st.subheader("📧 HR Notification")

        st.code(
            f"""
To: {candidate['username']}@github.com

Subject:
Recruitment Decision

Hello {candidate['username']},

Coding Challenge Score : {coding_score}/10

Final Decision : {final_status}

Thank you for participating in the
recruitment process.

Regards,
HushHush Recruiter
""",
            language="text",
        )

        print(
            "\n"
            "=====================================================\n"
            "HR FINAL DECISION EMAIL\n"
            "=====================================================\n"
            f"Candidate      : {candidate['username']}\n"
            f"Coding Score   : {coding_score}/10\n"
            f"Final Decision : {final_status}\n"
            "=====================================================\n"
        )

        if st.button("🔄 Refresh Candidate List"):

            st.rerun()

    except Exception as e:

        st.error(f"Error: {e}")