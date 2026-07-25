"""
GitHub Data Source
Responsible for fetching candidate data from the GitHub API.
"""

import os
import time

import pandas as pd
import requests

BASE_URL = "https://api.github.com"
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")  # Recommended

HEADERS: dict[str, str] = {
    "Accept": "application/vnd.github+json",
}
if GITHUB_TOKEN:
    HEADERS["Authorization"] = f"Bearer {GITHUB_TOKEN}"


class GitHubSource:
    """GitHub implementation of the candidate data source.

    Supports two modes via :meth:`fetch_candidates`:
        - Bulk collection (``usernames=None``): pages through /users
          until ``total_users`` profiles are collected.
        - Targeted collection (``usernames="octocat"`` or a list):
          fetches only those users and returns them in memory — nothing
          is written to disk by this class in either mode.
    """

    def __init__(self, total_users: int = 500, per_page: int = 100):
        self.total_users = total_users
        self.per_page = min(per_page, 100)  # GitHub max = 100

    def _get_users(self, since: int = 0) -> list[dict]:
        """Fetch a batch of GitHub users (summary records)."""
        url = f"{BASE_URL}/users?per_page={self.per_page}&since={since}"
        response = requests.get(url, headers=HEADERS, timeout=10)
        response.raise_for_status()
        return response.json()

    def _get_user_details(self, username: str) -> dict:
        """Fetch the complete profile of a single GitHub user."""
        url = f"{BASE_URL}/users/{username}"
        response = requests.get(url, headers=HEADERS, timeout=10)
        response.raise_for_status()
        return response.json()

    def fetch_candidates(self, usernames: str | list[str] | None = None) -> pd.DataFrame:
        """Fetch candidate information from GitHub.

        Parameters
        ----------
        usernames : str | list[str] | None, optional
            - ``None`` (default): bulk collection of ``total_users``
              profiles by paging through the public /users endpoint.
            - A single username (``"octocat"``) or list of usernames:
              fetch exactly those profiles. Unknown users are skipped
              with a warning instead of aborting the whole fetch.

        Returns
        -------
        pd.DataFrame
            One row per successfully fetched profile (empty DataFrame if
            none succeeded). Purely in-memory — no file I/O.
        """
        if usernames is not None:
            return self._fetch_by_usernames(usernames)
        return self._fetch_bulk()

    # -----------------------------
    # Targeted mode
    # -----------------------------

    def _fetch_by_usernames(self, usernames: str | list[str]) -> pd.DataFrame:
        """Fetch specific users by login; returns an in-memory DataFrame."""
        if isinstance(usernames, str):
            usernames = [usernames]

        candidates: list[dict] = []
        for i, username in enumerate(usernames, start=1):
            print(f"[{i}/{len(usernames)}] Fetching {username}")
            try:
                candidates.append(self._get_user_details(username))
                if i < len(usernames):  # be polite between calls
                    time.sleep(0.5)
            except requests.exceptions.RequestException as e:
                print(f"Warning: could not fetch {username}: {e}")

        print(f"\nCollected {len(candidates)} candidate(s).")
        return pd.json_normalize(candidates)

    # -----------------------------
    # Bulk mode
    # -----------------------------

    def _fetch_bulk(self) -> pd.DataFrame:
        """Page through /users until ``total_users`` profiles are collected."""
        all_candidates: list[dict] = []
        since = 0

        while len(all_candidates) < self.total_users:
            users = self._get_users(since)
            if not users:
                break

            print(f"\nFetched batch of {len(users)} users")

            for user in users:
                if len(all_candidates) >= self.total_users:
                    break

                username = user["login"]
                print(
                    f"[{len(all_candidates) + 1}/{self.total_users}] "
                    f"Fetching {username}"
                )
                try:
                    all_candidates.append(self._get_user_details(username))
                    time.sleep(0.5)
                except requests.exceptions.RequestException as e:
                    print(f"Error fetching {username}: {e}")

            # Continue from the last user ID
            since = users[-1]["id"]

        print(f"\nCollected {len(all_candidates)} candidates.")
        return pd.json_normalize(all_candidates)