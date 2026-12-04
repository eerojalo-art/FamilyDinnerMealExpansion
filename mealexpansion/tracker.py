"""Repeated-exposure tracking: record reactions, adopt winners, retire persistent misses."""

from __future__ import annotations

from typing import Mapping

from .catalog import household_catalog
from .models import REACTIONS, Exposure, Household, Meal, Trial

# Wait this many weeks before serving a not-yet-accepted meal again.
RETRY_COOLDOWN_WEEKS = 2
# Stop re-serving a meal after this many tries without adoption.
# Picky eaters often need many exposures, so this is deliberately generous.
MAX_EXPOSURES = 8


def is_adopted(reactions: Mapping[str, str]) -> bool:
    """Adopt when nobody refused and at least half the people who tried it accepted it."""
    values = list(reactions.values())
    if not values or "refused" in values:
        return False
    return sum(1 for r in values if r == "accepted") * 2 >= len(values)


def is_due_for_retry(trial: Trial, week: int) -> bool:
    return (
        trial.status == "trialing"
        and trial.last_week is not None
        and week - trial.last_week >= RETRY_COOLDOWN_WEEKS
    )


def record_feedback(
    household: Household,
    meal_id: str,
    reactions: Mapping[str, str],
    week: int | None = None,
    catalog: dict[str, Meal] | None = None,
) -> Trial:
    catalog = catalog if catalog is not None else household_catalog(household)
    if meal_id not in catalog:
        raise ValueError(f"unknown meal id {meal_id!r}")
    if not reactions:
        raise ValueError("record at least one member's reaction")
    unknown = sorted(set(reactions) - set(household.members))
    if unknown:
        raise ValueError(f"unknown member(s) {unknown}; household members are {household.members}")
    bad = sorted({r for r in reactions.values() if r not in REACTIONS})
    if bad:
        raise ValueError(f"unknown reaction(s) {bad}; use one of {list(REACTIONS)}")

    trial = household.trials.get(meal_id)
    if trial is None:
        if meal_id in household.rotation:
            raise ValueError(f"{meal_id!r} is already in the rotation; feedback is for new meals")
        trial = Trial(meal_id=meal_id)
    elif trial.status != "trialing":
        raise ValueError(f"{meal_id!r} is already {trial.status}")

    if week is None:
        week = household.last_planned_week or 1
    trial.exposures.append(Exposure(week=week, reactions=dict(reactions)))

    if is_adopted(reactions):
        trial.status = "adopted"
        if meal_id not in household.rotation:
            household.rotation.append(meal_id)
    elif len(trial.exposures) >= MAX_EXPOSURES:
        trial.status = "retired"

    household.trials[meal_id] = trial
    return trial
