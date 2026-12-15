---
title: Class identity: how it's played
date: 2026-12-11
project: pulse-hero
topics: [Combat Design, Systems Design, Balancing]
summary: In the beginning, I thought Pulse Hero's classes would be defined by the verbs they applied. Today the verb is just a tool, and the identity is in the condition each class has to meet to build Pulse.
cover: assets/images/projects/pulsehero-classes-cover.jpg
cover_alt: Class art of the Guardian with a tower shield, the Scout with a bow and the Trickster holding a mask
cover_caption: Three of Pulse Hero's 13 classes: the Guardian, the Scout and the Trickster.
decision: Each class's identity is in the condition it has to meet to build Pulse. The verb is just a tool.
why: With exclusive verbs, either the verbs became way too scarce, or a class lost its identity when another class took its verb. And in a talent tree there's always one build better than the others, and what should be variety becomes just a formality.
cost: I had to give up the talent tree, a format I really like. And all this depth creates another problem: not everyone at the gym wants that much depth.
---

Pulse Hero is an ambitious project that wants to merge fitness with nerdery. In it, you are able to choose one of the 13 classes, and even mix them together to create something with your own identity. As you can imagine, this comes with a lot of challenges, and here in this article I would like to explain what I finally did and how I think that it resolves most of the problems.

## How I thought it should be

In the beginning I had the idea that the classes could be defined by the verbs they applied. It sounds logical: Guardian applies Taunt, Scout applies Mark, Trickster applies Delay, Pyromancer applies Fire, Blademaster applies Bleed!

To help with a vertical progression for the classes, I created a talent system similar to WoW's, with nodes that go down and unlock new nodes, and the depth came from mixing nodes that reached areas belonging to other classes. It was all very clear: a bigger node unlocked the class, and from it came active skill nodes and passive nodes that defined the class's identity, but those nodes had side routes leading to skills from other classes, in this big tangle of nodes.

The goal was to create depth from the freedom to choose your own path through the nodes. Everything started well, but when I was creating the first classes, which I wanted to be nine, the problems started to show up.

## The problems that came with it

### 1. Too complex to balance

The first problem was that the complexity got too big. I had no real way to measure whether each node was balanced enough, which nodes should go where, why this specific node would lead to this one or that one, what logic should guide the layout of these nodes and what impact they could have on the characters.

### 2. Later classes look stronger

The second problem was that the tree started with three classes to unlock, and as you unlocked nodes and moved through the tree, other classes got unlocked. But I wanted each class to be strong on its own, and along a tree the natural thing is to think that a class unlocked later is stronger than the first one.

For example, the Novice unlocked the Battle Medic. The Novice has one healing skill, and the Battle Medic has more healing skills. If you kept the Battle Medic active, you could use the Novice's skill, because you went through it. And if you kept the Novice active, you could use the Battle Medic's medic skills too. So, on paper, one wasn't stronger than the other. But this unconscious idea, that the class you unlocked later is stronger, is very strong, and it would be very hard to get it out of players' heads.

### 3. Anyone could take the Taunt

Another problem was that if the Scout took the Guardian's Taunt, the Guardian didn't have its identity anymore, so to speak. It was a verb that only existed in its tree, but the tree was open to other classes, so any of them could take it.

To fix that, I decided that each class would have a special skill called the Signature, and it would give the class its identity. So I started putting the verbs mainly on each class's Signature. But that didn't solve the problem either, because either I took the verbs out of the normal skills and left them only on the Signature, which made the verbs way too scarce, or I kept the verbs on the normal skills and the Taunt problem came back.

:::lesson
The thing is, I kept fighting with this format for a long time, because I really like it, but at some point I understood that not even Blizzard itself can balance a system like that. And even after they supposedly balance it and ship the product, there's always one build better than the others. And what should become variety becomes just a formality, because everyone will want to play the same way. And if I, as the dev, found that build easily, players will find it too, sometimes even more easily.
:::

## The solution

### Horizontal classes

To solve these problems, I removed the talent tree inspired by World of Warcraft and made all the classes horizontal. You unlock a class as soon as you collect X of a resource I called shards, and you can unlock any class in the game directly. And after this horizontal planning, the nine classes I wanted at the start became 13. Each class has four skills and a Signature.

### The verb is just a tool

Now, about what defines the class identity: I stopped using the verb, because that limits the gameplay a lot. Sometimes I want the Pyromancer to throw Acid at the enemy, or I want the Scout, instead of only applying Mark, to also apply Delay to the enemy it hit with a strong arrow.

So, what did I come up with? The verb is just a tool. The verbs a class uses are stronger in its hands, but it doesn't own them. For example, the Fire the Pyromancer applies is 50% stronger, because it's the Pyromancer. But you, as a Scout, can absolutely have an arrow that applies Fire. It just won't have the same power.

### The Signature and Pulse

It's the Signature that gives the class its power, under a specific condition. It's not a condition like "first do A, then do B, and then you can cast it". No. It's a skill that rewards your play style, if you play the way the class is meant to be played.

:::rule
Strong skills should always be conditional.
:::

To cast the Signature, you need to build up a certain amount of Pulse (in the game's fantasy, pulse is also what you generate in your own body when you work out, as your heart rate goes up). Once you've built that amount, let's say 100, you can cast it. But the question is: how do you build Pulse? It's the energy you earn by meeting the class's condition, and that condition is unique to each class. That's where class identity actually happens.

For example, the Pyromancer gains Pulse when it applies Fire. It can use its own skills that apply Fire, which are two of the four, but there are also skills from other classes that apply Fire. Other classes can take the Pyromancer's skills, but those won't fill their Pulse; they're rewarded under their own conditions.

And that's where the depth of the game comes in. As a Pyromancer, I want the Scout's fire arrow, for example, because it has a purpose. The Scout might want the Fire Shield too, but in that case it's because it has a specific strategy that gives it a reason to use the Fire Shield.

### Up to three classes

Because of that, in Pulse Hero I let each player have up to three classes in the same character roster. One of them is the main active class, and the Signature belongs only to it. The other two give you the option to use their skills. So you end up with 12 skills, plus the Signature, but out of the 12 you pick only 8 to use in your deck during combat.

## Three examples

To show how each class's identity is built in the game, I'll use three examples: the Guardian, the Scout and the Trickster.

![The Guardian, the Scout and the Trickster, each with its line and the condition that charges its Pulse](assets/images/projects/pulsehero-classes-charge.jpg)
*Same game, three charge rules. Each one asks the player a different question every turn.*

**The Guardian** gains Pulse when a shield it cast absorbs damage. So if it has one or two skills that apply shields, it will look for shields from other classes to complete the build. And yes, those borrowed shields do charge its Pulse, because what counts is the shield absorbing damage, whichever class it came from. But it has to cast the shield at the right time.

**The Scout** gains Pulse when an enemy with its Mark takes damage, no matter which ally dealt it. That makes it an important piece of the strategy, because the Mark also amplifies the damage the target takes. So it needs some coordination with the team.

**The Trickster** gains Pulse when it acts before the target it hit that turn. So it always needs to stay ahead of its target, using Delay or Haste, two modifiers that mess with the turn order: Haste pulls a turn forward and Delay pushes it back, and both can be applied either to itself or to the target.

I believe these three are good examples of how the way you build Pulse brings depth to each class's identity.

## Wrapping up

All this depth creates another problem, of course, because not everyone who's at the gym and wants to use the app wants all this depth, but that's a problem for another article.

In the end, I believe Pulse Hero solves the class identity problem with this whole setup: three different classes, one of them being the main active class, 8 chosen skills and a Signature that can only be used if you play the way that defines that class.
