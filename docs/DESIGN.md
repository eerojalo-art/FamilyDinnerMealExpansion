# Design notes: Issue #1004 meal expansion

This document is input for the developer checklist on the issue: validating the problem,
reviewing tradeoffs, checking accessibility, defining metrics, and approving the solution.
It records what was built and why. It doesn't sign off on any of those items.

## Problem framing

The rut comes from low energy plus low risk tolerance. Parents avoid meals that might take long
or be refused. Kids prefer predictable tastes and textures. The workflow therefore aims to keep
**cost and risk per week small and bounded**, rather than maximizing variety directly.

## Algorithm

`plan_week` works in five steps:

1. **Exploration slots.** The number of slots is `new_meals_per_week`, capped so that at least
   one night stays familiar.
2. **Retries first.** Trial meals whose last exposure was at least `RETRY_COOLDOWN_WEEKS` (2)
   ago fill slots before any brand-new meal. Repeated exposure drives acceptance more than
   novelty does.
3. **Bridge meals.** Remaining slots are filled greedily by
   `0.6 × familiarity + 0.4 × nutrition_gain`.
   - *Familiarity* is the weighted attribute match to the closest rotation meal: format 0.35,
     flavor 0.25, carb 0.15, protein 0.15, build-your-own 0.10. Candidates below
     `MIN_SIMILARITY` (0.35) are excluded. This is the food-chaining guarantee.
   - *Nutrition gain* (0 to 1) rewards a protein category the rotation lacks, plant or fish
     protein, a whole-grain or starchy-vegetable base, and more vegetables than the rotation
     average. It is recomputed after each pick, so multiple new meals diversify.
   - Meals that don't fit the longest night's time budget are excluded, as are avoided meals.
4. **Placement.** Exploration meals go on the nights with the most time, longest prep first.
   Familiar meals fill the rest, cycling through the rotation from week to week, preferring
   meals that fit each night's time and avoiding repeats within a week.
5. **One upgrade.** One familiar dinner per week gets a small swap tip. The priority order is
   add a vegetable, then whole-grain blend, then partial meat-to-legume swap.

`record_feedback` appends an exposure for a new meal:

- **Adopted:** nobody refused and at least half of the people who responded accepted. The meal
  is appended to `rotation`.
- **Retired:** `MAX_EXPOSURES` (8) tries without adoption. The meal is never suggested again.
- **Otherwise** it stays `trialing` and comes back after the cooldown.

### Placing familiar meals

Familiar nights are filled roomiest-first. On each night, meals that wouldn't fit any remaining
shorter night are preferred, so a 55-minute makaronilaatikko lands on Sunday instead of being
crowded out by quick meals. The starting point in the rotation moves forward by one meal each
week, so every familiar meal takes a turn.

### Country packs and languages

- Meals carry an optional `countries` tuple. Empty means international.
- `household_catalog` includes international meals plus those matching `household.country`.
  Rotation, plans and suggestions all go through it, so a Finnish meal can't sit in an
  international household's rotation. The server rejects that with a clear error.
- Meal names have `name` and `name_fi`. Generated tips come from `i18n.py`. Language is a
  per-request parameter, never stored in the household file, so two people can view the same
  household in different languages. Language never changes *which* meals are planned; a test
  locks this in.

## Tradeoffs and alternatives considered

| Decision | Alternative | Why this way |
|---|---|---|
| Rule-based scoring over a hand-tagged catalog | ML recommender, recipe API | Explainable ("close to X because same format"), deterministic, testable, no data or network needed. The cost is a small catalog and coarse nutrition signals. |
| Coarse nutrition proxies (protein category, carb type, veg servings) | Full nutrient data (USDA etc.) | The goal is *variety*, not calorie tracking. Real nutrient data adds a big dependency and false precision. Revisit if metrics need it. |
| Retries outrank new meals | Always add something new | Repeated exposure is the main lever with picky eaters. The cost is slower catalog exploration when many trials are active. |
| Adoption rule: no refusals and at least half accept | Unanimous acceptance; parent decides | Unanimity stalls in larger families. A single refusal still blocks adoption, so meals aren't forced on anyone. Tunable in `is_adopted`. |
| 8 max exposures, 2-week cooldown | Unlimited retries | Bounded effort for parents. Feeding guidance often cites roughly 8–15 exposures, so 8 is a compromise. Constants live in `tracker.py`. |
| One JSON file per household | Database or web service | Zero setup, portable, inspectable. Single user only, no concurrent edits. Writes are atomic. |
| CLI first | Web or mobile UI | Fastest way to validate the workflow. The planning core has no I/O, so a UI can wrap it later. |
| Deterministic plans | Randomized suggestions | Reproducible and testable. Variety comes from rotation cycling and the trial lifecycle. |

Known limitations:

- The catalog is small (29 meals) and allergen tags are approximate.
- There are no per-member dietary constraints. `avoid` applies to the whole household.
- Leftover and batch-cooking nights aren't modeled.
- Reactions are self-reported and coarse.

## Web UI

`serve` runs a `ThreadingHTTPServer` from the standard library. It serves three static files
and a small JSON API:

| Endpoint | Purpose |
|---|---|
| `GET /api/state` | Next-week draft, latest saved plan, pending feedback, progress, settings, catalog |
| `GET /api/swap-options?night=` | Familiar, try-again and new alternatives for one night |
| `POST /api/plan` | Save a (possibly edited) week. Roles are re-derived on the server, never trusted from the client |
| `POST /api/feedback` | Record reactions for one meal |
| `POST /api/settings` | Update household settings. Validated through the same model as the CLI |

The household file stays the single source of truth. It is re-read on every request and
written atomically under a lock, so the CLI and the browser can be used side by side. The draft
plan is recomputed on each load; swaps live in the browser until **Save**.

Safety measures for a local server with no login:

- It binds to `127.0.0.1` by default, and the `Host` header must be `localhost` or `127.0.0.1`.
  This blocks DNS-rebinding attacks.
- POSTs must be `application/json`. Cross-site pages then need a CORS preflight, which the
  server never grants, so other websites can't silently change the file.
- `Content-Security-Policy: default-src 'self'`, no inline scripts or styles, and no
  third-party requests. The UI builds DOM with `textContent` only, so custom meal names can't
  inject HTML.
- Request bodies are capped at 64 KB. Errors return a message; tracebacks are logged on the
  server, never sent to the browser.
- `--host 0.0.0.0` prints a warning that anyone on the network can edit the file.

Tradeoff: there is no build step or framework, which keeps zero dependencies and makes it easy
to audit. A larger UI (accounts, sync, notifications) would justify a framework and a real
backend.

## Accessibility (CLI and web)

Web UI:

- Semantic landmarks, a skip link, real `<button>`s, `aria-current` on tabs, and
  `aria-expanded`/`aria-controls` on Swap.
- Reactions are native radio groups inside `<fieldset>`/`<legend>`. Emoji are decorative
  (`aria-hidden`) and always paired with a text label.
- Status, deltas and roles never rely on color alone. There are text badges, ▲/▼ plus words,
  and a ⚠ plus text for meals that are too long for the night.
- Visible focus rings, touch targets of at least 44 px, light and dark themes via
  `prefers-color-scheme`, `prefers-reduced-motion` respected, and toasts announced through a
  polite live region.
- Not yet done: an audit with real screen readers (VoiceOver, NVDA) and automated contrast
  checks.

CLI:

- Plain-text output. Roles are written words (`familiar`, `NEW`, `TRY AGAIN`), not color or
  emoji, so output works with screen readers and in monochrome terminals.
- Errors go to stderr, prefixed with `error:`, and say how to fix the problem (for example, an
  unknown meal id points to `catalog` and `custom_meals`).
- Not yet reviewed: screen-reader walkthrough of the column-aligned output, localization, and
  reading level of the tips.

## Proposed success metrics

`report` already shows most of these from the household file.

| Metric | Source | Suggested target (to validate) |
|---|---|---|
| Distinct meals per 4 weeks vs. baseline rotation size | `report` | At least 1.5× baseline by week 8 |
| Rotation growth (adopted meals) | `report` | At least 1 adopted meal per month |
| Adoption rate (adopted ÷ trials resolved) | `report` | At least 40% |
| Plant or fish protein share of dinners | `report` | Up from baseline, for example at least 25% |
| Whole-grain or vegetable base share | `report` | Up from baseline |
| Average veg servings per dinner | `report` | At least 1.0 |
| Retention: weeks with a saved plan | `history` | At least 6 of the first 8 weeks |
| Perceived effort and dinner stress | Not instrumented, needs a survey | No increase vs. baseline |

The targets are placeholders that need sign-off from the issue owner.

## Open questions for review

1. Is the catalog's default "rut" list representative of the target families?
2. Should adoption require the parent or cook to accept, rather than the current majority rule?
3. Should `avoid` move to per-member constraints?
4. What delivery surface comes after the CLI (web, mobile, messaging reminders)?
