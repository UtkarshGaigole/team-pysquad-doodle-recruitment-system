import streamlit as st

st.title("ℹ️ About")

st.header("🤖 HushHush Recruiter")
st.subheader("Machine Learning-Based GitHub Recruitment System")

st.write("""
HushHush Recruiter is a web-based recruitment system that uses a Machine Learning
model to analyze GitHub candidate profiles, visualize recruitment insights,
and predict candidate suitability based on GitHub activity.
""")

st.divider()

st.header("✨ Key Features")

st.markdown("""
- 📊 Recruitment Dashboard
- 📈 GitHub Analytics
- 👥 Candidate Explorer
- 🤖 ML-Based Candidate Prediction
- 📑 Interactive Reports
""")

st.divider()

st.header("🛠️ Technologies")

st.markdown("""
- **Python**
- **Pandas & NumPy**
- **Scikit-learn**
- **Streamlit**
- **Plotly**
""")

st.divider()

st.header("👨‍💻 Team")

st.table(
    {
        "Member": [
            "Aditya Sanjay Pawar",
            "Utkarsh Anil Gaigole",
            "Sreelakshmi Koyambrath Sivaraman",
            "Kalaivani Sivakumar",
        ]
    }
)

st.divider()

st.caption("Advanced Python Group Project • HushHush Recruiter")