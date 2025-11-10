"""Utilities to locate and load Analicer configuration files."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict

# __file__ = .../scrapymony/src/analicer_core/config_loader.py
# parents[0] = analicer_core, parents[1] = src, parents[2] = scrapymony (project root)
PROJECT_ROOT = Path(__file__).resolve().parents[2]
CONFIG_DIR = PROJECT_ROOT / "config"


def get_config_path(filename: str) -> Path:
    """Return absolute path inside the config folder."""
    return CONFIG_DIR / filename


def load_json(path: Path) -> Dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def load_bot_config() -> Dict[str, Any]:
    """Load bot configuration from config/bot_config.json."""
    return load_json(get_config_path("bot_config.json"))
