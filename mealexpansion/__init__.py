"""Low-friction family dinner expansion (Issue #1004)."""

from .catalog import BUILTIN_MEALS, build_catalog
from .models import Household, Meal, Trial
from .planner import PlannedDinner, plan_week
from .tracker import record_feedback

__all__ = ["BUILTIN_MEALS", "build_catalog", "Household", "Meal", "Trial",
           "PlannedDinner", "plan_week", "record_feedback"]
__version__ = "0.1.0"
