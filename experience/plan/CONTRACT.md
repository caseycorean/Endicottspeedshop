# Plan ↔ My Garage contract (Claude, 26 Nov 2026)

Plan owns the **vehicle development plan** record. My Garage (Work) owns cars, saved configurations, Garage name and personalization. Neither keeps a copy of the other's list.

## Storage
- Key `ess.plan.v1` (this browser only): `{ v: 1, active: <project id>, projects: [Project, …] }`, max 12 projects.
- Read and write only through `experience/plan/plan-store.mjs` (`loadStore`, `saveStore`, `upsert`, `remove`, `cleanProject`). Every read is validated; corrupt data loads as an empty store.

## Project
| Field | Meaning |
|---|---|
| `id` | stable id (UUID) |
| `name` | personal project name (≤ 60) |
| `vision` | owner's description of the intended result (≤ 600) |
| `vehicle` | `null` (objective-first start) or `{ id, garageKey?, setup?, mode? }` — `id` is the shared catalogue id; `garageKey` is the `ess.garage.v1` entry the owner picked; `setup`/`mode` a cleaned configuration copy so the plan still runs if the Garage entry is removed |
| `objectives[]` | `{ key, done{step:true}, approach, decisionNote, notes, blockers[], measured, measuredOn }`; keys and steps in `objectives.mjs` |
| `created`, `updated` | `YYYY-MM-DD` |

Progress is the list of completed steps and decisions (`completed()`, `stage()`, `summary()`), never a percentage.

## What Garage can do with it
- Show a vehicle's plan(s): `loadStore().projects.filter(p => p.vehicle?.garageKey === entry.key || p.vehicle?.id === entry.setup.id)`.
- Link to a plan: `../plan/` (the active project opens). A per-project deep link is not yet implemented.
- Show `summary(project)` and `stage(objective)` for "recent activity".

## What Plan does with Garage and active configuration
- Reads `getActive()` (offer "Use <car>") and `getGarage()` (choose a saved car). Never writes `ess.garage.v1`.
- Writes `ess.active-configuration.v1` only when the owner picks a car in Plan **and** no active configuration exists.

## Reserved for later (not implemented)
`photos` (current / aspirational), inspiration collections, saved experiments per objective, community publishing. Add as optional project fields through `cleanProject`; do not create a second record.

## Sharing
`encodePlan()` → `#p=…` on `/plan/`: name, vision, car (no Garage key) and objectives including notes. The recipient sees a read-only copy and can save it as a new project; their own plans and Garage are unchanged.

## Integrated behavior (Work, November 26)

- Garage lists the canonical Plan records from `loadStore()`. Local project links use `planHref(id)` and reopen that exact project and its last selected objective. `focus` is optional in existing records and is local only.
- Configuration cards associate via the saved Garage entry key first. A project with no Garage key can match the same configuration and mode, or a stock catalogue plan can match a stock baseline. Shared copies have no sender-side Garage key.
- A contextual start from a vehicle reference (`?car=<catalogue id>`) or saved Garage setup (`?garage=<local key>`) proposes that baseline. The visitor chooses an objective before a project is created. An existing active Garage configuration stays active.
- Garage owns the vehicle nickname and its vehicle notes. Project name, vision and development objectives belong to Plan. Saved replay/compare activities use the existing Garage activity store and the existing replay/compare share formats.
- Custom configurations can be attached from Garage. The Plan replay model continues to use supported catalogue configurations. The custom reference and qualitative planning workflow remain available.
- Shared links stay read-only on arrival. The recipient can inspect objectives and steps. Saving a copy writes only a new Plan record, with its own project ID; an at-capacity store keeps the read-only preview open and explains how to make space.

## Release revision (Claude, November 26–27)
- **Exploration before saving.** Choosing an objective with no open plan shows the model result on the context car (exact page, active configuration or Garage pick) or on a labeled example (`firebird`, "Example car … Not your car"). Exploring writes nothing: no `ess.plan.v1`, no `ess.active-configuration.v1`. "Save to a plan" creates the project; only a real car is saved as the plan's vehicle, and only then is a prediction saved. Inside an existing plan, adding an objective saves it as before.
- **Optional objective fields** (validated by `experience/plan/outcomes.mjs` through `cleanObjective`; absent when not recorded):
  - `expectation` `{ metric, value, on, afterReveal, note }`: the owner's belief, in canonical units. `afterReveal` is true unless it was entered with the model result hidden ("Guess first").
  - `prediction` `{ metric, before, after, change, label, vehicle, vname, sig, on }`: a frozen ESS model run. It is never recomputed. Unit changes only reformat it; a car change leaves it attributed to its own `vehicle`/`sig`.
  - `measurement` `{ metric, before?, after, method: 'standard'|'other', conditions, on, sig }`: the owner's test on the configuration `sig`.
  - `metric` is fixed per objective (`LOOP_METRIC`: handling → skidpad g, braking → 60–0 ft, power/weight/traction → quarter-mile s, comfort → 60–0 ft). Polar moment has no loop.
- **Comparison rule** (`compareLoop`): a numeric finding only for the same metric, a `standard` method and the same configuration signature. A measured change is compared with the predicted change when a "before" exists. Otherwise the readings are shown side by side, with the reason they aren't compared.
- **Progress** is accomplishments (`accomplishments()`, `progress()`): prediction saved, expectation recorded, approach chosen, decision recorded, result measured, open questions. Question/Learn/Experiment/Components no longer have checkboxes. Old `done` flags are kept in stored records but no longer count.
- **Garage unchanged.** `summary()`, `projectsForVehicle()`, `planHref()` and the `?project=` deep link behave as before. Plan still never writes `ess.garage.v1`. After a measurement, the owner is pointed to My Garage to update the car's setup themselves. Recording completed modifications into Garage history with explicit confirmation is future work.
- The share codec carries the new fields. A recipient sees them read-only and can save a copy.

## Comparison-basis correction (Claude, November 26, after Work QA)
- `expectation` is now `{ metric, gain, on, afterReveal, note }`: the expected improvement (positive = quicker, shorter or more grip). Earlier absolute `value` entries are kept and shown, but never compared.
- `measurement.method` is a timing or test convention: quarter mile `standstill` | `timeslip` | `other`; stop and skidpad `standard` | `other`. The earlier quarter-mile `standard` ("timeslip or timing gear") is ambiguous and is read as `other`.
- New `sameConditions`, `sameChange`, `sameConfig` booleans. They default to false (not confirmed).
- `compareLoop` gives a numeric finding only for: the model's convention (`MODEL_TIMING`: standstill quarter mile, 60–0 stop, steady 200 ft circle); a measured before and after; the same configuration signature; and all three confirmations. It compares the measured improvement with the predicted improvement, never absolute values. Otherwise it returns `{ kind: 'shown', reasons }`, and the page lists those reasons (`NOT_COMPARED`).
