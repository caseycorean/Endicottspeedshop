"""ESS-made proportion figures: one parametric side profile, varied one thing at a time. Output: inline-safe SVGs."""
import sys, os
OUT = sys.argv[1]
INK, BODY, GLASS, TIRE, RIM, GROUND, MARK = '#1d252c', '#d9cbbb', '#9fb6c9', '#1d252c', '#c9ccd1', '#8f7357', '#1f5486'

def car(x0=40, wb=300, fo=70, ro=80, wheel=64, ride=12, rake=0, dta=95, roof=62, body_h=58, gap=8, flush=True, label=''):
    """Side profile. wb wheelbase, fo/ro overhangs, wheel tire diameter, ride ground-to-sill, rake nose-down px,
    dta dash-to-axle (front axle to base of windshield), roof greenhouse height, body_h body-side height, gap arch-to-tire gap."""
    gy = 200                       # ground line
    r = wheel / 2
    fx, rx = x0 + fo, x0 + fo + wb  # axle x
    axle_y = gy - r
    sill = gy - ride - 0                # sill height above ground (bottom of body)
    sill_f, sill_r = sill + rake, sill - rake
    top_f, top_r = sill_f - body_h, sill_r - body_h
    xf, xr = x0, x0 + fo + wb + ro
    ws = fx + dta                       # windshield base
    roof_front = ws + 55
    roof_rear = rx - 25
    deck = xr - 15
    belt = lambda x: top_f + (top_r - top_f) * (x - xf) / (xr - xf)
    body = (f'M{xf},{sill_f-10} Q{xf},{top_f+6} {xf+18},{top_f} L{ws},{belt(ws)} '
            f'L{roof_front},{belt(roof_front)-roof} L{roof_rear},{belt(roof_rear)-roof} L{deck},{belt(deck)} '
            f'L{xr-6},{top_r+4} Q{xr},{top_r+8} {xr},{sill_r-8} L{xr},{sill_r} L{xf},{sill_f} Z')
    glass = (f'M{ws+8},{belt(ws+8)-3} L{roof_front+3},{belt(roof_front)-roof+6} L{roof_rear-6},{belt(roof_rear)-roof+6} '
             f'L{deck-14},{belt(deck-14)-3} Z')
    def arch(x):
        ar = r + gap
        yb = sill_f + (sill_r - sill_f) * (x - xf) / (xr - xf)
        return f'<path d="M{x-ar},{yb} A{ar},{ar} 0 0 1 {x+ar},{yb} Z" fill="#fff"/>'
    def wheelg(x):
        rim = r * (0.62 if flush else 0.52)
        return (f'<circle cx="{x}" cy="{axle_y}" r="{r}" fill="{TIRE}"/><circle cx="{x}" cy="{axle_y}" r="{rim}" fill="{RIM}" stroke="{INK}" stroke-width="1"/>'
                f'<circle cx="{x}" cy="{axle_y}" r="{rim*0.22}" fill="{INK}"/>')
    g = (f'<line x1="10" y1="{gy}" x2="{xr+30}" y2="{gy}" stroke="{GROUND}" stroke-width="2"/>'
         f'<path d="{body}" fill="{BODY}" stroke="{INK}" stroke-width="2" stroke-linejoin="round"/>'
         f'<path d="{glass}" fill="{GLASS}" stroke="{INK}" stroke-width="1.5"/>'
         f'{arch(fx)}{arch(rx)}{wheelg(fx)}{wheelg(rx)}')
    return g, dict(fx=fx, rx=rx, xf=xf, xr=xr, ws=ws, gy=gy, axle_y=axle_y, r=r)

def dim(x1, x2, y, text, below=False):
    return (f'<g stroke="{MARK}" stroke-width="1.5"><line x1="{x1}" y1="{y}" x2="{x2}" y2="{y}"/>'
            f'<line x1="{x1}" y1="{y-5}" x2="{x1}" y2="{y+5}"/><line x1="{x2}" y1="{y-5}" x2="{x2}" y2="{y+5}"/></g>'
            f'<text x="{(x1+x2)/2}" y="{y+17 if below else y-7}" text-anchor="middle" font-size="13" font-family="system-ui,sans-serif" fill="{MARK}">{text}</text>')

def panel(title, parts, w=540, h=240):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{title}">'
            f'<rect width="{w}" height="{h}" fill="#fff"/>{parts}</svg>')

def pair(name, a, b, la, lb, notes=('', '')):
    """Two cars stacked, each with a caption label."""
    ga, ma = car(**a); gb, mb = car(**b)
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 560 500" role="img" aria-label="{la} compared with {lb}">'
         f'<rect width="560" height="480" fill="#fff"/>'
         f'<text x="16" y="26" font-size="15" font-weight="700" font-family="system-ui,sans-serif" fill="{INK}">{la}</text>'
         f'<g transform="translate(0,10)">{ga}{notes[0] and notes[0](ma)}</g>'
         f'<text x="16" y="274" font-size="15" font-weight="700" font-family="system-ui,sans-serif" fill="{INK}">{lb}</text>'
         f'<g transform="translate(0,258)">{gb}{notes[1] and notes[1](mb)}</g></svg>')
    open(os.path.join(OUT, name + '.svg'), 'w').write(s)

base = dict()
# 1 overhangs: same car, long overhangs vs short overhangs (wheels pushed to corners)
pair('overhangs', dict(wb=270, fo=105, ro=105), dict(wb=350, fo=65, ro=65),
     'Long overhangs, short wheelbase', 'Same length, wheels pushed to the corners',
     (lambda m: dim(m['xf'], m['fx'], 214, 'overhang', True) , lambda m: dim(m['xf'], m['fx'], 214, 'overhang', True)))
# 2 wheel fill: small wheels with big gaps vs wheels that fill the arches
pair('wheels', dict(wheel=52, gap=16, ride=22, flush=False), dict(wheel=66, gap=5, ride=12),
     'Small wheels, big gaps, tall ride', 'Wheels that fill the arches, less gap')
# 3 dash-to-axle: short vs long
pair('dash-to-axle', dict(dta=45), dict(dta=120),
     'Short dash-to-axle', 'Long dash-to-axle',
     (lambda m: dim(m['fx'], m['ws'], 222, 'dash-to-axle', True), lambda m: dim(m['fx'], m['ws'], 222, 'dash-to-axle', True)))
# 4 stance: raked nose-up vs level and settled
pair('stance', dict(rake=-9, ride=22, gap=14), dict(rake=2, ride=10, gap=6),
     'Nose up, tall and raked', 'Level and settled over the wheels')
# thumbnail: single car, good proportions, with axle marks
g, m = car(wb=340, fo=68, ro=70, dta=118, wheel=66, gap=5, ride=10)
open(os.path.join(OUT, 'thumb.svg'), 'w').write(panel('Side profile with wheels at the corners and a long dash-to-axle',
     g + dim(m['fx'], m['rx'], 226, 'wheelbase'), 560, 240))
print('ok')
