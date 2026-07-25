"""
GitHub Data Source
Responsible for fetching candidate data from the GitHub API.
"""
import os
import time
import requests
import pandas as pd
BASE_URL = "https://api.github.com"
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")  # Recommended
#print("Token loaded:", GITHUB_TOKEN is not None)
HEADERS = {
   "Accept": "application/vnd.github+json"
}
if GITHUB_TOKEN:
   HEADERS["Authorization"] = f"Bearer {GITHUB_TOKEN}"

class GitHubSource:
   """
   GitHub implementation of the candidate data source.
   """
   def __init__(self, total_users=500, per_page=100):
       self.total_users = total_users
       self.per_page = min(per_page, 100)   # GitHub max = 100
   def _get_users(self, since=0):
       """
       Fetch a batch of GitHub users.
       """
       url = (
           f"{BASE_URL}/users"
           f"?per_page={self.per_page}"
           f"&since={since}"
       )
       response = requests.get(url, headers=HEADERS, timeout=10)
       response.raise_for_status()
       return response.json()
   def _get_user_details(self, username):
       """
       Fetch complete profile of a GitHub user.
       """
       url = f"{BASE_URL}/users/{username}"
       response = requests.get(url, headers=HEADERS, timeout=10)
       response.raise_for_status()
       return response.json()
   def fetch_candidates(self, usernames=None):
       """
       Fetch candidate information from GitHub.
       """
       all_candidates = []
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
                   f"[{len(all_candidates)+1}/{self.total_users}] "
                   f"Fetching {username}"
               )
               try:
                   details = self._get_user_details(username)
                   # Store ALL GitHub profile fields
                   all_candidates.append(details)
                   time.sleep(0.5)
               except requests.exceptions.RequestException as e:
                   print(f"Error fetching {username}: {e}")
           # Continue from the last user ID
           since = users[-1]["id"]
       print(f"\nCollected {len(all_candidates)} candidates.")
       return pd.json_normalize(all_candidates)