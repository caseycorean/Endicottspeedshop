"""Curated first-party links and explanatory illustrations for the homepage."""

from html import escape

DESIGNS = {
    "compare": '<path d="M36 100h240M36 76h174M36 52h128"/><circle cx="276" cy="100" r="6"/><circle cx="210" cy="76" r="6"/><circle cx="164" cy="52" r="6"/>',
    "acceleration": '<path d="M26 40h260M26 114h260M26 77h260" stroke-dasharray="0 0"/><rect x="92" y="54" width="62" height="15" rx="5"/><rect x="180" y="86" width="62" height="15" rx="5"/>',
    "plan": '<path d="M52 80h208"/><circle cx="58" cy="80" r="15"/><circle cx="156" cy="80" r="15"/><circle cx="254" cy="80" r="15"/><path d="m50 80 6 6 10-12m82 6 6 6 10-12m84 6h12"/>',
    "traction": '<circle cx="156" cy="78" r="56"/><path d="M156 22v112M100 78h112m-56 0 38-38"/><circle cx="194" cy="40" r="6"/>',
    "switchback": '<path d="M26 101c31 0 35-68 88-68s36 89 91 89 40-70 81-70"/><path d="M26 117c41 0 44-68 88-68s31 89 91 89 49-70 81-70" opacity=".35"/>',
    "suspension": '<path d="m35 104 147-14 46-44L95 63 35 104zm60-41 87 27m46-44 32 76m-44 0h70"/><circle cx="182" cy="90" r="5"/><circle cx="95" cy="63" r="5"/>',
    "gearing": '<path d="M37 121h239M50 45h37v76m29-57h37v57m29-38h37v38m29-27h28v27"/><path d="M35 69h249" stroke-dasharray="5 6"/>',
}

AREAS = (
    ("Explore", "Discover and compare performance cars.", "vehicles/"),
    ("Test", "Change your car. See the difference.", "experience/"),
    ("Plan", "Turn your ideas into a better build.", "plan/"),
    ("Learn", "Discover what makes cars perform.", "learn/"),
)

SPOTLIGHT = (
    ("Explore", "Two kinds of quick", "Compare the Miata and Civic Type R from their factory specifications.", "vehicles/compare/?a=1990-mazda-mx-5-miata-1-6-base-manual-m5-us&b=2023-honda-civic-type-r-six-speed-manual-m6-us", "Compare specifications", "compare"),
    ("Test", "A different launch", "Watch a Camaro and Mustang run side by side on the strip.", "replay/?car=camaro#accelerate", "Watch the acceleration replay", "acceleration"),
    ("Plan", "Set a baseline before buying parts", "Turn one build objective into a list of measurements and a first test.", "plan/#model-before-you-spend", "Open the build guide", "plan"),
    ("Learn", "Why braking uses cornering grip", "See how two forces share one tire limit, then try the experiment.", "articles/traction-circle/#try-it", "Try the traction circle", "traction"),
)

EXPERIMENTS = (
    ("Cornering", "Follow a Miata through a corner sequence", "Choose a hairpin, sweeper or S-curve and follow the fixed line.", "replay/?car=miata#sequence", "Open corner sequences", "switchback"),
    ("Geometry", "Move a suspension pivot", "See what happens to camber and roll center as the wheel travels.", "suspension-v2/", "Open suspension geometry", "suspension"),
    ("Drivetrain", "Try a different final drive", "See what a shorter ratio changes about launch and cruising.", "experience/#performance", "Open gearing and traction", "gearing"),
    ("Braking", "Find the difference grip makes", "Watch one car on two tire setups come to a stop.", "replay/?car=camaro&compare=change#brake", "Try the braking comparison", "acceleration"),
)


def rotation(identifier, items, rel, title):
    panels = []
    for category, heading, text, path, action, diagram in items:
        panels.append(
            f'<article class="home-rotation-panel">'
            f'<div class="home-rotation-diagram"><svg viewBox="0 0 312 156" aria-hidden="true" fill="none" '
            f'stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round">{DESIGNS[diagram]}</svg></div>'
            f'<div class="home-rotation-copy"><p class="home-rotation-category">{category}</p>'
            f'<h3>{heading}</h3><p>{text}</p><a href="{escape(rel + path, quote=True)}">{action} <span aria-hidden="true">→</span></a></div></article>'
        )
    return (f'<section class="home-rotation" data-home-rotation aria-labelledby="{identifier}">'
            f'<h2 id="{identifier}">{title}</h2>{"".join(panels)}'
            '<div class="home-rotation-controls" hidden>'
            f'<button type="button" data-rotation-prev aria-label="Previous {title.lower()}">‹</button>'
            '<span data-rotation-position></span>'
            f'<button type="button" data-rotation-next aria-label="Next {title.lower()}">›</button>'
            '<button type="button" data-rotation-toggle>Pause rotation</button>'
            '</div></section>')


def entrances(rel):
    return '<nav class="intent-choices" aria-label="Explore, Test, Plan and Learn">' + ''.join(
        f'<a class="intent-choice" href="{rel}{path}"><strong>{name}</strong><span>{description}</span></a>'
        for name, description, path in AREAS
    ) + '</nav>'
