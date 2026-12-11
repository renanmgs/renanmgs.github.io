---
title: Class identity is the charge loop, not the verb
date: 2026-12-11
project: pulse-hero
topics: [Combat Design, Systems Design, Balancing]
summary: What makes 13 classes feel different in a turn-based RPG? Not who owns the dispel. How each class charges its signature move.
cover: assets/images/projects/pulsehero-classes-cover.jpg
cover_alt: Class art of the Guardian with a tower shield, the Scout with a bow and the Trickster holding a mask
cover_caption: Three of Pulse Hero's 13 classes: the Guardian, the Scout and the Trickster.
decision: A class is defined by how it charges its Signature (its Pulse trigger), not by owning exclusive verbs like dispel, taunt or interrupt. Verbs can appear on any class's skill ladder.
why: Exclusive verbs are scarcity, not identity, and protecting them kept forcing fixes that narrowed builds.
cost: Borrowed verbs change the balance of every class that can take them, so rock-paper-scissors has to be measured, not assumed.
---

Pulse Hero is a fitness RPG: real steps and workouts become XP, loot and progression, and fights are
turn-based. It has **13 playable classes**, and the hardest design question in a roster that size is an
old one. What actually makes a class feel like itself?

This decision came out of a bug hunt, so I'll start there.

## The Scout one-shot

In August 2026 the Scout was killing opponents in a single hit. The investigation turned into a burst
rework of the whole roster, and on the way I wrote down the design rules it forced me to make explicit.

The obvious suspect was the critical hit on Dexterity. I cut that bonus in half, and it took 11 points
off a hit that was removing **110% of the opponent's health bar**. Barely a dent. The real cause was the
**base hit**, worth about 35 points of the bar. The critical only doubled something that was already too
big.

:::lesson Measure before you blame
The plausible cause and the real cause were different. I keep the hypotheses that measurement proved
wrong in the design docs, because plausible ideas come back, and knowing what is *not* the cause is worth
as much as knowing what is.
:::

## The rule

While going through the classes one by one, I noticed I kept protecting the wrong thing. "Only the
Trickster delays." "Only one class can dispel." I was treating owning a verb as the class's identity.
It isn't. It's scarcity.

> What really decides a class's identity is the gameplay loop for charging the Signature: those
> conditions. The ladders with verbs only give build options and answers to certain situations, at the
> cost of not gaining Pulse.
> — My note on the class rules, 4 August 2026

Every class builds up **Pulse** to fire its Signature, and each one builds it under a different
condition. That condition is the identity:

- **The Guardian charges when its shield absorbs a hit.** It has to be armed before the blow lands: a
  shield nobody hits is a turn thrown away.
- **The Scout charges when its Marked target takes damage**, from any source, and more when an ally
  deals it. It chooses the prey, and the team brings it down.
- **The Trickster charges by acting before its target** in the round. Its kit pushes enemies down the
  initiative track to keep that true.

![The Guardian, the Scout and the Trickster, each with its line and the condition that charges its Pulse](assets/images/projects/pulsehero-classes-charge.jpg)
*Same game, three charge rules. Each one asks the player a different question every turn.*

The triggers have been sharpened since that note. The Guardian, for example, first charged by simply
taking hits; now only the damage its shield stops counts. The identity held. The rule got more precise.

Two classes with the same verbs but different charge rules play completely differently. Two classes with
different verbs but the same charge rule feel like reskins.

## What the rule allows

Once identity lives in the charge loop, verbs are free to move:

- **Verbs can go on any class's ladder.** Dispel, cleanse, interrupt and taunt can sit on the skill
  ladders of other classes, to close the rock-paper-scissors between matchups.
- **The price is built in.** A turn spent on a borrowed verb is a turn not spent charging your own
  Pulse. That is a tactical choice, not a free bonus.
- **The one thing never copied is the charge condition.**

I also set a target for how much borrowing should help: a class mixing in other classes' cards should
win **3 to 8 points** more than its own deck alone. Your own deck has to be viable on its own, and mixing
well pays a little.

## Two rules that came with it

:::rule No hidden rules per mode
Nothing works only in PvP or only in PvE. Monsters are the same data as heroes, just buffed. If a fix
needs an exception for one mode, the fix is wrong.
:::

The second came from the burst rework itself. The quick fix for a stat that grows too strong is a cap. I
don't like caps:

> I don't like giving attribute caps. It limits the build too much.
> — Me, during the rework

Games I looked at, like Ragnarok (×1.4), World of Warcraft (×2) and Octopath Traveler (about ×1.5),
don't cap critical damage. They **never let it grow** past a fixed multiplier in the first place. So
caps became the last resort. If a stat is too strong, I would rather take it off the attribute than put
a ceiling on it.

The burst rule that did ship is a design rule, not a cap. **No instant action takes a full health bar.**
A telegraphed attack, one the opponent sees coming over two turns and can interrupt, is allowed to hit
harder, because the warning and the lost turn are its price.

## What it cost

Moving verbs around has a side effect I learned the hard way. A card's weapon damage reads the weapon
of **whoever casts it**. A card I had authored big, to make up for its owner's small weapon, exploded in
a borrowed hand: one Guardian card reached **301% of the bar** when the Novice used it. So the weight
moved to the part of the card that scales with the owner's own attribute.

:::cost
- **Every card change ripples.** A tweak to one class's card affects everyone who can borrow it.
- **Some cards needs to be locked.** Powerful cards, which should be restricted to a small group of characters, must include conditions for their use (such as, for example, requiring a specific type of weapon).
- **Balance has to be measured.** I run thousands of simulated legal-build duels across fixed seeds,
  with a target band of **47 to 53%** win rate per class, and the noise of the measurement is the line
  where a class gets no change.
:::

Identity in the charge loop is what let 13 classes share tools without becoming the same class. The
verbs give players options. The loop gives each class a personality.
