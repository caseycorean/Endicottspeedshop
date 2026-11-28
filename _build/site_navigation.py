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

# Owner 28 Nov (Learn / Build): two visitor intentions above one shared set of capabilities, plus My Garage.
# Four category-level destinations each, always visible so both intentions fit on a phone's first screen.
# Each section heading opens its landing page. Every child is an existing working route.
SECTIONS = (
    ("Learn", "learn/", (
        ("Vehicles", "vehicles/"),
        ("Simulators", "improve/"),
        ("Calculators", "tools/"),
        ("Articles", "articles/"),
    )),
    ("Build", "build/", (
        ("My car", "experience/?custom=1#build"),
        ("Modify", "experience/#build"),
        ("Compare", "experience/#compare"),
        ("Plan", "plan/"),
    )),
    ("My Garage", "experience/?view=garage#garage", ()),
)

SECONDARY = (
    ("About", "about/"),
    ("Contact", "contact/"),
    ("Follow the work", "about/#follow"),
)

# One established icon per Menu category (owner 28 Nov: consistent Lucide icons across phone and desktop).
SECTION_ICONS = {"Learn": "book-open", "Build": "wrench", "My Garage": "warehouse"}

def url(rel, path):
    return escape(rel + path or "./", quote=True)

def primary_link(rel, label, path, active, css=""):
    current = ' aria-current="true"' if label == active else ''
    return f'<a class="{css}" data-ess-section="{escape(label)}" href="{url(rel, path)}"{current}>{escape(label)}</a>'

def directory(rel, active):
    groups = []
    for label, path, children in SECTIONS:
        current = ' aria-current="true"' if label == active else ''
        link = (f'<a class="ess-directory-section" data-ess-section="{escape(label)}" href="{url(rel, path)}"{current}>'
                f'<span class="ess-directory-label">{icon(SECTION_ICONS[label])}{escape(label)}</span></a>')
        links = ''.join(f'<li><a href="{url(rel, to)}">{escape(name)}</a></li>' for name, to in children)
        sub = f'<ul class="ess-directory-subnav ess-directory-tiles">{links}</ul>' if children else ''
        groups.append(f'<li class="ess-directory-group">{link}{sub}</li>')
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
