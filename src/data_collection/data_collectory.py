"""
Candidate Data Collector

Acts as the orchestrator for collecting candidate data from
different sources (GitHub, Kaggle, Stack Overflow, etc.).
"""

import os
import pandas as pd

from .sources.github_source import GitHubSource


OUTPUT_PATH = "data/raw/candidates_raw.csv"


class DataCollector:
    """
    Generic data collection controller.

    Any source passed to this class must implement:
        fetch_candidates()
    """

    def __init__(self, source):
        self.source = source

    def collect(self, usernames=None) -> pd.DataFrame:
        """
        Fetch candidate data from the configured source.

        Parameters
        ----------
        usernames : str | list[str] | None, optional
            If None, performs bulk collection.
            If a username or list of usernames is provided,
            fetches only those users and returns the data
            as a DataFrame without saving it.

        Returns
        -------
        pd.DataFrame
            Candidate data.
        """

        print(f"Collecting data using {self.source.__class__.__name__}...")

        df = self.source.fetch_candidates(usernames=usernames)

        print(f"Collected {len(df)} candidate(s).")

        return df

    def save(self, df: pd.DataFrame, output_path: str = OUTPUT_PATH):
        """
        Save collected data to CSV.
        """

        os.makedirs(os.path.dirname(output_path), exist_ok=True)

        df.to_csv(
            output_path,
            mode="a",
            header=not os.path.exists(output_path),
            index=False,
        )

        print(f"Data saved to {output_path}")


def main():
    source = GitHubSource(per_page=30)

    collector = DataCollector(source)

    df = collector.collect()

    collector.save(df)


if __name__ == "__main__":
    main()
    
    
'''
To run command team-pysquad-doodle-recruitment-system> python -m src.data_collection.data_collector

'''
