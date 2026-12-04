import tempfile
import unittest
from pathlib import Path

from mealexpansion.catalog import BUILTIN_MEALS, build_catalog, household_catalog
from mealexpansion.i18n import TEXT, check_lang, t
from mealexpansion.models import Household
from mealexpansion.planner import make_dinner, plan_week, swap_options
from mealexpansion.scoring import suggest_upgrade
from mealexpansion.storage import TEMPLATE, TEMPLATE_FI, load_household, write_template
from mealexpansion.web import App


class TranslationTests(unittest.TestCase):
    def test_languages_have_same_keys(self):
        self.assertEqual(set(TEXT["en"]), set(TEXT["fi"]))

    def test_every_builtin_meal_has_finnish_name(self):
        missing = [m.id for m in BUILTIN_MEALS if not m.name_fi]
        self.assertEqual(missing, [])

    def test_check_lang(self):
        self.assertEqual(check_lang(None), "en")
        self.assertEqual(check_lang("fi"), "fi")
        with self.assertRaises(ValueError):
            check_lang("sv")

    def test_upgrade_and_notes_in_finnish(self):
        meal = build_catalog()["mac-and-cheese"]
        self.assertEqual(suggest_upgrade(meal, "fi"), t("fi", "upgrade.veg"))
        h = Household.from_dict(TEMPLATE)
        new = next(d for d in plan_week(h, lang="fi") if d.role == "new")
        self.assertIn("Muistuttaa tuttua ruokaa", new.note)
        self.assertIn("Spagetti bolognese", new.note)  # anchor named in Finnish
        self.assertEqual(new.bridge_from, "Spagetti bolognese")

    def test_plan_choice_does_not_depend_on_language(self):
        h = Household.from_dict(TEMPLATE)
        en = [(d.night, d.meal.id, d.role) for d in plan_week(h, week=3, lang="en")]
        fi = [(d.night, d.meal.id, d.role) for d in plan_week(h, week=3, lang="fi")]
        self.assertEqual(en, fi)


class CountryTests(unittest.TestCase):
    def test_finnish_meals_only_offered_in_finland(self):
        intl = household_catalog(Household.from_dict(TEMPLATE))
        fi = household_catalog(Household.from_dict(TEMPLATE_FI))
        self.assertNotIn("makaronilaatikko", intl)
        self.assertIn("makaronilaatikko", fi)
        self.assertIn("beef-tacos", fi)  # international meals stay available

    def test_unknown_country_rejected(self):
        with self.assertRaises(ValueError):
            Household.from_dict(dict(TEMPLATE, country="XX"))

    def test_finnish_rotation_requires_finland(self):
        h = Household.from_dict(dict(TEMPLATE, rotation=["makaronilaatikko"]))
        with self.assertRaisesRegex(ValueError, "for this country"):
            plan_week(h)

    def test_finnish_plan_bridges_to_finnish_meals(self):
        h = Household.from_dict(TEMPLATE_FI)
        new = [d for d in plan_week(h) if d.role == "new"]
        self.assertEqual(len(new), 1)
        self.assertIn("FI", new[0].meal.countries)
        options = {d.meal.id for d in swap_options(h, "sun")["new"]}
        self.assertIn("harkis-makaronilaatikko", options)

    def test_long_meals_get_roomy_nights(self):
        h = Household.from_dict(TEMPLATE_FI)
        for week in range(1, 7):
            for d in plan_week(h, week=week):
                if d.role == "anchor" and d.meal.prep_minutes > 30:
                    self.assertGreaterEqual(h.nights[d.night], d.meal.prep_minutes)
        long_meals = {d.meal.id for w in range(1, 7) for d in plan_week(h, week=w) if d.meal.prep_minutes > 30}
        self.assertTrue({"makaronilaatikko", "lihapullat-muusi", "makkarakeitto"} & long_meals)

    def test_rotation_starting_meal_moves_each_week(self):
        h = Household.from_dict(dict(TEMPLATE_FI, nights={f"n{i}": 60 for i in range(6)}, new_meals_per_week=0))
        firsts = {plan_week(h, week=w)[0].meal.id for w in range(1, 7)}
        self.assertEqual(len(firsts), 6)

    def test_finnish_template(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "h.json"
            write_template(path, country="FI")
            self.assertEqual(load_household(path).country, "FI")
            with self.assertRaises(ValueError):
                write_template(Path(tmp) / "x.json", country="XX")


class WebLanguageAndCountryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "h.json"
        write_template(self.path)
        self.app = App(self.path)

    def tearDown(self):
        self.tmp.cleanup()

    def test_state_in_finnish(self):
        s = self.app.state("fi")
        self.assertEqual(s["lang"], "fi")
        names = {d["meal_id"]: d["name"] for d in s["draft"]}
        self.assertEqual(names.get("cheese-pizza"), "Juustopizza")
        with self.assertRaises(ValueError):
            self.app.state("xx")

    def test_catalog_lists_all_countries_with_tags(self):
        cat = {m["id"]: m for m in self.app.state()["catalog"]}
        self.assertEqual(cat["makaronilaatikko"]["countries"], ["FI"])
        self.assertEqual(cat["beef-tacos"]["countries"], [])

    def test_switch_country_in_settings(self):
        s = self.app.state()["settings"]
        body = {**s, "nights": s["nights"], "country": "FI", "rotation": ["makaronilaatikko", "beef-tacos"]}
        self.app.save_settings(body)
        self.assertEqual(load_household(self.path).country, "FI")
        # Switching back leaves a Finnish meal in the rotation: rejected, file unchanged.
        with self.assertRaisesRegex(ValueError, "for this country"):
            self.app.save_settings({**body, "country": ""})
        self.assertEqual(load_household(self.path).country, "FI")
        with self.assertRaises(ValueError):
            self.app.save_settings({**body, "country": "XX"})

    def test_describe_and_swap_in_finnish(self):
        out = self.app.describe({"lang": "fi", "dinners": [{"night": "mon", "meal_id": "fish-tacos"}]})
        self.assertEqual(out["dinners"][0]["name"], "Miedot kalatacot")
        self.assertEqual(out["dinners"][0]["role"], "new")
        opts = self.app.swap_options("sat", "fi")
        self.assertTrue(all(d["name"] for d in opts["new"]))

    def test_feedback_name_in_finnish(self):
        res = self.app.feedback({"meal_id": "fish-tacos", "reactions": {"child": "refused"}, "lang": "fi"})
        self.assertEqual(res["name"], "Miedot kalatacot")


if __name__ == "__main__":
    unittest.main()
