from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, Dict

import pandas as pd


class MapEngine(ABC):
    """Abstract map engine interface for building and exporting maps."""

    def __init__(self, height: int = 600, config: Dict[str, Any] | None = None) -> None:
        self.height = height
        self.config = config or {}

    @abstractmethod
    def create_blank(self) -> Any:
        """Create a blank map object."""

    @abstractmethod
    def create_with_data(self, data_name_to_df: Dict[str, pd.DataFrame]) -> Any:
        """Create a map with data layers."""

    @abstractmethod
    def save_html(self, map_obj: Any, file_name: str, read_only: bool = True) -> None:
        """Persist the map to an HTML file."""


class KeplerEngine(MapEngine):
    def __init__(self, height: int = 600, config: Dict[str, Any] | None = None) -> None:
        super().__init__(height=height, config=config)
        from keplergl import KeplerGl  # import lazily to avoid hard dependency at import time

        self._KeplerGl = KeplerGl

    def create_blank(self) -> Any:
        return self._KeplerGl(height=self.height)

    def create_with_data(self, data_name_to_df: Dict[str, pd.DataFrame]) -> Any:
        return self._KeplerGl(height=self.height, data=data_name_to_df, config=self.config or None)

    def save_html(self, map_obj: Any, file_name: str, read_only: bool = True) -> None:
        map_obj.save_to_html(file_name=file_name, read_only=read_only)
