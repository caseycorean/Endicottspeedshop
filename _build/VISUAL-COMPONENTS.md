# ESS shared visual components (28 Nov 2026)

Reuse these before drawing anything page-specific. Engineering diagrams keep using calculated geometry.

| Need | Use | Where |
|---|---|---|
| Colours, surfaces, borders, buttons, cards | Theme tokens (`--np-*`), white theme block at the end | `assets/ess-neutral.css` |
| Navigation / card / ordinary symbols | `icon(name)` — Lucide outline set, `currentColor`, transparent | `_build/icons.py` |
| Menu sections and children | `SECTIONS` (six peers, every child an existing route) | `_build/site_navigation.py` |
| Homepage intentions | `INTENTS` (label, line, route, icon) | `_build/home.py` |
| Hub cards (Test, Learn, homepage carousels) | `feature()` / `split_section()`; real replay captures or `ART_ICONS` | `_build/capability_landing.py` |
| Replay car, lane colours, body styles, legend figures | `drawCar`, `LANE_COLORS`, `LANE_STYLES`, `liveFigure` | `experience/replay/stage.mjs` |
| Replay stage palette | `--replay-*` tokens | `assets/ess-neutral.css` (end) |

Affordances: an arrow (→) goes somewhere; a chevron opens or expands in place; underlined text is an inline link.
Replay identification: colour + body style (solid / outline / dashed) + lane position, named once in the legend.
Replay thumbnails (`assets/capabilities/*.webp`) are captures of the live renderer; recapture them after a renderer
change (720 × 318, letterboxed with the stage background).
