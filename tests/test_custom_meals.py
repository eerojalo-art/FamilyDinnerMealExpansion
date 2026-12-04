import tempfile
import unittest
from pathlib import Path

from mealexpansion.storage import load_household, write_template
from mealexpansion.web import App, _unique_id

SOUP = {"name": "", "name_fi": "Mummon kalakeitto", "prep_minutes": 40, "veg_servings": 1,
        "protein": "fish", "carb": "starchy_veg", "format": "soup", "flavor": "creamy",
        "deconstructable": False, "tags": ["fish", "dairy"]}


class CustomMealTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "h.json"
        write_template(self.path, country="FI")
        self.app = App(self.path)

    def tearDown(self):
        self.tmp.cleanup()

    def test_unique_id_slug(self):
        self.assertEqual(_unique_id("Mummon kalakeitto", set()), "custom-mummon-kalakeitto")
        self.assertEqual(_unique_id("Mummon kalakeitto", {"custom-mummon-kalakeitto"}),
                         "custom-mummon-kalakeitto-2")
        self.assertEqual(_unique_id("!!!", set()), "custom-meal")

    def test_add_finnish_only_name_as_new_idea(self):
        res = self.app.save_custom_meal({"meal": SOUP, "lang": "fi"})
        self.assertEqual(res, {"id": "custom-mummon-kalakeitto", "name": "Mummon kalakeitto"})
        h = load_household(self.path)
        meal = h.custom_meals[0]
        self.assertEqual(meal.name, "Mummon kalakeitto")  # English falls back to the Finnish name
        self.assertNotIn(meal.id, h.rotation)
        state = self.app.state("en")
        self.assertEqual(state["custom_meals"][0]["in_rotation"], False)
        self.assertIn(meal.id, {m["id"] for m in state["catalog"]})

    def test_custom_idea_is_suggested_when_close_to_rotation(self):
        # Rotation has makkarakeitto (soup, homestyle); a creamy fish soup chains from it.
        self.app.save_custom_meal({"meal": SOUP})
        opts = self.app.swap_options("sun")
        self.assertEqual(opts["new"][0]["meal_id"], "custom-mummon-kalakeitto")  # own ideas listed first
        draft = self.app.state()["draft"]
        self.assertIn("custom-mummon-kalakeitto", [d["meal_id"] for d in draft if d["role"] == "new"])

    def test_own_idea_unrelated_to_rotation_is_not_forced(self):
        # A breakfast-style sweet dish shares too little with the Finnish starter rotation.
        far = dict(SOUP, name_fi="Mustikkapuuro", protein="dairy", carb="whole_grain",
                   format="breakfast", flavor="sweet", tags=[])
        res = self.app.save_custom_meal({"meal": far})
        self.assertNotIn(res["id"], [d["meal_id"] for d in self.app.state()["draft"]])

    def test_add_to_rotation_then_edit_out(self):
        res = self.app.save_custom_meal({"meal": dict(SOUP, name="Grandma's fish soup"), "in_rotation": True})
        self.assertIn(res["id"], load_household(self.path).rotation)
        self.assertEqual(self.app.state("en")["custom_meals"][0]["name"], "Grandma's fish soup")
        self.app.save_custom_meal({"id": res["id"], "meal": dict(SOUP, prep_minutes=50), "in_rotation": False})
        h = load_household(self.path)
        self.assertNotIn(res["id"], h.rotation)
        self.assertEqual(len(h.custom_meals), 1)
        self.assertEqual(h.custom_meals[0].prep_minutes, 50)

    def test_marking_trialed_meal_as_regular_adopts_it(self):
        res = self.app.save_custom_meal({"meal": SOUP})
        self.app.feedback({"meal_id": res["id"], "reactions": {"lapsi": "refused"}})
        self.app.save_custom_meal({"id": res["id"], "meal": SOUP, "in_rotation": True})
        self.assertEqual(load_household(self.path).trials[res["id"]].status, "adopted")

    def test_validation_messages_in_finnish(self):
        cases = [
            (dict(SOUP, name_fi=""), "nimi"),
            (dict(SOUP, prep_minutes=0), "Valmistusajan"),
            (dict(SOUP, veg_servings=9), "Kasvisannoksia"),
        ]
        for meal, text in cases:
            with self.assertRaisesRegex(ValueError, text):
                self.app.save_custom_meal({"meal": meal, "lang": "fi"})
        with self.assertRaises(ValueError):
            self.app.save_custom_meal({"meal": dict(SOUP, protein="unicorn")})
        with self.assertRaises(ValueError):
            self.app.save_custom_meal({"meal": dict(SOUP, tags=["nuts"])})
        with self.assertRaises(ValueError):
            self.app.save_custom_meal({"id": "makaronilaatikko", "meal": SOUP})  # can't edit built-ins
        self.assertEqual(load_household(self.path).custom_meals, [])

    def test_delete(self):
        res = self.app.save_custom_meal({"meal": SOUP, "in_rotation": True})
        out = self.app.delete_custom_meal({"id": res["id"]})
        self.assertEqual(out["id"], res["id"])
        h = load_household(self.path)
        self.assertEqual(h.custom_meals, [])
        self.assertNotIn(res["id"], h.rotation)

    def test_delete_blocked_when_in_history(self):
        res = self.app.save_custom_meal({"meal": SOUP})
        self.app.feedback({"meal_id": res["id"], "reactions": {"lapsi": "refused"}})
        with self.assertRaisesRegex(ValueError, "ei voi poistaa"):
            self.app.delete_custom_meal({"id": res["id"], "lang": "fi"})
        self.assertEqual(len(load_household(self.path).custom_meals), 1)
        self.app.state()  # state still loads fine

    def test_cannot_remove_last_regular_meal(self):
        res = self.app.save_custom_meal({"meal": SOUP, "in_rotation": True})
        s = self.app.state()["settings"]
        self.app.save_settings({**s, "rotation": [res["id"]]})
        with self.assertRaisesRegex(ValueError, "at least one"):
            self.app.delete_custom_meal({"id": res["id"]})
        with self.assertRaisesRegex(ValueError, "at least one"):
            self.app.save_custom_meal({"id": res["id"], "meal": SOUP, "in_rotation": False})


if __name__ == "__main__":
    unittest.main()
