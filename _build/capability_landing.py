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

def links(items):
    return '<ul class="ess-task-links">' + ''.join(f'<li><a href="{escape(path)}"><strong>{escape(title)}</strong><span>{escape(detail)}</span></a></li>'
           for path, title, detail in items) + '</ul>'

def split_section(key, title, intro, art, items):
    primary_path, primary_title, _ = items[0]
    return (f'<section class="ess-capability-band" id="{key}">'
            f'<a class="ess-band-card" href="{escape(primary_path, quote=True)}" aria-label="{escape(primary_title, quote=True)}">'
            f'<span class="ess-band-art ess-icon-art">{drawing(art, "../")}</span>'
            f'<div class="ess-band-copy"><h2>{title}</h2><span>{intro}</span>'
            f'<strong>{escape(primary_title)} <span aria-hidden="true">→</span></strong></div></a>'
            f'{links(items[1:])}</section>')

def improve():
    replays = "".join(feature(title, desc, f"replay/?{params.replace('car=', 'example=', 1)}#{key}", key, "../", lazy=i>=3)
                      for i, (key, title, desc, params) in enumerate(REPLAYS))
    return f'''<main class="page ess-capabilities">
  <header class="ess-section-intro">
    <h1>Test</h1>
    <p class="lede">Test one car: watch it run or read the numbers, then try a different gear, a lighter setup or new suspension geometry before you buy parts.</p>
    <div class="ess-entry-actions">
      <a class="btn primary" href="../replay/?mode=single">Watch one car</a>
      <a class="btn secondary" href="../simulate/">Numbers and charts</a>
      <a class="btn secondary" href="../experience/#build">Modify a car first</a>
    </div>
    <p class="ess-entry-aside">Two cars, or before and after a change? <a href="../experience/#compare">Compare them</a>.</p>
  </header>
  <nav class="ess-section-index" aria-label="Engineering capabilities">
    {test_section_links()}
  </nav>
  <section class="ess-replay-band" id="replays">
    <div class="ess-band-heading"><div><h2>Watch it happen</h2><p>Six model-driven replays. Pick a maneuver, then choose the cars or the change you want to test.</p></div>
    <a href="../simulate/">Numbers and charts →</a></div>
    <div class="ess-replay-grid">{replays}</div>
  </section>
  {split_section("handling", "Suspension and handling", "Follow what the wheels and links do as the car moves.", "suspension", [
      ("../suspension-v2/", "Suspension geometry", "Explore front and rear geometry, camber and roll center."),
      ("../tools/spring-rate/", "Spring rate and ride frequency", "Find the wheel rate the tire actually feels."),
      ("../experience/?event=oval#compare", "Compare an oval run", "Compare two setups on the existing modeled oval."),
  ])}
  {split_section("drivetrain", "Engine and drivetrain", "Find out where a change helps, and what it costs elsewhere.", "gearing", [
      ("../experience/#build", "Modify engine or transmission", "Apply a supported donor, or enter your own measured change."),
      ("../experience/#performance", "Gearing and traction", "Compare ratios, shift speeds, cruise RPM and available grip."),
      ("../experience/#compare", "Compare modeled acceleration", "Run stock against modified, two cars or multiple setups."),
  ])}
  {split_section("grip", "Tires and traction", "See what limits grip when a car accelerates, turns or stops.", "traction", [
      ("../grip/", "Move load across four tires", "Adjust braking and cornering and see how tire loads respond."),
      ("../experience/#performance", "Compare tire and surface scenarios", "Check whether wheel force exceeds available grip."),
      ("../tools/load-transfer/", "Calculate load transfer", "Apply your car’s geometry, weight and acceleration."),
  ])}
  {split_section("balance", "Weight and balance", "Find out how much a lighter part helps and where its weight matters.", "balance", [
      ("../experience/#tools", "Weight and balance experiments", "Use the active vehicle to compare weight placement and ride."),
      ("../tools/cg-builder/", "Balance and CG Builder", "Work from individual axle or corner weights."),
      ("../tools/scale-delta/", "Estimate a part from corner scales", "Recover weight and longitudinal position from scale changes."),
  ])}
</main>'''

def learn(review_articles=()):
    lead = feature("How much grip do you have left while braking?",
                   "Read the traction circle, then move the brake input in the interactive diagram.",
                   "articles/traction-circle/#try-it", "traction", "../", "Interactive explanation", False)
    return f'''<main class="page ess-learning">
    <header class="ess-section-intro"><h1>Learn</h1><p class="lede">Understand what changes a car’s behavior. Start with a question, then try it on a car.</p>
      <div class="ess-entry-actions"><a class="btn primary" href="../articles/">Browse articles</a><a class="btn secondary" href="../tools/">Browse calculators</a><a class="btn secondary" href="../vehicles/">Look up a car</a></div>
      <p class="ess-entry-aside">Ready to try it on your own car? <a href="../build/">Go to Build</a>.</p></header>
    <div class="ess-learn-lead">{lead}
    <div><h2 id="engineering-foundations">Start with the fundamentals</h2>{links([
        ("../articles/traction-circle/", "Understanding the traction circle", "Why a single tire’s grip has to cover braking and turning."),
        ("../articles/weight-distribution-50-50/", "What 50/50 really means", "The balance number doesn’t tell you how far the weight sits from the center."),
        *((f"../{path}", title, desc) for path, title, _, desc in review_articles),
    ])}</div></div>
    <section class="ess-topic-list" aria-labelledby="learn-topics">
    <h2 id="learn-topics">Put the ideas to work</h2>
    <div class="ess-topic-row"><div><h3>Grip and load transfer</h3><p>Start with a visual demo, then calculate your own case.</p></div>{links([
      ("../grip/", "Interactive tire loads", "See braking and cornering move load between tires."),
      ("../tools/load-transfer/", "Advanced load transfer", "Calculate longitudinal and lateral load with your own settings."),
    ])}</div>
    <div class="ess-topic-row"><div><h3>Springs and geometry</h3><p>Understand wheel movement, rates and body motion.</p></div>{links([
      ("../suspension-v2/", "Explore suspension geometry", "Watch camber and roll center move as travel and geometry change."),
      ("../tools/spring-rate/", "Calculate ride frequency", "Go from spring rate and motion ratio to wheel rate."),
    ])}</div>
    <div class="ess-topic-row"><div><h3>Mass and measurement</h3><p>Use real scale numbers to judge a proposed change.</p></div>{links([
      ("../tools/scale-delta/", "Find a part’s weight and position", "Compare readings before and after the part comes off."),
      ("how-ess-measures/", "How ESS measures", "Establish a baseline and check the modeled change."),
    ])}</div>
    </section>
    <section class="ess-topic-list" aria-labelledby="learn-watch">
    <h2 id="learn-watch">See it happen</h2>
    <div class="ess-topic-row"><div><h3>Simulators</h3><p>Watch a car launch, brake and corner on the model, then change one thing.</p></div>{links([
      ("../replay/?mode=single", "Watch one car", "Launch, braking, cornering and corner sequences."),
      ("../improve/", "All simulators and experiments", "Every replay and engineering experiment in one place."),
    ])}</div>
    <div class="ess-topic-row"><div><h3>Vehicles</h3><p>Real specifications and sources behind every model.</p></div>{links([
      ("../vehicles/", "Find a car", "Specifications and sources for 120 cars."),
      ("../vehicles/compare/", "Why two cars differ", "Put two cars’ specifications side by side."),
    ])}</div>
    </section>
</main>'''


def build_landing():
    """Build: one visitor intention across existing capabilities (owner 28 Nov, Learn / Build). No new tools."""
    return f'''<main class="page ess-learning ess-build-landing">
    <header class="ess-section-intro"><h1>Build</h1><p class="lede">Make your car better. Start with your car, try a change, test and compare it, then plan what to do first. Your car stays with you from step to step.</p>
      <div class="ess-entry-actions"><a class="btn primary" href="../experience/?custom=1#build">Start with my car</a><a class="btn secondary" href="../vehicles/">Find a documented car</a><a class="btn secondary" href="../experience/?view=garage#garage">My Garage</a></div>
      <p class="ess-entry-aside">Not sure why a result moved? <a href="../learn/">Learn the principles</a>.</p></header>
    <section class="ess-topic-list" aria-labelledby="build-steps">
    <h2 id="build-steps">From idea to decision</h2>
    <div class="ess-topic-row"><div><h3>1 · Choose the car</h3><p>Your own measurements, or a documented car to start from.</p></div>{links([
      ("../experience/?custom=1#build", "Enter my own car", "Weight, wheelbase, tires, power and gearing."),
      ("../vehicles/", "Find a car", "Specifications and sources for 120 cars."),
    ])}</div>
    <div class="ess-topic-row"><div><h3>2 · Make a change</h3><p>Swap a part, change gearing or move suspension geometry.</p></div>{links([
      ("../experience/#build", "Modify a car", "Engine, transmission, tires, weight and more."),
      ("../suspension-v2/", "Suspension geometry", "Move a pivot and watch camber and roll center."),
    ])}</div>
    <div class="ess-topic-row"><div><h3>3 · Test it</h3><p>Watch it run, or read the numbers.</p></div>{links([
      ("../replay/?mode=single", "Watch one car", "Launch, braking, cornering and corner sequences."),
      ("../simulate/", "Numbers and charts", "Acceleration, gearing and grip results."),
      ("../improve/", "All tests", "Every simulator and experiment."),
    ])}</div>
    <div class="ess-topic-row"><div><h3>4 · Compare</h3><p>Before and after one change, or two different cars.</p></div>{links([
      ("../experience/#compare", "Compare results", "Two cars, or two setups of one car."),
      ("../replay/?mode=change", "Watch before and after", "See one change side by side."),
    ])}</div>
    <div class="ess-topic-row"><div><h3>5 · Plan and measure</h3><p>Decide what to do first, then check the result on the car.</p></div>{links([
      ("../plan/", "Plan a project", "Set a goal and decide what to change first."),
      ("../tools/scale-delta/", "Measure a part on the scales", "Find a part’s weight and position from corner readings."),
      ("../learn/how-ess-measures/", "How ESS measures", "Baselines, estimates and what counts as evidence."),
    ])}</div>
    </section>
</main>'''
