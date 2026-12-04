"""Local web UI: a small JSON API over the household file plus a static single-page app.

Standard library only. The household JSON file stays the source of truth, so the CLI
and the web UI can be used side by side.
"""

from __future__ import annotations

import json
import logging
import re
import threading
import unicodedata
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from importlib import resources
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlsplit

from .catalog import build_catalog, household_catalog, is_avoided, resolve
from .i18n import LANGUAGES, check_lang, t
from .models import CARBS, COUNTRIES, FLAVORS, FORMATS, PROTEINS, REACTIONS, Household, Meal
from .planner import PlannedDinner, make_dinner, plan_record, plan_week, swap_options
from .scoring import variety_metrics
from .storage import load_household, save_household
from .tracker import MAX_EXPOSURES, record_feedback

log = logging.getLogger(__name__)

MAX_BODY_BYTES = 64 * 1024
RECENT_WEEKS = 4
STATIC_FILES = {
    "/": ("index.html", "text/html; charset=utf-8"),
    "/app.js": ("app.js", "text/javascript; charset=utf-8"),
    "/app.css": ("app.css", "text/css; charset=utf-8"),
}
AVOID_TAGS = ("gluten", "dairy", "egg", "peanut", "fish", "soy")
SECURITY_HEADERS = {
    "Content-Security-Policy": "default-src 'self'; frame-ancestors 'none'; base-uri 'none'",
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "no-referrer",
}


def _dinner_json(d: PlannedDinner, minutes: int | None = None, lang: str = "en") -> dict[str, Any]:
    return {
        "night": d.night,
        "meal_id": d.meal.id,
        "name": d.meal.display_name(lang),
        "role": d.role,
        "prep_minutes": d.meal.prep_minutes,
        "minutes_available": minutes,
        "note": d.note,
        "bridge_from": d.bridge_from,
    }


class App:
    """All behavior behind the HTTP layer, so it can be tested without sockets."""

    def __init__(self, path: str | Path):
        self.path = Path(path)
        self.lock = threading.Lock()

    # ----- reads -------------------------------------------------------------

    def state(self, lang: str = "en") -> dict[str, Any]:
        lang = check_lang(lang)
        with self.lock:
            h = load_household(self.path)
        catalog = household_catalog(h)
        week = h.next_week
        draft = plan_week(h, catalog, week=week, lang=lang)

        def name(meal_id: str) -> str:
            return catalog[meal_id].display_name(lang) if meal_id in catalog else meal_id

        latest = None
        if h.history:
            rec = max(h.history, key=lambda r: r["week"])
            latest = {
                "week": rec["week"],
                "dinners": [
                    {"night": d["night"], "meal_id": d["meal_id"], "role": d["role"],
                     "name": name(d["meal_id"]),
                     "prep_minutes": catalog[d["meal_id"]].prep_minutes if d["meal_id"] in catalog else None}
                    for d in rec["dinners"]
                ],
            }

        all_meals = build_catalog(h.custom_meals)  # every country, so the picker can switch live
        return {
            "path": str(self.path),
            "lang": lang,
            "languages": list(LANGUAGES),
            "countries": [c for c in COUNTRIES],
            "next_week": week,
            "members": h.members,
            "reactions": list(REACTIONS),
            "max_exposures": MAX_EXPOSURES,
            "draft": [_dinner_json(d, h.nights[d.night], lang) for d in draft],
            "latest": latest,
            "pending_feedback": self._pending_feedback(h, catalog, lang),
            "progress": self._progress(h, catalog, lang),
            "settings": {
                "members": h.members,
                "rotation": h.rotation,
                "nights": [{"night": n, "minutes": m} for n, m in h.nights.items()],
                "new_meals_per_week": h.new_meals_per_week,
                "country": h.country,
                "avoid": h.avoid,
                "safe_sides": h.safe_sides,
            },
            # One value covers both a protein category and a tag of the same name (see is_avoided).
            "custom_meals": [
                dict(m.to_dict(), in_rotation=m.id in h.rotation) for m in h.custom_meals
            ],
            "meal_options": {
                "proteins": sorted(PROTEINS), "carbs": sorted(CARBS), "formats": sorted(FORMATS),
                "flavors": sorted(FLAVORS), "tags": list(AVOID_TAGS),
            },
            "avoid_options": {"proteins": sorted(PROTEINS),
                              "tags": [t for t in AVOID_TAGS if t not in PROTEINS]},
            "catalog": [
                {"id": m.id, "name": m.display_name(lang), "protein": m.protein,
                 "prep_minutes": m.prep_minutes, "countries": list(m.countries),
                 "avoided": is_avoided(m, h.avoid)}
                for m in sorted(all_meals.values(), key=lambda m: m.display_name(lang).lower())
            ],
        }

    @staticmethod
    def _pending_feedback(h: Household, catalog: dict, lang: str = "en") -> list[dict[str, Any]]:
        """New or retry meals in the latest saved week that have no reactions for that week yet."""
        if not h.history:
            return []
        rec = max(h.history, key=lambda r: r["week"])
        pending, seen = [], set()
        for d in rec["dinners"]:
            meal_id = d["meal_id"]
            if d["role"] == "anchor" or meal_id in seen or meal_id not in catalog:
                continue
            seen.add(meal_id)
            trial = h.trials.get(meal_id)
            if trial is not None and (trial.status != "trialing"
                                      or any(e.week == rec["week"] for e in trial.exposures)):
                continue
            if trial is None and meal_id in h.rotation:
                continue
            pending.append({
                "meal_id": meal_id,
                "name": catalog[meal_id].display_name(lang),
                "night": d["night"],
                "week": rec["week"],
                "try_number": (len(trial.exposures) if trial else 0) + 1,
            })
        return pending

    @staticmethod
    def _progress(h: Household, catalog: dict, lang: str = "en") -> dict[str, Any]:
        recent = sorted(h.history, key=lambda r: r["week"])[-RECENT_WEEKS:]
        planned = [catalog[d["meal_id"]] for r in recent for d in r["dinners"] if d["meal_id"] in catalog]
        trials = []
        for t in h.trials.values():
            last = t.exposures[-1].reactions if t.exposures else {}
            trials.append({
                "meal_id": t.meal_id,
                "name": catalog[t.meal_id].display_name(lang) if t.meal_id in catalog else t.meal_id,
                "status": t.status,
                "tries": len(t.exposures),
                "last_reactions": last,
            })
        order = {"trialing": 0, "adopted": 1, "retired": 2}
        trials.sort(key=lambda t: (order.get(t["status"], 9), t["name"]))
        return {
            "baseline": variety_metrics(resolve(h.baseline_rotation, catalog)),
            "recent": variety_metrics(planned) if planned else None,
            "weeks_counted": len(recent),
            "rotation_start": len(h.baseline_rotation),
            "rotation_now": len(h.rotation),
            "trials": trials,
        }

    def swap_options(self, night: str, lang: str = "en") -> dict[str, Any]:
        lang = check_lang(lang)
        with self.lock:
            h = load_household(self.path)
        minutes = h.nights.get(night)
        groups = swap_options(h, night, lang=lang)
        return {k: [_dinner_json(d, minutes, lang) for d in v] for k, v in groups.items()}

    def describe(self, body: dict[str, Any]) -> dict[str, Any]:
        """Describe user-picked dinners (role, tip) without saving, e.g. after a language switch."""
        lang = check_lang(body.get("lang"))
        dinners = body.get("dinners")
        if not isinstance(dinners, list):
            raise ValueError("dinners must be a list")
        with self.lock:
            h = load_household(self.path)
        catalog = household_catalog(h)
        out = []
        for d in dinners:
            if not isinstance(d, dict) or not isinstance(d.get("night"), str) \
                    or not isinstance(d.get("meal_id"), str):
                raise ValueError("each dinner needs a night and a meal_id")
            dinner = make_dinner(h, d["night"], d["meal_id"], catalog, lang)
            out.append(_dinner_json(dinner, h.nights[d["night"]], lang))
        return {"dinners": out}

    # ----- writes ------------------------------------------------------------

    def save_plan(self, body: dict[str, Any]) -> dict[str, Any]:
        dinners = body.get("dinners")
        if not isinstance(dinners, list) or not dinners:
            raise ValueError("dinners must be a non-empty list")
        with self.lock:
            h = load_household(self.path)
            catalog = household_catalog(h)
            chosen: dict[str, str] = {}
            for d in dinners:
                if not isinstance(d, dict) or not isinstance(d.get("night"), str) \
                        or not isinstance(d.get("meal_id"), str):
                    raise ValueError("each dinner needs a night and a meal_id")
                if d["night"] in chosen:
                    raise ValueError(f"night {d['night']!r} appears twice")
                chosen[d["night"]] = d["meal_id"]
            if set(chosen) != set(h.nights):
                raise ValueError("plan must include every dinner night exactly once")
            planned = [make_dinner(h, night, chosen[night], catalog) for night in h.nights]
            week = h.next_week
            h.history.append(plan_record(week, planned))
            save_household(h, self.path)
        return {"week": week}

    def feedback(self, body: dict[str, Any]) -> dict[str, Any]:
        lang = check_lang(body.get("lang"))
        meal_id, reactions = body.get("meal_id"), body.get("reactions")
        if not isinstance(meal_id, str) or not isinstance(reactions, dict):
            raise ValueError("send meal_id and a reactions object")
        reactions = {str(k): v for k, v in reactions.items() if v}
        if not all(isinstance(v, str) for v in reactions.values()):
            raise ValueError("reactions must be strings")
        with self.lock:
            h = load_household(self.path)
            trial = record_feedback(h, meal_id, reactions)
            save_household(h, self.path)
            name = household_catalog(h)[meal_id].display_name(lang)
        return {"meal_id": meal_id, "name": name, "status": trial.status, "tries": len(trial.exposures)}

    def save_custom_meal(self, body: dict[str, Any]) -> dict[str, Any]:
        """Add a meal of the family's own, or edit one (when `id` is given)."""
        lang = check_lang(body.get("lang"))
        m = body.get("meal")
        if not isinstance(m, dict):
            raise ValueError("send the meal as an object")
        name_en = str(m.get("name") or "").strip()
        name_fi = str(m.get("name_fi") or "").strip()
        if not (name_en or name_fi) or len(name_en) > 80 or len(name_fi) > 80:
            raise ValueError(t(lang, "err.custom_name"))
        try:
            minutes = int(m.get("prep_minutes"))
        except (TypeError, ValueError):
            raise ValueError(t(lang, "err.custom_minutes")) from None
        if not 1 <= minutes <= 600:
            raise ValueError(t(lang, "err.custom_minutes"))
        try:
            veg = int(m.get("veg_servings", 0))
        except (TypeError, ValueError):
            raise ValueError(t(lang, "err.custom_veg")) from None
        if not 0 <= veg <= 5:
            raise ValueError(t(lang, "err.custom_veg"))
        tags = m.get("tags", [])
        if not isinstance(tags, list) or any(tag not in AVOID_TAGS for tag in tags):
            raise ValueError(f"tags must be some of {list(AVOID_TAGS)}")
        in_rotation = bool(body.get("in_rotation"))

        with self.lock:
            h = load_household(self.path)
            custom_ids = [c.id for c in h.custom_meals]
            meal_id = body.get("id")
            if meal_id:
                if meal_id not in custom_ids:
                    raise ValueError(t(lang, "err.custom_unknown"))
            else:
                meal_id = _unique_id(name_en or name_fi, set(build_catalog(h.custom_meals)))
            meal = Meal(  # validates protein/carb/format/flavor
                id=meal_id, name=name_en or name_fi, name_fi=name_fi,
                protein=str(m.get("protein")), carb=str(m.get("carb")), veg_servings=veg,
                prep_minutes=minutes, format=str(m.get("format")), flavor=str(m.get("flavor")),
                deconstructable=bool(m.get("deconstructable")), tags=tuple(dict.fromkeys(tags)),
            )
            if meal_id in custom_ids:
                h.custom_meals[custom_ids.index(meal_id)] = meal
            else:
                h.custom_meals.append(meal)

            if in_rotation and meal_id not in h.rotation:
                h.rotation.append(meal_id)
                trial = h.trials.get(meal_id)
                if trial is not None and trial.status == "trialing":
                    trial.status = "adopted"  # the family says they already eat it
            elif not in_rotation and meal_id in h.rotation:
                if len(h.rotation) == 1:
                    raise ValueError(t(lang, "err.rotation_empty"))
                h.rotation.remove(meal_id)
            save_household(h, self.path)
        return {"id": meal_id, "name": meal.display_name(lang)}

    def delete_custom_meal(self, body: dict[str, Any]) -> dict[str, Any]:
        lang = check_lang(body.get("lang"))
        meal_id = body.get("id")
        with self.lock:
            h = load_household(self.path)
            meal = next((c for c in h.custom_meals if c.id == meal_id), None)
            if meal is None:
                raise ValueError(t(lang, "err.custom_unknown"))
            in_history = any(d["meal_id"] == meal_id for r in h.history for d in r["dinners"])
            if in_history or meal_id in h.trials or meal_id in h.baseline_rotation:
                raise ValueError(t(lang, "err.custom_in_use", name=meal.display_name(lang)))
            if meal_id in h.rotation:
                if len(h.rotation) == 1:
                    raise ValueError(t(lang, "err.rotation_empty"))
                h.rotation.remove(meal_id)
            h.custom_meals = [c for c in h.custom_meals if c.id != meal_id]
            save_household(h, self.path)
        return {"id": meal_id, "name": meal.display_name(lang)}

    def save_settings(self, body: dict[str, Any]) -> dict[str, Any]:
        with self.lock:
            h = load_household(self.path)
            data = h.to_dict()
            members = body.get("members")
            if not isinstance(members, list) or not all(isinstance(m, str) and m.strip() for m in members):
                raise ValueError("members must be a list of names")
            nights = body.get("nights")
            if not isinstance(nights, list):
                raise ValueError("nights must be a list")
            night_map: dict[str, int] = {}
            for n in nights:
                try:
                    name, minutes = str(n["night"]).strip(), int(n["minutes"])
                except (KeyError, TypeError, ValueError):
                    raise ValueError("each night needs a name and whole-number minutes") from None
                if not name or name in night_map:
                    raise ValueError("night names must be unique and non-empty")
                night_map[name] = minutes
            try:
                new_per_week = int(body.get("new_meals_per_week", 1))
            except (TypeError, ValueError):
                raise ValueError("new_meals_per_week must be a whole number") from None
            if not 0 <= new_per_week <= 7:
                raise ValueError("new_meals_per_week must be between 0 and 7")
            for key in ("rotation", "avoid", "safe_sides"):
                if not isinstance(body.get(key, []), list) or not all(isinstance(x, str) for x in body.get(key, [])):
                    raise ValueError(f"{key} must be a list of strings")
            country = body.get("country", h.country)
            if country not in COUNTRIES:
                raise ValueError(f"unknown country {country!r}")
            data.update(
                country=country,
                members=[m.strip() for m in members],
                rotation=list(dict.fromkeys(body.get("rotation", []))),
                nights=night_map,
                new_meals_per_week=new_per_week,
                avoid=list(body.get("avoid", [])),
                safe_sides=[s.strip() for s in body.get("safe_sides", []) if s.strip()],
            )
            updated = Household.from_dict(data)  # runs model validation
            resolve(updated.rotation, household_catalog(updated))
            save_household(updated, self.path)
        return {"ok": True}


def _unique_id(name: str, taken: set[str]) -> str:
    """URL-safe id such as `custom-mummon-kalakeitto`, unique among all known meals."""
    ascii_name = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    slug = re.sub(r"[^a-z0-9]+", "-", ascii_name.lower()).strip("-")[:40].strip("-") or "meal"
    base = f"custom-{slug}"
    candidate, n = base, 2
    while candidate in taken:
        candidate, n = f"{base}-{n}", n + 1
    return candidate


def _allowed_hosts(host: str, port: int) -> set[str] | None:
    """Host headers accepted when bound to loopback (blocks DNS-rebinding). None = no check."""
    if host in ("127.0.0.1", "localhost", "::1"):
        return {f"localhost:{port}", f"127.0.0.1:{port}", f"[::1]:{port}"}
    return None


def make_handler(app: App, allowed_hosts: set[str] | None):
    class Handler(BaseHTTPRequestHandler):
        server_version = "mealexpansion"

        def log_message(self, fmt: str, *args: Any) -> None:
            log.info("%s - %s", self.address_string(), fmt % args)

        def _send(self, status: int, body: bytes, content_type: str, cache: bool = False) -> None:
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-cache" if cache else "no-store")
            for k, v in SECURITY_HEADERS.items():
                self.send_header(k, v)
            self.end_headers()
            if self.command != "HEAD":
                self.wfile.write(body)

        def _json(self, status: int, payload: Any) -> None:
            self._send(status, json.dumps(payload).encode("utf-8"), "application/json")

        def _host_ok(self) -> bool:
            if allowed_hosts is None:
                return True
            if self.headers.get("Host", "") in allowed_hosts:
                return True
            self._json(HTTPStatus.FORBIDDEN, {"error": "unexpected Host header"})
            return False

        def _guard(self, fn) -> None:
            try:
                status, payload = fn()
                self._json(status, payload)
            except ValueError as exc:
                self._json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
            except Exception:  # noqa: BLE001 - never leak tracebacks to the browser
                log.exception("request failed")
                self._json(HTTPStatus.INTERNAL_SERVER_ERROR, {"error": "something went wrong; see server log"})

        def do_GET(self) -> None:  # noqa: N802
            if not self._host_ok():
                return
            url = urlsplit(self.path)
            if url.path in STATIC_FILES:
                name, ctype = STATIC_FILES[url.path]
                body = resources.files("mealexpansion").joinpath("web", name).read_bytes()
                self._send(HTTPStatus.OK, body, ctype, cache=True)
            elif url.path == "/api/state":
                lang = parse_qs(url.query).get("lang", ["en"])[0]
                self._guard(lambda: (HTTPStatus.OK, app.state(lang)))
            elif url.path == "/api/swap-options":
                query = parse_qs(url.query)
                night = query.get("night", [""])[0]
                lang = query.get("lang", ["en"])[0]
                self._guard(lambda: (HTTPStatus.OK, app.swap_options(night, lang)))
            else:
                self._json(HTTPStatus.NOT_FOUND, {"error": "not found"})

        do_HEAD = do_GET

        def do_POST(self) -> None:  # noqa: N802
            if not self._host_ok():
                return
            # Requiring JSON forces a CORS preflight for cross-site requests, which we never
            # answer, so other web pages can't silently post to this server.
            if self.headers.get("Content-Type", "").split(";")[0].strip() != "application/json":
                self._json(HTTPStatus.UNSUPPORTED_MEDIA_TYPE, {"error": "send application/json"})
                return
            try:
                length = int(self.headers.get("Content-Length", "0"))
            except ValueError:
                length = -1
            if not 0 < length <= MAX_BODY_BYTES:
                self._json(HTTPStatus.BAD_REQUEST, {"error": "missing or oversized body"})
                return
            try:
                body = json.loads(self.rfile.read(length))
            except (json.JSONDecodeError, UnicodeDecodeError):
                self._json(HTTPStatus.BAD_REQUEST, {"error": "invalid JSON"})
                return
            if not isinstance(body, dict):
                self._json(HTTPStatus.BAD_REQUEST, {"error": "expected a JSON object"})
                return
            routes = {
                "/api/plan": app.save_plan,
                "/api/feedback": app.feedback,
                "/api/settings": app.save_settings,
                "/api/describe": app.describe,
                "/api/custom-meal": app.save_custom_meal,
                "/api/custom-meal/delete": app.delete_custom_meal,
            }
            fn = routes.get(urlsplit(self.path).path)
            if fn is None:
                self._json(HTTPStatus.NOT_FOUND, {"error": "not found"})
                return
            self._guard(lambda: (HTTPStatus.OK, fn(body)))

    return Handler


def make_server(path: str | Path, host: str = "127.0.0.1", port: int = 8765) -> ThreadingHTTPServer:
    app = App(path)
    load_household(app.path)  # fail fast on a bad file
    server = ThreadingHTTPServer((host, port), None)  # type: ignore[arg-type]
    server.RequestHandlerClass = make_handler(app, _allowed_hosts(host, server.server_address[1]))
    return server
