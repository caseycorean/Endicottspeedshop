"""Navigation only for capabilities that are available in this build."""
from html import escape

TEST_TOPICS = (
    ("replays", "Graphical simulations"),
    ("handling", "Suspension and handling"),
    ("drivetrain", "Engine and drivetrain"),
    ("grip", "Tires and grip"),
    ("balance", "Weight and balance"),
)

SECTIONS = (
    ("Vehicles", "vehicles/", (
        ("Find a vehicle", "vehicles/#find-vehicle"),
        ("Browse by category", "vehicles/#browse-categories"),
        ("Compare factory specifications", "vehicles/compare/"),
    )),
    ("Test", "improve/", (
        *((label, "improve/#" + key) for key, label in TEST_TOPICS[:3]),
        ("Gearing and traction", "experience/#performance"),
        *((label, "improve/#" + key) for key, label in TEST_TOPICS[3:]),
    )),
    ("Plan", "plan/", (
        ("Set a build goal", "plan/#build-goal"),
        ("Compare build approaches", "plan/#build-approaches"),
        ("Model before you spend", "plan/#model-before-you-spend"),
    )),
    ("Learn", "learn/", (
        ("Engineering foundations", "learn/#engineering-foundations"),
        ("Articles and technical guides", "articles/"),
        ("Interactive tire loads", "grip/"),
        ("Calculators", "tools/"),
    )),
    ("My Garage", "experience/#garage", (
        ("Edit the current build", "experience/#build"),
        ("Enter a custom vehicle", "experience/?custom=1#build"),
    )),
)

SECONDARY = (
    ("About", "about/"),
    ("Contact", "contact/"),
    ("Follow the work", "about/#follow"),
)

def url(rel, path):
    return escape(rel + path or "./", quote=True)

def primary_link(rel, label, path, active, css=""):
    current = ' aria-current="true"' if label == active else ''
    return f'<a class="{css}" data-ess-section="{escape(label)}" href="{url(rel, path)}"{current}>{escape(label)}</a>'

def directory(rel, active):
    groups = []
    for label, path, children in SECTIONS:
        key = "directory-" + label.lower().replace(" ", "-")
        links = ''.join(f'<li><a href="{url(rel, to)}">{escape(name)}</a></li>' for name, to in children)
        groups.append(f'''<li class="ess-directory-group">
          {primary_link(rel, label, path, active, "ess-directory-section")}
          <button type="button" class="ess-directory-expand" aria-label="{escape(label)} links"
                  aria-expanded="false" aria-controls="{key}" data-directory-expand>
            <span class="ess-chevron" aria-hidden="true"></span>
          </button>
          <ul class="ess-directory-subnav" id="{key}" hidden>{links}</ul>
        </li>''')
    extra = ''.join(f'<li><a href="{url(rel, path)}">{escape(label)}</a></li>' for label, path in SECONDARY)
    return f'''<dialog class="ess-directory" id="ess-site-directory" aria-labelledby="ess-directory-title">
      <div class="ess-directory-bar">
        <h2 id="ess-directory-title">Site directory</h2>
        <button type="button" class="ess-directory-close" data-directory-close aria-label="Close menu" autofocus>
          <span aria-hidden="true">×</span>
        </button>
      </div>
      <nav class="ess-directory-body" aria-label="Site directory">
        <a class="ess-directory-home" href="{url(rel, "")}">Home</a>
        <ul class="ess-directory-groups">{''.join(groups)}</ul>
        <ul class="ess-directory-secondary" aria-label="More from ESS">{extra}</ul>
      </nav>
    </dialog>'''

def test_section_links():
    return "".join(f'<a href="#{key}">{escape(label)}</a>' for key, label in TEST_TOPICS)
