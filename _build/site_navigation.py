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

# Owner 28 Nov (Learn / Build, final): single-column hierarchy. Each section heading opens its landing page;
# its chevron reveals category-level destinations (enduring categories, not individual tools), so new capabilities
# join a category without changing the Menu. Every child is an existing working route.
SECTIONS = (
    ("Learn", "learn/", (
        ("Vehicles", "vehicles/"),
        ("Simulators", "improve/"),
        ("Calculators", "tools/"),
        ("Articles", "articles/"),
    )),
    ("Build", "build/", (
        ("Start with my car", "experience/?custom=1#build"),
        ("Modify a car", "experience/#build"),
        ("Test", "replay/?mode=single"),
        ("Compare", "experience/#compare"),
        ("Plan a project", "plan/"),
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
        if not children:
            groups.append(f'<li class="ess-directory-group ess-directory-garage">{link}</li>')
            continue
        key = "directory-" + label.lower().replace(" ", "-")
        links = ''.join(f'<li><a href="{url(rel, to)}">{escape(name)}</a></li>' for name, to in children)
        groups.append(f'''<li class="ess-directory-group">{link}
          <button type="button" class="ess-directory-expand" data-ess-section="{escape(label)}" aria-label="Show {escape(label)} destinations"
                  aria-expanded="false" aria-controls="{key}" data-directory-expand>{icon("chevron-down", "ess-chevron")}</button>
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
