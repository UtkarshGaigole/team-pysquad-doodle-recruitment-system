"""
GitHub Data Source

Responsible for fetching candidate profile data from the GitHub API.

Supports:
- Bulk candidate collection
- Collection starting after a specific GitHub user ID
- Individual username lookup
- Multiple username lookup
"""

import os
import time

import pandas as pd
import requests


BASE_URL = "https://api.github.com"

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")

HEADERS: dict[str, str] = {
    "Accept": "application/vnd.github+json",
}

if GITHUB_TOKEN:
    HEADERS["Authorization"] = f"Bearer {GITHUB_TOKEN}"


class GitHubSource:
    """GitHub implementation of the candidate data source."""

    def __init__(
        self,
        total_users: int = 500,
        per_page: int = 100,
        since: int = 0,
    ):
        self.total_users = total_users
        self.per_page = min(per_page, 100)
        self.since = since

    def _get_users(
        self,
        since: int = 0,
    ) -> list[dict]:
        """Fetch a batch of GitHub users after a given GitHub ID."""

        url = (
            f"{BASE_URL}/users"
            f"?per_page={self.per_page}"
            f"&since={since}"
        )

        print(
            f"GitHub request starting after ID: {since}"
        )

        response = requests.get(
            url,
            headers=HEADERS,
            timeout=10,
        )

        response.raise_for_status()

        return response.json()

    def _get_user_details(
        self,
        username: str,
    ) -> dict:
        """Fetch the complete GitHub profile for one user."""

        url = f"{BASE_URL}/users/{username}"

        response = requests.get(
            url,
            headers=HEADERS,
            timeout=10,
        )

        response.raise_for_status()

        return response.json()

    def fetch_candidates(
        self,
        usernames: str | list[str] | None = None,
    ) -> pd.DataFrame:
        """
        Fetch candidate profiles.

        If usernames is None:
            Perform bulk collection.

        If a username or list of usernames is provided:
            Fetch only those specific users.
        """

        if usernames is not None:
            return self._fetch_by_usernames(
                usernames
            )

        return self._fetch_bulk()

    def _fetch_by_usernames(
        self,
        usernames: str | list[str],
    ) -> pd.DataFrame:
        """Fetch one or more specific GitHub users."""

        if isinstance(usernames, str):
            usernames = [usernames]

        candidates: list[dict] = []

        total = len(usernames)

        for index, username in enumerate(
            usernames,
            start=1,
        ):

            username = username.strip()

            if not username:
                continue

            print(
                f"[{index}/{total}] "
                f"Fetching {username}"
            )

            try:

                candidate = self._get_user_details(
                    username
                )

                # Organizations cannot be recruited as candidates.
                if candidate.get("type") != "User":

                    print(
                        f"Warning: '{username}' is a "
                        f"{candidate.get('type', 'unknown')} "
                        f"account, not an individual "
                        f"candidate. Skipping."
                    )

                    if index < total:
                        time.sleep(0.5)

                    continue

                candidates.append(
                    candidate
                )

                if index < total:
                    time.sleep(0.5)

            except requests.exceptions.HTTPError as e:

                status_code = (
                    e.response.status_code
                    if e.response is not None
                    else None
                )

                if status_code == 404:

                    print(
                        f"Warning: GitHub user "
                        f"'{username}' was not found."
                    )

                elif status_code == 403:

                    print(
                        "Warning: GitHub API request "
                        "was forbidden. The API rate "
                        "limit may have been reached."
                    )

                else:

                    print(
                        f"Warning: could not fetch "
                        f"{username}: {e}"
                    )

            except requests.exceptions.RequestException as e:

                print(
                    f"Warning: could not fetch "
                    f"{username}: {e}"
                )

        print(
            f"\nCollected "
            f"{len(candidates)} candidate(s)."
        )

        if not candidates:
            return pd.DataFrame()

        return pd.json_normalize(
            candidates
        )

    def _fetch_bulk(self) -> pd.DataFrame:
        """
        Fetch GitHub candidates in bulk.

        Collection begins after self.since.

        This allows the application to continue collecting
        candidates after the highest GitHub ID already stored
        in the database.
        """

        all_candidates: list[dict] = []

        since = self.since

        print(
            f"Starting bulk collection after "
            f"GitHub ID: {since}"
        )

        while len(all_candidates) < self.total_users:

            try:

                users = self._get_users(
                    since
                )

            except requests.exceptions.HTTPError as e:

                status_code = (
                    e.response.status_code
                    if e.response is not None
                    else None
                )

                if status_code == 403:

                    print(
                        "\nGitHub API rate limit reached "
                        "or request was forbidden."
                    )

                else:

                    print(
                        f"\nGitHub API error: {e}"
                    )

                break

            except requests.exceptions.RequestException as e:

                print(
                    f"\nCould not connect to GitHub: {e}"
                )

                break

            if not users:

                print(
                    "No additional GitHub users found."
                )

                break

            print(
                f"\nFetched batch of "
                f"{len(users)} users"
            )

            for user in users:

                if len(all_candidates) >= self.total_users:
                    break

                # Organizations cannot be recruited as candidates.
                # The /users listing already includes the account
                # type, so skip them before spending an API call
                # on their full profile.
                if user.get("type") != "User":

                    print(
                        f"Skipping "
                        f"{user.get('login', '<unknown>')} "
                        f"(account type: "
                        f"{user.get('type', 'unknown')})"
                    )

                    continue

                username = user.get("login")

                if not username:
                    continue

                print(
                    f"[{len(all_candidates) + 1}/"
                    f"{self.total_users}] "
                    f"Fetching {username}"
                )

                try:

                    candidate = (
                        self._get_user_details(
                            username
                        )
                    )

                    all_candidates.append(
                        candidate
                    )

                except requests.exceptions.HTTPError as e:

                    status_code = (
                        e.response.status_code
                        if e.response is not None
                        else None
                    )

                    if status_code == 404:

                        print(
                            f"User {username} "
                            f"no longer exists."
                        )

                    elif status_code == 403:

                        print(
                            "GitHub API rate limit "
                            "may have been reached."
                        )

                        if all_candidates:
                            return pd.json_normalize(
                                all_candidates
                            )

                        return pd.DataFrame()

                    else:

                        print(
                            f"Error fetching "
                            f"{username}: {e}"
                        )

                except requests.exceptions.RequestException as e:

                    print(
                        f"Error fetching "
                        f"{username}: {e}"
                    )

                time.sleep(0.5)

            new_since = users[-1].get("id")

            if new_since is None:

                print(
                    "Could not determine the next "
                    "GitHub user ID."
                )

                break

            if new_since == since:

                print(
                    "GitHub pagination did not advance. "
                    "Stopping collection."
                )

                break

            since = new_since

        print(
            f"\nCollected "
            f"{len(all_candidates)} candidates."
        )

        if not all_candidates:
            return pd.DataFrame()

        return pd.json_normalize(
            all_candidates
        )