"""Public visitor entrances backed by currently functioning ESS routes."""
from html import escape
from icons import icon
from site_navigation import test_section_links

MATCHUP = "vehicles/compare/?a=1990-mazda-mx-5-miata-1-6-base-manual-m5-us&b=2023-honda-civic-type-r-six-speed-manual-m6-us"
MUSCLE_MATCHUP = "vehicles/compare/?a=2002-chevrolet-corvette-z06-ls6-six-speed-m6-us&b=2017-chevrolet-camaro-zl1-ten-speed-coupe-a10-us"

# All replay previews are captured from the existing solver's renderer.
REPLAYS = (
    ("accelerate", "Launch & accelerate", "Two cars launch side by side. Watch where gearing and grip open the gap.", "car=camaro"),
    ("brake", "Brake in a straight line", "Watch the same car stop on two tire setups and compare the distances.", "car=camaro&compare=change"),
    ("corner", "Hold a corner", "Compare steady-state cornering speed on a fixed radius.", "car=miata"),
    ("entry", "Brake into a corner", "See how braking and cornering compete for the same grip at entry.", "car=miata"),
    ("exit", "Power out of a corner", "Compare how the model puts power down as the steering opens.", "car=miata"),
    ("sequence", "Link a series of corners", "Follow a prescribed line through a hairpin, sweeper or S-curve.", "car=miata"),
)

# Owner 28 Nov: real replay captures stay; the hand-drawn card illustrations are replaced by the shared icon set.
ART_ICONS = {"miata-type-r": "arrow-left-right", "compare": "arrow-left-right", "plan": "clipboard-list", "traction": "disc",
             "suspension": "move-vertical", "gearing": "settings", "balance": "weight"}

def is_capture(key):
    return any(key == replay[0] for replay in REPLAYS)

def drawing(key, rel="", lazy=True):
    if is_capture(key):
        loading = ' loading="lazy"' if lazy else ''
        return f'<img src="{rel}assets/capabilities/{key}.webp" alt="" width="720" height="318"{loading}>'
    return icon(ART_ICONS[key])

def feature(title, description, path, art, rel="", label="", lazy=True):
    caption = f'<span class="ess-feature-label">{escape(label)}</span>' if label else ''
    return (f'<a class="ess-feature-card" href="{escape(rel+path, quote=True)}">'
            f'<span class="ess-feature-art{"" if is_capture(art) else " ess-icon-art"}">{drawing(art, rel, lazy)}</span><span class="ess-feature-copy">{caption}'
            f'<strong>{escape(title)}</strong><span>{escape(description)}</span></span></a>')

def tiles(items, css="ess-tiles"):
    """Large whole-card destinations: (path, icon, title, detail)."""
    return (f'<div class="{css}">' + ''.join(
        f'<a class="ess-tile" href="{escape(path, quote=True)}">{icon(art)}<strong>{escape(title)}</strong><span>{escape(detail)}</span></a>'
        for path, art, title, detail in items) + '</div>')

def crossover(text, path, label):
    return f'<a class="ess-crossover" href="{escape(path, quote=True)}"><span>{escape(text)}</span><strong>{escape(label)}</strong></a>'

def step(number, title, path, detail, more=()):
    extra = ''.join(f'<a href="{escape(to, quote=True)}">{escape(name)}</a>' for name, to in more)
    return (f'<li class="ess-step">{icon(number)}<div>'
            f'<a class="ess-step-main" href="{escape(path, quote=True)}">{escape(title)}</a><p>{escape(detail)}</p>'
            + (f'<p class="ess-step-more">{extra}</p>' if extra else '') + '</div></li>')

# Article directory images (owner 28 Nov): a representative picture beside an article's title where one exists.
# Keyed by article slug; files live in assets/editorial/<slug>/. Articles without one stay text-only.
THUMBS = {
    "proportion-before-paint": ("proportion/thumb.svg", "Side-profile drawing of a coupe with its wheels near the corners"),
    "plan-before-you-buy": ("plan/thumb.svg", "Goal, test, measure: the planning loop"),
    "factory-in-the-garage": ("garage-factory/thumb.svg", "Icons for scan, design, print and make"),
    "cobra-daytona-coupe": ("cobra-daytona-coupe/power-vs-speed.svg", "Chart of power needed rising with the cube of top speed"),
}

def _thumb(path):
    slug = path.rstrip("/").split("/")[-1].split("#")[0]
    if slug not in THUMBS:
        return ""
    src, alt = THUMBS[slug]
    return f'<img class="ess-link-thumb" src="../assets/editorial/{escape(src)}" alt="{escape(alt)}" width="112" height="64" loading="lazy">'

def links(items):
    out = []
    for path, title, detail in items:
        thumb = _thumb(path)
        cls = ' class="has-thumb"' if thumb else ''
        out.append(f'<li{cls}><a href="{escape(path)}">{thumb}<strong>{escape(title)}</strong><span>{escape(detail)}</span></a></li>')
    return '<ul class="ess-task-links">' + ''.join(out) + '</ul>'

def split_section(key, title, intro, art, items):
    primary_path, primary_title, _ = items[0]
    return (f'<section class="ess-capability-band" id="{key}">'
            f'<a class="ess-band-card" href="{escape(primary_path, quote=True)}" aria-label="{escape(primary_title, quote=True)}">'
            f'<span class="ess-band-art ess-icon-art">{drawing(art, "../")}</span>'
            f'<div class="ess-band-copy"><h2>{title}</h2><span>{intro}</span>'
            f'<strong>{escape(primary_title)} <span aria-hidden="true">→</span></strong></div></a>'
            f'{links(items[1:])}</section>')

def group(title, items):
    return f'<div class="ess-group"><h3>{escape(title)}</h3>{links(items)}</div>'

def improve():
    replays = "".join(feature(title, desc, f"replay/?{params.replace('car=', 'example=', 1)}#{key}", key, "../", lazy=i>=3)
                      for i, (key, title, desc, params) in enumerate(REPLAYS))
    return f'''<main class="page ess-capabilities ess-landing">
  <header class="ess-landing-head"><h1>Simulators</h1>
    <p class="lede">Watch a car run on the model, then change one thing. Pick a maneuver below, or <a href="../simulate/">see the numbers and charts</a>.</p></header>
  <section class="ess-replay-band" id="replays" aria-label="Replays">
    <div class="ess-replay-grid">{replays}</div>
  </section>
  <section class="ess-landing-section" aria-labelledby="experiments">
    <h2 id="experiments">Experiments by system</h2>
    <div class="ess-groups">
      <div id="handling">{group("Suspension and handling", [
        ("../suspension-v2/", "Suspension geometry", "Front and rear geometry, camber and roll center."),
        ("../tools/spring-rate/", "Spring rate and ride frequency", "The wheel rate the tire actually feels."),
        ("../experience/?event=oval#compare", "Compare an oval run", "Two setups on the modeled oval."),
      ])}</div>
      <div id="drivetrain">{group("Engine and drivetrain", [
        ("../experience/#build", "Modify engine or transmission", "A supported donor, or your own measured change."),
        ("../experience/#performance", "Gearing and traction", "Ratios, shift speeds, cruise RPM and grip."),
        ("../experience/#compare", "Compare modeled acceleration", "Stock against modified, or two cars."),
      ])}</div>
      <div id="grip">{group("Tires and traction", [
        ("../grip/", "Move load across four tires", "Brake and corner, and watch the tire loads."),
        ("../experience/#performance", "Tire and surface scenarios", "Does wheel force exceed available grip?"),
        ("../tools/load-transfer/", "Calculate load transfer", "Your car’s geometry, weight and acceleration."),
      ])}</div>
      <div id="balance">{group("Weight and balance", [
        ("../experience/#tools", "Weight and balance experiments", "Weight placement and ride on your car."),
        ("../tools/cg-builder/", "Balance and CG Builder", "Work from axle or corner weights."),
        ("../tools/scale-delta/", "Estimate a part from corner scales", "Weight and position from scale changes."),
      ])}</div>
    </div>
  </section>
  {crossover("Want to test your own car?", "../build/", "Build")}
</main>'''

def learn(review_articles=()):
    """Learn (owner 28 Nov, Learn / Build): lead with what works best today (vehicles, simulators, experiments,
    calculators); reading follows; one crossover to Build."""
    return f'''<main class="page ess-learning ess-landing">
    <header class="ess-landing-head"><h1>Learn</h1><p class="lede">See what makes a car perform, on real cars with real numbers.</p></header>
    {tiles([
      ("../vehicles/", "car", "Look up a car", "Specifications and sources for 120 cars."),
      ("../improve/", "circle-play", "Watch it happen", "Launch, braking and cornering on the model."),
      ("../suspension-v2/", "move-vertical", "Try an experiment", "Move a suspension pivot and watch the wheel."),
      ("../tools/", "calculator", "Calculate", "Weight, load transfer, springs and part weights."),
    ])}
    <section class="ess-landing-section" aria-labelledby="learn-read">
      <h2 id="learn-read">Articles and features</h2>
      {links([
        ("../articles/traction-circle/#try-it", "Understanding the traction circle", "Interactive: move the brake input and watch the grip that is left for turning."),
        ("../articles/weight-distribution-50-50/", "What 50/50 really means", "Why where the weight sits matters as much as the split."),
        *((f"../{path}", title, desc) for path, title, _, desc in review_articles),
        ("how-ess-measures/", "How ESS measures", "Baselines, estimates and what counts as evidence."),
      ])}
      <p class="ess-more-link"><a href="../articles/">All articles</a></p>
    </section>
    {crossover("Ready to try it on your car?", "../build/", "Build")}
</main>'''

def build_landing():
    """Build (owner 28 Nov, Learn / Build): start with a car, then four plain steps on existing routes.
    The working car carries through every step. No new tools."""
    return f'''<main class="page ess-learning ess-landing ess-build-landing">
    <header class="ess-landing-head"><h1>Build</h1><p class="lede">Make your car better. Your car stays with you from step to step.</p></header>
    {tiles([
      ("../experience/?custom=1#build", "wrench", "Start with my car", "Enter weight, tires, power and gearing."),
      ("../vehicles/", "car", "Pick a documented car", "Start from one of 120 cars with sources."),
    ], "ess-tiles ess-tiles-two")}
    <section class="ess-landing-section" aria-labelledby="build-steps">
      <h2 id="build-steps">Then, in any order</h2>
      <ul class="ess-steps">
        {step("settings", "Make a change", "../experience/#build", "Swap a part, change gearing or weight.", [("Suspension geometry", "../suspension-v2/")])}
        {step("gauge", "Test it", "../replay/?mode=single", "Watch it run on the model.", [("Numbers and charts", "../simulate/"), ("All simulators", "../improve/")])}
        {step("arrow-left-right", "Compare", "../experience/#compare", "Before and after, or two cars.", [("Watch before and after", "../replay/?mode=change")])}
        {step("clipboard-list", "Plan the project", "../plan/", "Decide what to change first.", [("Measure a part", "../tools/scale-delta/"), ("How ESS measures", "../learn/how-ess-measures/")])}
      </ul>
    </section>
    {crossover("Not sure why a result moved?", "../learn/", "Learn")}
</main>'''


def hub(title, lede, items, cross):
    """A plain list hub (Calculators, Articles) in the same card language as Learn and Build."""
    return (f'<main class="page ess-landing"><header class="ess-landing-head"><h1>{escape(title)}</h1><p class="lede">{escape(lede)}</p></header>'
            f'{links(items)}{crossover(*cross)}</main>')
