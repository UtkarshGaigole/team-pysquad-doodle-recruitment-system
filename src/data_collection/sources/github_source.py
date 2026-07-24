"""
GitHub Data Source

Responsible for fetching candidate data from the GitHub API.
"""

import requests
import pandas as pd
import time

BASE_URL = "https://api.github.com"

# Optional: Add your GitHub Personal Access Token
GITHUB_TOKEN = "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"

HEADERS = {}

if GITHUB_TOKEN:
    HEADERS["Authorization"] = f"Bearer {GITHUB_TOKEN}"


class GitHubSource:
    """
    GitHub implementation of the candidate data source.
    """

    def __init__(self, per_page=30):
        self.per_page = per_page

    def _get_users(self):
        """
        Fetch a list of GitHub users.
        """
        url = f"{BASE_URL}/users?per_page={self.per_page}"

        response = requests.get(url, headers=HEADERS, timeout=10)
        response.raise_for_status()

        return response.json()

    def _get_user_details(self, username):
        """
        Fetch detailed information for a GitHub user.
        """
        url = f"{BASE_URL}/users/{username}"

        response = requests.get(url, headers=HEADERS, timeout=10)
        response.raise_for_status()

        return response.json()

    def fetch_candidates(self) -> pd.DataFrame:
        """
        Fetch candidate information from GitHub.

        Returns:
            pd.DataFrame
        """

        users = self._get_users()

        all_candidates = []

        print(f"Found {len(users)} GitHub users")

        for i, user in enumerate(users, start=1):

            username = user["login"]

            print(f"[{i}/{len(users)}] Fetching {username}")

            try:

                details = self._get_user_details(username)

                # Store ALL returned attributes
                all_candidates.append(details)

                # Respect GitHub rate limits
                time.sleep(0.5)

            except requests.exceptions.RequestException as e:

                print(f"Error fetching {username}: {e}")

        return pd.json_normalize(all_candidates)