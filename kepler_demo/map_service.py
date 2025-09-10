from __future__ import annotations

from typing import Any, Dict, Optional

import pandas as pd

from .engines import KeplerEngine, MapEngine


class MapService:
    """Service for creating and saving maps via pluggable engines."""

    def __init__(
        self,
        engine: Optional[MapEngine] = None,
        *,
        height: int = 600,
        config: Optional[Dict[str, Any]] = None,
    ) -> None:
        self.engine = engine or KeplerEngine(height=height, config=config)

    def create_blank_map(self) -> Any:
        return self.engine.create_blank()

    def create_map(self, data: Dict[str, pd.DataFrame]) -> Any:
        return self.engine.create_with_data(data)

    def save_html(self, map_obj: Any, file_name: str, read_only: bool = True) -> None:
        self.engine.save_html(map_obj, file_name, read_only=read_only)


