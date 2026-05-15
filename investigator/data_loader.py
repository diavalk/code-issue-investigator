from __future__ import annotations

import json
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"


def _load_json(file_name: str):
    with (DATA_DIR / file_name).open("r", encoding="utf-8") as handle:
        return json.load(handle)


def load_issues() -> list[dict]:
    return _load_json("issues.json")


def load_logs() -> list[dict]:
    return _load_json("logs.json")


def load_code_index() -> list[dict]:
    return _load_json("code_index.json")
