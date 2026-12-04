"""Similarity (food chaining), nutritional-variety gain, upgrade swaps, and variety metrics."""

from __future__ import annotations

from typing import Sequence

from .i18n import t
from .models import PLANT_PROTEINS, WHOLE_FOOD_CARBS, Meal

# How much each shared attribute contributes to "this feels familiar".
# Format and flavor dominate: kids accept a new filling in a familiar shape/taste
# far more readily than a familiar ingredient in an unfamiliar dish.
SIMILARITY_WEIGHTS = {
    "format": 0.35,
    "flavor": 0.25,
    "carb": 0.15,
    "protein": 0.15,
    "deconstructable": 0.10,
}

# Blend of familiarity vs. nutritional gain when ranking new meals.
FAMILIARITY_WEIGHT = 0.6
GAIN_WEIGHT = 0.4


def similarity(a: Meal, b: Meal) -> float:
    """0..1 score of how familiar meal `a` would feel to someone who eats meal `b`."""
    return sum(w for attr, w in SIMILARITY_WEIGHTS.items() if getattr(a, attr) == getattr(b, attr))


def closest(meal: Meal, anchors: Sequence[Meal]) -> tuple[Meal | None, float]:
    best, best_score = None, 0.0
    for anchor in anchors:
        s = similarity(meal, anchor)
        if s > best_score:
            best, best_score = anchor, s
    return best, best_score


def nutrition_gain(meal: Meal, baseline: Sequence[Meal]) -> float:
    """0..1 score of how much `meal` broadens the nutrition of `baseline`."""
    score = 0.0
    proteins = {m.protein for m in baseline}
    if meal.protein not in proteins:
        score += 0.35
    if meal.protein in PLANT_PROTEINS or meal.protein == "fish":
        score += 0.15
    if meal.carb in WHOLE_FOOD_CARBS:
        score += 0.25
    avg_veg = sum(m.veg_servings for m in baseline) / len(baseline) if baseline else 0.0
    score += 0.25 * min(max((meal.veg_servings - avg_veg) / 2.0, 0.0), 1.0)
    return round(score, 4)


def candidate_score(meal: Meal, anchors: Sequence[Meal], baseline: Sequence[Meal]) -> float:
    _, sim = closest(meal, anchors)
    return FAMILIARITY_WEIGHT * sim + GAIN_WEIGHT * nutrition_gain(meal, baseline)


def suggest_upgrade(meal: Meal, lang: str = "en") -> str | None:
    """One small, low-effort swap for a familiar meal, or None if nothing obvious applies."""
    if meal.veg_servings < 1:
        return t(lang, "upgrade.veg")
    if meal.carb == "refined":
        return t(lang, "upgrade.whole_grain")
    if meal.protein == "red_meat":
        return t(lang, "upgrade.legume_swap")
    return None


def variety_metrics(meals: Sequence[Meal]) -> dict[str, float]:
    """Summary metrics for a set of dinners (e.g. a rotation or several weeks of plans)."""
    n = len(meals)
    if n == 0:
        return {"dinners": 0, "distinct_meals": 0, "distinct_proteins": 0,
                "plant_or_fish_share": 0.0, "whole_food_carb_share": 0.0, "avg_veg_servings": 0.0}
    return {
        "dinners": n,
        "distinct_meals": len({m.id for m in meals}),
        "distinct_proteins": len({m.protein for m in meals}),
        "plant_or_fish_share": round(
            sum(1 for m in meals if m.protein in PLANT_PROTEINS or m.protein == "fish") / n, 3),
        "whole_food_carb_share": round(sum(1 for m in meals if m.carb in WHOLE_FOOD_CARBS) / n, 3),
        "avg_veg_servings": round(sum(m.veg_servings for m in meals) / n, 2),
    }
