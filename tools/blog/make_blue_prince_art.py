"""Draws the animated illustrations of the Blue Prince post.

    python tools/blog/make_blue_prince_art.py              # writes the SVG files
    python tools/blog/make_blue_prince_art.py --sheet DIR  # also a page of still frames, to review

Writes assets/images/articles/blue-prince/*.svg. The shared look is in art.py.
"""

from art import (AMBER, BG, CYAN, HAMMER, KEY, LINE, MANSION, PANEL, RED, TEXT, TRUNK, TRUNK_OPEN,
                 Scene, guest, label, room, switch, window, publish)

STEP = 96  # distance between the centers of two neighboring rooms


def pop(t, end):
    """Scale and opacity of something that pops in at t and leaves at end."""
    return {"s": [(t, 0.3), (t + 0.15, 1.2), (t + 0.3, 1)], "o": window(t, end, 0.12)}


def burst(scene, x, y, t):
    rays = "".join(f'<path d="M0-30V-44" transform="rotate({a})" stroke="{AMBER}" stroke-width="5" stroke-linecap="round"/>'
                   for a in range(0, 360, 45))
    return scene.g(rays, x=x, y=y, s=[(t, 0.6), (t + 0.5, 1.5)], o=[(t - 0.01, 0), (t, 1), (t + 0.3, 1), (t + 0.6, 0)])


def darts():
    s = Scene("darts-formality", 13, 11.6, "The darts puzzle: a discovery once, a chore after that")
    found, again = 2.6, (5.2, 7.4, 9.6)
    board = (410, 128)
    wedges = "".join(f'<path d="M0 0L-13.3-83A84 84 0 0 1 13.3-83Z" transform="rotate({i * 18})" '
                     f'fill="{"#23232f" if i % 2 else "#3a3a4b"}"/>' for i in range(20))
    marks = "".join(f'<path d="M-9.4-59L-13.3-83A84 84 0 0 1 13.3-83L9.4-59A60 60 0 0 0-9.4-59Z" transform="rotate({a})" '
                    f'fill="{c}"/>' for a, c in ((36, CYAN), (162, AMBER), (270, RED)))
    turns = switch((0, 0), *((t, 72 * (i + 1)) for i, t in enumerate(again)))
    pulse = [(0, 1), (0.6, 0.35), (1.2, 1), (1.8, 0.35), (found, 1)]
    s.add(f'<g transform="translate({board[0]} {board[1]})"><circle r="92" fill="{BG}" stroke="{TEXT}" stroke-width="4"/>{wedges}'
          + s.g(s.g(marks, o=pulse), r=turns)
          + f'<circle r="14" fill="{RED}" stroke="{TEXT}" stroke-width="3"/></g>')
    sums = ((0, found, "? ? ?"), (found, again[0], "7 + 5 − 2"), (again[0], again[1], "9 + 4 − 1"),
            (again[1], again[2], "8 + 6 − 3"), (again[2], 13, "5 + 9 − 4"))
    for a, b, text in sums:
        s.add(s.g(label(board[0], 256, text, 24, 700), o=window(a, b, 0.1)))
    for i, (a, b) in enumerate(((0, again[0]), (again[0], again[1]), (again[1], again[2]), (again[2], 13))):
        s.add(s.g(label(150, 44, ("1st time", "2nd time", "3rd time", "4th time")[i], 22, 700, AMBER), o=window(a, b, 0.1)))
    face = guest(s, (0, "curious"), (found, "happy"), (again[0], "calm"), (again[1], "bored"))
    hop = [(found, 155), (found + 0.18, 130, "e"), (found + 0.4, 155, "e"), (found + 0.58, 138, "e"), (found + 0.8, 155, "e")]
    s.add(s.g(f'<g transform="scale(2.3)">{face}</g>', x=150, y=hop))
    s.add(s.g(label(0, 14, "?", 46, 800, TEXT), x=222, y=100, **pop(0.3, found)))
    s.add(s.g(label(0, 14, "!", 46, 800, AMBER), x=222, y=100, **pop(found, again[0] - 0.2)))
    s.add(burst(s, *board, found))
    for t in (found + 1.2, *(t + 1.0 for t in again)):
        s.add(s.g(f'{KEY}<g transform="translate(6 24)">{KEY}</g>', x=222, y=196,
                  **pop(t, min(t + 1.15, 12.9))))
    s.caption(0, found, "1. What does each marking mean?")
    s.caption(found, again[0], "2. I find the rule: a great discovery")
    s.caption(again[0], again[2], "3. Next time, only the numbers change")
    s.caption(again[2], 13, "4. Same rule, same prize: a formality")
    return s


def mansion_turns():
    s = Scene("mansion-turns", 11, 7.6, "A mansion that rotates a room can close the only way out")
    mark, turn, bump = 2.6, 4.9, 7.0
    y, xs = 165, [108 + STEP * i for i in range(5)]
    at = lambda i, art: f'<g transform="translate({xs[i]} {y})">{art}</g>'
    s.add(at(0, room("R")), at(1, room("LR")))
    s.add(at(3, f'<rect x="-43" y="-43" width="86" height="86" rx="4" fill="none" stroke="{LINE}" stroke-width="4" stroke-dasharray="9 8"/>'))
    s.add(at(4, room("L", stroke=AMBER) + label(0, 14, "?", 40, 800, AMBER)))
    spin = [(turn, 0), (turn + 0.8, 90, "e")]
    shake = [(mark + 0.4, 0), (mark + 0.5, 4), (mark + 0.6, -4), (mark + 0.7, 4), (mark + 0.8, 0)]
    s.add(s.g(s.g(room("LR"), r=spin) + s.g(room("LR", stroke=RED), r=spin, o=[(mark, 0), (mark + 0.2, 1)]), x=[(t, xs[2] + v) for t, v in shake], y=y,
              s=[(turn - 0.2, 1), (turn, 0.72), (turn + 0.8, 0.72), (turn + 1, 1)]))
    arrow = f'<path d="M0 0H150" stroke="{AMBER}" stroke-width="5" stroke-dasharray="4 11" stroke-linecap="round"/><path d="M150-9L166 0 150 9Z" fill="{AMBER}"/>'
    s.add(s.g(arrow, x=xs[1] + 32, y=y, o=window(0.5, turn + 0.2, 0.25)))
    s.add(s.g(MANSION, x=xs[2], y=[(mark - 0.6, -40), (mark, 58, "e"), (turn - 0.25, 58), (turn, 70, "e"), (turn + 0.4, 58, "e")]))
    edge = xs[1] + 20
    walk = [(bump - 0.5, xs[1]), (bump, edge), (bump + 0.25, edge - 14), (bump + 0.9, edge - 14), (bump + 1.2, edge), (bump + 1.45, xs[1])]
    s.add(s.g(guest(s, (0, "happy"), (mark, "curious"), (turn + 0.5, "sad")), x=walk, y=y))
    for t in (bump, bump + 1.2):
        s.add(s.g(f'<path d="M-9-9L9 9M9-9L-9 9" stroke="{RED}" stroke-width="6" stroke-linecap="round"/>', x=xs[1] + 48, y=y, **pop(t, t + 0.9)))
    s.caption(0, 2.5, "1. I still have one way out")
    s.caption(2.5, 4.8, "2. The mansion marks a room")
    s.caption(4.8, 6.9, "3. It rotates, and the way is closed")
    s.caption(6.9, 11, "4. More frustrating than beneficial")
    return s


def stuck_knowing():
    s = Scene("stuck-knowing", 12, 7.0, "Stuck without knowing, and stuck while knowing")
    solved, hit = 3.6, 5.0
    for x in (14, 306):
        s.add(f'<rect x="{x}" y="14" width="280" height="254" rx="12" fill="{PANEL}" stroke="{LINE}" stroke-width="2"/>')
    s.add(label(154, 46, "Point and click", 19, 600), label(446, 46, "Blue Prince", 19, 600))

    # Left: everything is there, the idea is missing
    s.add(s.g(TRUNK, x=232, y=190, s=1.15, o=switch((0, 1), (hit, 0))), s.g(TRUNK_OPEN, x=232, y=190, s=1.15, o=switch((0, 0), (hit, 1))))
    swing = [(0, -60), (hit - 0.35, -60), (hit - 0.12, -100, "e"), (hit, 10), (hit + 0.6, 10), (hit + 1.1, -60, "e")]
    hero = f'<g transform="translate(20 4) scale(.85)">{s.g(HAMMER, r=swing)}</g>'
    s.add(s.g(hero + f'<g transform="scale(1.35)">{guest(s, (0, "curious"), (solved, "happy"))}</g>',
              x=[(solved + 0.4, 80), (hit - 0.3, 138, "e")], y=185))
    s.add(s.g(label(0, 14, "?", 42, 800), x=80, y=112, **pop(0.3, solved)))
    s.add(s.g(label(0, 14, "!", 42, 800, AMBER), x=80, y=112, **pop(solved, solved + 1.1)))
    s.add(burst(s, 232, 182, hit))

    # Right: the idea is there, the trunk never comes
    bubble = (f'<circle cx="-34" cy="44" r="4" fill="{TEXT}"/><circle cx="-24" cy="33" r="6" fill="{TEXT}"/>'
              f'<rect x="-42" y="-30" width="84" height="56" rx="22" fill="{TEXT}"/><g transform="translate(0 1) scale(.85)">{TRUNK}</g>')
    s.add(s.g(f'<g transform="translate(20 4) scale(.85)"><g transform="rotate(-60)">{HAMMER}</g></g>'
              f'<g transform="scale(1.35)">{guest(s, (0, "calm"), (6.6, "bored"), (9.2, "sad"))}</g>', x=362, y=200))
    s.add(s.g(bubble, x=412, y=100, o=[(0.3, 0), (0.5, 1)]))
    bed = '<rect x="-24" y="-15" width="48" height="32" rx="5" fill="#6d6a9c"/><rect x="-20" y="-11" width="14" height="24" rx="4" fill="#e4e4ee"/>'
    plant = '<path d="M-9 6H9L6 22H-6Z" fill="#a86b32"/><path d="M0 6Q-22 2-18-18 0-14 0 6 0-14 18-18 22 2 0 6Z" fill="#5f9a62"/>'
    table = '<circle r="18" fill="#8a5a34" stroke="#1b1210" stroke-width="2.5"/><circle r="6" fill="#e4e4ee"/>'
    flips = (1.6, 3.2, 4.8, 6.4, 8.0, 9.6)
    squeeze = [(0, 1)]
    for t in flips:
        squeeze += [(t - 0.2, 1), (t, 0), (t + 0.2, 1)]
    contents = ""
    for i, art in enumerate((bed, plant, table, bed, "", plant, table)):
        a, b = (0, *flips)[i], (*flips, 12)[i]
        if art:
            contents += s.g(art, o=switch(*(((0, 0), (a, 1)) if i else ((0, 1),)), *(((b, 0),) if i < 6 else ())))
    s.add(s.g(room("L") + contents, x=520, y=190, sx=squeeze))
    for t in flips:
        s.add(s.g(f'<path d="M-8-8L8 8M8-8L-8 8" stroke="{RED}" stroke-width="5" stroke-linecap="round"/>', x=520, y=122, **pop(t - 0.9, t - 0.15)))
    s.caption(0, solved, "Left: I don't know. Right: I know.")
    s.caption(solved, 6.6, "Left: I work it out and move on")
    s.caption(6.6, 12, "Right: the trunk never shows up")
    return s


def rotate_room():
    s = Scene("rotate-room", 13, 9.4, "Rotating a room with three exits two times opens the way up")
    look, one, two, go = 2.8, 5.2, 6.6, 8.6
    cx, cy = 318, 190
    s.add(f'<g transform="translate({cx - STEP} {cy})">{room("R")}</g>')
    s.add(f'<g transform="translate({cx} {cy - STEP})">{room("D", stroke=AMBER)}'
          f'{s.g(label(0, 14, "?", 40, 800, AMBER), o=[(go + 1, 1), (go + 1.3, 0)])}</g>')
    dot = lambda x, y, c: f'<circle cx="{x}" cy="{y}" r="8" fill="{c}" stroke="{BG}" stroke-width="2"/>'
    spin = [(one, 0), (one + 0.9, 90, "e"), (two, 90), (two + 0.9, 180, "e")]
    doors = dot(-34, 0, TEXT) + dot(34, 0, CYAN) + dot(0, 34, AMBER)
    s.add(s.g(s.g(room("LRD") + doors, r=spin), x=cx, y=cy, s=[(one - 0.2, 1), (one, 0.72), (two + 0.9, 0.72), (two + 1.1, 1)]))
    # No way up, at first
    s.add(s.g(f'<path d="M-11-11L11 11M11-11L-11 11" stroke="{RED}" stroke-width="7" stroke-linecap="round"/>', x=cx, y=cy - STEP / 2, **pop(look, one - 0.2)))
    # What each exit became
    for x, y, text, color, a, b in ((cx + 82, cy + 6, "right", CYAN, 0, one), (cx + 36, cy + 68, "down", AMBER, 0, one),
                                    (cx + 88, cy - 40, "now up", AMBER, two + 1, 12.6), (cx - 14, cy + 68, "now left", CYAN, two + 1, 12.6)):
        s.add(s.g(label(x, y, text, 18, 700, color), o=window(a, b, 0.2)))
    for i, t in enumerate((one, two)):
        s.add(s.g(label(0, 9, f"{i + 1}x", 26, 800, AMBER), x=cx + 92, y=cy, **pop(t, t + 1.2)))
    x = [(go, cx - STEP), (go + 0.9, cx, "e")]
    y = [(go + 0.9, cy), (go + 1.8, cy - STEP, "e")]
    s.add(s.g(guest(s, (0, "calm"), (look, "sad"), (one, "curious"), (two + 0.9, "happy")), x=x, y=y))
    s.caption(0, look, "1. Three exits: left, right and down")
    s.caption(look, one, "2. None of them goes up")
    s.caption(one, go - 0.2, "3. I rotate the room 2 times")
    s.caption(go - 0.2, 13, "4. Right is now left, and down is up")
    return s


if __name__ == "__main__":
    publish("blue-prince", (darts, mansion_turns, stuck_knowing, rotate_room))
