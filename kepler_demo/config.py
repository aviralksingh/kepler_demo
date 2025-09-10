from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, Union


def load_keplergl_config(config_path: Union[str, Path]) -> Dict[str, Any]:
    """Load a KeplerGL configuration JSON file.

    The file may either be a full Kepler configuration object or an object with a
    top-level "config" key. This function normalizes by returning the config dict.
    """
    path = Path(config_path)
    if not path.exists():
        raise FileNotFoundError(f"Config file not found: {path}")

    with path.open("r", encoding="utf-8") as f:
        raw = json.load(f)

    # Support both raw config or {"config": {...}}
    if isinstance(raw, dict) and "config" in raw and isinstance(raw["config"], dict):
        return raw["config"]
    if isinstance(raw, dict):
        return raw

    raise ValueError("Invalid config file format: expected a JSON object")


