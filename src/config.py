"""Membaca configs/data.yaml."""
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]


def load_config(path=None):
    path = Path(path) if path else ROOT / "configs" / "data.yaml"
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)
