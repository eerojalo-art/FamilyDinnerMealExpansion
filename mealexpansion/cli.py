"""Command-line interface.

    python -m mealexpansion init household.json
    python -m mealexpansion catalog [--household household.json]
    python -m mealexpansion plan household.json [--save]
    python -m mealexpansion feedback household.json MEAL_ID member=reaction ...
    python -m mealexpansion report household.json [--weeks 4]
    python -m mealexpansion serve household.json [--port 8765]
"""

from __future__ import annotations

import argparse
import sys
from typing import Sequence

from .catalog import build_catalog, household_catalog, is_avoided, resolve
from .models import REACTIONS
from .planner import plan_record, plan_week
from .scoring import variety_metrics
from .storage import load_household, save_household, write_template
from .tracker import MAX_EXPOSURES, record_feedback

ROLE_LABELS = {"anchor": "familiar", "new": "NEW", "retry": "TRY AGAIN"}


def _cmd_init(args: argparse.Namespace) -> int:
    write_template(args.path, force=args.force, country=args.country)
    print(f"Created {args.path}. Edit 'members', 'rotation' (your usual meals) and 'nights' "
          f"(minutes you have each night), then run: plan {args.path}")
    return 0


def _cmd_catalog(args: argparse.Namespace) -> int:
    if args.household:
        household = load_household(args.household)
        catalog, avoid = household_catalog(household), household.avoid
    else:
        catalog, avoid = build_catalog(), []
    for meal in sorted(catalog.values(), key=lambda m: m.id):
        flag = " (avoided)" if is_avoided(meal, avoid) else ""
        print(f"{meal.id:34} {meal.prep_minutes:>3} min  {meal.protein:9} {meal.name}{flag}")
    return 0


def _cmd_plan(args: argparse.Namespace) -> int:
    household = load_household(args.path)
    week = household.next_week
    dinners = plan_week(household, week=week)
    print(f"Week {week} dinner plan")
    print()
    for d in dinners:
        print(f"{d.night:>4}  [{ROLE_LABELS[d.role]}]  {d.meal.name}  ({d.meal.prep_minutes} min)")
        if d.note:
            print(f"      Tip: {d.note}")
    explore = [d for d in dinners if d.role != "anchor"]
    if explore:
        print()
        print("After dinner, record reactions, e.g.:")
        example = " ".join(f"{m}=accepted" for m in household.members)
        print(f"  feedback {args.path} {explore[0].meal.id} {example}")
        print(f"  (reactions: {', '.join(REACTIONS)})")
    if args.save:
        household.history.append(plan_record(week, dinners))
        save_household(household, args.path)
        print()
        print(f"Saved as week {week}.")
    return 0


def _parse_reactions(pairs: Sequence[str]) -> dict[str, str]:
    reactions = {}
    for pair in pairs:
        member, sep, reaction = pair.partition("=")
        if not sep or not member or not reaction:
            raise ValueError(f"expected member=reaction, got {pair!r}")
        reactions[member] = reaction
    return reactions


def _cmd_feedback(args: argparse.Namespace) -> int:
    household = load_household(args.path)
    trial = record_feedback(household, args.meal_id, _parse_reactions(args.reactions), week=args.week)
    save_household(household, args.path)
    n = len(trial.exposures)
    if trial.status == "adopted":
        print(f"{args.meal_id} adopted after {n} tr{'y' if n == 1 else 'ies'}. It's now part of your rotation.")
    elif trial.status == "retired":
        print(f"{args.meal_id} retired after {n} tries. It won't be suggested again.")
    else:
        print(f"Recorded try #{n} of {args.meal_id}. It will come back in a couple of weeks "
              f"(up to {MAX_EXPOSURES} tries).")
    return 0


def _fmt_metrics(label: str, m: dict) -> list[str]:
    return [
        f"{label}",
        f"  dinners counted        {m['dinners']}",
        f"  distinct meals         {m['distinct_meals']}",
        f"  distinct proteins      {m['distinct_proteins']}",
        f"  plant/fish protein     {m['plant_or_fish_share']:.0%}",
        f"  whole-grain/veg base   {m['whole_food_carb_share']:.0%}",
        f"  avg veg servings       {m['avg_veg_servings']}",
    ]


def _cmd_report(args: argparse.Namespace) -> int:
    household = load_household(args.path)
    catalog = household_catalog(household)
    baseline = resolve(household.baseline_rotation, catalog)
    lines = _fmt_metrics("Starting rotation", variety_metrics(baseline))

    recent = sorted(household.history, key=lambda h: h["week"])[-args.weeks:]
    planned = [catalog[d["meal_id"]] for h in recent for d in h["dinners"] if d["meal_id"] in catalog]
    lines.append("")
    if planned:
        lines += _fmt_metrics(f"Last {len(recent)} saved week(s)", variety_metrics(planned))
    else:
        lines.append("No saved plans yet. Run `plan --save` to start tracking.")

    trials = list(household.trials.values())
    by_status = {s: [t for t in trials if t.status == s] for s in ("adopted", "trialing", "retired")}
    lines.append("")
    lines.append(f"Rotation size: {len(household.baseline_rotation)} at start, {len(household.rotation)} now")
    lines.append(f"New meals tried: {len(trials)}  (adopted {len(by_status['adopted'])}, "
                 f"still trying {len(by_status['trialing'])}, retired {len(by_status['retired'])})")
    for status, items in by_status.items():
        for t in items:
            name = catalog[t.meal_id].name if t.meal_id in catalog else t.meal_id
            n = len(t.exposures)
            lines.append(f"  - {status:8} {name} ({n} {'try' if n == 1 else 'tries'})")
    print("\n".join(lines))
    return 0


def _cmd_serve(args: argparse.Namespace) -> int:
    import webbrowser
    from pathlib import Path

    from .web import make_server

    if not Path(args.path).exists():
        write_template(args.path, country=args.country)
        print(f"Created {args.path} with starter settings. Adjust them on the Settings tab.")
    try:
        server = make_server(args.path, host=args.host, port=args.port)
    except OSError as exc:
        raise ValueError(f"can't listen on {args.host}:{args.port} ({exc.strerror}); "
                         f"try another --port") from None
    port = server.server_address[1]
    # Use the literal IPv4 address: "localhost" may resolve to IPv6 (::1) first and reach a
    # different program (e.g. Docker) that is listening on the same port number there.
    url = f"http://{'127.0.0.1' if args.host in ('127.0.0.1', 'localhost') else args.host}:{port}/"
    if args.host not in ("127.0.0.1", "localhost", "::1"):
        print("Warning: the web UI has no password. Anyone on this network can view and edit "
              "your household file.")
    print(f"Family Dinners running at {url}  (Ctrl+C to stop)")
    if not args.no_browser:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print()
    finally:
        server.server_close()
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="mealexpansion",
                                     description="Gently expand your family's dinner rotation.")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("init", help="create a starter household file")
    p.add_argument("path")
    p.add_argument("--force", action="store_true", help="overwrite an existing file")
    p.add_argument("--country", default="", choices=["", "FI"],
                   help="start with typical meals from this country (FI = Finland)")
    p.set_defaults(func=_cmd_init)

    p = sub.add_parser("catalog", help="list known meals and their ids")
    p.add_argument("--household", help="include custom meals and mark avoided ones")
    p.set_defaults(func=_cmd_catalog)

    p = sub.add_parser("plan", help="suggest next week's dinners")
    p.add_argument("path")
    p.add_argument("--save", action="store_true", help="record this plan in the household file")
    p.set_defaults(func=_cmd_plan)

    p = sub.add_parser("feedback", help="record how a new meal went")
    p.add_argument("path")
    p.add_argument("meal_id")
    p.add_argument("reactions", nargs="+", metavar="member=reaction")
    p.add_argument("--week", type=int, help="week number (defaults to the last saved plan)")
    p.set_defaults(func=_cmd_feedback)

    p = sub.add_parser("report", help="show variety metrics and new-meal progress")
    p.add_argument("path")
    p.add_argument("--weeks", type=int, default=4, help="how many recent saved weeks to include")
    p.set_defaults(func=_cmd_report)

    p = sub.add_parser("serve", help="open the web UI in your browser")
    p.add_argument("path", help="household file (created with starter settings if missing)")
    p.add_argument("--host", default="127.0.0.1",
                   help="address to listen on; use 0.0.0.0 to reach it from a phone on your Wi-Fi")
    p.add_argument("--port", type=int, default=8765)
    p.add_argument("--no-browser", action="store_true", help="don't open a browser tab")
    p.add_argument("--country", default="", choices=["", "FI"],
                   help="starter meals if the file is created (FI = Finland)")
    p.set_defaults(func=_cmd_serve)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return args.func(args)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
