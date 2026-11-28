"""Navigation only for capabilities that are available in this build."""
from html import escape

TEST_TOPICS = (
    ("replays", "Vehicle simulators"),
    ("handling", "Suspension and handling"),
    ("drivetrain", "Powertrain and gearing"),
    ("grip", "Tires and grip"),
    ("balance", "Weight and balance"),
)

SECTIONS = (
    ("Vehicles", "vehicles/", (("Explore vehicle specifications", "vehicles/"),)),
    ("Compare", "vehicles/compare/", (
        ("Compare factory specifications", "vehicles/compare/"),
        ("Compare modeled performance", "experience/#compare"),
    )),
    ("Test", "improve/", (
        ("Test one car", "replay/?mode=single"),
        ("Explore all tests", "improve/"),
        *((label, "improve/#" + key) for key, label in TEST_TOPICS if key != "grip"),
        ("Engineering calculators", "tools/"),
    )),
    ("Plan", "plan/", ()),
    ("Learn", "learn/", (("Explore all engineering topics", "learn/"), ("Engineering articles", "articles/"), ("Calculators", "tools/"))),
    ("My Garage", "experience/?view=garage#garage", ()),
)

SECONDARY = (
    ("About", "about/"),
    ("Contact", "contact/"),
    ("Follow the work", "about/#follow"),
)

DIRECT = (
    ("Build & modify", "experience/#build"),
    ("Articles", "articles/"),
)

def url(rel, path):
    return escape(rel + path or "./", quote=True)

def primary_link(rel, label, path, active, css=""):
    current = ' aria-current="true"' if label == active else ''
    return f'<a class="{css}" data-ess-section="{escape(label)}" href="{url(rel, path)}"{current}>{escape(label)}</a>'

def directory(rel, active):
    groups = []
    for label, path, children in (SECTIONS[-1], *SECTIONS[:-1]):
        link = primary_link(rel, label, path, active, "ess-directory-section")
        if not children:
            groups.append(f'<li class="ess-directory-group">{link}</li>')
            continue
        key = "directory-" + label.lower().replace(" ", "-")
        links = ''.join(f'<li><a href="{url(rel, to)}">{escape(name)}</a></li>' for name, to in children)
        groups.append(f'''<li class="ess-directory-group">
          <button type="button" class="ess-directory-expand" data-ess-section="{escape(label)}"
                  aria-expanded="false" aria-controls="{key}" data-directory-expand>
            <span>{escape(label)}</span><span class="ess-chevron" aria-hidden="true"></span>
          </button>
          <ul class="ess-directory-subnav" id="{key}" hidden>{links}</ul>
        </li>''')
    extra = ''.join(f'<li><a href="{url(rel, path)}">{escape(label)}</a></li>' for label, path in SECONDARY)
    shortcuts = ''.join(f'<a href="{url(rel, path)}">{escape(label)}</a>' for label, path in DIRECT)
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
        <div class="ess-directory-shortcuts" aria-label="Direct links">{shortcuts}</div>
        <ul class="ess-directory-secondary" aria-label="More from ESS">{extra}</ul>
      </nav>
    </dialog>'''

def test_section_links():
    return "".join(f'<a href="#{key}">{escape(label)}</a>' for key, label in TEST_TOPICS)
