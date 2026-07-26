import sys
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parents[2]

if str(ROOT) not in sys.path:
    sys.path.append(str(ROOT))

from main import predict_candidate
from utils.database import (
    insert_application,
    application_exists,
)

st.set_page_config(
    page_title="Candidate Application Portal",
    page_icon="💼",
    layout="centered",
)

st.title("💼 Candidate Application Portal")

st.write(
    """
Submit your GitHub username to begin the recruitment process.

The system performs an initial Machine Learning screening based on
your GitHub profile. Candidates who pass this stage are invited to
complete a coding challenge.
"""
)

st.divider()

with st.form("application_form"):

    username = st.text_input(
        "GitHub Username",
        placeholder="e.g. mojombo",
    )

    submitted = st.form_submit_button(
        "Submit Application",
        use_container_width=True,
    )

if submitted:

    username = username.strip().lower()

    if not username:

        st.warning("Please enter a GitHub username.")
        st.stop()

    # Prevent duplicate applications
    if application_exists(username):

        st.warning(
            f"⚠️ '{username}' already has an active application."
        )

        st.info(
            "Please complete or delete the existing application "
            "before submitting another one."
        )

        st.stop()

    try:

        with st.spinner("Running Machine Learning screening..."):

            result = predict_candidate(username)

        prediction = result["prediction"]
        probability = result["probability"]
        screening_status = result["screening_status"]

        application_id = insert_application(
            username=result["username"],
            ml_prediction=prediction,
            ml_probability=probability,
            screening_status=screening_status,
        )

        st.success("✅ Application submitted successfully!")

        st.divider()

        st.subheader("Initial Screening Result")

        col1, col2 = st.columns(2)

        with col1:

            st.metric(
                "GitHub Username",
                result["username"],
            )

        with col2:

            st.metric(
                "ML Hire Probability",
                f"{probability:.1%}",
            )

        if screening_status == "SHORTLISTED":

            st.success("✅ SHORTLISTED")

            st.info(
                f"""
This Candidate has successfully passed the initial Machine Learning screening.

GitHub Hire Probability:
{probability:.1%}

Application ID:
{application_id}

The next stage is a technical coding challenge.

A recruiter can now evaluate the coding performance
from the **Coding Challenge** page.
"""
            )

            st.code(
                f"""
MOCK EMAIL

To: {username}@gmail.com

Subject: Coding Challenge Invitation

Congratulations!

We have our eyes on you!
You have been selected in automated screening test. 

The next stage is a technical coding challenge.

Please proceed to the Coding Challenge stage.
A recruiter can now evaluate your coding performance. 

Best of Luck!

Application ID:
{application_id}

Thanks and Rgards,
HR - Doodle.
San-fransisco, CA, USA. 
""",
                language="text",
            )

            print(
                "\n"
                "=====================================================\n"
                "MOCK EMAIL\n"
                "=====================================================\n"
                f"Candidate      : {username}\n"
                f"Probability    : {probability:.1%}\n"
                f"Application ID : {application_id}\n"
                "=====================================================\n"
            )

        else:

            st.error("❌ REJECTED")

            st.warning(
                """
Unfortunately, the candidate did not pass
the initial Machine Learning screening.

No coding challenge will be scheduled.
"""
            )

    except ValueError as e:

        st.error(str(e))

    except FileNotFoundError as e:

        st.error(str(e))

    except Exception as e:

        st.error(f"Application could not be processed:\n{e}")

st.divider()

with st.expander("ℹ️ Recruitment Workflow"):

    st.markdown(
        """
### Recruitment Process

1. Candidate submits GitHub username.

2. Machine Learning model evaluates GitHub profile.

3. Candidate is either:

   - ✅ SHORTLISTED
   - ❌ REJECTED

4. Shortlisted candidates proceed to the Coding Challenge.

5. Recruiter enters coding score.

6. Final hiring decision is recorded.

---

This simulates a real AI-assisted recruitment workflow where
Machine Learning supports initial screening while recruiters
make the final hiring decision after technical evaluation.
"""
    )