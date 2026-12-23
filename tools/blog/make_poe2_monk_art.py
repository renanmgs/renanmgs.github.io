"""Draws the animated illustrations of the Path of Exile 2 Monk post.

    python tools/blog/make_poe2_monk_art.py              # writes the SVG files
    python tools/blog/make_poe2_monk_art.py --sheet DIR  # also a page of still frames, to review

Writes assets/images/articles/poe2-monk/*.svg. The shared look is in art.py.
"""

import math

from art import (AMBER, BG, BOSS, CYAN, DOG, GRUNT, HAMMER, HERO, LINE, PANEL, RED, SHOOTER, STAFF, TEXT,
                 Scene, cone, cone_attack, enemy, label, orbs, switch, value, window, publish)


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

    s.add(cone_attack(s, 545, 140, blast, 185, 40, flip=-1))
    s.add(enemy(s, SHOOTER, 415, 95, dies=blast + 0.2), enemy(s, SHOOTER, 412, 188, dies=blast + 0.2))
    for i, path in enumerate(paths):
        s.add(enemy(s, DOG, [(t, x) for t, x, _ in path], [(t, y) for t, _, y in path], dies=blast + 0.15 + i * 0.04))
    for t, a, b in ((0.5, (415, 95), (235, 150)), (1.6, (412, 188), (245, 190)), (2.5, (415, 95), (330, 238))):
        s.add(s.g('<circle r="6" fill="#b9bcc8" stroke="#1b1210" stroke-width="1.5"/>', x=[(t, a[0]), (t + 0.7, b[0])],
                  y=[(t, a[1]), (t + 0.7, b[1])], o=[(t, 0), (t + 0.02, 1), (t + 0.7, 1), (t + 0.85, 0)]))
    run = [start + (stop - start) * i / 16 for i in range(17)]
    staff = s.g(STAFF, r=[(0, -60), (blast - 0.3, -60), (blast, -200, "e"), (blast + 0.8, -200), (blast + 1.1, -60)])
    s.add(s.g(staff + s.g(HERO, sx=switch((0, -1), (start, 1), (stop + 0.1, -1))),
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
    s.add(s.g(s.g(s.g(STAFF, x=thrust) + s.g(HERO, r=spin), sx=flip), x=mx, y=my))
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
    s.add(cone_attack(s, *home, spend, 235, 36))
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
    s.add(s.g(orbs(s, [t + 0.3 for t in kills], spend) + s.g(STAFF, x=poke, r=swing) + HERO, x=x, y=y))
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
          f'<g transform="scale(1.7)"><g transform="rotate(-60)">{STAFF}</g>{HERO}</g></g>')
    s.caption(0, over, "Same time limit, two ways to show it")
    s.caption(over, 9, "Time is up: the charges are gone")
    return s


def dance_loop():
    s = Scene("dance-loop", 13.5, 5.0, "The proposed basic attack and how it feeds the charges")
    spin1, spin2, thrust, kills, spend, again = 0.9, 2.7, 4.5, (6.3, 6.85, 7.4), 9.2, 11.2
    line = (195, 260, 325)
    home = (375, 170)
    low = [(0, 1), (spin2 + 0.5, 1), (spin2 + 0.6, 0.8), (thrust + 0.1, 0.8), (thrust + 0.2, 0.18)]
    s.add(cone_attack(s, *home, spend, 215, 36))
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
              + s.g(s.g(STAFF, x=poke), r=turn) + s.g(HERO, sx=face), x=x, y=y))
    s.caption(0, 2.4, "1. Spin in: low damage, a lot of movement")
    s.caption(2.4, 4.2, "2. Spin back the other way")
    s.caption(4.2, 6.1, "3. Thrust: the line is left low on life")
    s.caption(6.1, 8.8, "4. Killing Palm takes the line: 3 charges")
    s.caption(8.8, 11.0, "5. Falling Thunder hits the next group")
    s.caption(11.0, 13.5, "6. And back to the dance")
    return s


if __name__ == "__main__":
    publish("poe2-monk", (kiting, offensive_roll, charge_cycle, diegetic_timer, dance_loop))
