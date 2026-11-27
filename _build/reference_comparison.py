"""Build the comparison index using only published reference configurations."""
import json
from pathlib import Path

HERE = Path(__file__).parent

def build_comparison(page, entries, groups, published_ids):
    payload = {}
    for entry in entries:
        title, variant, path, facts, sources = entry
        # Match the stable field key where possible, retaining evidence and original units.
        payload[path.rstrip('/')] = {
            'title': title, 'variant': variant, 'href': '../' + path, 'id': published_ids[path],
            'groups': {
                group: [{**{key: f[key] for key in ('label', 'value', 'unit', 'evidence', 'note', 'key')},
                         'source': sources[f['source']]['url']} for f in rows] for group, rows in facts.items()
            },
        }
    dest = HERE.parent/'vehicles'/'comparison-data.json'
    dest.write_text(json.dumps({'groups':groups, 'cars':payload}, ensure_ascii=False, separators=(',',':')), encoding='utf-8')
    page('vehicles/compare/index.html','Compare vehicle specifications | Endicott Speed Shop',
         'Compare sourcing and specifications for two distinct vehicles from the ESS reference library.',
         """<main class="page vr-page" id="main">
<nav class="ess-crumbs" aria-label="Breadcrumb"><a href="../../">Home</a> / <span aria-current="page">Compare</span></nav>
<section class="vr-hero"><h1>Compare vehicle specifications</h1>
<p class="vr-variant">Compare two configurations from the library. Values retain their source units and reported test conditions.</p></section>
<p id="comparison-state" role="status"></p>
<form id="comparison-select" class="vr-compare-select" hidden>
  <div class="vr-compare-pick"><span id="first-vehicle-label">First vehicle</span><button type="button" class="vr-button" data-open-catalog data-compare-side="a" aria-haspopup="dialog" aria-labelledby="first-vehicle-label first-vehicle-pick" id="first-vehicle-pick">Choose a vehicle</button>
  <input type="hidden" name="a"></div>
  <div class="vr-compare-pick"><span id="second-vehicle-label">Second vehicle</span><button type="button" class="vr-button" data-open-catalog data-compare-side="b" aria-haspopup="dialog" aria-labelledby="second-vehicle-label second-vehicle-pick" id="second-vehicle-pick">Choose a vehicle</button>
  <input type="hidden" name="b"></div>
  <button class="vr-button primary" type="submit">Compare specifications</button>
</form>
<div id="comparison-results"></div>
<p><a href="../">Browse factory specifications</a> · <a href="../../experience/#compare">Compare modeled performance</a></p>
<noscript><p>The interactive comparison requires JavaScript. <a href="../">Read the individual vehicle specifications</a>.</p></noscript>
</main>""", 'Compare', '<script type="module" src="../../experience/reference-compare.mjs"></script>', indexable=False)
