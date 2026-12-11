---
title: No fail states is not the same as no challenge
date: 2026-12-11
project: morning-star
topics: [Game Design, Systems Design, Level Design]
summary: How I gave a game for 10-year-olds real obstacles to plan around, without ever letting the player fail.
cover: assets/images/projects/morningstar-demo-poster.jpg
cover_alt: The apprentice on a riverbank path in the Unity build of The Morning Star
cover_caption: The Morning Star in Unity: the riverbank where climbing, swimming and the current meet.
decision: One energy for climbing, sprinting, swimming and strong water. It is spent by the metre, never by the second, and running out costs one stretch of the way, never progress.
why: The mechanics needed obstacles that ask for a plan, inside a hard rule of the design. A 10-year-old must finish every chapter without help, with no fail states and no precision timing.
cost: More rules for me as level designer, more states to animate, and a system that has to forgive the player by design.
---

The Morning Star is a cozy narrative adventure for players aged 10 to 15. One line in the design
document does not bend: **a 10-year-old can finish every chapter without outside help.** That means
no fail states, no timers on the main path and no required precision timing.

It is a good rule. It also has a trap in it. Once the first mechanics were in (walking, climbing,
crossing a creek on a rope line, the slingshot), everything was free. You could climb any wall to the
top, swim any river, and aim at leisure. It was pleasant, and it asked nothing of the player. The tools
were there, but there was no reason to think about them.

## What I asked for

My note when I opened this up was short. The mechanics needed **disruption that asks for a
strategy**: rest points to climb toward, a current you can read and beat, a wind you aim around. Play
should feel more like a challenge, still with no fail state.

The first ideas on the table were the usual small mishaps: a stack of planks that slips out of your
arms, a nail that bends under the hammer. I turned those down. They are random and you cannot plan
around them, so they are only frustration with nothing to learn.

:::rule The test I kept using
A disruption earns its place only if the player can **see it coming and plan around it**. If there is
nothing to read and nothing to decide, it is just a punishment.
:::

## One energy, four uses

The answer was a single energy, shown as an upright bar, spent by four things:

- **Climbing** up or across a face, or along a hand line.
- **Sprinting**, which is 1.6 times the jog and needs free hands.
- **Swimming**, only in water marked as swimmable.
- **Wading strong water** on a creek line.

It refills on the ground in about three seconds, or faster at a **rest spot**: a ledge on a cliff face,
a rock on the creek line, an eddy in the river, a little beach. The game is not about the bar. It is
about where the rests are, and that is a level-design question the player gets to read.

One energy instead of four separate systems keeps the rule easy for a child to learn. Once you know the
bar, you know climbing, swimming and sprinting all at once.

## By the metre, not by the second

This is the detail I care about most. The energy is spent **per metre travelled, never per second**.

On a phone, a child moves with a virtual stick. A thumb held at half tilt climbs at half speed. If the
energy drained by the second, that child would get half as far up the same wall as someone who pushes
the stick to the edge. A design meant for all ages would quietly become a precision task.

Per metre, the slow climber and the fast climber pay the same. Holding still costs nothing. Climbing
down costs nothing. Nobody is punished for being careful.

## Running out costs a stretch, never progress

Running dry is never a failure. It sends you back one stretch of the way, and only one:

1. A climber **slides down to the highest rest below**, or to the foot of the face.
2. A wader is **carried back along the creek line** to the last rest.
3. A swimmer **floats to the next rest with a landing**, downstream, and is set ashore there.
4. A sprinter simply **drops back to the jog**.

After running out you are *winded* until 30% is back: no sprint, no leaving the rest. It is a short,
readable pause, and it is the moment the player looks up at the wall and thinks about the route.

## Rules the levels have to follow

A forgiving system only works if the levels respect it. These rules came out of the design review,
and I build every level against them:

:::number By the numbers
- A full energy pays **4.4 m of climbing**, 28 m of sprinting and 22 m of swimming.
- On any required path, rests are never further apart than **80% of a full energy**, which is 3.5 m of
  climbing. The base energy always makes it, with a margin.
- Every target in a wind area can be hit **in that area's strongest wind**.
:::

For Chapter 1 that means: no wind near the apples the player must knock down, the creek with the
skiff stays out of strong water, and the gully's hand line is shorter than a full energy. Each of these
mechanics is also **shown before it is ever required**, in a moment built to teach it.

## The help that grows

Some players will still run out on the same stretch again and again. So each time the energy runs out
**on the same stretch in a row**, it grows by 25%, up to double. Rest, or get further, and it goes back
to normal. The help arrives without a pop-up and without telling anyone they struggled.

The slingshot's wind follows the same thinking. Wind areas alternate calm and steady wind, but **the
clock stops while the slingshot is raised**, so the wind you aimed in is the wind of your next try. A
miss teaches you something instead of changing under you.

For players who want none of it, there is a setting that turns the energy off entirely.

## What it cost

:::cost
- **Level design got stricter.** Every wall, creek and wind area now carries a rule I have to check.
- **More to animate.** Sliding down, swimming and being winded each need their own animation. Some are
  still placeholders.
- **The numbers are a first pass.** They will move after playtests with 10 to 15-year-olds on real
  phones.
:::

I think the trade is right. The design's pillars ask for **quiet wonder** first, and the tie-breaker
says that when a task needs to be more exciting, you remove pressure instead of adding it. The energy
does not add pressure. It adds a reason to look at the world, read it and pick a route, and it never
takes away what the player has already done.
