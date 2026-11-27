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
