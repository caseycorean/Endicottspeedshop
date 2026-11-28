"""The integrated homepage and the original tire load experiment route."""
from html import escape
from capability_landing import MATCHUP, MUSCLE_MATCHUP, feature

from icons import icon

# Owner 28 Nov: visitor intentions in the order people arrive with them; each is an existing route.
INTENTS = (
    ("Look up a car", "Specifications and sources for 120 cars.", "vehicles/", "car"),
    ("Modify a car", "Swap a part and see what changes.", "experience/#build", "wrench"),
    ("Test it", "Watch it run, or see the numbers.", "improve/", "gauge"),
    ("Compare", "Two cars, or before and after a change.", "experience/#compare", "arrow-left-right"),
    ("Plan a project", "Set a goal and decide what to change first.", "plan/", "clipboard-list"),
    ("Learn why", "Articles, calculators and how ESS measures.", "learn/", "book-open"),
)
FEATURED = (
    ("Two Camaros, two generations", "Watch a 1991 Z28 and a 2002 SS launch on the modeled strip.", "replay/?car=camaro#accelerate", "accelerate", "Acceleration replay"),
    ("How does a Miata measure up to a Type R?", "Put two different approaches to performance next to each other.", MATCHUP, "miata-type-r", "Published specifications"),
    ("What is worth changing first?", "Start with one goal and take it from experiment to decision.", "plan/", "plan", "Development plan"),
    ("How much grip is left when you brake?", "Start with the traction circle, then try it yourself.", "articles/traction-circle/#try-it", "traction", "Interactive explanation"),
)
DISCOVERY = (
    ("The corner-entry project", "See how a car, an objective and an experiment fit together in a Garage.", "experience/?demo=garage#garage", "entry", "ESS-created example Garage"),
    ("Follow a Miata through the esses", "Watch a prescribed corner sequence, then change the setup.", "replay/?car=miata#sequence", "sequence", "Graphical simulation"),
    ("Z06 and ZL1, fifteen years apart", "Compare the lightweight C5 Corvette with a supercharged Camaro.", MUSCLE_MATCHUP, "compare", "Published specifications"),
    ("Move a suspension pivot", "Follow what changes about wheel angle and roll center.", "suspension-v2/", "suspension", "Geometry experiment"),
    ("Does a shorter gear help everywhere?", "Compare launch, shift speed and highway RPM.", "experience/#performance", "gearing", "Gearing experiment"),
    ("What 50/50 weight really means", "Find out why where the weight sits matters as much as the split.", "articles/weight-distribution-50-50/", "balance", "Engineering article"),
)

def showcase(identifier, title, items, rel, size=1):
    panels = ''.join(f'<div data-showcase-item>{feature(path=path, title=name, description=detail, art=art, rel=rel, label=label, lazy=index>0)}</div>'
                     for index, (name, detail, path, art, label) in enumerate(items))
    pause = '<button data-showcase-pause type="button">Pause slides</button>' if size == 1 else ''
    return (f'<section data-showcase="{size}" class="ess-showcase" aria-labelledby="{identifier}">'
            f'<div class="ess-showcase-heading"><h2 id="{identifier}">{title}</h2>'
            f'<div data-showcase-controls hidden><button data-showcase-step="-1" type="button" aria-label="Previous {title.lower()}">‹</button>'
            f'<span data-showcase-position></span><button data-showcase-step="1" type="button" aria-label="Next {title.lower()}">›</button>{pause}</div></div>'
            f'<div class="ess-showcase-items">{panels}</div></section>')

# Owner 28 Nov (Learn / Build): a deliberately simple entrance that need not change when capabilities are added.
PATHS = (
    ("Learn", "learn/", "book-open",
     "Find out what makes a car fast, stable and predictable. Plain-language articles, real vehicle specifications, "
     "calculators and experiments you can run."),
    ("Build", "build/", "wrench",
     "Make your car better. Start with your car, try a change, test and compare it, then plan what to do first."),
)

def homepage(rel=""):
    cards = ''.join(f'<a href="{rel+path}" class="ess-path">{icon(art)}<strong>{escape(label)}</strong><span>{escape(detail)}</span></a>'
                    for label, path, art, detail in PATHS)
    return f"""<main class="page ess-home ess-home-paths" id="main">
<h1 class="sr-only">Endicott Speed Shop: learn and build</h1>
<div class="ess-paths">{cards}</div>
<a href="{rel}experience/?view=garage#garage" class="ess-path-garage">{icon("warehouse")}<span><strong>My Garage</strong><span>Your cars, plans and saved tests.</span></span></a>
</main>"""

def grip_entrance():
    return """<main class="page home-page" id="main">
<section class="alternate-entry">
  <p class="kicker">Engineering experiment</p>
  <h1>Watch the load move.</h1>
  <p class="lede">Brake and turn at the same time to see how the weight moves across all four tires.</p>
  <div class="glab" data-glab data-tools="../tools/load-transfer/" data-article="../articles/traction-circle/"></div>
  <div class="action-row"><a class="btn primary" href="../experience/#tools">Try it on your car</a>
  <a class="btn secondary" href="../">Vehicle-first entrance</a></div>
</section>
</main>"""
