# HushHush Recruiter — ML-Powered Recruitment System
*(Repository: team-pysquad-doodle-recruitment-system)*

HushHush Recruiter is a Python-based recruitment management system that combines GitHub candidate data, data preprocessing, machine learning, and coding challenge assessment to simulate an end-to-end technical recruitment workflow. 

The system collects public candidate information from GitHub, preprocesses and engineers candidate features, stores profiles in SQLite, performs ML-based initial screening, and allows shortlisted candidates to proceed to a coding challenge before a final recruitment decision is made. The application includes an interactive Streamlit dashboard for recruiters and a candidate application portal.

---

## Project Overview

Traditional recruitment often requires recruiters to manually review candidate profiles before deciding who should proceed to a technical assessment. This project demonstrates how Python, machine learning, APIs, databases, and an interactive web application can be combined to create a simplified automated recruitment pipeline.

**The Workflow:**
`GitHub Data Collection` ➔ `Data Preprocessing` ➔ `Feature Engineering` ➔ `SQLite Candidate Database` ➔ `Candidate Application` ➔ `ML Screening` ➔ `Coding Challenge` ➔ `Final Recruitment Decision`

---

## Key Features

### GitHub Candidate Data Collection
Candidate profiles are collected using the GitHub REST API. The data collection module supports bulk candidate collection, pagination using GitHub user IDs, continuing collection after the latest stored candidate, individual GitHub username lookup, and configurable numbers of candidates per collection. Authenticated GitHub API requests are made using a `GITHUB_TOKEN`. The dashboard also allows recruiters to collect additional candidates directly from the Streamlit interface.

### Data Preprocessing
Raw GitHub API data is cleaned before being used by the system. The preprocessing pipeline handles missing values, duplicate GitHub accounts, string normalization, numeric conversion, boolean encoding, date parsing, invalid values, and GitHub username normalization. The preprocessing pipeline can operate directly on pandas DataFrames, allowing newly collected GitHub candidates to be processed without requiring intermediate CSV files.

### Feature Engineering
Additional features are generated from candidate GitHub activity, including: repository-to-follower ratio, engagement score, high-profile indicator, repository activity, followers, following, public gists, profile information, and engineered ML features. 

> **Example:** `engagement_score = (0.6 * public_repos) + (0.4 * followers)`

These features provide the machine learning pipeline with additional information beyond the raw GitHub profile fields.

### Machine Learning Screening
When a candidate submits their GitHub username through the Candidate Portal, the system retrieves their profile information and performs an initial ML screening. The model produces a hire probability used to determine whether the candidate should proceed to the technical assessment stage (e.g., GitHub Username: *candidate123* | ML Hire Probability: *93.7%* | Screening Result: *SHORTLISTED*). Candidates who pass the screening stage are added to the coding challenge queue.

### Candidate Application Portal
Candidates can submit their GitHub username through the application portal. The system then retrieves the candidate profile, preprocesses the profile, generates ML features, runs the trained model, calculates hire probability, determines the screening status, stores the application in SQLite, and invites shortlisted candidates to the coding challenge stage. Duplicate applications can be handled through the database layer.

### Coding Challenge Simulation
Shortlisted candidates proceed to a simulated technical interview. Recruiters can select a pending candidate and assign a coding challenge score. The interface displays the candidate's GitHub username, ML screening result, ML hire probability, coding challenge score, and the predicted/final recruitment decision. This allows the project to simulate the second stage of the recruitment process.

### Combined Recruitment Evaluation
The final decision combines information from both stages of the recruitment process to prevent the final decision from depending entirely on one coding score, allowing strong GitHub profiles to contribute to the overall assessment. 

**Weighted Evaluation:**
*   **ML Screening:** 40%
*   **Coding Challenge:** 60%
*   **Technical minimum:** a coding score below 4/10 results in REJECT regardless of the ML score

**Decision thresholds:** combined score ≥ 80% → HIRE · ≥ 60% → REVIEW · otherwise REJECT

*(Note: The scoring system in this project is a simulation for educational purposes and should not be interpreted as a production hiring methodology.)*

---

## Recruitment Pipeline

1. **Stage 1 — Candidate Data:** GitHub candidate profiles are collected using the GitHub API.
2. **Stage 2 — Preprocessing:** Raw candidate information is cleaned and standardized.
3. **Stage 3 — Feature Engineering:** Additional ML-ready features are calculated from GitHub profile information.
4. **Stage 4 — Candidate Database:** Processed profiles are stored in SQLite.
5. **Stage 5 — Candidate Application:** A candidate enters their GitHub username through the Streamlit application portal.
6. **Stage 6 — ML Screening:** The trained model evaluates the candidate and generates a hire probability. Candidates are classified into screening outcomes such as SHORTLISTED or REJECTED.
7. **Stage 7 — Coding Challenge:** Shortlisted candidates complete a simulated coding challenge.
8. **Stage 8 — Final Decision:** The coding challenge and ML assessment are used to produce the final recruitment outcome (HIRE, REVIEW, or REJECT).

---

## Application Pages

| Page | Description | Key Features / Metrics |
| :--- | :--- | :--- |
| **Dashboard** | Overview of the recruitment system. | Candidate profiles, applications, shortlisted candidates, pending coding challenges, hired/rejected candidates, and candidate data collection interface. |
| **Analytics** | Visual analysis of candidate and recruitment data. | Understand candidate characteristics, screening results, and recruitment outcomes. |
| **All Candidates** | Displays candidate profiles stored in the recruitment database. | Candidate search, profile filtering, candidate statistics, GitHub profile information, repository counts, followers, following, and high-profile classification. |
| **Applications** | Tracks candidates through the recruitment pipeline. | GitHub Username, ML Screening, ML Score, Coding Score, Final Decision, and Applied At timestamp. |
| **Candidate Portal** | Interface for candidates to apply. | Submit GitHub username, perform initial ML screening, and inform candidates of their progression status. |
| **Coding Challenge** | Technical assessment simulation for recruiters. | Select a shortlisted candidate, review ML probability, assign a coding score, calculate the final assessment, and store the result. |
| **About** | Project documentation. | Information about the project, workflow, technologies, and system objectives. |

---

## Data Privacy (GDPR)

The problem statement requires the system to respect data privacy when analyzing publicly available data points. Publicly accessible data is still personal data under the GDPR, so the system applies the following principles:

**Data minimization (Art. 5(1)(c)):** The screening model only needs activity metrics (repositories, gists, followers, following, account age). PII columns returned by the GitHub API — `name`, `email`, `location`, `bio`, `twitter_username`, `company` — are stripped at every persistence boundary by `drop_pii()` in `src/data_contract.py`, so they are never written to the raw CSV, the processed CSV, or the SQLite database. The database schema does not even contain these columns; a schema migration automatically scrubs them from databases created before this change.

**Lawful basis (Art. 6(1)(f)):** Processing rests on legitimate interest — evaluating publicly shared professional activity for recruitment, comparable to a recruiter viewing a public profile. Only the minimal data needed for that purpose is retained.

**Identification and contact:** The GitHub `login` is retained because it is strictly necessary to identify, screen, and contact a candidate. Any profile URL can be derived from it on demand rather than stored.

**Retention:** Candidate profiles are kept only for the duration of the recruitment simulation and can be fully removed by deleting `data/` contents. A production system would add defined retention periods, a right-to-erasure workflow, and candidate notification at first contact (Art. 14).

*(This is a student project; the measures above demonstrate privacy-by-design principles rather than a complete GDPR compliance program.)*

---

## Technology Stack

| Category | Technologies Used |
| :--- | :--- |
| **Core** | Python, pandas, NumPy, SQLite |
| **Machine Learning** | scikit-learn, Serialized trained model files |
| **Data Collection** | GitHub REST API, Requests module |
| **Frontend** | Streamlit |
| **Database** | SQLite |
| **Development** | Git, GitHub, VS Code |

---

## Project Structure

```text
team-pysquad-doodle-recruitment-system/
│
├── data/
│   ├── raw/
│   │   └── candidates_raw.csv
│   ├── processed/
│   │   └── candidates_processed.csv
│   └── database/
│       └── recruitment.db
│
├── frontend/
│   ├── app.py
│   ├── components/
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
├── notebooks/
├── src/
│   ├── data_collection/
│   │   ├── data_collectory.py
│   │   └── sources/
│   │       └── github_source.py
│   ├── preprocessing/
│   │   └── pre_processor.py
│   └── models/
│
├── tests/
├── utils/
│   ├── database.py
│   └── import_candidates.py
│
├── main.py
├── requirements.txt
├── .gitignore
└── README.md