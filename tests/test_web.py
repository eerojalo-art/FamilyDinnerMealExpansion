import http.client
import json
import tempfile
import threading
import unittest
from pathlib import Path

from mealexpansion.planner import swap_options
from mealexpansion.storage import load_household, write_template
from mealexpansion.web import App, make_server


class AppTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "h.json"
        write_template(self.path)
        self.app = App(self.path)

    def tearDown(self):
        self.tmp.cleanup()

    def save_draft(self):
        draft = self.app.state()["draft"]
        return self.app.save_plan({"dinners": [{"night": d["night"], "meal_id": d["meal_id"]} for d in draft]})

    def test_initial_state(self):
        s = self.app.state()
        self.assertEqual(s["next_week"], 1)
        self.assertIsNone(s["latest"])
        self.assertEqual(s["pending_feedback"], [])
        self.assertEqual(len(s["draft"]), 7)
        self.assertEqual(sum(1 for d in s["draft"] if d["role"] == "new"), 1)
        self.assertIsNone(s["progress"]["recent"])
        self.assertTrue(all(d["minutes_available"] for d in s["draft"]))
        opts = s["avoid_options"]["proteins"] + s["avoid_options"]["tags"]
        self.assertEqual(len(opts), len(set(opts)))

    def test_save_plan_then_feedback_flow(self):
        self.assertEqual(self.save_draft()["week"], 1)
        s = self.app.state()
        self.assertEqual(s["latest"]["week"], 1)
        self.assertEqual(s["next_week"], 2)
        pending = s["pending_feedback"]
        self.assertEqual(len(pending), 1)
        self.assertEqual(pending[0]["try_number"], 1)

        res = self.app.feedback({"meal_id": pending[0]["meal_id"],
                                 "reactions": {"parent": "accepted", "child": "refused"}})
        self.assertEqual(res["status"], "trialing")
        s = self.app.state()
        self.assertEqual(s["pending_feedback"], [])
        self.assertEqual(s["progress"]["trials"][0]["tries"], 1)
        self.assertIsNotNone(s["progress"]["recent"])

    def test_feedback_skips_blank_members_and_adopts(self):
        self.save_draft()
        meal_id = self.app.state()["pending_feedback"][0]["meal_id"]
        res = self.app.feedback({"meal_id": meal_id, "reactions": {"parent": "accepted", "child": ""}})
        self.assertEqual(res["status"], "adopted")
        self.assertEqual(self.app.state()["progress"]["rotation_now"], 6)

    def test_save_plan_with_swap_infers_roles(self):
        draft = self.app.state()["draft"]
        dinners = [{"night": d["night"], "meal_id": d["meal_id"]} for d in draft]
        dinners[0]["meal_id"] = "fish-tacos"  # user picks a new meal on Monday
        self.app.save_plan({"dinners": dinners})
        rec = load_household(self.path).history[-1]
        self.assertEqual(rec["dinners"][0], {"night": "mon", "meal_id": "fish-tacos", "role": "new"})

    def test_save_plan_validation(self):
        draft = self.app.state()["draft"]
        dinners = [{"night": d["night"], "meal_id": d["meal_id"]} for d in draft]
        with self.assertRaisesRegex(ValueError, "every dinner night"):
            self.app.save_plan({"dinners": dinners[:-1]})
        with self.assertRaisesRegex(ValueError, "twice"):
            self.app.save_plan({"dinners": dinners + [dinners[0]]})
        with self.assertRaisesRegex(ValueError, "unknown meal"):
            self.app.save_plan({"dinners": [dict(d, meal_id="nope") for d in dinners]})
        with self.assertRaises(ValueError):
            self.app.save_plan({"dinners": "x"})
        self.assertEqual(load_household(self.path).history, [])

    def test_swap_options(self):
        opts = self.app.swap_options("tue")
        self.assertEqual({d["meal_id"] for d in opts["familiar"]}, set(load_household(self.path).rotation))
        self.assertTrue(opts["new"])
        self.assertTrue(all(d["role"] == "new" for d in opts["new"]))
        # Meals that fit Tuesday's 25 minutes are listed before ones that don't.
        fits = [d["prep_minutes"] <= 25 for d in opts["new"]]
        self.assertEqual(fits, sorted(fits, reverse=True))
        with self.assertRaises(ValueError):
            self.app.swap_options("funday")

    def test_swap_options_include_trialing(self):
        self.save_draft()
        meal_id = self.app.state()["pending_feedback"][0]["meal_id"]
        self.app.feedback({"meal_id": meal_id, "reactions": {"child": "refused"}})
        h = load_household(self.path)
        self.assertEqual([d.meal.id for d in swap_options(h, "sat")["try_again"]], [meal_id])

    def test_settings_round_trip(self):
        self.app.save_settings({
            "members": [" Sam ", "Alex"],
            "nights": [{"night": "mon", "minutes": 20}, {"night": "sat", "minutes": 50}],
            "new_meals_per_week": 1,
            "rotation": ["beef-tacos", "mac-and-cheese", "beef-tacos"],
            "avoid": ["peanut"],
            "safe_sides": ["rice", " "],
        })
        h = load_household(self.path)
        self.assertEqual(h.members, ["Sam", "Alex"])
        self.assertEqual(h.nights, {"mon": 20, "sat": 50})
        self.assertEqual(h.rotation, ["beef-tacos", "mac-and-cheese"])
        self.assertEqual(h.safe_sides, ["rice"])
        self.assertEqual(len(h.baseline_rotation), 5)  # baseline snapshot is kept

    def test_settings_validation_leaves_file_untouched(self):
        before = self.path.read_text()
        good = {"members": ["a"], "nights": [{"night": "mon", "minutes": 30}],
                "new_meals_per_week": 1, "rotation": ["beef-tacos"], "avoid": [], "safe_sides": []}
        for bad in (
            dict(good, members=[]),
            dict(good, nights=[{"night": "mon", "minutes": 0}]),
            dict(good, nights=[{"night": "mon", "minutes": "x"}]),
            dict(good, nights=[{"night": "mon", "minutes": 5}, {"night": "mon", "minutes": 5}]),
            dict(good, rotation=["nope"]),
            dict(good, rotation=[]),
            dict(good, new_meals_per_week=9),
            dict(good, avoid="fish"),
        ):
            with self.assertRaises(ValueError, msg=bad):
                self.app.save_settings(bad)
        self.assertEqual(self.path.read_text(), before)


class HttpTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.path = Path(cls.tmp.name) / "h.json"
        write_template(cls.path)
        cls.server = make_server(cls.path, port=0)
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.tmp.cleanup()

    def request(self, method, path, body=None, headers=None):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=5)
        hdrs = {"Host": f"127.0.0.1:{self.port}"}
        if body is not None:
            hdrs["Content-Type"] = "application/json"
            body = json.dumps(body)
        hdrs.update(headers or {})
        conn.request(method, path, body=body, headers=hdrs)
        res = conn.getresponse()
        data = res.read()
        conn.close()
        return res, data

    def test_static_files(self):
        for path, ctype in (("/", "text/html"), ("/app.js", "text/javascript"), ("/app.css", "text/css")):
            res, data = self.request("GET", path)
            self.assertEqual(res.status, 200, path)
            self.assertTrue(res.getheader("Content-Type").startswith(ctype))
            self.assertIn("default-src 'self'", res.getheader("Content-Security-Policy"))
            self.assertTrue(data)

    def test_state_endpoint(self):
        res, data = self.request("GET", "/api/state")
        self.assertEqual(res.status, 200)
        self.assertIn("draft", json.loads(data))

    def test_unknown_path_404(self):
        self.assertEqual(self.request("GET", "/etc/passwd")[0].status, 404)
        self.assertEqual(self.request("POST", "/api/nope", body={})[0].status, 404)

    def test_bad_input_is_400_with_message(self):
        res, data = self.request("POST", "/api/feedback", body={"meal_id": "nope", "reactions": {"child": "accepted"}})
        self.assertEqual(res.status, 400)
        self.assertIn("unknown meal", json.loads(data)["error"])
        res, _ = self.request("GET", "/api/swap-options?night=funday")
        self.assertEqual(res.status, 400)

    def test_post_requires_json_content_type(self):
        res, _ = self.request("POST", "/api/settings", body={}, headers={"Content-Type": "text/plain"})
        self.assertEqual(res.status, 415)

    def test_invalid_json_body(self):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=5)
        conn.request("POST", "/api/plan", body="{oops",
                     headers={"Host": f"127.0.0.1:{self.port}", "Content-Type": "application/json"})
        self.assertEqual(conn.getresponse().status, 400)
        conn.close()

    def test_rejects_foreign_host_header(self):
        res, _ = self.request("GET", "/api/state", headers={"Host": "evil.example:80"})
        self.assertEqual(res.status, 403)


if __name__ == "__main__":
    unittest.main()
