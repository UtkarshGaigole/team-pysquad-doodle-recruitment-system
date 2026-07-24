"""
GitHub Data Source

Responsible for fetching candidate data from GitHub.
"""

import requests
import pandas as pd
import time
from collections import Counter

BASE_URL = "https://api.github.com"

# Leave empty if you don't have one 
#Can add login total to avoid hitting requests limit
#Optional to add for larger requests
GITHUB_TOKEN = ""

HEADERS = {}

if GITHUB_TOKEN:
    HEADERS["Authorization"] = f"Bearer {GITHUB_TOKEN}"


class GitHubSource:

    def __init__(self, per_page=30):
        self.per_page = per_page


    def get_users(self):
        url = f"{BASE_URL}/users?per_page={self.per_page}"

        response = requests.get(url, headers=HEADERS, timeout=10)
        response.raise_for_status()

        return response.json()

 
    def get_user_details(self, username):

        url = f"{BASE_URL}/users/{username}"

        response = requests.get(url, headers=HEADERS, timeout=10)
        response.raise_for_status()

        return response.json()

    # ----------------------------------------------------
    # Repositories
    # ----------------------------------------------------

    def get_repositories(self, username):

        url = f"{BASE_URL}/users/{username}/repos?per_page=100"

        response = requests.get(url, headers=HEADERS, timeout=10)
        response.raise_for_status()

        return response.json()

    # ----------------------------------------------------
    # Aggregate Repository Statistics
    # ----------------------------------------------------

    def extract_repo_metrics(self, repos):

        total_stars = 0
        total_forks = 0
        total_watchers = 0
        total_open_issues = 0

        languages = Counter()

        for repo in repos:

            total_stars += repo.get("stargazers_count", 0)
            total_forks += repo.get("forks_count", 0)
            total_watchers += repo.get("watchers_count", 0)
            total_open_issues += repo.get("open_issues_count", 0)

            language = repo.get("language")

            if language:
                languages[language] += 1

        return {
            "total_stars": total_stars,
            "total_forks": total_forks,
            "total_watchers": total_watchers,
            "total_open_issues": total_open_issues,
            "languages": ", ".join(languages.keys())
        }

    # ----------------------------------------------------
    # Main Function
    # ----------------------------------------------------

    def fetch_candidates(self):

        users = self.get_users()

        candidates = []

        print(f"\nFound {len(users)} GitHub users\n")

        for index, user in enumerate(users, start=1):

            username = user["login"]

            print(f"[{index}/{len(users)}] Fetching {username}")

            try:

                profile = self.get_user_details(username)

                repos = self.get_repositories(username)

                repo_metrics = self.extract_repo_metrics(repos)

                candidate = {

                    # ---------------- Profile ---------------- #

                    "username": profile.get("login"),
                    "name": profile.get("name"),
                    "bio": profile.get("bio"),
                    "company": profile.get("company"),
                    "location": profile.get("location"),
                    "blog": profile.get("blog"),
                    "email": profile.get("email"),
                    "twitter": profile.get("twitter_username"),
                    "hireable": profile.get("hireable"),

                    # ---------------- Statistics ---------------- #

                    "followers": profile.get("followers"),
                    "following": profile.get("following"),
                    "public_repos": profile.get("public_repos"),
                    "public_gists": profile.get("public_gists"),

                    # ---------------- Dates ---------------- #

                    "created_at": profile.get("created_at"),
                    "updated_at": profile.get("updated_at"),

                    # ---------------- Repository Metrics ---------------- #

                    "total_stars": repo_metrics["total_stars"],
                    "total_forks": repo_metrics["total_forks"],
                    "total_watchers": repo_metrics["total_watchers"],
                    "total_open_issues": repo_metrics["total_open_issues"],
                    "languages": repo_metrics["languages"]

                }

                candidates.append(candidate)

                time.sleep(0.5)

            except requests.exceptions.RequestException as e:

                print(f"Error fetching {username}: {e}")

        return pd.DataFrame(candidates)