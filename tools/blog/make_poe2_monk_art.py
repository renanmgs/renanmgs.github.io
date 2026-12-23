"""Draws the animated illustrations of the Path of Exile 2 Monk post.

    python tools/blog/make_poe2_monk_art.py              # writes the SVG files
    python tools/blog/make_poe2_monk_art.py --sheet DIR  # also a page of still frames, to review

Writes assets/images/articles/poe2-monk/*.svg. Each file is a self-contained SVG animated with
CSS keyframes, so a post shows it like any other image. For readers who ask for reduced motion
it stays still, on the frame given by `poster`.

Standard library only. To make art for another post, reuse Scene and the characters.
"""

import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "assets" / "images" / "articles" / "poe2-monk"
W, H = 600, 330

BG, PANEL, LINE = "#12121a", "#1a1a24", "#2a2a3a"
TEXT, AMBER, RED, CYAN = "#e4e4ee", "#f59e0b", "#ef5b4f", "#5cc8ff"
FONT = "Inter,-apple-system,'Segoe UI',Roboto,sans-serif"
FADE = 0.35


# --------------------------------------------------------------------------- animation

def value(track, t):
    """A track is a number, or keys (time, value) or (time, value, 'e'): 'e' eases into that key."""
    if not isinstance(track, (list, tuple)):
        return track
    if t <= track[0][0]:
        return track[0][1]
    for a, b in zip(track, track[1:]):
        if t <= b[0]:
            k = (t - a[0]) / (b[0] - a[0]) if b[0] > a[0] else 1
            if len(b) > 2:
                k = k * k * (3 - 2 * k)
            return a[1] + (b[1] - a[1]) * k
    return track[-1][1]


def times(track):
    if not isinstance(track, (list, tuple)):
        return set()
    out = {k[0] for k in track}
    for a, b in zip(track, track[1:]):
        if len(b) > 2:
            out |= {a[0] + (b[0] - a[0]) * f for f in (0.12, 0.25, 0.4, 0.6, 0.75, 0.88)}
    return out


def num(v, digits=2):
    return f"{round(v, digits):g}"


class Scene:
    DEFAULTS = {"x": 0, "y": 0, "r": 0, "sx": 1, "sy": 1, "o": 1, "dash": 0}

    def __init__(self, name, dur, poster, title, fade=True):
        self.name, self.dur, self.poster, self.title, self.fade = name, dur, poster, title, fade
        self.css, self.parts, self.count = [], [], 0

    def style(self, tr, t):
        v = {k: value(tr.get(k, d), t) for k, d in self.DEFAULTS.items()}
        out = []
        if any(k in tr for k in ("x", "y", "r", "sx", "sy")):
            out.append(f"transform:translate({num(v['x'], 1)}px,{num(v['y'], 1)}px) "
                       f"rotate({num(v['r'], 1)}deg) scale({num(v['sx'], 3)},{num(v['sy'], 3)})")
        if "o" in tr:
            out.append(f"opacity:{num(v['o'])}")
        if "dash" in tr:
            out.append(f"stroke-dashoffset:{num(v['dash'], 1)}")
        return ";".join(out)

    def g(self, content, s=None, **tr):
        """A group moved by tracks: x, y, r (degrees), sx/sy or s (scale), o (opacity), dash."""
        if s is not None:
            tr["sx"] = tr["sy"] = s
        keys = sorted({min(max(t, 0), self.dur) for v in tr.values() for t in times(v)} | {0, self.dur})
        still = self.style(tr, self.poster)
        if len({self.style(tr, t) for t in keys}) == 1:
            return f'<g style="{still}">{content}</g>'
        self.count += 1
        cls = f"a{self.count}"
        frames = "".join(f"{num(t / self.dur * 100)}%{{{self.style(tr, t)}}}" for t in keys)
        self.css.append(f"@keyframes {cls}{{{frames}}}.{cls}{{animation:{cls} {self.dur}s linear infinite}}")
        return f'<g class="{cls}" style="{still}">{content}</g>'

    def add(self, *parts):
        self.parts.extend(parts)

    def caption(self, start, end, text):
        self.add(self.g(label(W / 2, 308, text, 20, 600), o=window(start, end)))

    def render(self, still=False):
        body = "".join(self.parts)
        if self.fade:
            body = self.g(body, o=[(0, 0), (FADE, 1), (self.dur - FADE, 1), (self.dur, 0)])
        css = "" if still else ("<style>" + "".join(self.css)
                                + "@media (prefers-reduced-motion:reduce){*{animation:none!important}}</style>")
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
                f'role="img"><title>{self.title}</title>{css}'
                f'<defs><pattern id="f" width="30" height="30" patternUnits="userSpaceOnUse">'
                f'<circle cx="15" cy="15" r="1.3" fill="{LINE}"/></pattern></defs>'
                f'<rect width="{W}" height="{H}" fill="{BG}"/><rect width="{W}" height="280" fill="url(#f)"/>'
                f'<rect y="280" width="{W}" height="50" fill="{PANEL}"/>{body}</svg>')


def window(start, end, ramp=0.18, top=1):
    """Opacity: visible between start and end."""
    keys = [(start, 0), (start + ramp, top), (end - ramp, top), (end, 0)]
    return keys if start > 0 else keys[1:]


def switch(*pairs):
    """A value that jumps: (time, value) pairs."""
    keys = [pairs[0]]
    for t, v in pairs[1:]:
        keys += [(t, keys[-1][1]), (t + 0.02, v)]
    return keys


def label(x, y, text, size, weight=500, fill=TEXT):
    return (f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="middle">{text}</text>')


def cone(radius, half, extra=""):
    a = math.radians(half)
    x, y = radius * math.cos(a), radius * math.sin(a)
    return f'<path d="M0 0L{x:.1f} {-y:.1f}A{radius} {radius} 0 0 1 {x:.1f} {y:.1f}Z" {extra}/>'


# --------------------------------------------------------------------------- characters

def eyes(x1, x2, y, r=2.4, fill="#1b1210"):
    return f'<circle cx="{x1}" cy="{y}" r="{r}" fill="{fill}"/><circle cx="{x2}" cy="{y}" r="{r}" fill="{fill}"/>'


MONK = (f'<path d="M-17-5l-13-6 3 7-9 4z" fill="{RED}"/><circle cy="-23" r="6.5" fill="#7a5237"/>'
        f'<circle r="20" fill="#f4c58f" stroke="{AMBER}" stroke-width="3.5"/>'
        f'<path d="M-16.5-8A18.3 18.3 0 0 1 16.5-8Q0-15-16.5-8Z" fill="#7a5237"/>'
        f'<path d="M-18.2-3Q0-10 18.2-3L17-9Q0-16-17-9Z" fill="{RED}"/>'
        f'{eyes(-3, 10, 3)}<path d="M-8-2l7 2M14-2l-6 2" stroke="#2b1d14" stroke-width="2.2" stroke-linecap="round"/>'
        f'<path d="M1 11h7" stroke="#7a3f22" stroke-width="2.2" stroke-linecap="round"/>')

STAFF = (f'<path d="M-32 0H32" stroke="#a86b32" stroke-width="5.5" stroke-linecap="round"/>'
         f'<path d="M-32 0h7M25 0h7" stroke="{AMBER}" stroke-width="5.5" stroke-linecap="round"/>')

DOG = (f'<path d="M-13-8l-3-15 12 6zM13-8l3-15-12 6z" fill="#8a5a44" stroke="{RED}" stroke-width="2" stroke-linejoin="round"/>'
       f'<circle r="15" fill="#a9714f" stroke="{RED}" stroke-width="3"/>{eyes(-5, 6, -3, 2.2)}'
       '<ellipse cx="1" cy="6" rx="7.5" ry="5.5" fill="#e2b896"/><ellipse cx="1" cy="3" rx="3" ry="2" fill="#1b1210"/>'
       '<path d="M-3 9l2 4 2-4zM2 9l2 4 2-4z" fill="#fff"/>')

SHOOTER = (f'<circle r="17" fill="#3d4a3a" stroke="{RED}" stroke-width="3"/>'
           '<path d="M-10 2Q0-14 10 2Q9 12 0 12Q-9 12-10 2Z" fill="#14140f"/>'
           f'{eyes(-4, 4, 2, 2.4, "#ffd76a")}')

GRUNT = (f'<path d="M-11-9l-4-11 10 6zM11-9l4-11-10 6z" fill="#e8dcc8"/>'
         f'<circle r="15" fill="#8d4a63" stroke="{RED}" stroke-width="3"/>{eyes(-5, 5, 0, 2.3)}'
         '<path d="M-9-5l6 3M9-5l-6 3" stroke="#1b1210" stroke-width="2" stroke-linecap="round"/>'
         '<path d="M-5 9q5-5 10 0" stroke="#1b1210" stroke-width="2" fill="none" stroke-linecap="round"/>')

BOSS = (f'<path d="M-30-28Q-46-46-34-62Q-30-44-14-38ZM30-28Q46-46 34-62Q30-44 14-38Z" fill="#e8dcc8"/>'
        f'<circle r="42" fill="#5b4a7d" stroke="{RED}" stroke-width="5"/>{eyes(-4, 24, -4, 5, "#ffd76a")}'
        '<path d="M-14-17l18 7M34-17l-17 7" stroke="#1b1210" stroke-width="5" stroke-linecap="round"/>'
        '<path d="M-6 18q15-10 30 0" stroke="#1b1210" stroke-width="4" fill="none" stroke-linecap="round"/>'
        '<path d="M-3 17l3-9 5 7zM21 17l-3-9-5 7z" fill="#fff"/>')

HAMMER = ('<path d="M0 0H52" stroke="#a86b32" stroke-width="7" stroke-linecap="round"/>'
          '<rect x="46" y="-17" width="24" height="34" rx="4" fill="#9aa0ad" stroke="#1b1210" stroke-width="2"/>')

MARKER = (f'<circle r="21" fill="none" stroke="{CYAN}" stroke-width="3" stroke-dasharray="8 5"/>'
          f'<path d="M-7-37H7L0-27Z" fill="{CYAN}"/>')

BOLTS = "".join(f'<path d="M{a} {b}l18 {c} 8-14 16 {c}" fill="none" stroke="#fff" stroke-width="3" '
                'stroke-linejoin="round" stroke-linecap="round"/>' for a, b, c in ((60, -14, 8), (110, 22, 10), (128, -34, 6)))


def life(scene, track, y=-29):
    bar = scene.g(f'<rect width="30" height="5" rx="1.5" fill="{RED}"/>', x=-15, sx=track)
    return (f'<g transform="translate(0 {y})"><rect x="-17" y="-2" width="34" height="9" rx="3" fill="#000" '
            f'opacity=".6"/>{bar}</g>')


def enemy(scene, art, x, y, dies=None, hits=(), hp=None, marked=None):
    """An enemy token. hits: times it flinches. marked: when the low-life marker shows up."""
    inner = art
    if hp:
        inner += life(scene, hp)
    if marked is not None:
        inner += scene.g(MARKER, o=[(marked, 0), (marked + 0.2, 1)] if marked > 0 else 1)
    size = [(0, 1)]
    for t in hits:
        size += [(t, 1), (t + 0.08, 0.8), (t + 0.25, 1)]
    if dies is None:
        return scene.g(inner, x=x, y=y, s=size)
    size += [(dies, 1), (dies + 0.1, 1.25), (dies + 0.35, 0.2)]
    return scene.g(inner, x=x, y=y, s=size, o=[(dies + 0.08, 1), (dies + 0.35, 0)])


def orbs(scene, gained, spent, radius=33, size=7.5, turn=3.2):
    """Charges orbiting the Monk. gained: one time per charge."""
    out = ""
    for i, t in enumerate(gained):
        a = math.radians(120 * i)
        out += scene.g(f'<circle r="{size + 4}" fill="{CYAN}" opacity=".25"/><circle r="{size}" fill="{CYAN}" '
                       'stroke="#fff" stroke-width="2"/>',
                       x=radius * math.cos(a), y=radius * math.sin(a),
                       s=[(t, 0), (t + 0.15, 1.6), (t + 0.35, 1), (spent, 1), (spent + 0.25, 2)],
                       o=[(t, 0), (t + 0.05, 1), (spent, 1), (spent + 0.25, 0)])
    return scene.g(out, r=[(0, 0), (scene.dur, 360 * round(scene.dur / turn))])


def falling_thunder(scene, x, y, t, radius, half, flip=1):
    art = cone(radius, half, f'fill="{CYAN}" fill-opacity=".45" stroke="{CYAN}" stroke-width="3" stroke-linejoin="round"') + BOLTS
    grow = [(t, 0.15), (t + 0.22, 1, "e")]
    return scene.g(art, x=x, y=y, sx=[(a, v * flip, *e) for a, v, *e in grow], sy=grow,
                   o=[(t - 0.01, 0), (t, 1), (t + 0.9, 1), (t + 1.3, 0)])


# --------------------------------------------------------------------------- scenes

def kiting():
    s = Scene("kiting", 9, 6.5, "Kiting: gather the enemies, then one area attack")
    start, stop, blast = 1.3, 4.4, 6.2
    points = [(210, 140), (285, 215), (400, 238), (505, 215), (545, 140)]

    def monk_at(t):
        k = min(max((t - start) / (stop - start), 0), 1) * (len(points) - 1)
        i = min(int(k), len(points) - 2)
        f = k - i
        p = [points[max(i - 1, 0)], points[i], points[i + 1], points[min(i + 2, len(points) - 1)]]
        return tuple(0.5 * (2 * p[1][a] + (p[2][a] - p[0][a]) * f
                            + (2 * p[0][a] - 5 * p[1][a] + 4 * p[2][a] - p[3][a]) * f ** 2
                            + (3 * p[1][a] - p[0][a] - 3 * p[2][a] + p[3][a]) * f ** 3) for a in (0, 1))

    # The dogs chase the Monk, then crowd in front of him, next to the shooters
    dogs = [[70, 85], [45, 145], [75, 205], [110, 140]]
    crowd = [(478, 100), (470, 182), (440, 140), (492, 142)]
    paths = [[(0, *d)] for d in dogs]
    dt, steps = 0.05, int(blast / 0.05)
    for n in range(1, steps + 1):
        t = n * dt
        if t > 0.5:
            goal = monk_at(t)
            for i, d in enumerate(dogs):
                gx, gy = crowd[i] if t > stop - 0.35 else goal
                dx, dy = gx - d[0], gy - d[1]
                far = math.hypot(dx, dy)
                step = min(142 * dt, max(far - (0 if t > stop - 0.35 else 48), 0))
                if far:
                    d[0] += dx / far * step
                    d[1] += dy / far * step
                for j, other in enumerate(dogs):
                    gap = math.hypot(d[0] - other[0], d[1] - other[1])
                    if j != i and 0 < gap < 36:
                        d[0] += (d[0] - other[0]) / gap * (36 - gap) * 0.5
                        d[1] += (d[1] - other[1]) / gap * (36 - gap) * 0.5
        if n % 4 == 0:
            for path, d in zip(paths, dogs):
                path.append((round(t, 2), *d))

    s.add(falling_thunder(s, 545, 140, blast, 185, 40, flip=-1))
    s.add(enemy(s, SHOOTER, 415, 95, dies=blast + 0.2), enemy(s, SHOOTER, 412, 188, dies=blast + 0.2))
    for i, path in enumerate(paths):
        s.add(enemy(s, DOG, [(t, x) for t, x, _ in path], [(t, y) for t, _, y in path], dies=blast + 0.15 + i * 0.04))
    for t, a, b in ((0.5, (415, 95), (235, 150)), (1.6, (412, 188), (245, 190)), (2.5, (415, 95), (330, 238))):
        s.add(s.g('<circle r="6" fill="#b9bcc8" stroke="#1b1210" stroke-width="1.5"/>', x=[(t, a[0]), (t + 0.7, b[0])],
                  y=[(t, a[1]), (t + 0.7, b[1])], o=[(t, 0), (t + 0.02, 1), (t + 0.7, 1), (t + 0.85, 0)]))
    run = [start + (stop - start) * i / 16 for i in range(17)]
    staff = s.g(STAFF, r=[(0, -60), (blast - 0.3, -60), (blast, -200, "e"), (blast + 0.8, -200), (blast + 1.1, -60)])
    s.add(s.g(staff + s.g(MONK, sx=switch((0, -1), (start, 1), (stop + 0.1, -1))),
              x=[(t, monk_at(t)[0]) for t in run], y=[(t, monk_at(t)[1]) for t in run]))
    s.caption(0, 1.6, "1. Dogs charge, shooters throw stones")
    s.caption(1.6, 4.4, "2. I run to the shooters, the dogs follow")
    s.caption(4.4, 6.1, "3. Now they are all in the same place")
    s.caption(6.1, 9, "4. One area attack hits all of them")
    return s


def offensive_roll():
    half = 6
    s = Scene("offensive-roll", half * 2, 3.0, "The defensive roll becomes offensive", fade=False)
    wind, roll, strike = 0.5, 2.4, 3.35
    mx, my, spin, flip, thrust = [(0, 205)], [(0, 140)], [(0, 0)], [(0, 1)], [(0, 0)]
    for n, side in ((0, 1), (1, -1)):
        t0 = n * half
        arc = [(300 - side * 95 * math.cos(a), 140 + 95 * math.sin(a)) for a in (math.pi * i / 10 for i in range(11))]
        for i, (x, y) in enumerate(arc):
            t = t0 + roll + 0.85 * i / 10
            mx.append((t, x))
            my.append((t, y))
        spin += [(t0 + roll, n * 360), (t0 + roll + 0.85, n * 360 + 360)]
        flip += [(t0 + roll + 0.85, side), (t0 + roll + 0.87, -side)]
        for t in (0.35, 1.2, 3.9, 4.6, 5.3):
            thrust += [(t0 + t, 0), (t0 + t + 0.12, 24), (t0 + t + 0.35, 0)]
        zone = s.g(f'<path d="M0-125A125 125 0 0 0 0 125Z" fill="{RED}" fill-opacity=".28" stroke="{RED}" '
                   'stroke-width="3" stroke-dasharray="9 6"/>', x=300, y=140, sx=side,
                   o=[(t0 + wind, 0), (t0 + wind + 0.3, 1), (t0 + strike, 1), (t0 + strike + 0.15, 0)])
        flash = s.g(f'<path d="M0-125A125 125 0 0 0 0 125Z" fill="{RED}"/>', x=300, y=140, sx=side,
                    o=[(t0 + strike, 0), (t0 + strike + 0.06, 0.95), (t0 + strike + 0.5, 0)])
        s.add(zone, flash)
        trail = " ".join(f"{x:.0f},{y:.0f}" for x, y in arc)
        s.add(s.g(f'<polyline points="{trail}" fill="none" stroke="{AMBER}" stroke-width="4" stroke-dasharray="3 10" '
                  'stroke-linecap="round"/>', o=window(t0 + roll, t0 + 4.6, 0.3)))
    face = switch((0, -1), (half, 1), (half * 2 - 0.04, -1))
    swing = []
    for t0 in (0, half):
        swing += [(t0, -35), (t0 + wind, -35), (t0 + wind + 0.7, -120, "e"), (t0 + strike - 0.15, -120),
                  (t0 + strike, 35), (t0 + 4.6, 35), (t0 + 5.4, -35, "e")]
    hits = [t0 + t + 0.1 for t0 in (0, half) for t in (0.35, 1.2, 3.9, 4.6, 5.3)]
    shake = [(0, 1)]
    for t in hits:
        shake += [(t, 1), (t + 0.08, 0.94), (t + 0.25, 1)]
    s.add(s.g(s.g(s.g(HAMMER, x=36, y=8, r=swing) + BOSS, sx=face), x=300, y=140, s=shake))
    for t in hits:
        left = value(mx, t) < 300
        s.add(s.g(f'<path d="M0-13L3-3 13 0 3 3 0 13-3 3-13 0-3-3Z" fill="{AMBER}"/>', x=250 if left else 350, y=140,
                  s=[(t, 0.4), (t + 0.2, 1.7)], o=[(t, 0), (t + 0.02, 1), (t + 0.3, 0)]))
    s.add(s.g(s.g(s.g(STAFF, x=thrust) + s.g(MONK, r=spin), sx=flip), x=mx, y=my))
    for t0 in (0, half):
        s.caption(t0, t0 + 2.3, "1. The boss winds up a strike")
        s.caption(t0 + 2.3, t0 + 3.8, "2. I roll diagonally around him")
        s.caption(t0 + 3.8, t0 + half, "3. I stop at his back and keep hitting")
    return s


def charge_cycle():
    s = Scene("charge-cycle", 12, 8.7, "Killing Palm builds charges, Falling Thunder spends them")
    kills, spend = (3.3, 4.5, 5.4), 8.3
    spots = ((185, 145), (262, 78), (325, 205))
    home = (355, 145)
    outline = 'fill="none" stroke="#fff" stroke-width="2.5" stroke-dasharray="6 5"'
    s.add(falling_thunder(s, *home, spend, 235, 36))
    crowd = ((435, 108), (435, 182), (495, 88), (500, 146), (495, 206), (556, 146))
    s.add(*(enemy(s, GRUNT, x, y, dies=spend + 0.15 + (x - 435) / 900) for x, y in crowd))
    s.add(enemy(s, GRUNT, *spots[0], dies=kills[0] + 0.15, hits=(0.9, 1.8), hp=[(0, 1), (0.9, 1), (1.0, 0.6), (1.8, 0.6), (1.9, 0.2)], marked=2.0))
    s.add(*(enemy(s, GRUNT, *spots[i], dies=kills[i] + 0.15, hp=0.2, marked=0) for i in (1, 2)))
    x, y, trails = [(0, 128)], [(0, 145)], [(128, 145), *spots]
    for i, t in enumerate(kills):
        x += [(t, x[-1][1]), (t + 0.18, spots[i][0])]
        y += [(t, y[-1][1]), (t + 0.18, spots[i][1])]
        a, b = trails[i], trails[i + 1]
        s.add(s.g(f'<path d="M{a[0]} {a[1]}L{b[0]} {b[1]}" stroke="{AMBER}" stroke-width="12" stroke-linecap="round"/>',
                  o=[(t, 0), (t + 0.1, 0.7), (t + 0.6, 0)]))
    x += [(6.2, spots[2][0]), (6.8, home[0], "e")]
    y += [(6.2, spots[2][1]), (6.8, home[1], "e")]
    poke = [(0, 0)]
    for t in (0.8, 1.7):
        poke += [(t, 0), (t + 0.12, 24), (t + 0.35, 0)]
    swing = [(0, 0), (kills[0] - 0.2, 0), (kills[0], -60), (spend - 0.5, -60), (spend - 0.2, -110, "e"), (spend, 20), (spend + 1, 20), (spend + 1.4, -60, "e")]
    s.add(s.g(cone(72, 36, outline), x=home[0], y=home[1], o=window(spend + 0.1, 11.6, 0.3)))
    s.add(s.g(cone(235, 36, f'fill="none" stroke="{CYAN}" stroke-width="2.5"'), x=home[0], y=home[1], o=window(spend + 0.8, 11.6, 0.4)))
    s.add(s.g(label(352, 222, "0 charges", 17, 600) + label(424, 264, "3 charges", 17, 600, CYAN), o=window(spend + 0.3, 11.6, 0.3)))
    s.add(s.g(orbs(s, [t + 0.3 for t in kills], spend) + s.g(STAFF, x=poke, r=swing) + MONK, x=x, y=y))
    s.caption(0, 2.9, "1. I hit until the marker shows up")
    s.caption(2.9, 6.0, "2. Killing Palm kills it: +1 charge")
    s.caption(6.0, 8.1, "3. Three charges is the maximum")
    s.caption(8.1, 12, "4. Falling Thunder spends all of them")
    return s


def diegetic_timer():
    s = Scene("diegetic-timer", 9, 4.2, "The same time limit as a clock and as charges")
    begin, over = 0.9, 7.0
    for x in (14, 306):
        s.add(f'<rect x="{x}" y="14" width="280" height="254" rx="12" fill="{PANEL}" stroke="{LINE}" stroke-width="2"/>')
    s.add(label(154, 46, "A clock on the screen", 19, 600), label(446, 46, "The charges on the Monk", 19, 600))
    ticks = "".join(f'<path d="M0-74V-66" transform="rotate({i * 30})" stroke="{TEXT}" stroke-width="3" stroke-linecap="round"/>' for i in range(12))
    ring = 2 * math.pi * 31
    pie = s.g(f'<circle r="31" fill="none" stroke="{AMBER}" stroke-width="62" stroke-dasharray="{ring:.1f}" '
              'transform="rotate(-90) scale(1 -1)"/>', dash=[(begin, 0), (over, ring)])
    hand = s.g(f'<path d="M0 6V-58" stroke="#fff" stroke-width="5" stroke-linecap="round"/><circle r="6" fill="#fff"/>',
               r=[(begin, 0), (over, 360)])
    alarm = s.g(f'<circle r="82" fill="none" stroke="{RED}" stroke-width="7"/>', o=[(over, 0), (over + 0.1, 1)])
    shake = [(over, 0)] + [(over + 0.06 * i, 5 * (-1) ** i) for i in range(1, 9)] + [(over + 0.55, 0)]
    s.add(s.g(f'<circle r="82" fill="{BG}" stroke="{TEXT}" stroke-width="5"/>{pie}{ticks}{hand}{alarm}', x=154, y=160, r=shake))
    blink = [(0, 1), (over - 1.6, 1)]
    for i in range(4):
        t = over - 1.6 + i * 0.4
        blink += [(t + 0.2, 0.25), (t + 0.4, 1 if i < 3 else 0)]
    balls = "".join(s.g(f'<circle r="19" fill="{CYAN}" opacity=".25"/><circle r="14" fill="{CYAN}" stroke="#fff" stroke-width="3"/>',
                        x=66 * math.cos(math.radians(120 * i)), y=66 * math.sin(math.radians(120 * i)),
                        s=[(begin, 1), (over, 0.35)]) for i in range(3))
    s.add(f'<g transform="translate(446 162)">{s.g(balls, r=[(0, 0), (9, 1080)], o=blink)}'
          f'<g transform="scale(1.7)"><g transform="rotate(-60)">{STAFF}</g>{MONK}</g></g>')
    s.caption(0, over, "Same time limit, two ways to show it")
    s.caption(over, 9, "Time is up: the charges are gone")
    return s


def dance_loop():
    s = Scene("dance-loop", 13.5, 5.0, "The proposed basic attack and how it feeds the charges")
    spin1, spin2, thrust, kills, spend, again = 0.9, 2.7, 4.5, (6.3, 6.85, 7.4), 9.2, 11.2
    line = (195, 260, 325)
    home = (375, 170)
    low = [(0, 1), (spin2 + 0.5, 1), (spin2 + 0.6, 0.8), (thrust + 0.1, 0.8), (thrust + 0.2, 0.18)]
    s.add(falling_thunder(s, *home, spend, 215, 36))
    crowd = ((452, 128), (452, 212), (508, 98), (512, 170), (508, 242), (564, 140), (564, 200))
    s.add(*(enemy(s, GRUNT, x, y, dies=spend + 0.15 + (x - 452) / 900) for x, y in crowd))
    # Off the line: hurt by the spins, still standing
    s.add(enemy(s, GRUNT, 135, 88, hits=(spin1 + 0.4, again + 0.5), hp=[(0, 1), (spin1 + 0.4, 1), (spin1 + 0.5, 0.75), (again + 0.5, 0.75), (again + 0.6, 0.55)]))
    s.add(enemy(s, GRUNT, 232, 82, hits=(spin1 + 0.7, spin2 + 0.3), hp=[(0, 1), (spin1 + 0.7, 1), (spin1 + 0.8, 0.75), (spin2 + 0.3, 0.75), (spin2 + 0.4, 0.55)]))
    s.add(enemy(s, GRUNT, 215, 246, hp=[(0, 1), (thrust + 0.1, 1)]))
    for i, x in enumerate(line):
        s.add(enemy(s, GRUNT, x, 170, dies=kills[i] + 0.12, hits=(spin2 + 0.5, thrust + 0.12), hp=low, marked=thrust + 0.5))
    # The Monk's path
    legs = [(spin1, spin1 + 0.9, 290, 105), (spin2, spin2 + 0.9, 125, 170), (thrust, thrust + 0.15, 145, 170)]
    legs += [(t, t + 0.16, x, 170) for t, x in zip(kills, line)] + [(7.95, 8.35, *home)]
    legs += [(again, again + 0.8, 170, 130)]
    x, y, at, under = [(0, 60)], [(0, 170)], (60, 170), []
    for a, b, nx, ny in legs:
        fast = b - a < 0.2
        x += [(a, at[0]), (b, nx) if fast else (b, nx, "e")]
        y += [(a, at[1]), (b, ny) if fast else (b, ny, "e")]
        if a in (spin1, spin2, again):
            under.append(s.g(f'<path d="M{at[0]} {at[1]}L{nx} {ny}" stroke="{AMBER}" stroke-width="58" stroke-linecap="round" opacity=".3"/>',
                             o=[(a, 0), (a + 0.6, 1), (b + 0.7, 0)]))
        elif a in kills:
            s.add(s.g(f'<path d="M{at[0]} {at[1]}L{nx} {ny}" stroke="{AMBER}" stroke-width="12" stroke-linecap="round"/>',
                      o=[(a, 0), (a + 0.1, 0.7), (a + 0.6, 0)]))
        at = (nx, ny)
    under.append(s.g(f'<path d="M0-13H205L228 0 205 13H0Z" fill="{AMBER}"/>', x=140, y=170, sx=[(thrust, 0.1), (thrust + 0.15, 1)],
                     o=[(thrust - 0.01, 0), (thrust, 0.85), (thrust + 0.5, 0.85), (thrust + 0.9, 0)]))
    s.parts[:0] = under  # on the floor, below the enemies
    turn = [(0, -60), (spin1, -60), (spin1 + 0.9, 660), (spin2, 660), (spin2 + 0.9, -60), (thrust - 0.35, -60),
            (thrust - 0.15, 0), (thrust + 0.9, 0), (thrust + 1.2, -60), (spend - 0.5, -60), (spend - 0.2, -110),
            (spend, 20), (spend + 1, 20), (spend + 1.4, -60), (again, -60), (again + 0.8, -780)]
    poke = [(thrust - 0.2, 0), (thrust - 0.05, -14), (thrust + 0.1, 30), (thrust + 0.7, 30), (thrust + 0.95, 0)]
    whirl = (f'<circle r="38" fill="none" stroke="{AMBER}" stroke-width="7" stroke-dasharray="85 34" stroke-linecap="round"/>')
    spinning = [(spin1, 0), (spin1 + 0.1, 1), (spin1 + 0.8, 1), (spin1 + 0.95, 0), (spin2, 0), (spin2 + 0.1, 1),
                (spin2 + 0.8, 1), (spin2 + 0.95, 0), (again, 0), (again + 0.1, 1), (again + 0.7, 1), (again + 0.85, 0)]
    face = switch((0, 1), (spin2, -1), (spin2 + 0.95, 1), (again, -1))
    s.add(s.g(orbs(s, [t + 0.25 for t in kills], spend) + s.g(whirl, r=turn, o=spinning)
              + s.g(s.g(STAFF, x=poke), r=turn) + s.g(MONK, sx=face), x=x, y=y))
    s.caption(0, 2.4, "1. Spin in: low damage, a lot of movement")
    s.caption(2.4, 4.2, "2. Spin back the other way")
    s.caption(4.2, 6.1, "3. Thrust: the line is left low on life")
    s.caption(6.1, 8.8, "4. Killing Palm takes the line: 3 charges")
    s.caption(8.8, 11.0, "5. Falling Thunder hits the next group")
    s.caption(11.0, 13.5, "6. And back to the dance")
    return s


SCENES = (kiting, offensive_roll, charge_cycle, diegetic_timer, dance_loop)


def main(argv):
    OUT.mkdir(parents=True, exist_ok=True)
    for make in SCENES:
        scene = make()
        svg = scene.render()
        (OUT / f"{scene.name}.svg").write_text(svg, encoding="utf-8", newline="\n")
        print(f"{scene.name}.svg  {len(svg) / 1024:.0f} KB  {scene.dur} s")
    if "--sheet" in argv:
        folder = Path(argv[argv.index("--sheet") + 1])
        folder.mkdir(parents=True, exist_ok=True)
        real = Scene.__init__
        for make in SCENES:
            cells = []
            for i in range(12):
                def at(self, name, dur, poster, title, fade=True, i=i):
                    real(self, name, dur, dur * (i + 0.5) / 12, title, fade)
                Scene.__init__ = at
                scene = make()
                cells.append(f'<figure>{scene.render(still=True)}<figcaption>{scene.poster:.1f} s</figcaption></figure>')
            Scene.__init__ = real
            (folder / f"{scene.name}.html").write_text(
                "<!DOCTYPE html><meta charset='utf-8'><style>body{margin:8px;background:#000;color:#fff;font:14px sans-serif;"
                "display:grid;grid-template-columns:repeat(3,1fr);gap:8px}figure{margin:0}svg{width:100%;height:auto}</style>"
                + "".join(cells), encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1:])
