"""Shared navigation for generated pages and the established standalone tools."""
from site_navigation import SECTIONS, directory, primary_link, url
from pathlib import Path
import re

ACTIVE = {"Explore": "Vehicles", "Compare vehicles": "Compare", "Vehicle Lab": "Test", "Improve": "Test",
          "Tools": "Learn", "Articles": "Learn", "Research": "Learn"}
STANDALONE = {"experience/index.html": "Test", "replay/index.html": "Test",
              "simulate/index.html": "Test", "suspension-v2/index.html": "Test",
              "weight-distribution-calculator/index.html": "Learn"}

def header(rel, active=""):
    links = ''.join(primary_link(rel, label, path, active) for label, path, _ in SECTIONS[:-1])
    garage, garage_path, _ = SECTIONS[-1]
    return f'''<!-- ess-shell:start -->
<header class="site-header ess-global" data-ess-current="{active}">
  <div class="header-inner">
    <a class="brand" href="{url(rel, "")}" aria-label="Endicott Speed Shop home">
      <img class="a-logo" src="{rel}logo-horizontal-tight.png" width="611" height="192" alt="Endicott Speed Shop">
    </a>
    <nav class="ess-primary-nav" aria-label="Main navigation">{links}</nav>
    {primary_link(rel, garage, garage_path, active, "ess-garage-link")}
    <button class="ess-directory-open" type="button" data-directory-open aria-haspopup="dialog"
            aria-label="Menu" aria-expanded="false" aria-controls="ess-site-directory" hidden>
      <span class="ess-menu-icon" aria-hidden="true"></span>
    </button>
  </div>
</header>
{directory(rel, active)}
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
