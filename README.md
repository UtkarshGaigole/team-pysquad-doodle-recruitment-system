# team-pysquad-doodle-recruitment-system

 
# HushHush Recruiter — ML-Powered Recruitment System
HushHush Recruiter is a Python-based recruitment management system that combines GitHub candidate data, data preprocessing, machine learning, and coding challenge assessment to simulate an end-to-end technical recruitment workflow.
The system collects public candidate information from GitHub, preprocesses and engineers candidate features, stores profiles in SQLite, performs ML-based initial screening, and allows shortlisted candidates to proceed to a coding challenge before a final recruitment decision is made.
The application includes an interactive Streamlit dashboard for recruiters and a candidate application portal.
---
## Project Overview
Traditional recruitment often requires recruiters to manually review candidate profiles before deciding who should proceed to technical assessment.
This project demonstrates how Python, machine learning, APIs, databases, and an interactive web application can be combined to create a simplified automated recruitment pipeline.
The workflow is:
GitHub Data Collection  
↓  
Data Preprocessing  
↓  
Feature Engineering  
↓  
SQLite Candidate Database  
↓  
Candidate Application  
↓  
ML Screening  
↓  
Coding Challenge  
↓  
Final Recruitment Decision
---
## Key Features
### GitHub Candidate Data Collection
Candidate profiles are collected using the GitHub REST API.
The data collection module supports:
- Bulk candidate collection
- Pagination using GitHub user IDs
- Continuing collection after the latest stored candidate
- Individual GitHub username lookup
- Authenticated GitHub API requests using `GITHUB_TOKEN`
- Configurable number of candidates per collection
The dashboard also allows recruiters to collect additional candidates directly from the Streamlit interface.
---
### Data Preprocessing
Raw GitHub API data is cleaned before being used by the system.
The preprocessing pipeline handles:
- Missing values
- Duplicate GitHub accounts
- String normalization
- Numeric conversion
- Boolean encoding
- Date parsing
- Invalid values
- GitHub username normalization
The preprocessing pipeline can operate directly on pandas DataFrames, allowing newly collected GitHub candidates to be processed without requiring intermediate CSV files.
---
### Feature Engineering
Additional features are generated from candidate GitHub activity.
Examples include:
- Repository-to-follower ratio
- Engagement score
- High-profile indicator
- Repository activity
- Followers
- Following
- Public gists
- Profile information
- Engineered ML features
Example:
```text
engagement_score =
    0.6 × public_repos
    + 0.4 × followers
 
These features provide the machine learning pipeline with additional information beyond the raw GitHub profile fields.
Machine Learning Screening
When a candidate submits their GitHub username through the Candidate Portal, the system retrieves their profile information and performs an initial ML screening.
The model produces a hire probability used to determine whether the candidate should proceed to the technical assessment stage.
Example:
GitHub Username: candidate123
ML Hire Probability: 93.7%
Screening Result: SHORTLISTED
Candidates who pass the screening stage are added to the coding challenge queue.
Candidate Application Portal
Candidates can submit their GitHub username through the application portal.
The system then:
Retrieves the candidate profile
Preprocesses the profile
Generates ML features
Runs the trained model
Calculates hire probability
Determines the screening status
Stores the application in SQLite
Invites shortlisted candidates to the coding challenge stage
Duplicate applications can be handled through the database layer.
Coding Challenge Simulation
Shortlisted candidates proceed to a simulated technical interview.
Recruiters can select a pending candidate and assign a coding challenge score.
The interface displays information such as:
GitHub username
ML screening result
ML hire probability
Coding challenge score
Predicted/final recruitment decision
This allows the project to simulate the second stage of the recruitment process.
Combined Recruitment Evaluation
The final decision can combine information from both stages of the recruitment process:
Machine Learning Screening
Coding Challenge Performance
This prevents the final decision from depending entirely on one coding score and allows strong GitHub profiles to contribute to the candidate's overall assessment.
The project can use a weighted evaluation such as:
ML Screening      → 60%
Coding Challenge  → 40%
This demonstrates how multiple assessment signals can be incorporated into a recruitment decision.
The scoring system in this project is a simulation for educational purposes and should not be interpreted as a production hiring methodology.
Recruitment Pipeline
Stage 1 — Candidate Data
GitHub candidate profiles are collected using the GitHub API.
Stage 2 — Preprocessing
Raw candidate information is cleaned and standardized.
Stage 3 — Feature Engineering
Additional ML-ready features are calculated from GitHub profile information.
Stage 4 — Candidate Database
Processed profiles are stored in SQLite.
Stage 5 — Candidate Application
A candidate enters their GitHub username through the Streamlit application portal.
Stage 6 — ML Screening
The trained model evaluates the candidate and generates a hire probability.
Candidates are classified into screening outcomes such as:
SHORTLISTED
REJECTED
Stage 7 — Coding Challenge
Shortlisted candidates complete a simulated coding challenge.
Stage 8 — Final Decision
The coding challenge and ML assessment are used to produce the final recruitment outcome.
Possible outcomes include:
HIRE
REVIEW
REJECT
Application Pages
The Streamlit application contains several pages for managing the recruitment workflow.
Dashboard
Provides an overview of the recruitment system.
Metrics include:
Candidate profiles
Applications
Shortlisted candidates
Pending coding challenges
Hired candidates
Rejected candidates
The dashboard also contains the candidate data collection interface.
Analytics
Provides visual analysis of candidate and recruitment data.
It can be used to understand candidate characteristics, screening results, and recruitment outcomes.
All Candidates
Displays candidate profiles stored in the recruitment database.
Features include:
Candidate search
Profile filtering
Candidate statistics
GitHub profile information
Repository counts
Followers
Following
High-profile classification
Applications
Tracks candidates through the recruitment pipeline.
Example information:
Field	Description
GitHub Username	Candidate GitHub account
ML Screening	Initial screening result
ML Score	Model hire probability
Coding Score	Technical assessment score
Final Decision	HIRE / REVIEW / REJECT
Applied At	Application timestamp
Candidate Portal
Allows candidates to submit their GitHub username and begin the recruitment process.
The page performs the initial ML screening and informs candidates whether they have progressed to the coding challenge.
Coding Challenge
Provides the recruiter with a technical assessment simulation for shortlisted candidates.
The recruiter can:
Select a shortlisted candidate
Review their ML probability
Assign a coding score
Calculate the final assessment
Store the result in the recruitment database
About
Provides information about the project, workflow, technologies, and system objectives.
Technology Stack
Core
Python
pandas
NumPy
SQLite
Machine Learning
scikit-learn
Serialized trained model files
Data Collection
GitHub REST API
Requests
Frontend
Streamlit
Database
SQLite
Development
Git
GitHub
VS Code
Project Structure
team-pysquad-doodle-recruitment-system/
│
├── data/
│   ├── raw/
│   │   └── candidates_raw.csv
│   │
│   ├── processed/
│   │   └── candidates_processed.csv
│   │
│   └── database/
│       └── recruitment.db
│
├── frontend/
│   ├── app.py
│   │
│   ├── components/
│   │
│   └── views/
│       ├── Dashboard.py
│       ├── Analytics.py
│       ├── All_Candidates.py
│       ├── Candidates.py
│       ├── Predict.py
│       ├── Challenge.py
│       └── About.py
│
├── models/
│   └── ...
│
├── notebooks/
│   └── ...
│
├── src/
│   ├── data_collection/
│   │   ├── data_collectory.py
│   │   └── sources/
│   │       └── github_source.py
│   │
│   ├── preprocessing/
│   │   └── pre_processor.py
│   │
│   └── models/
│       └── ...
│
├── tests/
│   └── ...
│
├── utils/
│   ├── database.py
│   └── import_candidates.py
│
├── main.py
├── requirements.txt
├── .gitignore
└── README.md
The exact structure may vary as the project continues to evolve.
Installation
1. Clone the Repository
git clone <repository-url>cd team-pysquad-doodle-recruitment-system
2. Create a Virtual Environment
Windows
python -m venv .venv.venv\Scripts\Activate.ps1
macOS / Linux
python3 -m venv .venvsource .venv/bin/activate
3. Install Dependencies
pip install -r requirements.txt
GitHub API Configuration
The project uses the GitHub API to retrieve candidate profiles.
Using a GitHub Personal Access Token increases the API rate limit.
Set the token using an environment variable.
PowerShell
$env:GITHUB_TOKEN="YOUR_GITHUB_TOKEN"
Verify:
python -c "import os; print(bool(os.getenv('GITHUB_TOKEN')))"
Expected output:
True
macOS / Linux
export GITHUB_TOKEN="YOUR_GITHUB_TOKEN"
Never commit a GitHub token to the repository.
Add environment files and secrets to .gitignore.
Database Setup
The application uses SQLite.
The database is stored under:
data/database/recruitment.db
Candidate profiles can be imported using:
python -m utils.import_candidates
You can verify the database using:
python -c "from utils.database import get_all_candidate_profiles; print(len(get_all_candidate_profiles()))"
Collecting Candidate Data
Bulk candidate data can be collected through the data collection module.
python -m src.data_collection.data_collector
The collector communicates with the GitHub API and retrieves candidate profile information.
Candidate collection can also be initiated directly from the Streamlit Dashboard.
The system can determine the highest GitHub user ID already stored in the database and continue collection from that point.
This avoids repeatedly requesting the same initial GitHub users.
Preprocessing Data
The preprocessing pipeline can be executed using:
python -m src.preprocessing.pre_processor
The pipeline performs:
Raw Data
   ↓
Cleaning
   ↓
Normalization
   ↓
Feature Engineering
   ↓
Processed Dataset
For candidates retrieved directly through the application, preprocessing can also run entirely in memory.
Running the Application
From the project root:
streamlit run frontend/app.py
Streamlit should start the application locally.
Usually:
Local URL: http://localhost:8501
Open the displayed local URL in your browser.
Example Workflow
A recruiter can begin by collecting candidate profiles:
Dashboard
↓
Collect New Candidates
↓
GitHub API
↓
Preprocessing
↓
SQLite
A candidate then applies:
Candidate Portal
↓
Enter GitHub Username
↓
Profile Retrieval
↓
Feature Engineering
↓
ML Prediction
If shortlisted:
SHORTLISTED
↓
Coding Challenge
↓
Coding Score
↓
Combined Evaluation
↓
HIRE / REVIEW / REJECT
The Applications page can then be used to track the candidate through the complete pipeline.
Database Design
The project uses SQLite to persist candidate and application information.
Candidate Profiles
Stores GitHub profile and engineered candidate information.
Example fields include:
login
id
name
location
public_repos
public_gists
followers
following
hireable
created_at
updated_at
repo_to_follower_ratio
engagement_score
is_high_profile
target_label
Applications
Stores recruitment pipeline information such as:
id
username
ml_probability
screening_status
coding_score
final_status
applied_at
This separates the candidate profile dataset from individual recruitment applications.
Machine Learning Disclaimer
This project is designed for educational and academic purposes.
GitHub activity alone is not an appropriate basis for real-world hiring decisions.
Metrics such as:
Followers
Repository count
Public gists
GitHub activity
Profile completeness
do not necessarily represent a candidate's professional ability, experience, or suitability for employment.
The ML screening and recruitment decisions implemented in this project are simulations intended to demonstrate:
Data collection
Data preprocessing
Feature engineering
Machine learning integration
Database management
Application development
The system should not be used as an autonomous hiring system in a real recruitment environment.
Security
Do not commit API credentials or secrets.
Avoid:
GITHUB_TOKEN = "actual-token"
Use environment variables instead:
import osGITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
Recommended .gitignore entries:
.venv/
__pycache__/
*.pyc
.env
.streamlit/secrets.toml
Whether generated model files and database files should be committed depends on the project's deployment strategy.
Troubleshooting
GitHub API Rate Limit
If candidate collection returns no profiles or reports a rate-limit error, configure a valid GITHUB_TOKEN.
Verify:
python -c "import os; print(bool(os.getenv('GITHUB_TOKEN')))"
Model Feature Mismatch
If prediction reports:
Missing model features
the trained model and preprocessing pipeline are not using the same feature set.
Ensure that:
Training preprocessing
        =
Prediction preprocessing
The same feature engineering logic and feature order used during model training must also be used when making predictions.
Empty Candidate Database
Check:
python -c "from utils.database import get_all_candidate_profiles; print(len(get_all_candidate_profiles()))"
If necessary, import the processed candidate dataset:
python -m utils.import_candidates
Database Path
The database location can be checked with:
python -c "from utils.database import DB_PATH; print(DB_PATH)"
Make sure all parts of the application use the same SQLite database.
Future Improvements
Possible extensions include:
Additional candidate data sources
Kaggle integration
Stack Overflow integration
Resume upload and analysis
Job-specific ML models
Candidate skill extraction
Automated coding challenge evaluation
Recruiter authentication
Candidate authentication
Role-based access control
Email notifications
Model explainability
Bias and fairness analysis
Docker deployment
Cloud database support
CI/CD pipeline
REST API backend
More comprehensive automated testing
Academic Purpose
This project demonstrates concepts from advanced Python and applied data science, including:
Object-oriented programming
Modular software architecture
API integration
Data collection
pandas data processing
Feature engineering
Machine learning
Model serialization
SQLite database integration
Exception handling
Environment variables
Streamlit application development
Git and collaborative development
Contributors
Developed collaboratively by the PySquad Doodle project team.
Contributors can be viewed through the repository's GitHub contributor history.