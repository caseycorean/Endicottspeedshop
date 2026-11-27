"""Shared navigation for generated pages and the established standalone tools."""
from html import escape
from pathlib import Path
import re

ACTIVE = {"Explore": "Vehicles", "Vehicle Lab": "Improve", "Test": "Improve",
          "Tools": "Learn", "Articles": "Learn", "Research": "Learn"}
LINKS = (("Vehicles", "vehicles/"), ("Improve", "improve/"), ("Plan", "plan/"), ("Learn", "learn/"))
STANDALONE = {"experience/index.html": "", "replay/index.html": "Improve",
              "simulate/index.html": "Improve", "suspension-v2/index.html": "Improve",
              "weight-distribution-calculator/index.html": "Learn"}

def header(rel, active=""):
    def item(name, path, css=""):
        current = ' aria-current="page"' if name == active else ''
        return f'<a class="{css}" href="{escape(rel + path)}"{current}>{name}</a>'
    links = ''.join(item(name, path) for name, path in LINKS)
    return f'''<!-- ess-shell:start -->
<header class="site-header ess-global">
  <div class="header-inner">
    <a class="brand" href="{rel or './'}" aria-label="Endicott Speed Shop home">
      <img class="a-logo" src="{rel}logo-horizontal-tight.png" width="611" height="192" alt="Endicott Speed Shop">
    </a>
    <details class="ess-directory" open>
      <summary>Menu</summary>
      <nav aria-label="Main navigation">{links}</nav>
    </details>
    {item("My Garage", "experience/#garage", "ess-garage-link")}
  </div>
</header>
<!-- ess-shell:end -->'''

def stylesheet(rel):
    return f'<link rel="stylesheet" href="{rel}assets/ess-neutral.css">'

def standalone(root):
    for path, active in STANDALONE.items():
        target = Path(root, path)
        source = target.read_text(encoding="utf-8")
        new_header = header("../", active)
        if "<!-- ess-shell:start -->" in source:
            source = re.sub(r"<!-- ess-shell:start -->.*?<!-- ess-shell:end -->", lambda _: new_header, source, count=1, flags=re.S)
        elif path.startswith("weight-distribution-calculator/"):
            source, count = re.subn(r'<header class="weight-tool-header">.*?</header>', '', source, count=1, flags=re.S)
            if count != 1:
                raise ValueError("Weight calculator header could not be located")
            source = re.sub(r'(<body[^>]*>)', lambda m: m[1] + "\n" + new_header, source, count=1)
            source = source.replace("</body>", '<script src="../assets/site.js"></script>\n</body>', 1)
        else:
            source, count = re.subn(r'<header class="site-header">.*?</header>\s*<aside class="sidebar".*?</aside>',
                                    lambda _: new_header, source, count=1, flags=re.S)
            if count != 1:
                raise ValueError(f"Standalone header could not be located in {path}")
        if stylesheet("../") not in source:
            source = source.replace("</head>", stylesheet("../") + "\n</head>", 1)
        source = source.replace('data-ess-skin="candidate-a">', 'data-ess-skin="candidate-a" data-ess-tone="neutral">')
        target.write_text(source, encoding="utf-8")
