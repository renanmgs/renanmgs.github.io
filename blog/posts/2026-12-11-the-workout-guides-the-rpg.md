---
title: The workout guides the RPG, never the other way around
date: 2026-12-11
project: pulse-hero
topics: [Game Design, Economy & Monetization, Systems Design]
summary: In a fitness RPG, what should a real workout be worth in a fight? A small, short, measured edge, and nothing that money can buy instead.
cover: assets/images/projects/pulsehero-2.jpg
cover_alt: Pulse Hero screens showing missions, training and workouts
cover_caption: Missions, training and workouts in Pulse Hero.
decision: A workout the server accepts gives a small, short edge in every mode (+10% for 2 hours), and Premium sells fitness value, never power.
why: Pulse Hero is meant to be a complete fitness app with an RPG layer, not an RPG that rewards workouts. If the game starts distorting how people train, both halves lose.
cost: Less "pay for power" revenue, and a lot of validation on the server, because nothing the phone reports can be trusted.
---

Pulse Hero turns real training into character progression. Steps and workouts become XP, loot and
missions, and the RPG gives people a reason to come back tomorrow.

That loop has an obvious failure mode. The moment the game rewards training *too* well, people start
training for the game: faking workouts, gaming step counters, doing whatever the missions pay for instead
of what their body needs. So the first decision was about direction.

## The direction

> The direction is to turn Pulse Hero into a complete fitness app with an RPG layer, not just an RPG
> that rewards workouts.
> — The fitness design doc

From that came the rule every other system is checked against: **fitness guides the RPG, it is not
distorted by it.**

## What a workout is worth: the Pulse Boost

Every workout the server accepts opens a window called the **Pulse Boost**:

- **+10%** physical damage, magic damage and healing power, for **2 hours**.
- The 2 hours count **from the end of the workout**, never from an end in the future.
- It works in **every mode**, including for an arena defender who trained in the 2 hours before being
  attacked.
- It is a modifier on the hero's body, not a status effect, so **no dispel can remove it**. Your
  training can't be undone by an enemy skill.

:::number By the numbers
Against someone without it, the boost is worth about **55 to 57%** win rate. You notice it, but it
doesn't decide the fight. And the balance measurements run **without it on both sides**, so the
classes are tuned for everyone, and the boost sits on top.
:::

Why so small? It has to be noticeable to someone who trained today, without deciding the fight for
them.

## What I ruled out

The fitness doc keeps an explicit list of things the game will not do:

- **Fake workouts that farm items.**
- **A Premium plan that gives a better build.**
- **Premium unlocking a class.**
- **An RPG mission that pushes bad fitness behaviour.**
- **A ranking where Premium buys a competitive pace.**

Each one is tempting to someone at some point, usually because it would sell. Having the list written
down early means the answer is already there when the idea comes back.

## What Premium sells instead

Premium sells **real fitness value**: planning, analysis, consistency, convenience and progress
tracking. The Premium Coach is a **rules-based engine running on the server**. It reads your history,
plan, muscle groups, recent load and weekly adherence, and suggests what to do next.

I chose **not to use generative AI** for the Coach, for now. A deterministic rules engine keeps the cost
low, behaves the same way every time, can be tested, and keeps the product in my control. "Coach" here
means algorithmic follow-up, not a free chat.

## Trust nothing the phone reports

The other half of the decision is technical. Pulse Hero's backend is **server-authoritative**: battles
are resolved on the server, and rewards are settled there.

But a step count or a workout timer comes from the phone, and nothing the phone reports can be verified.

:::rule Caps take the place of the guard
When a number can't be checked, the cap is the check. The question isn't "is this real?" but "what is
the worst a lie can do?", and the design keeps that answer small.
:::

A few of those caps:

- During a workout, small mid-session rewards are capped at 40 a day, one per 90-second window, never
  two within 60 seconds of each other. **Reaching the cap costs an honest hour on the clock, lying or
  not.** The worst case is about 10% of a level, still a fraction of what the session itself gives.
- Ambient steps count toward profession materials only up to **15,000 steps a day**.
- Distance counts toward the guild only after the plausibility checks, and only up to **15 km a day**.

## What it cost

:::cost
- **Revenue I won't take.** Selling power is the easiest money in mobile games, and it is off the
  table.
- **Server work.** Validation, caps, idempotent settlement and anti-abuse rules sit behind every reward.
- **A smaller reward for the person who just trained.** Ten percent is less exciting than double damage.
  That is the point.
:::

The bet is simple. People will keep a game on their phone that makes them train better. They won't keep
one that makes them train worse, however good the loot is.
