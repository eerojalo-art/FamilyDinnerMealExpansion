"""Weekly plan: mostly familiar meals, one small step into new territory."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from .catalog import household_catalog, is_avoided, resolve
from .i18n import check_lang, t
from .models import Household, Meal
from .scoring import SIMILARITY_WEIGHTS, candidate_score, closest, suggest_upgrade
from .tracker import is_due_for_retry

# A new meal must share at least this much with something the family already eats
# (0.35 = same format, or same flavor plus one more attribute). This is the
# food-chaining guarantee: no leaps to totally unfamiliar dishes.
MIN_SIMILARITY = 0.35


@dataclass(frozen=True)
class PlannedDinner:
    night: str
    meal: Meal
    role: str  # "anchor" (familiar), "new" (first try), or "retry" (repeat exposure)
    note: str | None = None
    bridge_from: str | None = None  # name of the familiar meal a new meal chains from


def _shared_traits(a: Meal, b: Meal, lang: str = "en") -> list[str]:
    return [t(lang, f"trait.{k}") for k in SIMILARITY_WEIGHTS
            if getattr(a, k) == getattr(b, k) and (k != "deconstructable" or a.deconstructable)]


def _exploration_note(meal: Meal, role: str, household: Household, anchor: Meal | None,
                      exposures: int, lang: str = "en") -> str:
    parts = []
    if role == "retry":
        parts.append(t(lang, "note.retry", n=exposures + 1))
    elif anchor is not None:
        parts.append(t(lang, "note.close_to", anchor=anchor.display_name(lang),
                       traits=", ".join(_shared_traits(meal, anchor, lang))))
    if household.safe_sides:
        parts.append(t(lang, "note.serve_side", side=household.safe_sides[0]))
    else:
        parts.append(t(lang, "note.serve_default"))
    if meal.deconstructable:
        parts.append(t(lang, "note.deconstruct"))
    parts.append(t(lang, "note.taste"))
    return " ".join(parts)


def _pick_anchor(anchors: list[Meal], minutes: int, used: set[str], cursor: int,
                 max_later: int = 0) -> tuple[Meal, int]:
    """Pick the next anchor in rotation order, preferring unused meals that fit the time budget.

    `max_later` is the largest budget among nights still to fill. Meals too long for any of
    those nights are preferred here, so long-cooking favourites land on the roomy nights.
    """
    n = len(anchors)
    order = [anchors[(cursor + i) % n] for i in range(n)]
    for test in (
        lambda m: m.id not in used and max_later < m.prep_minutes <= minutes,
        lambda m: m.id not in used and m.prep_minutes <= minutes,
        lambda m: m.prep_minutes <= minutes,
        lambda m: m.id not in used,
    ):
        for meal in order:
            if test(meal):
                return meal, anchors.index(meal) + 1
    quickest = min(anchors, key=lambda m: m.prep_minutes)
    return quickest, anchors.index(quickest) + 1


def new_meal_pool(household: Household, catalog: dict[str, Meal], anchors: list[Meal],
                  max_minutes: int) -> list[Meal]:
    """Never-tried meals that are allowed, fit the time budget, and chain from the rotation."""
    excluded = set(household.rotation) | set(household.trials)
    return [
        m for m in catalog.values()
        if m.id not in excluded
        and not is_avoided(m, household.avoid)
        and m.prep_minutes <= max_minutes
        and closest(m, anchors)[1] >= MIN_SIMILARITY
    ]


def plan_week(household: Household, catalog: dict[str, Meal] | None = None,
              week: int | None = None, lang: str = "en") -> list[PlannedDinner]:
    lang = check_lang(lang)
    catalog = catalog if catalog is not None else household_catalog(household)
    week = week if week is not None else household.next_week
    anchors = resolve(household.rotation, catalog)
    nights = list(household.nights.items())
    max_minutes = max(household.nights.values())

    # Always keep at least one familiar dinner when there is more than one night.
    slots = min(household.new_meals_per_week, len(nights) - 1 if len(nights) > 1 else 1)

    exploration: list[tuple[Meal, str, Meal | None]] = []

    # 1. Repeat exposures take priority over brand-new meals.
    retries = sorted(
        (t for t in household.trials.values()
         if is_due_for_retry(t, week) and t.meal_id in catalog
         and not is_avoided(catalog[t.meal_id], household.avoid)
         and catalog[t.meal_id].prep_minutes <= max_minutes),
        key=lambda t: (t.last_week, len(t.exposures), t.meal_id),
    )
    for trial in retries[:slots]:
        exploration.append((catalog[trial.meal_id], "retry", None))

    # 2. Fill remaining slots with the best-scoring bridge meals.
    pool = new_meal_pool(household, catalog, anchors, max_minutes)
    own = {m.id for m in household.custom_meals}  # ideas the family added themselves go first
    while len(exploration) < slots and pool:
        baseline = anchors + [e[0] for e in exploration]
        best = max(pool, key=lambda m: (m.id in own, round(candidate_score(m, anchors, baseline), 6), m.id))
        pool.remove(best)
        exploration.append((best, "new", closest(best, anchors)[0]))

    # 3. Put exploration meals on the roomiest nights (longest-prep meal first).
    assigned: dict[str, PlannedDinner] = {}
    for meal, role, anchor in sorted(exploration, key=lambda e: -e[0].prep_minutes):
        free = [(name, mins) for name, mins in nights if name not in assigned and mins >= meal.prep_minutes]
        if not free:
            continue
        night = max(free, key=lambda nm: nm[1])[0]  # max() keeps the earliest night on ties
        exposures = len(household.trials[meal.id].exposures) if meal.id in household.trials else 0
        assigned[night] = PlannedDinner(
            night=night, meal=meal, role=role,
            note=_exploration_note(meal, role, household, anchor, exposures, lang),
            bridge_from=anchor.display_name(lang) if anchor else None,
        )

    # 4. Fill the rest with familiar meals, cycling through the rotation week to week.
    anchor_nights = [(n, m) for n, m in nights if n not in assigned]
    # Start one meal further along the rotation each week, so every meal takes turns going first
    # (advancing by the number of nights would stall whenever it is a multiple of the rotation size).
    cursor = (week - 1) % len(anchors)
    used: set[str] = set()
    anchor_dinners: list[PlannedDinner] = []
    # Fill the roomiest nights first (stable sort keeps week order on ties).
    by_room = sorted(anchor_nights, key=lambda nm: -nm[1])
    for i, (night, minutes) in enumerate(by_room):
        max_later = max((m for _, m in by_room[i + 1:]), default=0)
        meal, cursor = _pick_anchor(anchors, minutes, used, cursor, max_later)
        used.add(meal.id)
        dinner = PlannedDinner(night=night, meal=meal, role="anchor")
        assigned[night] = dinner
        anchor_dinners.append(dinner)

    # 5. One small upgrade to one familiar meal per week.
    order = {name: i for i, (name, _) in enumerate(nights)}
    anchor_dinners.sort(key=lambda d: order[d.night])
    upgradable = [d for d in anchor_dinners if suggest_upgrade(d.meal, lang)]
    if upgradable:
        target = upgradable[(week - 1) % len(upgradable)]
        assigned[target.night] = PlannedDinner(
            night=target.night, meal=target.meal, role="anchor", note=suggest_upgrade(target.meal, lang))

    return [assigned[name] for name, _ in nights if name in assigned]


def plan_record(week: int, dinners: list[PlannedDinner]) -> dict[str, Any]:
    return {
        "week": week,
        "dinners": [{"night": d.night, "meal_id": d.meal.id, "role": d.role} for d in dinners],
    }


def make_dinner(household: Household, night: str, meal_id: str,
                catalog: dict[str, Meal] | None = None, lang: str = "en") -> PlannedDinner:
    """Build a dinner for a meal the family picked themselves, inferring its role and tip."""
    catalog = catalog if catalog is not None else household_catalog(household)
    if night not in household.nights:
        raise ValueError(f"unknown night {night!r}")
    if meal_id not in catalog:
        raise ValueError(f"unknown meal id {meal_id!r}")
    meal = catalog[meal_id]
    if meal_id in household.rotation:
        return PlannedDinner(night=night, meal=meal, role="anchor")
    trial = household.trials.get(meal_id)
    if trial is not None and trial.status == "retired":
        raise ValueError(f"{meal.name} was retired after {len(trial.exposures)} tries")
    role = "retry" if trial is not None else "new"
    anchor = closest(meal, resolve(household.rotation, catalog))[0] if role == "new" else None
    exposures = len(trial.exposures) if trial is not None else 0
    return PlannedDinner(
        night=night, meal=meal, role=role,
        note=_exploration_note(meal, role, household, anchor, exposures, lang),
        bridge_from=anchor.display_name(lang) if anchor else None,
    )


def swap_options(household: Household, night: str, catalog: dict[str, Meal] | None = None,
                 limit: int = 6, lang: str = "en") -> dict[str, list[PlannedDinner]]:
    """Alternatives for one night, grouped. Meals that fit the night's time come first."""
    catalog = catalog if catalog is not None else household_catalog(household)
    if night not in household.nights:
        raise ValueError(f"unknown night {night!r}")
    minutes = household.nights[night]
    anchors = resolve(household.rotation, catalog)

    def by_fit(meals: list[Meal]) -> list[Meal]:
        return sorted(meals, key=lambda m: m.prep_minutes > minutes)  # stable: keeps prior order

    familiar = by_fit(list(dict.fromkeys(anchors)))
    trying = by_fit([catalog[t.meal_id] for t in household.trials.values()
                     if t.status == "trialing" and t.meal_id in catalog
                     and not is_avoided(catalog[t.meal_id], household.avoid)])
    pool = new_meal_pool(household, catalog, anchors, max(household.nights.values()))
    own = {m.id for m in household.custom_meals}
    pool.sort(key=lambda m: (m.id not in own, -round(candidate_score(m, anchors, anchors), 6), m.id))
    new = by_fit(pool)[:limit]
    return {
        "familiar": [make_dinner(household, night, m.id, catalog, lang) for m in familiar],
        "try_again": [make_dinner(household, night, m.id, catalog, lang) for m in trying],
        "new": [make_dinner(household, night, m.id, catalog, lang) for m in new],
    }
