from __future__ import annotations

import argparse
from pathlib import Path
from typing import List, Optional

from .config import load_keplergl_config
from .data_loaders import load_csv, load_sf_trees, prepare_sf_trees
from .engines import KeplerEngine
from .map_service import MapService


def _add_common_args(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--config",
        type=str,
        default="./data/sftrees/config.json",
        help="Path to KeplerGL config JSON (default: ./data/sftrees/config.json)",
    )
    parser.add_argument(
        "--height",
        type=int,
        default=600,
        help="Map height in pixels (default: 600)",
    )


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Generate maps with pluggable engines")
    subparsers = parser.add_subparsers(dest="command", required=True)

    # blank
    blank = subparsers.add_parser("blank", help="Create a blank map (no data)")
    _add_common_args(blank)
    blank.add_argument(
        "--engine",
        choices=["kepler", "folium"],
        default="kepler",
        help="Map engine to use (default: kepler)",
    )
    blank.add_argument(
        "--output",
        type=str,
        default="map_with_data.html",
        help="Output HTML file (default: map_with_data.html)",
    )

    # csv
    csv_cmd = subparsers.add_parser("csv", help="Create a map from a CSV file")
    _add_common_args(csv_cmd)
    csv_cmd.add_argument("--csv", type=str, required=True, help="Path to CSV file")
    csv_cmd.add_argument(
        "--name",
        type=str,
        default="dataset",
        help="Dataset name shown in KeplerGL (default: dataset)",
    )
    csv_cmd.add_argument(
        "--output",
        type=str,
        default="empty_map.html",
        help="Output HTML file (default: empty_map.html)",
    )

    # sf-trees
    trees = subparsers.add_parser("sf-trees", help="Create SF trees map")
    _add_common_args(trees)
    trees.add_argument(
        "--url",
        type=str,
        default=(
            "https://raw.githubusercontent.com/ajdavis-sf/sf-datasets/main/street-tree-list.csv"
        ),
        help="URL for the SF trees dataset",
    )
    trees.add_argument(
        "--fallback",
        type=str,
        default="./data/sftrees/data.csv",
        help="Fallback CSV path if URL is unavailable (default: ./data/sftrees/data.csv)",
    )
    trees.add_argument(
        "--output",
        type=str,
        default="sf_trees_map.html",
        help="Output HTML file (default: sf_trees_map.html)",
    )
    trees.add_argument(
        "--engine",
        choices=["kepler", "folium"],
        default="kepler",
        help="Map engine to use (default: kepler)",
    )

    # all
    all_cmd = subparsers.add_parser("all", help="Generate all maps")
    _add_common_args(all_cmd)
    all_cmd.add_argument(
        "--engine",
        choices=["kepler", "folium"],
        default="kepler",
        help="Map engine to use (default: kepler)",
    )

    args = parser.parse_args(argv)

    # Load config if provided
    config = load_keplergl_config(args.config) if getattr(args, "config", None) else None

    def make_service(engine_name: str) -> MapService:
        engine = KeplerEngine(height=args.height, config=config)
        return MapService(engine=engine)

    if args.command == "blank":
        service = make_service(args.engine)
        m = service.create_blank_map()
        service.save_html(m, args.output, read_only=True)
        return 0

    if args.command == "csv":
        service = make_service(args.engine)
        df = load_csv(args.csv)
        m = service.create_map({args.name: df})
        service.save_html(m, args.output, read_only=True)
        return 0

    if args.command == "sf-trees":
        service = make_service(args.engine)
        df = load_sf_trees(url=args.url, fallback_path=args.fallback)
        prepared = prepare_sf_trees(df)
        m = service.create_map({"San_Francisco_Trees": prepared})
        service.save_html(m, args.output, read_only=True)
        return 0

    if args.command == "all":
        service = make_service(args.engine)
        # 1) blank (replicates original map_with_data.html)
        m1 = service.create_blank_map()
        service.save_html(m1, "map_with_data.html", read_only=True)

        # 2) csv based on local sftrees CSV (replicates original empty_map.html)
        df_local = load_csv("./data/sftrees/data.csv")
        m2 = service.create_map({"sftrees": df_local})
        service.save_html(m2, "empty_map.html", read_only=True)

        # 3) sf trees with URL + fallback and cleaned columns
        df_trees = load_sf_trees(fallback_path="./data/sftrees/data.csv")
        prepared = prepare_sf_trees(df_trees)
        m3 = service.create_map({"San_Francisco_Trees": prepared})
        service.save_html(m3, "sf_trees_map.html", read_only=True)
        return 0

    parser.error("Unknown command")
    return 2


