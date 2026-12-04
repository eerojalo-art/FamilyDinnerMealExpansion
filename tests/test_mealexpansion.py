import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from mealexpansion.catalog import BUILTIN_MEALS, build_catalog, is_avoided, resolve
from mealexpansion.cli import main
from mealexpansion.models import Household, Meal, Trial, Exposure
from mealexpansion.planner import MIN_SIMILARITY, plan_record, plan_week
from mealexpansion.scoring import closest, nutrition_gain, similarity, suggest_upgrade, variety_metrics
from mealexpansion.storage import TEMPLATE, load_household, save_household
from mealexpansion.tracker import MAX_EXPOSURES, is_adopted, is_due_for_retry, record_feedback

CATALOG = build_catalog()


def make_household(**overrides) -> Household:
    data = json.loads(json.dumps(TEMPLATE))
    data.update(overrides)
    return Household.from_dict(data)


def meal(**overrides) -> Meal:
    base = dict(id="x", name="X", protein="poultry", carb="refined", veg_servings=0,
                prep_minutes=20, format="pasta", flavor="tomato")
    base.update(overrides)
    return Meal(**base)


class ModelTests(unittest.TestCase):
    def test_builtin_catalog_ids_unique(self):
        ids = [m.id for m in BUILTIN_MEALS]
        self.assertEqual(len(ids), len(set(ids)))

    def test_meal_rejects_unknown_attributes(self):
        with self.assertRaises(ValueError):
            meal(protein="unicorn")
        with self.assertRaises(ValueError):
            meal(prep_minutes=0)

    def test_household_validation(self):
        with self.assertRaises(ValueError):
            make_household(rotation=[])
        with self.assertRaises(ValueError):
            make_household(members=["a", "a"])
        with self.assertRaises(ValueError):
            make_household(nights={"mon": 0})

    def test_baseline_snapshot_defaults_to_rotation(self):
        h = make_household()
        self.assertEqual(h.baseline_rotation, TEMPLATE["rotation"])
        h.rotation.append("burrito-bowls")
        self.assertNotIn("burrito-bowls", h.baseline_rotation)

    def test_round_trip(self):
        h = make_household(custom_meals=[meal(id="grandmas-stew").to_dict()])
        h.trials["fish-tacos"] = Trial("fish-tacos", [Exposure(1, {"child": "refused"})])
        again = Household.from_dict(json.loads(json.dumps(h.to_dict())))
        self.assertEqual(again.to_dict(), h.to_dict())


class ScoringTests(unittest.TestCase):
    def test_similarity_bounds(self):
        m = CATALOG["beef-tacos"]
        self.assertAlmostEqual(similarity(m, m), 1.0)
        self.assertLess(similarity(CATALOG["mild-chickpea-curry"], CATALOG["chicken-nuggets-fries"]), MIN_SIMILARITY)

    def test_food_chaining_prefers_same_format(self):
        anchor, score = closest(CATALOG["black-bean-quesadillas"], [CATALOG["beef-tacos"], CATALOG["mac-and-cheese"]])
        self.assertEqual(anchor.id, "beef-tacos")
        self.assertGreaterEqual(score, 0.6)

    def test_nutrition_gain_rewards_new_plant_protein_and_veg(self):
        baseline = resolve(TEMPLATE["rotation"], CATALOG)
        self.assertGreater(nutrition_gain(CATALOG["lentil-bolognese"], baseline),
                           nutrition_gain(CATALOG["spaghetti-bolognese"], baseline))
        self.assertLessEqual(nutrition_gain(CATALOG["minestrone"], baseline), 1.0)

    def test_upgrades(self):
        self.assertIn("vegetable", suggest_upgrade(CATALOG["mac-and-cheese"]))
        self.assertIn("whole-grain", suggest_upgrade(CATALOG["spaghetti-bolognese"]))
        self.assertIsNone(suggest_upgrade(CATALOG["minestrone"]))

    def test_variety_metrics(self):
        m = variety_metrics([CATALOG["lentil-bolognese"], CATALOG["mac-and-cheese"]])
        self.assertEqual(m["distinct_proteins"], 2)
        self.assertEqual(m["plant_or_fish_share"], 0.5)
        self.assertEqual(m["whole_food_carb_share"], 0.5)
        self.assertEqual(variety_metrics([])["dinners"], 0)


class PlannerTests(unittest.TestCase):
    def test_plan_covers_every_night_in_order(self):
        h = make_household()
        plan = plan_week(h)
        self.assertEqual([d.night for d in plan], list(h.nights))

    def test_one_new_meal_on_roomiest_night(self):
        plan = plan_week(make_household())
        new = [d for d in plan if d.role == "new"]
        self.assertEqual(len(new), 1)
        self.assertEqual(new[0].night, "sat")
        self.assertIsNotNone(new[0].bridge_from)

    def test_new_meals_are_close_to_rotation(self):
        h = make_household(new_meals_per_week=3)
        anchors = resolve(h.rotation, CATALOG)
        for d in plan_week(h):
            if d.role == "new":
                self.assertGreaterEqual(closest(d.meal, anchors)[1], MIN_SIMILARITY)
                self.assertNotIn(d.meal.id, h.rotation)

    def test_multiple_new_meals_are_distinct(self):
        plan = plan_week(make_household(new_meals_per_week=3))
        new_ids = [d.meal.id for d in plan if d.role == "new"]
        self.assertEqual(len(new_ids), 3)
        self.assertEqual(len(set(new_ids)), 3)

    def test_always_keeps_a_familiar_night(self):
        plan = plan_week(make_household(new_meals_per_week=10))
        self.assertTrue(any(d.role == "anchor" for d in plan))

    def test_zero_new_meals(self):
        plan = plan_week(make_household(new_meals_per_week=0))
        self.assertTrue(all(d.role == "anchor" for d in plan))

    def test_respects_avoid_list(self):
        h = make_household(new_meals_per_week=6, avoid=["legumes", "fish", "gluten"])
        for d in plan_week(h):
            if d.role != "anchor":
                self.assertFalse(is_avoided(d.meal, h.avoid), d.meal.id)

    def test_new_meals_fit_time_budget(self):
        h = make_household(nights={"mon": 20, "tue": 20, "wed": 20}, new_meals_per_week=2)
        for d in plan_week(h):
            if d.role != "anchor":
                self.assertLessEqual(d.meal.prep_minutes, 20)

    def test_anchors_vary_across_weeks(self):
        h = make_household(nights={"mon": 30, "tue": 30}, new_meals_per_week=0)
        w1 = [d.meal.id for d in plan_week(h, week=1)]
        w2 = [d.meal.id for d in plan_week(h, week=2)]
        self.assertNotEqual(w1, w2)

    def test_no_repeated_anchor_when_rotation_is_big_enough(self):
        h = make_household(nights={"mon": 30, "tue": 30, "wed": 30}, new_meals_per_week=0)
        ids = [d.meal.id for d in plan_week(h)]
        self.assertEqual(len(ids), len(set(ids)))

    def test_exactly_one_upgrade_tip_per_week(self):
        plan = plan_week(make_household())
        self.assertEqual(sum(1 for d in plan if d.role == "anchor" and d.note), 1)

    def test_retry_takes_priority_after_cooldown(self):
        h = make_household()
        h.history.append({"week": 1, "dinners": []})
        record_feedback(h, "fish-tacos", {"child": "refused"}, week=1)
        self.assertFalse(any(d.role == "retry" for d in plan_week(h, week=2)))
        retry = [d for d in plan_week(h, week=3) if d.role == "retry"]
        self.assertEqual([d.meal.id for d in retry], ["fish-tacos"])
        self.assertIn("Try #2", retry[0].note)

    def test_adopted_and_retired_meals_not_suggested_as_new(self):
        h = make_household(new_meals_per_week=6)
        h.trials["lentil-bolognese"] = Trial("lentil-bolognese", [Exposure(1, {})], status="retired")
        record_feedback(h, "black-bean-quesadillas", {"parent": "accepted", "child": "accepted"}, week=1)
        new_ids = {d.meal.id for d in plan_week(h, week=2) if d.role == "new"}
        self.assertNotIn("lentil-bolognese", new_ids)
        self.assertNotIn("black-bean-quesadillas", new_ids)

    def test_unknown_rotation_meal_is_clear_error(self):
        with self.assertRaisesRegex(ValueError, "custom_meals"):
            plan_week(make_household(rotation=["not-a-meal"]))

    def test_custom_meals_usable_in_rotation(self):
        custom = meal(id="grandmas-stew", name="Grandma's stew", format="soup", flavor="herby").to_dict()
        plan = plan_week(make_household(rotation=["grandmas-stew"], custom_meals=[custom]))
        self.assertIn("grandmas-stew", [d.meal.id for d in plan])

    def test_plan_record(self):
        h = make_household()
        rec = plan_record(4, plan_week(h, week=4))
        self.assertEqual(rec["week"], 4)
        self.assertEqual(len(rec["dinners"]), len(h.nights))


class TrackerTests(unittest.TestCase):
    def test_is_adopted(self):
        self.assertTrue(is_adopted({"a": "accepted", "b": "tolerated"}))
        self.assertFalse(is_adopted({"a": "accepted", "b": "refused"}))
        self.assertFalse(is_adopted({"a": "tolerated", "b": "tolerated", "c": "accepted"}))
        self.assertFalse(is_adopted({}))

    def test_adoption_adds_to_rotation(self):
        h = make_household()
        trial = record_feedback(h, "burrito-bowls", {"parent": "accepted", "child": "accepted"})
        self.assertEqual(trial.status, "adopted")
        self.assertIn("burrito-bowls", h.rotation)

    def test_retire_after_max_exposures(self):
        h = make_household()
        for week in range(1, MAX_EXPOSURES + 1):
            trial = record_feedback(h, "fish-tacos", {"child": "refused"}, week=week)
        self.assertEqual(trial.status, "retired")
        self.assertNotIn("fish-tacos", h.rotation)
        with self.assertRaises(ValueError):
            record_feedback(h, "fish-tacos", {"child": "accepted"})

    def test_due_for_retry(self):
        t = Trial("x", [Exposure(3, {})])
        self.assertFalse(is_due_for_retry(t, 4))
        self.assertTrue(is_due_for_retry(t, 5))
        self.assertFalse(is_due_for_retry(Trial("x"), 5))

    def test_validation(self):
        h = make_household()
        with self.assertRaisesRegex(ValueError, "unknown member"):
            record_feedback(h, "fish-tacos", {"stranger": "accepted"})
        with self.assertRaisesRegex(ValueError, "unknown reaction"):
            record_feedback(h, "fish-tacos", {"child": "yum"})
        with self.assertRaisesRegex(ValueError, "already in the rotation"):
            record_feedback(h, "mac-and-cheese", {"child": "accepted"})
        with self.assertRaisesRegex(ValueError, "unknown meal"):
            record_feedback(h, "nope", {"child": "accepted"})
        with self.assertRaises(ValueError):
            record_feedback(h, "fish-tacos", {})

    def test_week_defaults_to_last_planned(self):
        h = make_household()
        h.history.append({"week": 7, "dinners": []})
        trial = record_feedback(h, "fish-tacos", {"child": "refused"})
        self.assertEqual(trial.last_week, 7)


class StorageAndCliTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = str(Path(self.tmp.name) / "household.json")

    def tearDown(self):
        self.tmp.cleanup()

    def run_cli(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = main(list(argv))
        return code, out.getvalue(), err.getvalue()

    def test_save_and_load(self):
        h = make_household()
        save_household(h, self.path)
        self.assertEqual(load_household(self.path).to_dict(), h.to_dict())

    def test_load_errors_are_friendly(self):
        with self.assertRaisesRegex(ValueError, "not found"):
            load_household(self.path)
        Path(self.path).write_text("{oops")
        with self.assertRaisesRegex(ValueError, "not valid JSON"):
            load_household(self.path)
        Path(self.path).write_text("{}")
        with self.assertRaisesRegex(ValueError, "missing required field"):
            load_household(self.path)

    def test_full_workflow(self):
        self.assertEqual(self.run_cli("init", self.path)[0], 0)
        code, _, err = self.run_cli("init", self.path)
        self.assertEqual(code, 2)
        self.assertIn("already exists", err)

        code, out, _ = self.run_cli("plan", self.path, "--save")
        self.assertEqual(code, 0)
        self.assertIn("Week 1", out)
        self.assertIn("[NEW]", out)
        self.assertEqual(len(load_household(self.path).history), 1)

        new_id = load_household(self.path).history[0]["dinners"]
        new_id = next(d["meal_id"] for d in new_id if d["role"] == "new")
        code, out, _ = self.run_cli("feedback", self.path, new_id, "parent=accepted", "child=accepted")
        self.assertEqual(code, 0)
        self.assertIn("adopted", out)
        self.assertIn(new_id, load_household(self.path).rotation)

        code, out, _ = self.run_cli("report", self.path)
        self.assertEqual(code, 0)
        self.assertIn("Rotation size: 5 at start, 6 now", out)
        self.assertIn("adopted 1", out)

    def test_plan_without_save_does_not_write(self):
        self.run_cli("init", self.path)
        before = Path(self.path).read_text()
        self.run_cli("plan", self.path)
        self.assertEqual(Path(self.path).read_text(), before)

    def test_feedback_bad_pair(self):
        self.run_cli("init", self.path)
        code, _, err = self.run_cli("feedback", self.path, "fish-tacos", "child")
        self.assertEqual(code, 2)
        self.assertIn("member=reaction", err)

    def test_catalog_lists_meals(self):
        code, out, _ = self.run_cli("catalog")
        self.assertEqual(code, 0)
        self.assertIn("lentil-bolognese", out)


if __name__ == "__main__":
    unittest.main()
