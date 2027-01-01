"""The shared look of the blog's animated illustrations: colors, characters and animation.

Each post has its own make_<post>_art.py, with one function per illustration, and calls publish().
The style rules are in tools/blog/README.md, under "Animações". Example: make_poe2_monk_art.py.

Each file is a self-contained SVG animated with CSS keyframes, so a post shows it like any other
image. For readers who ask for reduced motion it stays still. Standard library only.
"""

import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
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
    """One looping illustration. poster: the second shown when the reader asks for reduced motion."""
    still_at = None  # set by the review sheet: a moment of the loop, from 0 to 1
    DEFAULTS = {"x": 0, "y": 0, "r": 0, "sx": 1, "sy": 1, "o": 1, "dash": 0}

    def __init__(self, name, dur, poster, title, fade=True):
        self.name, self.dur, self.title, self.fade = name, dur, title, fade
        self.poster = poster if Scene.still_at is None else dur * Scene.still_at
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


HERO = (f'<path d="M-17-5l-13-6 3 7-9 4z" fill="{RED}"/><circle cy="-23" r="6.5" fill="#7a5237"/>'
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

MANSION = (f'<path d="M-29-10L0-38 29-10Z" fill="#6b4a5e" stroke="{RED}" stroke-width="3" stroke-linejoin="round"/>'
           f'<circle r="22" fill="#4a3a52" stroke="{RED}" stroke-width="3"/>{eyes(-8, 8, -3, 3.6, "#ffd76a")}'
           '<path d="M-15-11l10 4M15-11l-10 4" stroke="#1b1210" stroke-width="3" stroke-linecap="round"/>'
           '<path d="M-9 8Q0 15 9 8" stroke="#ffd76a" stroke-width="2.6" fill="none" stroke-linecap="round"/>')

GUEST = (f'<circle r="20" fill="#f0c39a" stroke="{AMBER}" stroke-width="3.5"/>'
         '<path d="M-18.3-2Q-19-18 0-18.3 19-18 18.3-2 13-9 5-9.5-6-9-18.3-2Z" fill="#3a2a22"/>')

INK = 'stroke="#2b1d14" stroke-width="2.2" stroke-linecap="round" fill="none"'
MOODS = {
    "calm": eyes(-6, 7, 1) + f'<path d="M-3 10h7" {INK}/>',
    "curious": eyes(-6, 7, 1, 3) + f'<path d="M-10-5l7-1M4-7l7 1" {INK}/><circle cx="1" cy="11" r="2.6" fill="#7a3f22"/>',
    "happy": f'<path d="M-9 2q3-4 6 0M4 2q3-4 6 0" {INK}/><path d="M-6 7H8Q1 17-6 7Z" fill="#7a3f22"/>',
    "bored": eyes(-6, 7, 2) + f'<path d="M-10 0h8M3 0h8M-4 11h9" {INK}/>',
    "sad": eyes(-6, 7, 2) + f'<path d="M-11-2l7-4M12-2l-7-4M-4 12q5-5 9 0" {INK}/>',
}

KEY = (f'<circle r="8" fill="none" stroke="{AMBER}" stroke-width="5"/>'
       f'<path d="M8 0H30M23 0v8M29 0v7" stroke="{AMBER}" stroke-width="5" stroke-linecap="round"/>')

TRUNK = ('<rect x="-26" y="-6" width="52" height="26" rx="3" fill="#8a5a34" stroke="#1b1210" stroke-width="2.5"/>'
         '<path d="M-26-6V-10Q-26-22-14-22H14Q26-22 26-10V-6Z" fill="#a86b32" stroke="#1b1210" stroke-width="2.5"/>'
         '<rect x="-7" y="-10" width="14" height="14" rx="3" fill="#9aa0ad" stroke="#1b1210" stroke-width="2"/>')

TRUNK_OPEN = ('<path d="M-26-8V-24Q-26-36-14-36H14Q26-36 26-24V-8Z" fill="#6f4526" stroke="#1b1210" stroke-width="2.5"/>'
              f'<path d="M-20-7Q0-26 20-7Z" fill="{AMBER}"/>'
              '<rect x="-26" y="-8" width="52" height="28" rx="3" fill="#8a5a34" stroke="#1b1210" stroke-width="2.5"/>')

BOLTS = "".join(f'<path d="M{a} {b}l18 {c} 8-14 16 {c}" fill="none" stroke="#fff" stroke-width="3" '
                'stroke-linejoin="round" stroke-linecap="round"/>' for a, b, c in ((60, -14, 8), (110, 22, 10), (128, -34, 6)))


def life(scene, track, y=-29):
    bar = scene.g(f'<rect width="30" height="5" rx="1.5" fill="{RED}"/>', x=-15, sx=track)
    return (f'<g transform="translate(0 {y})"><rect x="-17" y="-2" width="34" height="9" rx="3" fill="#000" '
            f'opacity=".6"/>{bar}</g>')


def guest(scene, *moods):
    """The player of the board-like games. moods: (time, name) pairs, names from MOODS; the first starts at 0."""
    out = GUEST
    for i, (t, mood) in enumerate(moods):
        end = moods[i + 1][0] if i + 1 < len(moods) else None
        keys = [(0, 1)] if i == 0 else switch((0, 0), (t, 1))
        if end is not None:
            keys += switch((end - 0.01, 1), (end, 0))
        out += scene.g(MOODS[mood], o=keys)
    return out


def room(doors, size=92, stroke=TEXT, fill=PANEL, gap=30):
    """A square room seen from above, centered on 0,0. doors: sides with an opening, from "LRUD"."""
    h, g = size / 2 - 3, gap / 2
    walls = ""
    for side, turn in (("U", 0), ("R", 90), ("D", 180), ("L", 270)):
        d = f"M{-h} {-h}H{-g}M{g} {-h}H{h}" if side in doors else f"M{-h} {-h}H{h}"
        walls += f'<path d="{d}" transform="rotate({turn})"/>'
    return (f'<rect x="{-h}" y="{-h}" width="{2 * h}" height="{2 * h}" fill="{fill}"/>'
            f'<g stroke="{stroke}" stroke-width="6" stroke-linecap="round" fill="none">{walls}</g>')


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
    """Charges orbiting the player. gained: one time per charge."""
    out = ""
    for i, t in enumerate(gained):
        a = math.radians(120 * i)
        out += scene.g(f'<circle r="{size + 4}" fill="{CYAN}" opacity=".25"/><circle r="{size}" fill="{CYAN}" '
                       'stroke="#fff" stroke-width="2"/>',
                       x=radius * math.cos(a), y=radius * math.sin(a),
                       s=[(t, 0), (t + 0.15, 1.6), (t + 0.35, 1), (spent, 1), (spent + 0.25, 2)],
                       o=[(t, 0), (t + 0.05, 1), (spent, 1), (spent + 0.25, 0)])
    return scene.g(out, r=[(0, 0), (scene.dur, 360 * round(scene.dur / turn))])


def cone_attack(scene, x, y, t, radius, half, flip=1):
    """An area attack in a cone, at second t. flip=-1 aims to the left."""
    art = cone(radius, half, f'fill="{CYAN}" fill-opacity=".45" stroke="{CYAN}" stroke-width="3" stroke-linejoin="round"') + BOLTS
    grow = [(t, 0.15), (t + 0.22, 1, "e")]
    return scene.g(art, x=x, y=y, sx=[(a, v * flip, *e) for a, v, *e in grow], sy=grow,
                   o=[(t - 0.01, 0), (t, 1), (t + 0.9, 1), (t + 1.3, 0)])


# --------------------------------------------------------------------------- output

def publish(slug, scenes, argv=None):
    """Writes assets/images/articles/<slug>/*.svg. With --sheet DIR, also pages of still frames."""
    argv = sys.argv[1:] if argv is None else argv
    out = ROOT / "assets" / "images" / "articles" / slug
    out.mkdir(parents=True, exist_ok=True)
    for make in scenes:
        scene = make()
        svg = scene.render()
        (out / f"{scene.name}.svg").write_text(svg, encoding="utf-8", newline="\n")
        print(f"{scene.name}.svg  {len(svg) / 1024:.0f} KB  {scene.dur} s")
    if "--sheet" in argv:
        sheet(Path(argv[argv.index("--sheet") + 1]), scenes)


def sheet(folder, scenes, frames=12):
    folder.mkdir(parents=True, exist_ok=True)
    for make in scenes:
        cells = []
        for i in range(frames):
            Scene.still_at = (i + 0.5) / frames
            scene = make()
            cells.append(f'<figure>{scene.render(still=True)}<figcaption>{scene.poster:.1f} s</figcaption></figure>')
        Scene.still_at = None
        (folder / f"{scene.name}.html").write_text(
            "<!DOCTYPE html><meta charset='utf-8'><style>body{margin:8px;background:#000;color:#fff;font:14px sans-serif;"
            "display:grid;grid-template-columns:repeat(3,1fr);gap:8px}figure{margin:0}svg{width:100%;height:auto}</style>"
            + "".join(cells), encoding="utf-8")
