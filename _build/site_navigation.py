"""Navigation only for capabilities that are available in this build."""
from html import escape
from icons import icon

TEST_TOPICS = (
    ("replays", "Vehicle simulators"),
    ("handling", "Suspension and handling"),
    ("drivetrain", "Powertrain and gearing"),
    ("grip", "Tires and grip"),
    ("balance", "Weight and balance"),
)

# Owner 28 Nov: six expandable peers in visitor order; Build is a category of its own; no appended shortcuts.
# "Test" is one car, "Compare" is two cars or two setups. Every child is an existing working route.
SECTIONS = (
    ("Vehicles", "vehicles/", (
        ("Find a car", "vehicles/"),
        ("Compare specifications", "vehicles/compare/"),
    )),
    ("Build", "experience/#build", (
        ("Modify a car", "experience/#build"),
        ("Enter my own car", "experience/?custom=1#build"),
        ("Plan a project", "plan/"),
    )),
    ("Test", "improve/", (
        ("Watch one car", "replay/?mode=single"),
        ("Numbers and charts", "simulate/"),
        ("Suspension geometry", "suspension-v2/"),
        ("Tires and grip", "grip/"),
        ("All tests", "improve/"),
    )),
    ("Compare", "experience/#compare", (
        ("Two cars: numbers", "experience/#compare"),
        ("Two cars: watch them run", "replay/?mode=two"),
        ("Before and after one change", "replay/?mode=change"),
        ("Specifications side by side", "vehicles/compare/"),
    )),
    ("Learn & Explore", "learn/", (
        ("Explore all topics", "learn/"),
        ("Articles", "articles/"),
        ("Calculators", "tools/"),
        ("How ESS measures", "build/"),
    )),
    ("My Garage", "experience/?view=garage#garage", ()),
)

SECONDARY = (
    ("About", "about/"),
    ("Contact", "contact/"),
    ("Follow the work", "about/#follow"),
)

# One established icon per Menu category (owner 28 Nov: consistent Lucide icons across phone and desktop).
SECTION_ICONS = {"Vehicles": "car", "Build": "wrench", "Test": "gauge", "Compare": "arrow-left-right",
                 "Learn & Explore": "book-open", "My Garage": "warehouse"}

def url(rel, path):
    return escape(rel + path or "./", quote=True)

def primary_link(rel, label, path, active, css=""):
    current = ' aria-current="true"' if label == active else ''
    return f'<a class="{css}" data-ess-section="{escape(label)}" href="{url(rel, path)}"{current}>{escape(label)}</a>'

def directory(rel, active):
    groups = []
    for label, path, children in (SECTIONS[-1], *SECTIONS[:-1]):
        current = ' aria-current="true"' if label == active else ''
        link = (f'<a class="ess-directory-section" data-ess-section="{escape(label)}" href="{url(rel, path)}"{current}>'
                f'<span class="ess-directory-label">{icon(SECTION_ICONS[label])}{escape(label)}</span></a>')
        if not children:
            groups.append(f'<li class="ess-directory-group">{link}</li>')
            continue
        key = "directory-" + label.lower().replace(" ", "-")
        links = ''.join(f'<li><a href="{url(rel, to)}">{escape(name)}</a></li>' for name, to in children)
        groups.append(f'''<li class="ess-directory-group">
          <button type="button" class="ess-directory-expand" data-ess-section="{escape(label)}"
                  aria-expanded="false" aria-controls="{key}" data-directory-expand>
            <span class="ess-directory-label">{icon(SECTION_ICONS[label])}{escape(label)}</span>{icon("chevron-down", "ess-chevron")}
          </button>
          <ul class="ess-directory-subnav" id="{key}" hidden>{links}</ul>
        </li>''')
    extra = ''.join(f'<li><a href="{url(rel, path)}">{escape(label)}</a></li>' for label, path in SECONDARY)
    return f'''<dialog class="ess-directory" id="ess-site-directory" aria-labelledby="ess-directory-title">
      <div class="ess-directory-bar">
        <h2 id="ess-directory-title">Menu</h2>
        <button type="button" class="ess-directory-close" data-directory-close aria-label="Close menu" autofocus>
          {icon("x")}
        </button>
      </div>
      <nav class="ess-directory-body" aria-label="Menu">
        <a class="ess-directory-home" href="{url(rel, "")}"><span class="ess-directory-label">{icon("house")}Home</span></a>
        <ul class="ess-directory-groups">{''.join(groups)}</ul>
        <ul class="ess-directory-secondary" aria-label="More from ESS">{extra}</ul>
      </nav>
    </dialog>'''

def test_section_links():
    return "".join(f'<a href="#{key}">{escape(label)}</a>' for key, label in TEST_TOPICS)
