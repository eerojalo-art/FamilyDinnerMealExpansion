"""Core data types for the meal-expansion workflow (Issue #1004)."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

PROTEINS = frozenset({"red_meat", "poultry", "fish", "legumes", "tofu", "eggs", "dairy"})
PLANT_PROTEINS = frozenset({"legumes", "tofu"})
CARBS = frozenset({"refined", "whole_grain", "starchy_veg", "none"})
WHOLE_FOOD_CARBS = frozenset({"whole_grain", "starchy_veg"})
FORMATS = frozenset(
    {"pasta", "pizza", "tacos", "bowl", "finger_food", "sandwich", "soup", "sheet_pan", "breakfast",
     "casserole", "plate"}  # plate = meat/fish/veg + sauce + potatoes, the classic Nordic dinner
)
FLAVORS = frozenset(
    {"tomato", "cheesy", "tex_mex", "soy_ginger", "mild_curry", "crispy", "herby", "grilled", "sweet",
     "homestyle", "creamy"}
)
# Country code -> English name. "" means international meals only.
COUNTRIES = {"": "International", "FI": "Finland"}
# Ordered from worst to best; index is used as a score.
REACTIONS = ("refused", "tolerated", "accepted")


def _require(value: str, allowed: frozenset[str], what: str, meal_id: str) -> None:
    if value not in allowed:
        raise ValueError(f"meal {meal_id!r}: unknown {what} {value!r} (expected one of {sorted(allowed)})")


@dataclass(frozen=True)
class Meal:
    id: str
    name: str
    protein: str
    carb: str
    veg_servings: int
    prep_minutes: int
    format: str
    flavor: str
    deconstructable: bool = False  # can be served build-your-own / components separate
    tags: tuple[str, ...] = ()  # approximate allergen / dietary tags, e.g. "gluten", "peanut"
    name_fi: str = ""  # Finnish name; falls back to `name`
    countries: tuple[str, ...] = ()  # empty = international, offered everywhere

    def display_name(self, lang: str = "en") -> str:
        return self.name_fi if lang == "fi" and self.name_fi else self.name

    def __post_init__(self) -> None:
        if not self.id or not self.name:
            raise ValueError("meal id and name are required")
        _require(self.protein, PROTEINS, "protein", self.id)
        _require(self.carb, CARBS, "carb", self.id)
        _require(self.format, FORMATS, "format", self.id)
        _require(self.flavor, FLAVORS, "flavor", self.id)
        if self.veg_servings < 0:
            raise ValueError(f"meal {self.id!r}: veg_servings must be >= 0")
        if self.prep_minutes <= 0:
            raise ValueError(f"meal {self.id!r}: prep_minutes must be > 0")

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Meal":
        return cls(
            id=data["id"],
            name=data["name"],
            protein=data["protein"],
            carb=data["carb"],
            veg_servings=int(data["veg_servings"]),
            prep_minutes=int(data["prep_minutes"]),
            format=data["format"],
            flavor=data["flavor"],
            deconstructable=bool(data.get("deconstructable", False)),
            tags=tuple(data.get("tags", ())),
            name_fi=data.get("name_fi", ""),
            countries=tuple(data.get("countries", ())),
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "protein": self.protein,
            "carb": self.carb,
            "veg_servings": self.veg_servings,
            "prep_minutes": self.prep_minutes,
            "format": self.format,
            "flavor": self.flavor,
            "deconstructable": self.deconstructable,
            "tags": list(self.tags),
            "name_fi": self.name_fi,
            "countries": list(self.countries),
        }


@dataclass
class Exposure:
    week: int
    reactions: dict[str, str]  # member -> reaction

    def to_dict(self) -> dict[str, Any]:
        return {"week": self.week, "reactions": dict(self.reactions)}


@dataclass
class Trial:
    """Tracks repeated exposures to one new meal until it is adopted or retired."""

    meal_id: str
    exposures: list[Exposure] = field(default_factory=list)
    status: str = "trialing"  # trialing | adopted | retired

    @property
    def last_week(self) -> int | None:
        return self.exposures[-1].week if self.exposures else None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Trial":
        return cls(
            meal_id=data["meal_id"],
            exposures=[Exposure(int(e["week"]), dict(e["reactions"])) for e in data.get("exposures", [])],
            status=data.get("status", "trialing"),
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "meal_id": self.meal_id,
            "status": self.status,
            "exposures": [e.to_dict() for e in self.exposures],
        }


@dataclass
class Household:
    rotation: list[str]  # meal ids the family reliably eats ("the rut")
    members: list[str]
    nights: dict[str, int]  # night label -> minutes available to cook, in week order
    new_meals_per_week: int = 1
    country: str = ""  # adds that country's traditional meals; see COUNTRIES
    avoid: list[str] = field(default_factory=list)  # protein categories or tags to never suggest
    safe_sides: list[str] = field(default_factory=list)  # sides every member reliably eats
    custom_meals: list[Meal] = field(default_factory=list)
    baseline_rotation: list[str] = field(default_factory=list)  # snapshot of the rut, for metrics
    trials: dict[str, Trial] = field(default_factory=dict)
    history: list[dict[str, Any]] = field(default_factory=list)  # saved weekly plans

    def __post_init__(self) -> None:
        if not self.rotation:
            raise ValueError("rotation must list at least one meal the family already eats")
        if not self.members:
            raise ValueError("members must list at least one person")
        if len(set(self.members)) != len(self.members):
            raise ValueError("member names must be unique")
        if not self.nights:
            raise ValueError("nights must list at least one dinner night")
        if any(m <= 0 for m in self.nights.values()):
            raise ValueError("minutes available per night must be > 0")
        if self.new_meals_per_week < 0:
            raise ValueError("new_meals_per_week must be >= 0")
        if self.country not in COUNTRIES:
            raise ValueError(f"unknown country {self.country!r}; supported: {sorted(c for c in COUNTRIES if c)}")
        if not self.baseline_rotation:
            self.baseline_rotation = list(self.rotation)

    @property
    def next_week(self) -> int:
        return (max(h["week"] for h in self.history) + 1) if self.history else 1

    @property
    def last_planned_week(self) -> int | None:
        return max(h["week"] for h in self.history) if self.history else None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Household":
        return cls(
            rotation=list(data["rotation"]),
            members=list(data["members"]),
            nights={str(k): int(v) for k, v in data["nights"].items()},
            new_meals_per_week=int(data.get("new_meals_per_week", 1)),
            country=str(data.get("country", "")),
            avoid=list(data.get("avoid", [])),
            safe_sides=list(data.get("safe_sides", [])),
            custom_meals=[Meal.from_dict(m) for m in data.get("custom_meals", [])],
            baseline_rotation=list(data.get("baseline_rotation", [])),
            trials={k: Trial.from_dict(v) for k, v in data.get("trials", {}).items()},
            history=list(data.get("history", [])),
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "rotation": list(self.rotation),
            "members": list(self.members),
            "nights": dict(self.nights),
            "new_meals_per_week": self.new_meals_per_week,
            "country": self.country,
            "avoid": list(self.avoid),
            "safe_sides": list(self.safe_sides),
            "custom_meals": [m.to_dict() for m in self.custom_meals],
            "baseline_rotation": list(self.baseline_rotation),
            "trials": {k: t.to_dict() for k, t in self.trials.items()},
            "history": list(self.history),
        }
