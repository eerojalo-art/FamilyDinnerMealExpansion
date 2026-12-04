"""Load and save the household JSON file."""

from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path

from .models import Household

TEMPLATE = {
    "members": ["parent", "child"],
    "rotation": [
        "spaghetti-bolognese",
        "chicken-nuggets-fries",
        "beef-tacos",
        "mac-and-cheese",
        "cheese-pizza",
    ],
    "nights": {"mon": 30, "tue": 25, "wed": 30, "thu": 25, "fri": 30, "sat": 60, "sun": 45},
    "new_meals_per_week": 1,
    "avoid": [],
    "safe_sides": ["apple slices", "buttered peas"],
    "custom_meals": [],
}


TEMPLATE_FI = {
    "members": ["aikuinen", "lapsi"],
    "country": "FI",
    "rotation": [
        "makaronilaatikko",
        "jauhelihakastike-perunat",
        "lihapullat-muusi",
        "kalapuikot-muusi",
        "beef-tacos",
        "makkarakeitto",
    ],
    "nights": {"mon": 30, "tue": 30, "wed": 30, "thu": 30, "fri": 30, "sat": 60, "sun": 60},
    "new_meals_per_week": 1,
    "avoid": [],
    "safe_sides": ["kurkkutikut", "ruisleipä"],
    "custom_meals": [],
}
TEMPLATES = {"": TEMPLATE, "FI": TEMPLATE_FI}


def load_household(path: str | os.PathLike) -> Household:
    path = Path(path)
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise ValueError(f"{path} not found; create one with `init {path}`") from None
    except json.JSONDecodeError as exc:
        raise ValueError(f"{path} is not valid JSON: {exc}") from None
    try:
        return Household.from_dict(data)
    except KeyError as exc:
        raise ValueError(f"{path} is missing required field {exc}") from None


def save_household(household: Household, path: str | os.PathLike) -> None:
    """Write atomically so an interrupted save never corrupts the file."""
    path = Path(path)
    payload = json.dumps(household.to_dict(), indent=2) + "\n"
    fd, tmp = tempfile.mkstemp(dir=path.parent or ".", prefix=f".{path.name}.", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(payload)
        os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


def write_template(path: str | os.PathLike, force: bool = False, country: str = "") -> None:
    path = Path(path)
    if country not in TEMPLATES:
        raise ValueError(f"no starter template for country {country!r}; use one of {sorted(TEMPLATES)}")
    if path.exists() and not force:
        raise ValueError(f"{path} already exists; pass --force to overwrite")
    save_household(Household.from_dict(TEMPLATES[country]), path)
