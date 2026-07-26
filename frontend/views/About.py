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

# Standardized the dictionary so everyone has a separate "name" and "role" key
team_members = [
    {"name": "Aditya Sanjay Pawar", "role": "Integration Lead", "image": "assets/AdityaPawar.jpg"},
    {"name": "Utkarsh Anil Gaigole", "role": "Project Manager", "image": "assets/UtkarshGaigole.png"},
    {"name": "Sreelakshmi Koyambrath Sivaraman", "role": "Business Lead", "image": "assets/Sreelakshmi.jpg"},
    {"name": "Kalaivani Sivakumar", "role": "Machine Learning Lead", "image": "assets/KalaivaniSivakumar.jpeg"} 
]

# Loop through the list and create a row for each member
for member in team_members:
    col1, col2 = st.columns([1, 3]) 
    
    with col1:
        try:
            st.image(member["image"], width=150) 
        except Exception:
            st.write("🖼️") 
        
    with col2:
        st.write("")
        st.write("")
        
        # Display the name in bold H3
        st.markdown(f"### **{member['name']}**")
        
        # Display the role right below it in italics
        st.markdown(f"*{member['role']}*")
        
    st.write("") 
    st.write("") 

st.divider()

st.caption("Advanced Python Group Project • HushHush Recruiter")