# Family Dinner Meal Expansion

Breaking the family dinner rut with healthy, sustainable meal expansion (Issue #1004).

Busy families settle into cooking the same 4–6 meals. This tool doesn't try to replace that
rotation. It keeps most of the week familiar and adds **one small, well-chosen step** at a time:

- **Food chaining.** Every new meal is chosen because it closely resembles something the family
  already eats (same format, same flavor profile). Lentil bolognese follows spaghetti bolognese;
  bean quesadillas follow beef tacos.
- **One new meal a week (configurable), on your roomiest night.** Rushed weeknights stay familiar.
- **Repeated, low-pressure exposure.** A refused meal isn't thrown away. It comes back after two
  weeks, up to 8 tries. Once nobody refuses it and at least half accept it, it joins the rotation.
  As the rotation grows, more meals come within reach.
- **One small upgrade a week to a familiar meal.** For example, add a side vegetable, use a
  50/50 whole-grain blend, or swap a third of the ground meat for lentils.
- **Picky-eater-friendly serving tips.** Each new meal comes with a safe side and a
  build-your-own option where possible, and asks for one no-pressure taste.

Requires Python 3.10+. No third-party dependencies.

## Web app (easiest)

```sh
python3 -m mealexpansion serve household.json
```

This opens `http://127.0.0.1:8765/` in your browser. If `household.json` doesn't exist yet, it is
created with starter settings. The app has three tabs:

- **This week:** next week's plan with a **Swap** button on every night. Swap options are
  grouped as familiar meals, meals worth another try, and new ideas, with meals that fit the
  night's time listed first. Save the week with one button. After dinner, a **How did it go?**
  card asks for one tap per person (👎 Refused, 😐 So-so, 👍 Liked it).
- **Progress:** variety now compared with your starting meals, plus every new meal tried and
  where it stands.
- **Settings:** who's eating, dinner nights and minutes, new meals per week, meals you already
  make, foods to never suggest, and safe sides. No JSON editing needed.

Options: `--port 8001` if 8765 is busy, `--no-browser` to skip opening a tab, and
`--host 0.0.0.0` to use it from a phone on the same Wi-Fi.

> Use the `127.0.0.1` address rather than `localhost`. If another program (Docker, for
> example) uses the same port, `localhost` may reach that program instead. There's **no password**, so only do
that on a network you trust. The web app and the CLI share the same file, so you can mix them.

## Country and language

- **Country** (Settings tab, or `"country": "FI"` in the file): **Finland** adds traditional
  Finnish family meals (makaronilaatikko, jauhelihakastike ja perunat, lihapullat ja muusi,
  kalapuikot, lohikeitto, hernekeitto and more) plus healthier steps from them (Härkis
  makaronilaatikko, kasvispyörykät, uunilohi, nyhtökauratacot...). International meals stay
  available. To start with typical Finnish meals, run
  `python3 -m mealexpansion init household.json --country FI`.
- **Language:** use the **FI | EN** switch in the web app's header. It translates the UI, meal
  names and tips. The choice is remembered in the browser and defaults to the browser's
  language. The command line stays in English.

More countries can be added: give their meals a `countries` code in `catalog.py`, add the code to
`COUNTRIES` in `models.py`, and add a starter template in `storage.py`.

## Quick start (command line)

```sh
python3 -m mealexpansion init household.json     # create a starter file, then edit it
python3 -m mealexpansion catalog                 # list meal ids
python3 -m mealexpansion plan household.json     # preview next week
python3 -m mealexpansion plan household.json --save
# ...cook, eat, then record how the new meal went:
python3 -m mealexpansion feedback household.json lentil-bolognese parent=accepted child=refused
python3 -m mealexpansion report household.json   # variety metrics and progress
```

Or `pip install .` and use the `mealexpansion` command.

Reactions are `refused`, `tolerated`, or `accepted`.

Example plan output:

```
Week 1 dinner plan

 mon  [familiar]  Spaghetti bolognese  (30 min)
      Tip: Mix half whole-grain into the usual pasta/rice/bread. ...
 tue  [familiar]  Chicken nuggets and fries  (25 min)
 ...
 sat  [NEW]  Lentil bolognese on whole-wheat spaghetti  (35 min)
      Tip: Close to Spaghetti bolognese (same format, flavor). Serve with apple slices. ...
```

## Household file

```json
{
  "members": ["parent", "child"],
  "rotation": ["spaghetti-bolognese", "chicken-nuggets-fries", "beef-tacos"],
  "nights": {"mon": 30, "tue": 25, "wed": 30, "thu": 25, "fri": 30, "sat": 60, "sun": 45},
  "new_meals_per_week": 1,
  "avoid": ["peanut", "fish"],
  "safe_sides": ["apple slices", "buttered peas"],
  "custom_meals": []
}
```

| Field | Meaning |
|---|---|
| `members` | Names used when recording reactions. |
| `rotation` | Meals the family reliably eats today. Adopted meals are appended automatically. |
| `nights` | Dinner nights in week order, each with the minutes available to cook. |
| `new_meals_per_week` | How many new or retry meals per week. At least one night always stays familiar. |
| `avoid` | Protein categories (`red_meat`, `poultry`, `fish`, `legumes`, `tofu`, `eggs`, `dairy`) or tags (`gluten`, `dairy`, `egg`, `peanut`, `fish`, `soy`) that are never suggested. |
| `safe_sides` | Sides everyone eats. The first one is suggested alongside new meals. |
| `custom_meals` | Your own meals, in the same shape as `Meal.to_dict()`. Use these when your real staples aren't in the catalog. |

The tool also maintains `baseline_rotation`, `trials` and `history` in this file.

> **Allergies:** catalog tags are approximate and recipes vary. Always check real ingredients.
> `avoid` is a convenience filter, not an allergen guarantee.

## Development

```sh
python3 -m unittest discover -s tests -v
```

Layout:

| Module | Responsibility |
|---|---|
| `mealexpansion/models.py` | `Meal`, `Household`, `Trial`, `Exposure`, validation and JSON (de)serialization |
| `mealexpansion/catalog.py` | Built-in meals, custom-meal merging, avoid filtering |
| `mealexpansion/scoring.py` | Similarity, nutrition gain, upgrade swaps, variety metrics |
| `mealexpansion/planner.py` | Weekly plan generation |
| `mealexpansion/tracker.py` | Feedback, adoption and retirement rules |
| `mealexpansion/storage.py` | Atomic JSON load and save, starter template |
| `mealexpansion/cli.py` | `init`, `catalog`, `plan`, `feedback`, `report`, `serve` |
| `mealexpansion/web.py` | Local web server: JSON API (`App`) plus static file serving |
| `mealexpansion/i18n.py` | English/Finnish text for tips and upgrade suggestions (UI strings live in `web/app.js`) |
| `mealexpansion/web/` | Single-page UI (`index.html`, `app.js`, `app.css`), no build step or CDN |

See [docs/DESIGN.md](docs/DESIGN.md) for the algorithm, tradeoffs, proposed success metrics,
and open questions.
