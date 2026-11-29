# Page content for endicottspeedshop.com. Edit here, then run: python3 _build/build.py
import json, os, re
from html import escape, unescape
from icons import icon
from reference_pages import discovery
from pathlib import Path
HERE = os.path.dirname(os.path.abspath(__file__))

ARTICLES = [
 ("articles/weight-distribution-50-50/", "What 50/50 Weight Distribution Really Means", "Engineering foundations",
  "A balanced car is a good thing, but the percentage alone doesn't tell you where the mass sits — and that matters too."),
 ("articles/traction-circle/", "Understanding the Traction Circle", "Engineering foundations",
  "Why braking into a corner costs grip, and how tires set the limit on everything the car can do."),

]
EDITORIAL_PREVIEW = os.environ.get('ESS_EDITORIAL_PREVIEW') == '1'
# Owner 28 Nov (editorial release review): both passed independent editorial and numerical review and are released.
# Self-contained article bodies in _build/content/<slug>.html with live examples (editorial-examples.mjs).
STANDALONE_ARTICLES = [
 ("articles/spring-rate-vs-wheel-rate/", "Why the Same Spring Can Feel Softer at the Wheel", "Engineering foundations",
  "Compare two installations of the same spring and repeat the calculation in the ESS tool."),
 ("articles/why-0-60-times-disagree/", "Why Two Honest 0–60 MPH Times Disagree", "Engineering foundations",
  "See how one-foot rollout changes a 0–60 time on the same modeled run."),
 ("articles/load-transfer-braking/", "Where the Weight Goes When You Brake", "Engineering foundations",
  "How much load moves onto the front tires in a hard stop, and the three numbers that decide it."),
 ("articles/herb-adams-chassis-engineer/", "Herb Adams and the Gray Ghost: Soft Springs, Big Bars", "Feature · Engineers",
  "The Pontiac engineer behind the Trans Am raced a family Tempest against Donohue, then wrote the book on chassis setup."),
 ("articles/proportion-before-paint/", "What Makes a Car Look Right: Proportion Before Paint", "Feature · Design",
  "Wheels at the corners, arches filled, a long dash-to-axle and a settled stance."),
 ("articles/plan-before-you-buy/", "Why We Plan Before We Buy Anything", "Build planning",
  "Six steps for deciding what to measure, change and buy on a project car."),
 ("articles/factory-in-the-garage/", "The Factory in Your Garage", "Feature · Modern methods",
  "Scanning, free CAD, 3D printing and online laser cutting and machining: how a home builder can now go from idea to part."),
 ("articles/mark-stielow-pro-touring/", "Mark Stielow and the Camaro That Learned to Turn", "Feature · Builders",
  "How a GM engineer's One Lap of America Camaro helped start pro touring, and why it was a systems problem, not a horsepower one."),
 ("articles/cobra-daytona-coupe/", "The Cobra Daytona Coupe: Finding Speed in the Air", "Feature · Engineering history",
  "How Peter Brock's Kamm-tail coupe found the top speed the Cobra roadster lacked, and why drag mattered more than power."),
]
ARTICLES += STANDALONE_ARTICLES
# Directory order (owner 28 Nov): alternate features and fundamentals so the first screen shows the range.
REVIEW_ARTICLES = []  # drafts awaiting editorial review (preview builds only)
TOOLS = [
 ("tools/cg-builder/", "Balance & CG Builder", "New",
  "Start from your scale numbers, add, remove or move parts, and watch front %, side-to-side balance and center of gravity move. Includes illustrative parts and positions."),
 ("weight-distribution-calculator/", "Weight Distribution Calculator", "Original",
  "The quick version: move or change components and see the front-to-rear balance change."),
 ("tools/load-transfer/", "Load Transfer Calculator", "New",
  "See how much load moves front to rear under braking and side to side in a corner, and what each tire carries when you brake into a turn."),
 ("tools/spring-rate/", "Spring Rate & Ride Frequency", "New",
  "Turn a spring rate into the rate the wheel actually feels, see how stiff the car rides, and find the spring you need for a target."),
 ("tools/scale-delta/", "Part Weight from Corner Scales", "New",
  "Weigh the car before and after removing a part to get the part's weight AND where it sat — the method ESS uses."),
]

CATS = {"Engineering foundations": "cat-found", "Build data": "cat-data", "Testing": "cat-test"}
def cat(t):
    return CATS.get(t, "cat-notes" if t.startswith("Build notes") else "")

def cards(items, rel):
    return "".join(f'<article class="card"><span class="tag {cat(t)}">{t}</span><h3><a href="{rel}{p}">{h}</a></h3><p>{d}</p><a class="more" href="{rel}{p}">Open</a></article>' for p, h, t, d in items)

# Goal-first routing (owner desktop review, 24 Nov 2026): each goal pairs the idea with a tool.
GOALS = [
 ("Balance and weight placement", "Where your car's weight sits, and what moving, removing or swapping parts does to it.",
  [("What 50/50 really means", "articles/weight-distribution-50-50/"), ("Balance &amp; CG Builder", "tools/cg-builder/")]),
 ("Grip in corners and under braking", "How tires share their grip, and how much load moves when you brake, accelerate and turn.",
  [("Understanding the traction circle", "articles/traction-circle/"), ("Load Transfer Calculator", "tools/load-transfer/")]),
 ("Springs and ride", "Turn a spring rate into what the wheel feels, and find the spring for the ride you want.",
  [("Spring Rate &amp; Ride Frequency", "tools/spring-rate/")]),
 ("Know what your parts weigh", "Measured second-gen F-body part weights, and how to weigh parts on your own car.",
  [("How ESS measures parts", "learn/how-ess-measures/"), ("Part Weight from Corner Scales", "tools/scale-delta/")]),
]
def GOALS_HTML(rel):
    return "".join(f'<article class="card goal"><h3>{g}</h3><p>{d}</p><ul class="links">' +
                   "".join(f'<li><a href="{rel}{h}">{n}</a></li>' for n, h in links) + '</ul></article>' for g, d, links in GOALS)

def article_directory(articles):
    groups = {
        "Engineering foundations": [],
        "Cars and people": [],
        "Design and build planning": [],
    }
    for path, title, kicker, description in articles:
        if kicker.startswith("Engineering"):
            group = "Engineering foundations"
        elif kicker in ("Feature · Engineering history", "Feature · Builders", "Feature · Engineers"):
            group = "Cars and people"
        else:
            group = "Design and build planning"
        slug = path.rstrip("/").split("/")[-1]
        body = (Path(HERE) / "content" / f"{slug}.html").read_text(encoding="utf-8")
        body = re.sub(r"<(?:script|style)\b[^>]*>.*?</(?:script|style)>", "", body, flags=re.S)
        words = " ".join(unescape(re.sub(r"<[^>]+>", " ", body)).split())
        groups[group].append(
            f'<li data-article-entry data-search="{escape(words)}">'
            f'<a href="../{escape(path)}">{escape(title)}</a><p>{escape(description)}</p></li>'
        )
    groups["Engineering foundations"].append(
        '<li data-article-entry><a href="../learn/how-ess-measures/">How ESS measures</a>'
        '<p>Baselines, estimates and what counts as evidence.</p></li>'
    )
    sections = "".join(
        f'<details open data-article-group><summary>{escape(name)}</summary><ul>{"".join(items)}</ul></details>'
        for name, items in groups.items() if items
    )
    feature = ('<a class="article-directory-feature" href="cobra-daytona-coupe/">'
               '<img src="../assets/editorial/cobra-daytona-coupe/csx2287.webp" alt="" width="1280" height="854">'
               '<div><span>Featured</span><strong>The Cobra Daytona Coupe</strong>'
               '<span>Finding speed in the air</span></div></a>')
    return (
        '<main class="page ess-landing article-directory" data-article-directory>'
        '<header class="ess-landing-head"><h1>Articles</h1></header>'
        f'{feature}<div class="article-directory-search" hidden>'
        '<label for="article-search">Search articles</label><input type="search" id="article-search" placeholder="Try spring rate or Daytona">'
        '<p role="status" data-article-count></p></div>'
        f'{sections}</main>'
    )


def journey(path, rel):
    """Mount point for the model-driven 'try it on a car' band (experience/journey.mjs). Visible content, filled by the
    visitor's active car or the page's reference car; links open the experiment already applied."""
    key = path.strip("/").replace("/index.html", "") or "home"
    return (f'<section class="ig-journey" data-ess-journey="{key}" data-lab-root="{rel}experience/" aria-label="Try it on a car">'
            f'<noscript><p><a href="{rel}experience/">Try it on a car</a></p></noscript></section>')

def article(page, path, title, kicker, desc, meta, body):
    rel = "../" * path.count("/")
    next_name, next_tool = ("Try the Load Transfer Calculator", "tools/load-transfer/") if "traction-circle" in path else (
        "Try the Balance &amp; CG Builder", "tools/cg-builder/")
    page(path + "index.html", f"{title} | Endicott Speed Shop", desc,
         f'<main class="page narrow article ig-article"><div class="kicker">{kicker}</div><h1>{title}</h1><div class="meta">{meta}</div>{body}'
         f'{journey(path, rel)}'
         f'<div class="section"><div class="section-label">Keep going</div><p><a href="{rel}{next_tool}">{next_name}</a> · <a href="{rel}articles/">All articles</a></p></div></main>',
         active="Articles")

from home import homepage, grip_entrance
from capability_landing import improve, learn, build_landing, hub

def build(page):
    page("index.html", "Endicott Speed Shop | Learn. Build.",
         "Learn what makes a car perform, then build yours: real specifications, engineering experiments and tools to test changes in weight, grip, gearing and suspension.",
         homepage())
    page("grip/index.html", "Tire Load Experiment | Endicott Speed Shop",
         "See how braking and cornering move load between your tires with an interactive experiment.",
         grip_entrance(), extra_head='<script type="module" src="../assets/grip-lab.js"></script>')

    # TOOLS HUB
    page("tools/index.html", "Calculators | Endicott Speed Shop", "Free calculators for weight distribution, center of gravity, load transfer, spring rates and part weights.",
         hub("Calculators", "Model it before you build it. Each result is an estimate you can check against your own measurements.", [
           ("../tools/cg-builder/", "Balance & CG Builder", "Start from scale numbers, then add, remove or move parts."),
           ("../weight-distribution-calculator/", "Weight distribution, quick version", "Move a component and see the front-to-rear balance change."),
           ("../tools/load-transfer/", "Load transfer", "What each tire carries when you brake, corner or both."),
           ("../tools/spring-rate/", "Spring rate and ride frequency", "The rate the wheel feels, and the spring for a target ride."),
           ("../tools/scale-delta/", "Part weight from corner scales", "A part’s weight and where it sat, from before-and-after readings."),
         ], ("Want to see it on a whole car?", "../improve/", "Simulators")), active="Tools", journey=False)

    page("improve/index.html", "Test | Endicott Speed Shop",
         "Try graphical automotive simulations and engineering experiments for suspension, gearing, traction and weight.",
         improve(), active="Test", journey=False)
    page("learn/index.html", "Learn | Endicott Speed Shop",
         "Automotive engineering articles, hands-on experiments and calculators.",
         learn(STANDALONE_ARTICLES + (REVIEW_ARTICLES if EDITORIAL_PREVIEW else [])), active="Learn", journey=False)

    # ARTICLES HUB
    page("articles/index.html", "Articles | Endicott Speed Shop", "Engineering foundations from Endicott Speed Shop.",
         article_directory(ARTICLES + (REVIEW_ARTICLES if EDITORIAL_PREVIEW else [])),
         active="Articles", journey=False,
         extra_head='<script type="module" src="../experience/editorial-examples.mjs"></script>')

    page("learn/how-ess-measures/index.html", "How ESS measures | Endicott Speed Shop",
         "How Endicott Speed Shop establishes a measurable baseline, models changes and checks the results.",
         """<main class="page narrow article"><div class="kicker">How ESS measures</div>
<h1>Build a case for the change.</h1>
<p class="lede">Every result on ESS starts from a baseline and is labeled for what it is. This is how we separate a published specification, a measurement and a model estimate — and how you can do the same with your own car.</p>
<h2>Start with the car and its job</h2><p>A daily-driver hatchback, a tow-capable pickup and a track car have different goals. Establish a baseline for the one you have. Record the exact configuration, the equipment, and the conditions that matter.</p>
<h2>Model one change</h2><p>Use a shared model to see what changing gearing, tires, weight or suspension might do. Distinguish factory specifications, independent tests and your own measurements from estimates.</p>
<h2>Repeat the measurement</h2><p>Check the prediction under comparable conditions. Capture the setup and what changed, including results that challenge the model.</p>
<h2>How figures are labeled</h2><p><strong>Published specification</strong>: a manufacturer figure for a named configuration. <strong>Independent test</strong>: a figure measured by a third party, with its method where known. <strong>Measurement</strong>: a value weighed or measured directly. <strong>Calculated</strong>: derived from published figures, such as a front share from axle weights. <strong>Model estimate</strong>: an ESS prediction from those inputs. A vehicle page shows which one each figure is and links its source.</p>
<p><a href="../../vehicles/">Find a documented baseline</a> · <a href="../../improve/">Try a simulator</a> · <a href="../../build/">Start a build</a> · <a href="../../plan/">Plan a build</a></p>
</main>""", active="Research")
    page("build/index.html", "Build | Endicott Speed Shop",
         "Start with your car, try a change, test and compare it, then plan what to do first.",
         build_landing(), active="Build", journey=False)

    # ABOUT (owner 28 Nov, editorial release review): identity first, history last and brief. No invented history or credentials.
    page("about/index.html", "About | Endicott Speed Shop",
         "Endicott Speed Shop brings automotive engineering within reach of enthusiasts: documented vehicle specifications, simulations, articles and tools to learn how cars work and build yours better.",
         f"""<main class="page narrow article ess-about"><div class="kicker">About Endicott Speed Shop</div>
<h1>Understand your car. Build it better.</h1>
<p class="lede">Endicott Speed Shop brings automotive engineering within reach of enthusiasts who want to understand how cars work and explore what theirs could become.</p>
<p>Look up a documented car, watch it launch, brake and corner on the ESS models, change a part and compare the result — before you commit time and money. Whether you're improving a daily driver, developing a track car or simply curious about performance, you can learn, experiment and compare at your own pace.</p>
<div class="ess-tiles ess-tiles-two">
<a class="ess-tile" href="../learn/">{icon("book-open")}<strong>Learn</strong><span>Vehicles, simulators, calculators and articles that explain why a car behaves the way it does.</span></a>
<a class="ess-tile" href="../build/">{icon("wrench")}<strong>Build</strong><span>Start with your car, try a change, test and compare it, then plan what to do first.</span></a>
</div>
<h2>Measure. Test. Improve.</h2>
<p>ESS is grounded in engineering principles, documented sources and real measurement where we have it. Every figure is labeled for what it is: a published specification, an independent test, a measurement or a model estimate. When a question still needs testing, we say so.</p>
<p>The goal is not only to tell you what might work, but to help you understand why — so you can judge the next change for yourself. <a href="../learn/how-ess-measures/">How ESS measures</a> explains the approach.</p>
<h2 id="beta">What beta means</h2>
<p>ESS is in beta. We add vehicles, tools and articles as the evidence supports them. If a source conflicts, a model needs an input or a specification is missing, we show that rather than fill the gap. <a href="../contact/">Tell us what needs attention</a>.</p>
<h2 id="history">History</h2>
<p>ESS continues the work of Supercar X, an earlier enthusiast vehicle site. Some historical specifications carry a Supercar X archive label while they are confirmed against current sources.</p>
</main>""", active="About")

    for route in ("measured-firebird-weights", "ls-swap-real-cost"):
        page(f"articles/{route}/index.html", "Engineering research | Endicott Speed Shop",
             "Explore the ESS approach to measuring parts and planning a build.",
             '<main class="page narrow article"><h1>Engineering research</h1><p>This article is awaiting editorial review.</p>'
             '<p><a href="../../learn/how-ess-measures/">How ESS measures</a> · <a href="../../articles/">Articles</a></p></main>',
             indexable=False, journey=False)

    # PLAN YOUR BUILD (owner desktop review, 24 Nov 2026): first version of the Build Planning Guide.
    page("plan/index.html", "Plan Your Build | Endicott Speed Shop",
         "Build a development plan for your car: several objectives, each from an engineering question through learning, model experiments, approaches and components to a decision and a measured result.",
         f"""<main class="page plan-page"><h1>Plan your build.</h1>
<p class="lede">Set a goal, try a change and decide what to do first.</p>
<div class="plan-app" data-ess-plan><noscript><p>Enable JavaScript to use the interactive plan, or follow the guide below.</p></noscript></div>
<details class="plan-guide-fold"><summary>How the plan works: seven steps</summary>
<section class="article plan-guide" aria-labelledby="method">
<h2 class="plan-guide-intro" id="method">The method behind the plan</h2>
<p>The interactive plan follows the same seven steps ESS uses on its own cars. Save a baseline in <a href="../experience/#garage">My Garage</a> and use a measured baseline when you have one.</p>
<h2 id="build-goal">1 · Name the goal</h2>
<p>What should the car do better: turn in, put power down, stop, ride, or simply weigh less? Is it a street car, a track car or both? A clear goal is what lets you say no to parts that don't serve it.</p>
<ul class="links">{"".join(f'<li>{g}: ' + ' · '.join(f'<a href="../{h}">{n}</a>' for n, h in links) + '</li>' for g, d, links in GOALS)}</ul>
<h2>2 · Record your baseline</h2>
<p>Write down what you have now: total weight and corner weights if you can get the car on scales, wheelbase and track, tires, and the current suspension. Every later decision is measured against this.</p>
<p><a href="../tools/cg-builder/">Balance &amp; CG Builder</a> · <a href="../tools/scale-delta/">Part Weight from Corner Scales</a> · <a href="../learn/how-ess-measures/">Research method</a></p>
<h2>3 · Set your constraints</h2>
<p>Budget, time, tools, the fabrication you can actually do, and what has to stay (comfort, registration, originality). Constraints aren't limits on a good build — they are design inputs that narrow the options to the ones that fit.</p>
<h2>4 · Understand what drives the result</h2>
<p>Before comparing parts, understand the mechanism you're trying to change: how tires share grip, how load moves when the car brakes and turns, and why where mass sits matters as well as the percentage on the scale.</p>
<p><a href="../articles/traction-circle/">Understanding the traction circle</a> · <a href="../articles/weight-distribution-50-50/">What 50/50 really means</a></p>
<h2 id="build-approaches">5 · Compare the options on the same terms</h2>
<p>Put each option side by side: cost, weight and where it sits, fabrication required, what it changes and what it doesn't. Compare approaches before products. For example, a second-gen F-body owner improving the front suspension has four broad approaches:</p>
<div class="table-wrap"><table class="plan-approaches"><caption>Front suspension approaches for a 1970–81 Camaro or Firebird: typical, not ratings. ESS judgment; details vary by product and car.</caption>
<thead><tr><th scope="col">Approach</th><th scope="col">What it involves</th><th scope="col">Cost</th><th scope="col">Fabrication</th><th scope="col">Reversible</th></tr></thead>
<tbody>
<tr><th scope="row">Improve the factory parts</th><td data-label="What it involves">Alignment settings, bushings, anti-roll bar, taller ball joints, compatible later uprights</td><td data-label="Cost">Low</td><td data-label="Fabrication">Little</td><td data-label="Reversible">Mostly</td></tr>
<tr><th scope="row">Period race preparation</th><td data-label="What it involves">How these cars were prepared for racing when new: setup and low-cost modifications to the factory structure</td><td data-label="Cost">Low–moderate</td><td data-label="Fabrication">Moderate</td><td data-label="Reversible">Partly</td></tr>
<tr><th scope="row">Modern aftermarket system</th><td data-label="What it involves">Bolt-in arms, spindles or coilover packages (QA1 and Pro Touring F-Body are examples)</td><td data-label="Cost">Moderate–high</td><td data-label="Fabrication">Little</td><td data-label="Reversible">Mostly</td></tr>
<tr><th scope="row">Replacement architecture</th><td data-label="What it involves">A complete aftermarket subframe or a Corvette front suspension conversion</td><td data-label="Cost">High</td><td data-label="Fabrication">Substantial</td><td data-label="Reversible">Rarely</td></tr>
</tbody></table></div>
<p>Which is right depends on the goal and the constraints, not on the most expensive row. ESS is documenting these comparisons with sources and measurements; they will be published here as the data is checked. (Brands are examples, not recommendations.)</p>
<h2 id="model-before-you-spend">6 · Model before you spend</h2>
<p>Use the calculators for balance, load transfer and spring rates. <a href="../replay/">Watch a change play out</a> in a launch, a stop, a corner or a corner sequence, <a href="../experience/#compare">compare acceleration</a> in Test, or <a href="../suspension-v2/?from=plan">explore front and rear suspension geometry</a> before deciding what to measure next.</p>
<p><a href="../tools/">All calculators</a></p>
<h2>7 · Build in stages, and measure each one</h2>
<p>Make the reversible decisions first. After each stage, weigh, test and compare against your baseline — that is how you find out whether a change did what you expected, and it's how the ESS cars are developed too.</p>
<p><a href="../learn/how-ess-measures/">How ESS measures and tests</a> · <a href="../contact/">Questions or suggestions for this guide</a></p>
</section></details></main>""", active="Plan", journey=False,
         extra_head='<link rel="stylesheet" href="../experience/plan/plan.css"><link rel="stylesheet" href="../experience/catalog.css">'
                    '<script type="module" src="../experience/plan/plan-app.mjs"></script>')

    # PRIVACY (launch blocker fix, 23 Nov 2026)
    page("privacy/index.html", "Privacy | Endicott Speed Shop", "What Endicott Speed Shop collects when you visit, why, and how to opt out.",
         open(os.path.join(HERE, "content", "privacy.html")).read())

    # ARTICLES
    for p, title, kicker, desc in STANDALONE_ARTICLES + REVIEW_ARTICLES:
        output = Path(HERE).parent / p / "index.html"
        review = (p, title, kicker, desc) in REVIEW_ARTICLES
        if review and not EDITORIAL_PREVIEW:
            output.unlink(missing_ok=True)
            continue
        name = p.rstrip("/").split("/")[-1]
        body = (Path(HERE) / "content" / f"{name}.html").read_text(encoding="utf-8")
        page(p + "index.html", f"{title} | Endicott Speed Shop", desc,
             f'<main class="page narrow article ig-article"><nav class="ess-crumbs" aria-label="Breadcrumb"><a href="../../">Home</a> / '
             f'<a href="../">Articles</a> / <span aria-current="page">{title}</span></nav>'
             f'<div class="kicker">{"Engineering foundations · Editorial review" if review else kicker}</div><h1>{title}</h1>{body}</main>',
             active="Articles", journey=False, indexable=not review,
             extra_head='<script type="module" src="../../experience/editorial-examples.mjs"></script>')

    for p, t, k, d in ARTICLES:
        if (p, t, k, d) in STANDALONE_ARTICLES:
            continue  # built above with their own live examples
        body = open(os.path.join(HERE, "content", p.strip("/").split("/")[-1] + ".html")).read()
        meta = "Endicott Speed Shop · Engineering foundations"
        article(page, p, t, k, d, meta, body)

    # TOOLS
    for slug, title, desc in [("cg-builder", "Balance & CG Builder", "Free center of gravity and weight distribution builder: start from corner weights, add, remove or move parts, see front %, side balance and CG height change."),
                              ("scale-delta", "Part Weight from Corner Scales", "Find a part's weight and fore-aft location from four-corner scale readings taken before and after removing it."),
                              ("load-transfer", "Load Transfer Calculator", "Free load transfer calculator: braking, acceleration and cornering weight transfer, front/rear split from roll stiffness and roll centers, and the load on each tire."),
                              ("spring-rate", "Spring Rate & Ride Frequency Calculator", "Free spring rate calculator: wheel rate from motion ratio and spring angle, ride rate with the tire, ride frequency front and rear, and the spring rate needed for a target frequency.")]:
        body = open(os.path.join(HERE, "content", "tool-" + slug + ".html")).read()
        ev, res = {"cg-builder": ("cg_builder", "oF"), "scale-delta": ("scale_delta", "w"), "load-transfer": ("load_transfer", "lx"), "spring-rate": ("spring_rate", "ff")}[slug]
        tag = f'<script src="../../assets/tool-events.js" data-tool="{ev}" data-result="{res}" defer></script>'
        page(f"tools/{slug}/index.html", f"{title} | Endicott Speed Shop", desc, body, active="Tools", extra_head=tag)
