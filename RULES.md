# Deck Dungeon

A single-player dungeon crawl played with one standard 52-card deck. No dice,
no tokens, no pen and paper — every stat in the game is tracked by the cards
themselves. A full run takes about 10–20 minutes.

## The Big Idea

Your HP is a literal pile of cards. Taking damage moves cards off it; healing
moves them back — you can never overheal past where you started, and you
never have to write a number down. The dungeon is four floors deep, each one
ending in a boss, and after every floor you get to choose: push deeper for
more loot, or retreat and bank what you've survived with.

## Setup

1. Shuffle the full 52-card deck.
2. Pull out the **4 Kings**, the **4 Aces**, the **4 Jacks**, and the **4
   Queens** — 16 cards set aside in four separate small piles. Do this
   *before* dealing the Health Pile in step 4, so none of them can vanish
   into it unseen.
3. Shuffle the 4 Kings, the 4 Aces, the 4 Jacks, and the 4 Queens (each pile
   separately), then deal **one King, one Ace, one Jack, and one Queen to
   each floor** — every floor is guaranteed exactly one Boss, one Magic
   Item, one Trap/Event, and one Queen's Gambit, though which specific one
   of each is random.
4. Shuffle the remaining **36 cards** (ranks 2–10, all four suits). Deal the
   top **12 cards face-down** into a pile — this is your **Health Pile**,
   and it *is* your HP (12 to start). You can count it any time to check
   your exact HP; the identities of these cards never matter, only how many
   are left.
5. Deal the remaining **24 cards** into **4 groups of 6**, one per floor.
6. For each floor: shuffle its 6 regular cards together with its assigned
   Ace, Jack, and Queen (9 cards total), then place its assigned King
   face-down on the **bottom** — the King is always the last card of the
   10-card Floor Deck, and the Ace/Jack/Queen land somewhere randomly among
   the first 9.
7. Set out three empty piles next to your Health Pile:
   - **Grave Pile** — HP you've lost (refillable by potions).
   - **Discard Pile** — kept **face-up** so you can search through it. Spent
     weapons, drunk potions, resolved traps, and fled/avoided enemies all go
     here — and several Queens let you dig back through it.
   - **Trophy Pile** — defeated monsters and bosses, kept face-up and
     separate. This *is* your score — see Scoring below.
8. You have no weapon equipped. You're standing at the mouth of Floor 1.

```
[Boss: Floor 1 King]      [Health Pile: 12]   [Grave Pile: —]
[9 cards: 6 regular        [Discard Pile: —]
 + 1 Ace + 1 Jack + 1 Queen]  <- Floor 1
                                                [Trophy Pile: —]
```

## Card Roles (quick reference)

| Suit                | Ranks 2–10               | Jack        | Queen              | Ace                    |
|---------------------|---------------------------|-------------|---------------------|------------------------|
| ♠ Spades            | Monster (value = power)  | Oaken Glade | Restored Valor      | Magic Rope             |
| ♣ Clubs             | Monster (value = power)  | Cave-In     | Chaos               | Weapon Scabbard        |
| ♦ Diamonds          | Weapon (value = power)   | Hidden Cache| Scavenge Weapon      | Spyglass               |
| ♥ Hearts            | Potion (value = healing) | Cursed Spring | Reclaim Potion    | Ring of Protection     |
| Kings (all suits)   | — one dealt to each floor as its Boss, see Boss Fights below |

Card values: number cards = face value (2–10, no Queen — top numbered value
is now 10). Aces are magic items (see Magic Items) and Queens are Queen's
Gambit events (see below); neither is a monster/weapon/potion anymore.
Since one Ace, one Jack, and one Queen are guaranteed per floor, every run
features all 4 magic items, all 4 events, and all 4 Queen's Gambits exactly
once each, just distributed randomly across the 4 floors.

## Your HP (Health Pile / Grave Pile)

- **Take N damage:** move the top N cards from your Health Pile to your Grave
  Pile. If fewer than N remain, move them all — an empty Health Pile means
  you're defeated.
- **Drink a potion worth N:** move up to N cards from your Grave Pile back to
  your Health Pile. If the Grave Pile has fewer than N available, move
  however many there are. This is why you can never heal past your starting
  12 HP — there's nowhere for the extra cards to come from.
- Potions are drunk the instant you draw them. No stockpiling.
- Drinking a potion also **sharpens** any dull weapon(s) you're carrying —
  see Weapons below.

## Weapons

- Draw a Diamond: you may **equip** it now (your old weapon, if any, goes to
  the Discard Pile) or leave it unused and discard it.
- Normally only one weapon at a time (see Weapon Scabbard for a second slot).
- **Sharp vs. dull, not a tracked number:** a fresh weapon starts sharp. After
  it's used in any encounter (win or lose), rotate it sideways — it's now
  **dull**. A dull weapon still works, but it only inflicts **half its power,
  rounded up** (e.g., a dull 7-power weapon reduces incoming damage as if it
  were power 4). Nothing to remember beyond "is it turned sideways or not."
- **Sharpening:** a dull weapon turns sharp again any turn you drink a
  potion, or when an event lets you (Oaken Glade — see Traps & Events).

## Fighting Monsters

Draw a black card (Spades/Clubs) of value V — pick one:
- **Bare-handed:** take V damage.
- **With your weapon** (effective power P — its full value if sharp, half
  rounded up if dull): take `max(0, V − P)` damage. Either way, using the
  weapon turns it dull afterward if it wasn't already.
- **Flee the enemy:** instead of fighting, take a flat **2 unavoidable
  damage** and send the card straight to the Discard Pile, unfought. Your
  weapon doesn't dull from this, and you earn no Trophy Pile point — but 2
  damage is a lot cheaper than a fight you can't win.
- **Avoid it for free** by spending a **Magic Rope**, if you have one (see
  Magic Items) — no damage at all, but the Rope is used up.

If you fought (didn't flee/avoid) and won, the monster goes to the **Trophy
Pile** instead of the Discard Pile — worth 1 point there (see Scoring).

*("Flee the enemy" is a single-card escape, distinct from "Flee the Floor"
below, which abandons the rest of the current floor entirely.)*

## Traps & Events (Jacks)

| Card | Name           | Effect |
|------|----------------|--------|
| J♠   | Oaken Glade    | Heal 1 HP, and sharpen a dull weapon if you have one. |
| J♣   | Cave-In        | Your equipped weapon (if any) is destroyed. |
| J♦   | Hidden Cache   | Look at the next 3 cards of this floor. Take any that are **potions or weapons** and use/equip them immediately, as if just drawn. Leave everything else (monsters, traps, the boss) face-down in its original order to be drawn normally later. |
| J♥   | Cursed Spring  | Heal 4 HP, then immediately take 2 unavoidable damage. |

## Magic Items (Aces)

Aces are no longer monsters, weapons, or potions — each one is a unique,
permanent-until-used magic item, one per suit:

| Card | Item | Effect |
|------|------|--------|
| A♠   | **Magic Rope** | A one-time escape: avoid any single enemy (monster or boss) completely, no damage at all, no retaliation if it's a boss. The Rope is consumed after use. |
| A♣   | **Weapon Scabbard** | You can now carry a **second weapon**. Before any fight, you effectively use whichever of your two weapons is more effective right now. Whenever a weapon of yours would be sharpened, **both** are sharpened together. |
| A♥   | **Ring of Protection** | Permanently reduce **all** damage you take by 1 (minimum 0) — monsters, traps, boss retaliation, even the cost of fleeing. |
| A♦   | **Spyglass** | From now on, after you resolve any drawn card, the next card in the floor deck is immediately flipped face-up so you can see it coming. |

## Queen's Gambit (Queens)

Queens are neither monsters, weapons, nor potions — each one lets you dig
through the **Discard Pile** and put something you already used back into
play, one flavor per suit:

| Card | Name | Effect |
|------|------|--------|
| Q♦ | **Scavenge Weapon** | You may take any weapon card from the Discard Pile and equip it — but it comes back **already dulled**, not sharp. |
| Q♥ | **Reclaim Potion** | You may take any potion card from the Discard Pile and drink it now, healing as normal (capped by the Grave Pile) and sharpening your weapon(s). If there's no potion in the Discard Pile, this does nothing — there's no consolation sharpen. |
| Q♠ | **Restored Valor** | You may take a monster card you previously **fled** or **avoided** back out of the Discard Pile and fight it again, right now, for its Trophy Pile point. |
| Q♣ | **Chaos** | You may reshuffle the **entire** Discard Pile into what's left of the current Floor Deck (the floor's King stays face-down on the bottom, unaffected). If you do, you are healed to full HP and every weapon you carry is sharpened. |

None of these require tracking anything new — the Discard Pile is a real,
face-up pile of cards sitting on the table; a Queen just means look through
it. All four are optional: if the pile has nothing of the right kind (or,
for Chaos, nothing to gain), simply discard the Queen and move on.

Chaos is the wildest of the four: because the Discard Pile accumulates for
the *entire run*, not just the current floor, a late-game Chaos can dump
weapons, potions, fled monsters, and resolved events from floors you've
already cleared back into your current floor — including a previously
avoided King, which would trigger a second full boss fight this floor if
you're unlucky (or lucky, if you're ready for it).

## The Floor Loop: Delve or Retreat

At the start of **each floor**, before drawing anything:
- **Delve** — draw and resolve this floor's cards one at a time, all the way
  down to its King, or
- **Retreat** — stop here. Your run ends and you bank your current score
  (see below).

While delving, after resolving each card (except mid-Hidden-Cache peeks) you
may instead **Flee the Floor** — stop drawing immediately. This forfeits the
rest of that floor (including its boss) and ends your run. You can't change
your mind and go back down.

Empty the Floor Deck (meaning you got past its King, fought or fled) and you
move on to the next floor, choosing Delve or Retreat again.

## Boss Fights (Kings)

A King's power is **5 + its floor number**: 6 on Floor 1, 7 on Floor 2, 8 on
Floor 3, 9 on Floor 4 — bosses get tougher the deeper you go, regardless of
which King you happen to draw. When you draw one, choose:
- **Fight it:** resolve one round of combat normally (bare-handed or
  weapon, same math as any monster — and it dulls your weapon the same
  way), then — whatever happened — the King lands one **unavoidable 6
  damage retaliatory strike**, bypassing your weapon, before it falls. If
  you're still standing after both hits, it goes to the Trophy Pile worth
  **5 points**.
- **Avoid it with a Magic Rope**, if you have one: the only way to skip a
  boss unfought. No damage, no retaliatory strike, but the Rope is consumed.
  You get no points for it, but you do clear the floor (the King was the
  last card in the Floor Deck) and move on. **You cannot flee a boss the
  ordinary way** — without a Rope in hand, you must fight it, whatever the
  cost.

## Ending the Run

- **Health Pile hits 0:** you're defeated. Note which floor you died on.
- **You retreat or flee the floor voluntarily:** your run is "banked" at
  wherever you stopped.
- **You defeat the Floor 4 King:** full victory — the Dungeon is Cleared.

## Scoring

Your score comes from the **Trophy Pile**, not from how many floors you
finished — every monster and boss you defeat banks points immediately, so a
run that dies partway through Floor 3 still scores for everything killed
along the way. Nothing you've already earned is retroactively lost by dying
later.

**Score** = `(Trophy Pile points: 1 per monster + 5 per boss) + (HP
remaining, if you survived) + (equipped weapon value(s), if you survived)`.

If you were defeated, the HP-remaining and weapon-value bonuses both count
as 0 — only a retreat, a fled floor, or full victory lets those bonuses
count, since you have to survive with the loot to claim it. Trophy Pile
points always count, win or lose.

Play again and try to beat your best score.

## Worked Example Turn

You're partway through **Floor 4** (King power = 5 + 4 = 9), having already
banked 18 Trophy Pile points from Floors 1–3. HP is at 7, you're carrying a
dull 6♦ weapon (effective power 3 while dull), and you have no Magic Rope in
hand.

1. Draw **8♥** (potion, heals up to 8). Drink it: the Grave Pile only has 2
   cards available to restore, so you only heal 2 (HP: 7 → 9) — but your
   dull 6♦ turns sharp again (effective power 6 while sharp).
2. Draw **7♣** (monster, value 7). Fight with your now-sharp 6♦: take
   `7 − 6 = 1` damage (HP: 9 → 8), the weapon goes dull again, and the
   monster joins the Trophy Pile (19 points now).
3. Draw **K♦** (this floor's boss, power 9). Your only weapon is dull
   (effective 3): fighting would cost `9 − 3 = 6`, plus the unavoidable 6
   retaliation = 12 total — more than your 8 HP. Normally you'd want out,
   but you have no Magic Rope, and a boss can't be fled the ordinary way —
   you're forced to fight regardless. Take 6 damage (HP: 8 → 2), then the
   retaliation strike lands for 6 — but only 2 HP remain, so all 2 are lost
   and **you are defeated**.

Since you were defeated, your final score is just the 19 Trophy Pile points
you'd already banked — the HP-remaining and weapon-value bonuses both drop
to 0 for a death, since you have to survive with the loot to claim it. Had
you drawn a Magic Rope somewhere earlier in the run, spending it here
instead would have avoided the King entirely (no damage, no retaliation) and
let you walk away with those 19 points plus whatever HP and weapon value
you still had.

*(Boss power scaling with floor depth means Floor 4's King (9) hits far
harder than Floor 1's (6) — the "no fleeing a boss" rule bites hardest right
when you're deepest into a run and have the most to lose.)*
