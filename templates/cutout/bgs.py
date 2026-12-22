"""Code-drawn inked environments: hospital (inside / outside), home front, shop front,
factory floor and a simple studio background. Same look as the cutouts: flat colour, thin ink outline (#2b2633).

Recolour per video and add new places here when a story needs them (then copy them back to the skill).

Each function returns an <svg class="il-env"> (not "il-set": IL.Sets.mount removes those) drawn in 1920x1080 frame coordinates with 10 % bleed
(viewBox -96 -54 2112 1188), z-index 2 (the mounted base set is z 1 and comes later in the DOM) and C.depth() parallax drifts it.
"""
INK = "#2b2633"
S = 'stroke="#2b2633" stroke-width="4" stroke-linejoin="round"'
S3 = 'stroke="#2b2633" stroke-width="3" stroke-linejoin="round"'


def _svg(sid, body, extra=""):
    return (f'<svg id="{sid}-bg" class="il-env" viewBox="-96 -54 2112 1188" width="2112" height="1188" preserveAspectRatio="none" '
            f'style="position:absolute;left:-96px;top:-54px;z-index:2;{extra}">{body}</svg>')


def _rect(x, y, w, h, fill, rx=0, st=S):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" {st}/>'


def _cloud(x, y, s=1.0):
    parts = [(0, 34, 40), (50, 0, 55), (130, 20, 48), (190, 44, 30)]
    c = "".join(f'<circle cx="{x + (a + d) * s:.0f}" cy="{y + (b + d) * s:.0f}" r="{d * s:.0f}" fill="#fff" {S3}/>' for a, b, d in parts)
    return c + f'<rect x="{x + 6 * s:.0f}" y="{y + 60 * s:.0f}" width="{236 * s:.0f}" height="{36 * s:.0f}" fill="#fff"/>'


def _sky(top="#bfe6f7", bot="#eef9ff", gid="sk"):
    return (f'<defs><linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/><stop offset="1" stop-color="{bot}"/></linearGradient></defs>'
            f'<rect x="-96" y="-54" width="2112" height="1188" fill="url(#{gid})"/>')


def _bush(x, y, s=1.0, c1="#5fb86a", c2="#3f9a4e"):
    return (f'<ellipse cx="{x}" cy="{y}" rx="{90 * s:.0f}" ry="{56 * s:.0f}" fill="{c2}" {S3}/>'
            f'<ellipse cx="{x - 50 * s:.0f}" cy="{y + 8 * s:.0f}" rx="{60 * s:.0f}" ry="{44 * s:.0f}" fill="{c1}" {S3}/>'
            f'<ellipse cx="{x + 55 * s:.0f}" cy="{y + 10 * s:.0f}" rx="{58 * s:.0f}" ry="{40 * s:.0f}" fill="{c1}" {S3}/>')


def _cross(cx, cy, r, bg="#fff", red="#e52521"):
    a, b = r * 0.62, r * 0.2
    return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{bg}" {S}/>'
            f'<path d="M{cx - b} {cy - a} h{2 * b} v{a - b} h{a - b} v{2 * b} h{-(a - b)} v{a - b} h{-2 * b} v{-(a - b)} h{-(a - b)} v{-2 * b} h{a - b} Z" fill="{red}" {S3}/>')


# ------------------------------------------------------------------------------------------------ hospital inside
def hospital_in(sid, wall="#b9e6d8", accent="#3fae8f"):
    b = _rect(-96, -54, 2112, 1188, wall, st="")
    b += _rect(-96, 560, 2112, 64, accent, st=S3) + _rect(-96, 624, 2112, 170, "#9fd8c6", st="")
    # tiled floor
    b += _rect(-96, 794, 2112, 340, "#cfe0ee", st=S3)
    b += "".join(f'<line x1="{x}" y1="794" x2="{x + (x - 960) * 0.35:.0f}" y2="1134" stroke="#b5c9db" stroke-width="3"/>' for x in range(-96, 2040, 160))
    b += "".join(f'<line x1="-96" y1="{y}" x2="2016" y2="{y}" stroke="#d3dbe3" stroke-width="3"/>' for y in (860, 950, 1060))
    # window with blinds
    b += _rect(1220, 110, 520, 380, "#a9d8ef", 10) + "".join(f'<line x1="1226" y1="{y}" x2="1734" y2="{y}" stroke="#e8f5fb" stroke-width="10"/>' for y in range(140, 480, 34))
    b += _rect(1220, 110, 520, 380, "none", 10) + f'<line x1="1480" y1="110" x2="1480" y2="490" {S}/>'
    # red cross sign + clock
    b += _rect(250, 110, 190, 190, "#fff", 22) + _cross(345, 205, 70, "#fff")
    b += f'<circle cx="840" cy="190" r="62" fill="#fff" {S}/><path d="M840 190 L840 150 M840 190 L870 205" {S} stroke-linecap="round"/>'
    # privacy curtain on a rail (left) and an IV stand (right)
    b += f'<line x1="-96" y1="70" x2="640" y2="70" {S}/>'
    b += f'<path d="M-96 76 Q-40 120 10 76 Q60 120 110 76 Q160 120 210 76 L230 76 L210 760 Q160 740 110 760 Q60 740 10 760 Q-40 740 -96 760 Z" fill="#b9dcf2" {S3}/>'
    b += "".join(f'<line x1="{x}" y1="90" x2="{x}" y2="740" stroke="#9cc8e6" stroke-width="5"/>' for x in (-40, 60, 160))
    b += (f'<line x1="1860" y1="180" x2="1860" y2="900" {S}/><line x1="1800" y1="180" x2="1920" y2="180" {S}/>'
          f'<rect x="1812" y="190" width="56" height="90" rx="14" fill="#e8f6ff" {S3}/><path d="M1840 280 Q1840 420 1880 520" fill="none" stroke="#9cc8e6" stroke-width="4"/>'
          f'<path d="M1820 900 h80" {S}/>')
    return _svg(sid, b)


# ------------------------------------------------------------------------------------------------ hospital outside
def hospital_out(sid):
    b = _sky("#9fd5f2", "#e6f6fd", f"{sid}g") + _cloud(120, 40, 0.9) + _cloud(1560, 70, 1.1)
    # main block
    b += _rect(80, 170, 1760, 660, "#f4f6f9", 8)
    b += _rect(80, 170, 1760, 70, "#d6dde6", 8)
    for r in range(3):
        for c in range(10):
            x, y = 150 + c * 172, 280 + r * 140
            if 760 <= x <= 1060 and r == 2:
                continue
            b += _rect(x, y, 110, 90, "#9ccbe8", 6, S3) + f'<line x1="{x + 55}" y1="{y}" x2="{x + 55}" y2="{y + 90}" stroke="#2b2633" stroke-width="2"/>'
    # sign + cross
    b += _rect(640, 96, 640, 104, "#fff", 18) + f'<text x="1000" y="170" text-anchor="middle" font-family="Montserrat,sans-serif" font-size="66" font-weight="900" fill="#e52521">HOSPITAL</text>'
    b += _cross(720, 148, 44)
    # entrance with canopy and glass doors
    b += f'<path d="M700 560 L1220 560 L1260 610 L660 610 Z" fill="#4689b3" {S}/>'
    b += _rect(760, 610, 400, 220, "#bfe3f5", 4) + f'<line x1="960" y1="610" x2="960" y2="830" {S}/>'
    b += "".join(f'<line x1="{x}" y1="620" x2="{x - 40}" y2="820" stroke="#e8f6ff" stroke-width="8"/>' for x in (840, 1060))
    # bushes, pavement, kerb
    b += _bush(300, 820, 1.1) + _bush(1620, 822, 1.2) + _bush(560, 830, 0.8)
    b += _rect(-96, 830, 2112, 304, "#c3cedb", st=S3)
    b += "".join(f'<line x1="{x}" y1="830" x2="{x + (x - 960) * 0.3:.0f}" y2="1134" stroke="#c6ccd4" stroke-width="3"/>' for x in range(-96, 2040, 220))
    b += f'<line x1="-96" y1="900" x2="2016" y2="900" stroke="#c6ccd4" stroke-width="3"/>'
    return _svg(sid, b)


# ------------------------------------------------------------------------------------------------ home front
def home_front(sid):
    b = _sky("#a8dcf5", "#eaf8ff", f"{sid}g") + _cloud(1500, 50, 1.0) + _cloud(150, 90, 0.8)
    # house body + roof
    b += f'<path d="M300 330 L1000 70 L1700 330 Z" fill="#c0504d" {S}/>' + f'<path d="M360 318 L1000 98 L1640 318" fill="none" stroke="#a23f3d" stroke-width="10"/>'
    b += _rect(380, 320, 1240, 520, "#f3d9b1")
    b += "".join(f'<line x1="382" y1="{y}" x2="1618" y2="{y}" stroke="#e4c494" stroke-width="3"/>' for y in range(360, 840, 40))
    # windows with shutters
    for x in (480, 1320):
        b += _rect(x - 34, 430, 30, 200, "#4689b3", 4, S3) + _rect(x + 204, 430, 30, 200, "#4689b3", 4, S3)
        b += _rect(x, 430, 200, 200, "#bfe3f5", 6) + f'<line x1="{x + 100}" y1="430" x2="{x + 100}" y2="630" {S3}/><line x1="{x}" y1="530" x2="{x + 200}" y2="530" {S3}/>'
        b += _rect(x - 10, 630, 220, 24, "#fff", 4, S3)
    # door + porch light + step
    b += _rect(920, 560, 170, 280, "#2f8f8a", 8) + f'<circle cx="1062" cy="710" r="9" fill="#f5a623" {S3}/>' + _rect(950, 590, 110, 90, "#6cc0b8", 6, S3)
    b += _rect(880, 836, 250, 30, "#d9dde3", 4, S3) + f'<circle cx="880" cy="560" r="16" fill="#ffe08a" {S3}/>'
    # lawn, path, fence, bushes
    b += _rect(-96, 840, 2112, 294, "#8fcf7a", st=S3)
    b += f'<path d="M940 866 L1070 866 L1180 1134 L830 1134 Z" fill="#e8d9bf" {S3}/>'
    for x0, x1 in ((-96, 330), (1680, 2016)):
        b += "".join(f'<path d="M{x} 860 L{x} 760 L{x + 18} 740 L{x + 36} 760 L{x + 36} 860 Z" fill="#fff" {S3}/>' for x in range(x0, x1, 52))
        b += f'<line x1="{x0}" y1="790" x2="{x1}" y2="790" {S3}/>'
    b += _bush(470, 845, 0.9) + _bush(1520, 845, 0.9)
    return _svg(sid, b)


# ------------------------------------------------------------------------------------------------ shop front
def shop_front(sid):
    b = _sky("#b3e0f7", "#eef9ff", f"{sid}g")
    b += _rect(-96, 60, 2112, 790, "#e9d8c6", st=S)
    b += "".join(f'<line x1="-96" y1="{y}" x2="2016" y2="{y}" stroke="#dcc6ae" stroke-width="3"/>' for y in range(100, 850, 46))
    b += _rect(330, 96, 1260, 130, "#21243c", 18) + (f'<text x="960" y="186" text-anchor="middle" font-family="Montserrat,sans-serif" font-size="78" font-weight="900" fill="#f5a623">CORNER STORE</text>')
    # striped awning with scallops
    stripes = "".join(f'<path d="M{x} 250 L{x + 120} 250 L{x + 120} 330 L{x} 330 Z" fill="{["#e52521", "#fff"][k % 2]}"/>' for k, x in enumerate(range(-96, 2016, 120)))
    scal = "".join(f'<path d="M{x} 330 Q{x + 60} 380 {x + 120} 330" fill="{["#e52521", "#fff"][k % 2]}" {S3}/>' for k, x in enumerate(range(-96, 2016, 120)))
    b += stripes + f'<rect x="-96" y="250" width="2112" height="80" fill="none" {S}/>' + scal
    # windows with shelves of goods + door
    for x0, x1 in ((120, 860), (1240, 1820)):
        b += _rect(x0, 400, x1 - x0, 380, "#cfe9f7", 8)
        for r, y in enumerate((500, 610, 720)):
            b += f'<line x1="{x0 + 10}" y1="{y}" x2="{x1 - 10}" y2="{y}" stroke="#8a5a35" stroke-width="8"/>'
            b += "".join(_rect(x, y - 58 + (k % 3) * 6, 46, 58 - (k % 3) * 6, ["#f5a623", "#3fae5a", "#4689b3", "#e52521"][(k + r) % 4], 6, S3) for k, x in enumerate(range(x0 + 30, x1 - 60, 70)))
        b += f'<line x1="{x0}" y1="400" x2="{x1}" y2="400" {S}/>'
    b += _rect(940, 420, 220, 430, "#4689b3", 8) + _rect(970, 450, 160, 200, "#cfe9f7", 6, S3) + f'<circle cx="1130" cy="680" r="9" fill="#f5a623" {S3}/>'
    b += _rect(980, 480, 140, 44, "#fff", 8, S3) + '<text x="1050" y="512" text-anchor="middle" font-family="Montserrat,sans-serif" font-size="28" font-weight="900" fill="#3fae5a">OPEN</text>'
    # sidewalk
    b += _rect(-96, 850, 2112, 284, "#d2d6dc", st=S3) + "".join(f'<line x1="{x}" y1="850" x2="{x + (x - 960) * 0.3:.0f}" y2="1134" stroke="#bfc5cd" stroke-width="3"/>' for x in range(-96, 2040, 240))
    return _svg(sid, b)


# ------------------------------------------------------------------------------------------------ factory floor
def factory_in(sid):
    b = _rect(-96, -54, 2112, 1188, "#cfd6df", st="")
    # sawtooth skylights
    b += "".join(f'<path d="M{x} 120 L{x + 200} -20 L{x + 200} 120 Z" fill="#a9d8ef" {S3}/>' for x in range(-96, 2016, 200))
    b += f'<rect x="-96" y="120" width="2112" height="34" fill="#7d8796" {S3}/>'
    # steel columns + truss
    for x in range(40, 2016, 420):
        b += _rect(x, 154, 46, 640, "#7d8796", 0, S3) + "".join(f'<line x1="{x}" y1="{y}" x2="{x + 46}" y2="{y + 40}" stroke="#5d6676" stroke-width="3"/>' for y in range(170, 780, 80))
    # wall pipes, gears, safety sign, big window band
    b += _rect(-96, 230, 2112, 26, "#a0a8b4", 13, S3) + _rect(-96, 274, 2112, 18, "#e2a03a", 9, S3)
    for (gx, gy, r, c) in ((560, 430, 70, "#f5a623"), (680, 520, 46, "#e2a03a"), (1500, 420, 60, "#9aa3b5")):
        teeth = "".join(f'<rect x="{gx - 12}" y="{gy - r - 16}" width="24" height="26" rx="4" fill="{c}" {S3} transform="rotate({k * 45} {gx} {gy})"/>' for k in range(8))
        b += teeth + f'<circle cx="{gx}" cy="{gy}" r="{r}" fill="{c}" {S3}/><circle cx="{gx}" cy="{gy}" r="{r * 0.35:.0f}" fill="#cfd6df" {S3}/>'
    b += _rect(1030, 340, 300, 150, "#f5d23a", 10) + '<text x="1180" y="400" text-anchor="middle" font-family="Montserrat,sans-serif" font-size="34" font-weight="900" fill="#21243c">SAFETY</text>'
    b += '<text x="1180" y="448" text-anchor="middle" font-family="Montserrat,sans-serif" font-size="34" font-weight="900" fill="#21243c">FIRST</text>'
    # hazard band + concrete floor with walkway lines
    b += f'<rect x="-96" y="760" width="2112" height="34" fill="#f5d23a" {S3}/>'
    b += "".join(f'<path d="M{x} 760 l34 0 l-34 34 l-34 0 Z" fill="#21243c"/>' for x in range(-96, 2050, 68))
    b += _rect(-96, 794, 2112, 340, "#b9c0c9", st=S3)
    b += f'<line x1="-96" y1="1000" x2="2016" y2="1000" stroke="#f5d23a" stroke-width="10" stroke-dasharray="60 40"/>'
    return _svg(sid, b)


# ------------------------------------------------------------------------------------------------ simple studio background
def motion(sid, c1="#d8f1ff", c2="#7cc4f2", floor="#4f9fd8"):
    """Simple moving background : soft diagonal bands (-bands) drift over a flat gradient."""
    bands = "".join(f'<path d="M{x} -200 h150 l-620 1500 h-150 Z" fill="#fff" opacity="{.20 if k % 2 else .11}"/>' for k, x in enumerate(range(-300, 3400, 330)))
    b = (f'<defs><linearGradient id="{sid}g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></linearGradient></defs>'
         f'<rect x="-96" y="-54" width="2112" height="1188" fill="url(#{sid}g)"/><g id="{sid}-bands">{bands}</g><rect x="-96" y="900" width="2112" height="240" fill="{floor}" {S}/>')
    return _svg(sid, b)


def plain(sid, c1="#ffe7b0", c2="#f4b24e", floor=820):
    b = (f'<defs><radialGradient id="{sid}g" cx="50%" cy="38%" r="75%"><stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></radialGradient></defs>'
         f'<rect x="-96" y="-54" width="2112" height="1188" fill="url(#{sid}g)"/>'
         f'<ellipse cx="960" cy="{floor + 210}" rx="1300" ry="260" fill="rgba(43,38,51,.07)"/>'
         f'<line x1="-96" y1="{floor}" x2="2016" y2="{floor}" stroke="rgba(43,38,51,.18)" stroke-width="3"/>')
    return _svg(sid, b)
