import sys
from pathlib import Path

import streamlit as st


# =========================================================
# Project Root
# =========================================================

# Predict.py:
# project/frontend/views/Predict.py
# parents[2] = project root
PROJECT_ROOT = Path(__file__).resolve().parents[2]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


# =========================================================
# Project Imports
# =========================================================

from main import predict_candidate
from utils.database import insert_candidate


# =========================================================
# Page Configuration
# =========================================================

st.set_page_config(
    page_title="Candidate Application Portal",
    page_icon="💼",
    layout="centered",
)


# =========================================================
# Header
# =========================================================

st.title("💼 Candidate Application Portal")

st.write(
    "Enter your GitHub username and coding challenge score "
    "to submit your application."
)

st.divider()


# =========================================================
# Application Form
# =========================================================

with st.form("candidate_application_form"):

    username = st.text_input(
        "GitHub Username",
        placeholder="e.g. mojombo",
    )

    coding_score = st.slider(
        "Coding Challenge Score",
        min_value=0,
        max_value=10,
        value=5,
        step=1,
    )

    submitted = st.form_submit_button(
        "Submit Application",
        use_container_width=True,
    )


# =========================================================
# Application Processing
# =========================================================

if submitted:

    username = username.strip()

    # ---------------------------------------------
    # Validation
    # ---------------------------------------------

    if not username:

        st.warning(
            "Please enter a GitHub username."
        )

    else:

        try:

            with st.spinner(
                f"Evaluating candidate '{username}'..."
            ):

                # ---------------------------------
                # Run ML Prediction
                # ---------------------------------

                result = predict_candidate(username)

                recommendation = result["recommendation"]
                confidence = result["confidence"]

                # ---------------------------------
                # Store Application in SQLite
                # ---------------------------------

                insert_candidate(
                    username=result["username"],
                    coding_score=coding_score,
                    recommendation=recommendation,
                    confidence=confidence,
                )

            # -------------------------------------
            # Display Result
            # -------------------------------------

            if recommendation == "HIRE":

                st.success(
                    "✅ Application submitted successfully!"
                )

                st.subheader("Recommendation")

                st.success("HIRE")

            else:

                st.success(
                    "✅ Application submitted successfully!"
                )

                st.subheader("Recommendation")

                st.error("REJECT")

            # -------------------------------------
            # Metrics
            # -------------------------------------

            col1, col2 = st.columns(2)

            with col1:

                st.metric(
                    "Coding Challenge",
                    f"{coding_score}/10",
                )

            with col2:

                if confidence is not None:

                    st.metric(
                        "Model Confidence",
                        f"{confidence:.1%}",
                    )

                else:

                    st.metric(
                        "Model Confidence",
                        "N/A",
                    )

            # -------------------------------------
            # Mock Email Notification
            # Milestone 6 Requirement
            # -------------------------------------

            print("\n")
            print("=" * 50)
            print("MOCK EMAIL NOTIFICATION")
            print("=" * 50)
            print(f"To: {result['username']}@github.com")
            print("Subject: Doodle Recruitment Application")
            print()
            print(
                f"Your application has been evaluated."
            )
            print(
                f"Recommendation: {recommendation}"
            )
            print(
                f"Coding Challenge Score: "
                f"{coding_score}/10"
            )

            if confidence is not None:
                print(
                    f"Model Confidence: "
                    f"{confidence:.1%}"
                )

            print("=" * 50)
            print()


        # =================================================
        # Candidate Not Found / Other Errors
        # =================================================

        except ValueError as e:

            st.error(str(e))

        except FileNotFoundError as e:

            st.error(str(e))

        except Exception as e:

            st.error(
                f"Application could not be processed: {e}"
            )


# =========================================================
# Information
# =========================================================

st.divider()

with st.expander(
    "How does candidate evaluation work?"
):

    st.write(
        """
        The recruitment system evaluates candidate data using
        a trained Random Forest machine learning model.

        Candidate features are retrieved from the processed
        recruitment dataset and passed to the model.

        The application, coding challenge score, model
        recommendation, and confidence are then stored in
        the recruitment database.
        """
    )