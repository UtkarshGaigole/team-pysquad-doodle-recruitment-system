"""
Candidate Data Collector

Acts as the orchestrator for collecting candidate data from
different sources (GitHub, Kaggle, Stack Overflow, etc.).

Two flows:
    - Bulk:   ``collector.collect()``          -> DataFrame, then ``collector.save(df)``
    - Single: ``collector.collect("octocat")`` -> DataFrame in memory, never saved

Run bulk collection from the project root with:
    python -m src.data_collection.data_collector
"""

import os

import pandas as pd

from .sources.github_source import GitHubSource

OUTPUT_PATH = "data/raw/candidates_raw.csv"


class DataCollector:
    """Generic data collection controller.

    Any source passed to this class must implement::

        fetch_candidates(usernames=None) -> pd.DataFrame
    """

    def __init__(self, source):
        self.source = source

    def collect(self, usernames: str | list[str] | None = None) -> pd.DataFrame:
        """Fetch candidate data from the configured source.

        Parameters
        ----------
        usernames : str | list[str] | None, optional
            If ``None``, performs bulk collection. If a username or list
            of usernames is provided, fetches only those users and
            returns the data purely in memory — ``collect`` never writes
            to disk; persisting is an explicit, separate call to
            :meth:`save`.

        Returns
        -------
        pd.DataFrame
            Candidate data (empty DataFrame if nothing was fetched).
        """
        print(f"Collecting data using {self.source.__class__.__name__}...")

        df = self.source.fetch_candidates(usernames=usernames)

        print(f"Collected {len(df)} candidate(s).")

        return df

    def save(self, df: pd.DataFrame, output_path: str = OUTPUT_PATH) -> None:
        """Append collected data to the raw CSV.

        Creates parent directories if needed; writes the header only
        when the file does not exist yet. Empty DataFrames are skipped
        so a failed fetch can't append a stray header-only block.
        """
        if df.empty:
            print("Nothing to save (empty DataFrame).")
            return

        parent = os.path.dirname(output_path)
        if parent:
            os.makedirs(parent, exist_ok=True)

        df.to_csv(
            output_path,
            mode="a",
            header=not os.path.exists(output_path),
            index=False,
        )

        print(f"Data saved to {output_path}")


def main() -> None:
    """Bulk collection entry point: fetch and append to the raw CSV."""
    source = GitHubSource(per_page=30)
    collector = DataCollector(source)

    df = collector.collect()
    collector.save(df)


if __name__ == "__main__":
    main()