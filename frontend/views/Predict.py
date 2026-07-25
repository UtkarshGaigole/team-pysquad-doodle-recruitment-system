import sys
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parents[2]

if str(ROOT) not in sys.path:
    sys.path.append(str(ROOT))

from main import predict_candidate
from utils.database import insert_application


st.set_page_config(
    page_title="Candidate Application Portal",
    page_icon="💼",
    layout="centered",
)

st.title("💼 Candidate Application Portal")

st.write(
    "Enter your GitHub username to submit your application. "
    "Your GitHub profile will be evaluated during the initial ML screening stage."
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

    else:

        try:

            with st.spinner("Evaluating candidate..."):

                result = predict_candidate(username)

                # Safely read values
                prediction = result.get("prediction")
                probability = result.get("probability")
                screening_status = result.get("screening_status")

                application_id = insert_application(
                    username=result["username"],
                    ml_prediction=prediction,
                    ml_probability=probability,
                    screening_status=screening_status,
                )

            st.success("Application submitted successfully!")

            st.subheader("Initial Screening")

            st.metric(
                "GitHub Username",
                result["username"],
            )

            st.metric(
                "ML Hire Probability",
                f"{probability:.1%}" if probability is not None else "N/A",
            )

            if screening_status == "SHORTLISTED":

                st.success("✅ SHORTLISTED")

                st.info(
                    "Congratulations! You passed the initial ML screening.\n\n"
                    "A coding challenge invitation has been sent."
                )

                print("\n" + "=" * 60)
                print("MOCK EMAIL")
                print("=" * 60)
                print(f"To: {username}@github.com")
                print("Subject: Coding Challenge Invitation\n")
                print("Congratulations!")
                print("You passed the ML screening.")
                print(f"Hire Probability: {probability:.1%}")
                print(f"Application ID: {application_id}")
                print("=" * 60)

            else:

                st.error("❌ REJECTED")

                st.warning(
                    "Unfortunately, you did not pass the initial ML screening."
                )

        except Exception as e:

            import traceback

            st.exception(traceback.format_exc())