"""Curated first-party links and explanatory illustrations for the homepage."""

from html import escape

DESIGNS = {
    "miata-type-r": '''
        <path d="M18 122h276M26 66h260" opacity=".26"/>
        <g fill="#273b4b">
          <path d="M35 59l5-10 22-4 18-3 15-14h6l10 15 23-1 17 5 27 3 18 7v6l-15 3H48z"/>
          <path d="M64 113l6-12 28-6 22-19 28-5h44l24 9 19 14 28 5 11 10v8l-16 4H80z"/>
          <path d="M236 94l4-13h25v4h-19l-3 11"/>
        </g>
        <g fill="#191d22">
          <circle cx="66" cy="64" r="8"/><circle cx="166" cy="64" r="8"/>
          <circle cx="101" cy="119" r="10"/><circle cx="241" cy="119" r="10"/>
        </g>
        <path d="M119 97l15-14 20-4h32l23 7 10 9zm35-18-3 17M54 53l13-2m108 1 13 3m-56 55h76" opacity=".65"/>
        <path d="M219 42h45M24 99h24" opacity=".38" stroke-dasharray="6 5"/>
    ''',
    "compare": '<path d="M36 100h240M36 76h174M36 52h128"/><circle cx="276" cy="100" r="6"/><circle cx="210" cy="76" r="6"/><circle cx="164" cy="52" r="6"/>',
    "acceleration": '<path d="M26 40h260M26 114h260M26 77h260" stroke-dasharray="0 0"/><rect x="92" y="54" width="62" height="15" rx="5"/><rect x="180" y="86" width="62" height="15" rx="5"/>',
    "plan": '<path d="M52 80h208"/><circle cx="58" cy="80" r="15"/><circle cx="156" cy="80" r="15"/><circle cx="254" cy="80" r="15"/><path d="m50 80 6 6 10-12m82 6 6 6 10-12m84 6h12"/>',
    "traction": '<circle cx="156" cy="78" r="56"/><path d="M156 22v112M100 78h112m-56 0 38-38"/><circle cx="194" cy="40" r="6"/>',
    "switchback": '<path d="M26 101c31 0 35-68 88-68s36 89 91 89 40-70 81-70"/><path d="M26 117c41 0 44-68 88-68s31 89 91 89 49-70 81-70" opacity=".35"/>',
    "suspension": '''
        <path d="M46 130h220M66 27v84m10-61 100-6 18 61-118-4m36-2 35-57m29 2 18 61" stroke-width="4"/>
        <path d="m129 67 20 4-24 4 19 4-23 4 19 4-22 4" opacity=".7"/>
        <path d="M187 43l12 63 24-4-12-63z" fill="#273b4b"/>
        <path d="m216 30 19-4 19 99-19 4z" fill="#273b4b"/>
        <path d="M66 50h10m-10 51h10m112 4h12" stroke="#f0b574"/>
        <circle cx="176" cy="44" r="4"/><circle cx="194" cy="105" r="4"/>
    ''',
    "gearing": '''
        <path d="M31 121h250M43 26v95m0-29h229m-229-28h229m-229-28h229" opacity=".3"/>
        <path d="M47 114l43-75m0 45 56-45m0 36 65-36m0 28 63-28" stroke-width="4"/>
        <path d="M90 39v45m56-45v36m65-36v28" stroke-dasharray="4 6" opacity=".65"/>
        <path d="M47 114l62-61 57-18" stroke="#f0b574" stroke-dasharray="6 6"/>
        <path d="M273 121l-6-5m6 5-6 5" opacity=".7"/>
    ''',
    "balance": '''
        <path d="M31 121h250" opacity=".45"/>
        <path d="m36 91 12-13 27-4 32-29 56-7 41 11 18 24 42 5 15 10v12H39z"
              fill="#273b4b"/>
        <path d="M92 74l23-22 47-6 35 10 16 18z" opacity=".7"/>
        <circle cx="79" cy="101" r="15" fill="#191d22"/><circle cx="234" cy="101" r="15" fill="#191d22"/>
        <path d="M66 122h27m128 0h27" stroke-width="5"/>
        <path d="M156 61v40m-8-8 8 8 8-8" stroke="#f0b574"/>
        <circle cx="156" cy="77" r="7" stroke="#f0b574"/>
    ''',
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
