import sys
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parents[2]

if str(ROOT) not in sys.path:
    sys.path.append(str(ROOT))

from main import evaluate_final_candidate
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
    This page simulates the technical assessment stage.

    The final recruitment decision combines the candidate's
    **ML profile assessment** with their **coding challenge performance**.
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

ml_probability = float(candidate["ml_probability"])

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
        "ML Screening Score",
        f"{ml_probability:.1%}",
    )

st.success(
    "Candidate passed the initial ML screening and "
    "progressed to the technical assessment."
)

st.divider()

st.subheader("⚖️ Final Assessment Formula")

col1, col2 = st.columns(2)

with col1:
    st.metric(
        "ML Profile Assessment",
        "40%",
    )

with col2:
    st.metric(
        "Coding Challenge",
        "60%",
    )

st.caption(
    "The ML score represents the model's assessment of the candidate's "
    "GitHub profile. Coding performance receives the larger weight in "
    "the final assessment."
)

st.divider()

st.subheader("📝 Technical Assessment")

st.info(
    """
Suggested areas to consider while assigning the coding score:

• Code correctness  
• Problem solving  
• Algorithm efficiency  
• Code readability  
• Technical understanding
"""
)

coding_score = st.slider(
    "Coding Challenge Score",
    min_value=0,
    max_value=10,
    value=7,
)

st.progress(coding_score / 10)

coding_percentage = coding_score * 10

final_status, final_score = evaluate_final_candidate(
    ml_probability=ml_probability,
    coding_score=coding_score,
)

st.divider()

st.subheader("📊 Assessment Breakdown")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "ML Score",
        f"{ml_probability:.1%}",
    )

with col2:
    st.metric(
        "Coding Score",
        f"{coding_score}/10",
    )

with col3:
    st.metric(
        "Combined Score",
        f"{final_score:.1f}%",
    )

st.write(
    f"""
**Calculation**

ML contribution:

{ml_probability * 100:.1f}% × 40% = \
{ml_probability * 100 * 0.40:.1f}

Coding contribution:

{coding_percentage:.0f}% × 60% = \
{coding_percentage * 0.60:.1f}

**Combined Score = {final_score:.1f}%**
"""
)

st.subheader("Predicted Final Decision")

if final_status == "HIRE":
    st.success("✅ HIRE")

elif final_status == "REVIEW":
    st.warning("🟨 REVIEW")

else:
    st.error("❌ REJECT")

if coding_score < 4:
    st.warning(
        "The coding score is below the minimum technical threshold "
        "of 4/10, so the candidate cannot be hired regardless of "
        "the ML screening score."
    )

st.divider()

st.subheader("Decision Rules")

st.markdown(
    """
- **HIRE:** Combined score ≥ 80%
- **REVIEW:** Combined score ≥ 60%
- **REJECT:** Combined score < 60%
- **Technical minimum:** Coding score below 4/10 results in REJECT
"""
)

submit = st.button(
    "Finalize Recruitment Decision",
    use_container_width=True,
)

if submit:

    try:
        final_status, final_score = evaluate_final_candidate(
            ml_probability=ml_probability,
            coding_score=coding_score,
        )

        update_coding_result(
            application_id=int(candidate_id),
            coding_score=coding_score,
            final_status=final_status,
        )

        st.success(
            "Recruitment database updated successfully."
        )

        st.divider()

        st.subheader("📄 Final Assessment")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric(
                "ML Score",
                f"{ml_probability:.1%}",
            )

        with col2:
            st.metric(
                "Coding Score",
                f"{coding_score}/10",
            )

        with col3:
            st.metric(
                "Final Score",
                f"{final_score:.1f}%",
            )

        if final_status == "HIRE":

            st.success(
                "✅ Final Decision: HIRE"
            )

        elif final_status == "REVIEW":

            st.warning(
                "🟨 Final Decision: REVIEW"
            )

        else:

            st.error(
                "❌ Final Decision: REJECT"
            )

        st.divider()

        st.subheader("📧 HR Notification")

        st.code(
            f"""
To: {candidate['username']}@github.com

Subject: Recruitment Assessment Result

Hello {candidate['username']},

Your technical assessment has been completed.

Screening Score    : {ml_probability:.1%}
Coding Score       : {coding_score}/10
Combined Score     : {final_score:.1f}%

Our HR will contact you soon!

Thank you for participating in the recruitment process.

Thanks and Rgards,
HR - Doodle.
San-fransisco, CA, USA.
""",
            language="text",
        )

        print(
            "\n"
            "HR FINAL DECISION\n"
            f"Candidate: {candidate['username']}\n"
            f"ML Score: {ml_probability:.1%}\n"
            f"Coding Score: {coding_score}/10\n"
            f"Combined Score: {final_score:.1f}%\n"
            f"Final Decision: {final_status}\n"
        )

        st.info(
            "The candidate's application has been updated. "
            "The result can now be viewed on the Applications page."
        )

        if st.button("🔄 Continue to Next Candidate"):
            st.rerun()

    except Exception as e:
        st.error(f"Could not save the assessment: {e}")