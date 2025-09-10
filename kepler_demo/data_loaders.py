from __future__ import annotations

from pathlib import Path
from typing import Optional, Union

import pandas as pd


DEFAULT_SF_TREES_URL = (
    "https://raw.githubusercontent.com/ajdavis-sf/sf-datasets/main/street-tree-list.csv"
)


def load_csv(path: Union[str, Path], **read_csv_kwargs) -> pd.DataFrame:
    """Load a CSV from a filesystem path into a DataFrame."""
    return pd.read_csv(path, **read_csv_kwargs)


def load_sf_trees(
    url: str = DEFAULT_SF_TREES_URL, fallback_path: Optional[Union[str, Path]] = None
) -> pd.DataFrame:
    """Load the San Francisco trees dataset from URL with optional local fallback."""
    try:
        return pd.read_csv(url)
    except Exception:
        if fallback_path is None:
            raise
        return pd.read_csv(fallback_path)


def prepare_sf_trees(df: pd.DataFrame) -> pd.DataFrame:
    """Select and rename relevant columns for visualization, dropping missing rows."""
    wanted_columns = ["latitude", "longitude", "qSpecies", "qSiteInfo", "TreeID", "qAddress", "SiteOrder"]
    existing_columns = [c for c in wanted_columns if c in df.columns]
    cleaned = df.loc[:, existing_columns].dropna()
    rename_map = {"qSpecies": "Species", "qSiteInfo": "SiteInfo"}
    return cleaned.rename(columns=rename_map)


