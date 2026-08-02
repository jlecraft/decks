"""
Deck Dungeon — automated playthrough.

Simulates one full run of the single-deck solitaire dungeon crawler
described in RULES.md, played by an aggressive auto-player that always
delves deeper and never retreats or flees a floor. It fights every monster
unless doing so would be fatal, fleeing for a flat cost instead (Magic Ropes
are reserved for bosses, since only bosses lack a flee option — a Rope is
only spent on a monster if even fleeing would be fatal). Bosses cannot be
fled the ordinary way; without a Rope in hand, a lethal boss fight is forced
regardless of the odds. With a Spyglass, the player also looks one card
ahead: if fighting the current monster would dull the weapon needed to
survive the next known fight, and staying sharp would make that next fight
survivable, it avoids the current one instead.

The Discard Pile is tracked as a real list of cards (not just a narrative
concept), since the four Queens ("Queen's Gambit" events) search it:
Scavenge Weapon (Q♦), Reclaim Potion (Q♥), Restored Valor (Q♠), and Chaos
(Q♣) — see RULES.md for full descriptions.

Prints a line-by-line account of the run: HP, weapons (sharp/dull), magic
items, each card drawn, and its resolution.
"""

import math
import random
import sys

RANKS = ['2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K', 'A']
SUITS = ['♠', '♣', '♦', '♥']  # spades, clubs, diamonds, hearts

START_HP = 12
BOSS_POWER_BASE = 5  # boss power = BOSS_POWER_BASE + floor number (1-4)
BOSS_RETALIATION = 6
FLEE_COST = 2


def value_of(rank):
    return int(rank)  # only ever called for numeric ranks 2-10


def label_of(card):
    rank, suit = card
    return f"{rank}{suit}"


def get_card_kind(card):
    rank, suit = card
    if rank == 'K':
        return 'boss'
    if rank == 'J':
        return 'trap'
    if rank == 'Q':
        return 'queen_event'
    if rank == 'A':
        return 'magic_item'
    if suit in ('♠', '♣'):
        return 'monster'
    if suit == '♦':
        return 'weapon'
    return 'potion'  # hearts


class GameState:
    def __init__(self):
        self.health = START_HP
        self.grave = 0
        self.weapons = []             # list of {'value','label','dull','card'}
        self.discard = []             # list of (rank, suit) tuples — the real Discard Pile
        self.has_scabbard = False
        self.has_ring = False
        self.has_spyglass = False
        self.magic_ropes = 0
        self.alive = True
        self.floors_cleared = 0
        self.points = 0                # Trophy Pile: 1/monster, 5/boss


def max_weapon_slots(state):
    return 2 if state.has_scabbard else 1


def effective_value(weapon):
    return weapon['value'] if not weapon['dull'] else math.ceil(weapon['value'] / 2)


def best_weapon_index(state):
    if not state.weapons:
        return None
    return max(range(len(state.weapons)), key=lambda i: effective_value(state.weapons[i]))


def sharpen_all(state):
    changed = False
    for w in state.weapons:
        if w['dull']:
            w['dull'] = False
            changed = True
    return changed


def ring_adjusted(state, amount):
    """What apply_damage will actually subtract, accounting for the Ring."""
    return max(0, amount - 1) if state.has_ring else amount


def best_effective_hypothetical(weapons, force_dull_index):
    """Best effective weapon value if the weapon at force_dull_index were dull
    (regardless of its real state) — used to project post-fight weapon wear."""
    if not weapons:
        return 0
    best = 0
    for i, w in enumerate(weapons):
        if i == force_dull_index or w['dull']:
            val = math.ceil(w['value'] / 2)
        else:
            val = w['value']
        best = max(best, val)
    return best


def project_encounter_cost(state, card, floor_num, force_dull_index):
    """Total damage a future monster/boss card would cost, given a
    hypothetical weapon state (force_dull_index simulates 'already used')."""
    kind = get_card_kind(card)
    value = BOSS_POWER_BASE + floor_num if kind == 'boss' else value_of(card[0])
    best_eff = best_effective_hypothetical(state.weapons, force_dull_index)
    dmg = max(0, value - best_eff)
    if kind == 'boss':
        return ring_adjusted(state, dmg) + ring_adjusted(state, BOSS_RETALIATION)
    return ring_adjusted(state, dmg)


def print_status(state):
    if state.weapons:
        weapon_desc = ", ".join(f"{w['label']}({'dull' if w['dull'] else 'sharp'})" for w in state.weapons)
    else:
        weapon_desc = "none"

    extras = []
    if state.has_ring:
        extras.append("Ring")
    if state.has_scabbard:
        extras.append("Scabbard")
    if state.has_spyglass:
        extras.append("Spyglass")
    if state.magic_ropes:
        extras.append(f"Rope x{state.magic_ropes}")
    extra_desc = f"  |  Items: {', '.join(extras)}" if extras else ""

    print(f"    HP: {state.health}/{START_HP}  |  Weapon: {weapon_desc}{extra_desc}")


def apply_damage(state, amount):
    original = amount
    if state.has_ring:
        amount = max(0, amount - 1)
    if amount != original:
        print(f"    (Ring of Protection reduces damage from {original} to {amount})")
    actual = min(amount, state.health)
    state.health -= actual
    state.grave += actual
    if state.health <= 0:
        state.alive = False
    print_status(state)


def heal(state, amount):
    actual = min(amount, state.grave)
    state.grave -= actual
    state.health += actual
    return actual


def _apply_weapon_pickup(state, value, label, card, force_dull=False):
    slots = max_weapon_slots(state)
    new_weapon = {'value': value, 'label': label, 'dull': force_dull, 'card': card}
    if len(state.weapons) < slots:
        state.weapons.append(new_weapon)
        return ('added', None)
    weakest_idx = min(range(len(state.weapons)), key=lambda i: state.weapons[i]['value'])
    weakest = state.weapons[weakest_idx]
    if value > weakest['value']:
        old_card = weakest['card']
        state.weapons[weakest_idx] = new_weapon
        return ('replaced', old_card)
    return ('discarded', None)


def equip_weapon(state, value, label, card):
    print(f"Draw: {label} (Weapon, power {value})")
    action, old_card = _apply_weapon_pickup(state, value, label, card)
    if action == 'added':
        print(f"  Equip {label} (slot {len(state.weapons)}/{max_weapon_slots(state)})")
    elif action == 'replaced':
        print(f"  Equip {label} (replaces {label_of(old_card)})")
        state.discard.append(old_card)
    else:
        print(f"  Keep current weapon(s) (discard {label} unused)")
        state.discard.append(card)
    print_status(state)


def equip_weapon_from_cache(state, value, label, card):
    action, old_card = _apply_weapon_pickup(state, value, label, card)
    if action == 'added':
        print(f"    Take {label} from the cache (slot {len(state.weapons)}/{max_weapon_slots(state)})")
    elif action == 'replaced':
        print(f"    Take {label} from the cache (replaces {label_of(old_card)})")
        state.discard.append(old_card)
    else:
        print(f"    Leave {label} in the cache (current weapon(s) already as good or better)")
        state.discard.append(card)
    print_status(state)


def drink_potion(state, value, label, card):
    print(f"Draw: {label} (Potion, heals up to {value})")
    actual = heal(state, value)
    if actual == value:
        print(f"  Drink it -> heal {actual} HP")
    else:
        print(f"  Drink it -> heal {actual} HP (capped, grave pile only had {actual} to restore)")
    if sharpen_all(state):
        print("  Weapon(s) sharpened by drinking a potion")
    state.discard.append(card)
    print_status(state)


def drink_potion_from_cache(state, value, label, card):
    actual = heal(state, value)
    if actual == value:
        print(f"    Take {label} from the cache -> heal {actual} HP")
    else:
        print(f"    Take {label} from the cache -> heal {actual} HP (capped, grave pile only had {actual} to restore)")
    if sharpen_all(state):
        print("    Weapon(s) sharpened by drinking a potion")
    state.discard.append(card)
    print_status(state)


def resolve_monster_core(state, value, label, card, queue, floor_num):
    widx = best_weapon_index(state)
    dmg = max(0, value - effective_value(state.weapons[widx])) if widx is not None else value
    real_dmg = ring_adjusted(state, dmg)
    flee_dmg = ring_adjusted(state, FLEE_COST)

    if real_dmg >= state.health:
        # Monsters can always be fled for a flat cost, so the Rope is reserved
        # for bosses (which have no such alternative) — unless fleeing itself
        # would be fatal, in which case the Rope is the only safe option left.
        if flee_dmg >= state.health and state.magic_ropes > 0:
            state.magic_ropes -= 1
            state.discard.append(('A', '♠'))
            state.discard.append(card)
            print(f"  Fighting would cost {real_dmg} damage and even fleeing ({flee_dmg}) would be fatal "
                  f"(only {state.health} HP left) -> use Magic Rope to avoid it for free! "
                  f"(ropes left: {state.magic_ropes})")
            print_status(state)
        else:
            print(f"  Fighting would cost {real_dmg} damage (only {state.health} HP left) -> flee instead")
            apply_damage(state, FLEE_COST)
            state.discard.append(card)
            if state.alive:
                print("  Fled - no point earned, enemy discarded")
        return

    # Spyglass lookahead: if fighting now would dull the weapon we'd need to
    # survive the very next card, and staying sharp (by avoiding this fight)
    # would make that next fight survivable, avoid this one instead.
    if state.has_spyglass and queue and widx is not None:
        next_card = queue[0]
        if get_card_kind(next_card) in ('monster', 'boss'):
            hp_after_fighting = state.health - real_dmg
            cost_if_dulled = project_encounter_cost(state, next_card, floor_num, widx)
            cost_if_preserved = project_encounter_cost(state, next_card, floor_num, None)
            hp_after_fleeing = state.health - flee_dmg
            if (cost_if_dulled >= hp_after_fighting
                    and cost_if_preserved < hp_after_fleeing
                    and state.magic_ropes == 0):
                print(f"  Spyglass shows {label_of(next_card)} coming up next — fighting this one would "
                      f"dull my weapon and leave that fight unwinnable -> flee this one to stay sharp")
                apply_damage(state, FLEE_COST)
                state.discard.append(card)
                if state.alive:
                    print("  Fled - no point earned, enemy discarded (keeping the weapon's edge for what's ahead)")
                return

    if widx is not None:
        w = state.weapons[widx]
        print(f"  Fight with {w['label']} ({'dull' if w['dull'] else 'sharp'}, "
              f"effective {effective_value(w)}) -> take {dmg} damage")
        w['dull'] = True
    else:
        print(f"  Fight bare-handed (no weapon) -> take {dmg} damage")

    apply_damage(state, dmg)

    if state.alive:
        state.points += 1
        print(f"  Defeated! +1 point (Trophy Pile: {state.points})")


def resolve_monster(state, value, label, card, queue, floor_num):
    print(f"Draw: {label} (Monster, power {value})")
    resolve_monster_core(state, value, label, card, queue, floor_num)


def resolve_boss(state, label, card, floor_num):
    value = BOSS_POWER_BASE + floor_num
    print(f"Draw: {label} (BOSS! power {value})")

    widx = best_weapon_index(state)
    dmg = max(0, value - effective_value(state.weapons[widx])) if widx is not None else value
    total_if_fought = ring_adjusted(state, dmg) + ring_adjusted(state, BOSS_RETALIATION)

    if total_if_fought >= state.health and state.magic_ropes > 0:
        state.magic_ropes -= 1
        state.discard.append(('A', '♠'))
        state.discard.append(card)
        print(f"  Fighting would cost {total_if_fought} damage total, only {state.health} HP left "
              f"-> use Magic Rope to avoid it for free! (ropes left: {state.magic_ropes})")
        print_status(state)
        return

    if total_if_fought >= state.health:
        print(f"  Fighting would cost {total_if_fought} damage total, only {state.health} HP left, "
              f"but bosses can't be fled without a Magic Rope -> forced to fight anyway")

    if widx is not None:
        w = state.weapons[widx]
        print(f"  Fight with {w['label']} ({'dull' if w['dull'] else 'sharp'}, "
              f"effective {effective_value(w)}) -> take {dmg} damage")
        w['dull'] = True
    else:
        print(f"  Fight bare-handed -> take {dmg} damage")

    apply_damage(state, dmg)
    if not state.alive:
        return

    print(f"  {label} lands an unavoidable retaliatory strike -> take {BOSS_RETALIATION} damage")
    apply_damage(state, BOSS_RETALIATION)

    if state.alive:
        state.points += 5
        print(f"  Boss defeated! +5 points (Trophy Pile: {state.points})")


def resolve_hidden_cache(state, queue):
    print("  Hidden Cache! Peeking the next cards for potions or weapons...")
    peeked = []
    for _ in range(3):
        if not queue:
            break
        peeked.append(queue.pop(0))

    if not peeked:
        print("    (floor deck is empty, nothing to find)")
        return

    print(f"    Revealed: {', '.join(label_of(c) for c in peeked)}")
    keep = []
    for card in peeked:
        rank, suit = card
        kind = get_card_kind(card)
        label = label_of(card)
        if kind == 'weapon':
            equip_weapon_from_cache(state, value_of(rank), label, card)
        elif kind == 'potion':
            drink_potion_from_cache(state, value_of(rank), label, card)
        else:
            keep.append(card)

    if keep:
        print(f"    Leaving behind: {', '.join(label_of(c) for c in keep)} (still ahead in the floor deck)")
    queue[:0] = keep


def resolve_trap(state, suit, label, card, queue):
    print(f"Draw: {label} (Trap/Event)")
    if suit == '♠':  # Oaken Glade
        print("  Oaken Glade! Heal 1 HP, and sharpen a dull weapon")
        actual = heal(state, 1)
        print(f"    Heal {actual} HP")
        if sharpen_all(state):
            print("    Weapon(s) sharpened")
        print_status(state)
    elif suit == '♣':  # Cave-In
        idx = best_weapon_index(state)
        if idx is not None:
            destroyed = state.weapons.pop(idx)
            print(f"  Cave-In! Your weapon ({destroyed['label']}) is destroyed")
            state.discard.append(destroyed['card'])
        else:
            print("  Cave-In! (no weapon equipped, nothing to destroy)")
        print_status(state)
    elif suit == '♦':  # Hidden Cache
        resolve_hidden_cache(state, queue)
    elif suit == '♥':  # Cursed Spring
        print("  Cursed Spring! Heal 4, then take 2 unavoidable damage")
        actual = heal(state, 4)
        print(f"    Heal {actual} HP")
        if state.alive:
            apply_damage(state, 2)
    state.discard.append(card)


def resolve_magic_item(state, suit, label):
    print(f"Draw: {label} (Magic Item)")
    if suit == '♠':  # Magic Rope
        state.magic_ropes += 1
        print(f"  Magic Rope acquired! (charges: {state.magic_ropes}) - avoid one enemy free later")
    elif suit == '♣':  # Weapon Scabbard
        state.has_scabbard = True
        print("  Weapon Scabbard acquired! You can now carry a second weapon")
    elif suit == '♥':  # Ring of Protection
        state.has_ring = True
        print("  Ring of Protection acquired! All damage taken is reduced by 1")
    elif suit == '♦':  # Spyglass
        state.has_spyglass = True
        print("  Spyglass acquired! The next card in the floor deck will be revealed ahead of time")
    print_status(state)


def _resolve_scavenge_weapon(state):
    print("  Scavenge Weapon! Searching the Discard Pile for a weapon...")
    candidates = [c for c in state.discard if get_card_kind(c) == 'weapon']
    if not candidates:
        print("    No weapon in the Discard Pile to scavenge")
        return
    best = max(candidates, key=lambda c: value_of(c[0]))
    value = value_of(best[0])
    label = label_of(best)
    slots = max_weapon_slots(state)
    worth_it = len(state.weapons) < slots or value > min(w['value'] for w in state.weapons)
    if not worth_it:
        print(f"    Found {label}, but current weapon(s) are already as good or better -> declined")
        return
    state.discard.remove(best)
    action, old_card = _apply_weapon_pickup(state, value, label, best, force_dull=True)
    if action == 'added':
        print(f"    Scavenge {label} from the Discard Pile, equip DULLED (slot {len(state.weapons)}/{slots})")
    else:
        print(f"    Scavenge {label} from the Discard Pile, equip DULLED (replaces {label_of(old_card)})")
        state.discard.append(old_card)
    print_status(state)


def _resolve_reclaim_potion(state):
    print("  Reclaim Potion! Searching the Discard Pile for a potion...")
    candidates = [c for c in state.discard if get_card_kind(c) == 'potion']
    if not candidates:
        print("    No potion in the Discard Pile -> nothing to drink, weapons cannot be sharpened this way")
        return
    best = max(candidates, key=lambda c: value_of(c[0]))
    state.discard.remove(best)
    value = value_of(best[0])
    label = label_of(best)
    actual = heal(state, value)
    if actual == value:
        print(f"    Reclaim {label} from the Discard Pile -> heal {actual} HP")
    else:
        print(f"    Reclaim {label} from the Discard Pile -> heal {actual} HP "
              f"(capped, grave pile only had {actual} to restore)")
    if sharpen_all(state):
        print("    Weapon(s) sharpened by drinking a potion")
    state.discard.append(best)
    print_status(state)


def _resolve_restored_valor(state, queue, floor_num):
    print("  Restored Valor! Searching the Discard Pile for a fled monster...")
    candidates = [c for c in state.discard if get_card_kind(c) == 'monster']
    if not candidates:
        print("    No fled monster in the Discard Pile to reclaim")
        return
    safest = min(candidates, key=lambda c: value_of(c[0]))
    value = value_of(safest[0])
    widx = best_weapon_index(state)
    dmg = max(0, value - effective_value(state.weapons[widx])) if widx is not None else value
    real_dmg = ring_adjusted(state, dmg)
    if real_dmg >= state.health:
        print(f"    Found {label_of(safest)}, but even the safest option ({real_dmg} damage) "
              f"isn't survivable right now -> declined")
        return
    state.discard.remove(safest)
    label = label_of(safest)
    print(f"    Reclaim {label} from the Discard Pile and fight it again")
    resolve_monster_core(state, value, label, safest, queue, floor_num)


def _resolve_chaos(state, queue):
    print("  Chaos! Considering whether to reshuffle the Discard Pile into this floor...")
    needs_heal = state.health < START_HP
    needs_sharpen = any(w['dull'] for w in state.weapons)
    if not state.discard or not (needs_heal or needs_sharpen):
        print("    Nothing to gain right now -> declined")
        return
    recovered = list(state.discard)
    state.discard = []
    king = queue.pop()
    combined = queue + recovered
    random.shuffle(combined)
    queue[:] = combined
    queue.append(king)
    healed = state.grave
    state.health = START_HP
    state.grave = 0
    sharpen_all(state)
    print(f"    {len(recovered)} card(s) shuffled back into this floor. Healed {healed} HP to full, "
          f"weapons sharpened!")
    print_status(state)


def resolve_queen(state, suit, label, card, queue, floor_num):
    print(f"Draw: {label} (Queen's Gambit)")
    if suit == '♦':
        _resolve_scavenge_weapon(state)
    elif suit == '♥':
        _resolve_reclaim_potion(state)
    elif suit == '♠':
        _resolve_restored_valor(state, queue, floor_num)
    elif suit == '♣':
        _resolve_chaos(state, queue)
    state.discard.append(card)


def resolve_card(card, queue, state, floor_num):
    rank, suit = card
    label = label_of(card)
    kind = get_card_kind(card)
    if kind == 'boss':
        resolve_boss(state, label, card, floor_num)
    elif kind == 'trap':
        resolve_trap(state, suit, label, card, queue)
    elif kind == 'queen_event':
        resolve_queen(state, suit, label, card, queue, floor_num)
    elif kind == 'magic_item':
        resolve_magic_item(state, suit, label)
    elif kind == 'monster':
        resolve_monster(state, value_of(rank), label, card, queue, floor_num)
    elif kind == 'weapon':
        equip_weapon(state, value_of(rank), label, card)
    elif kind == 'potion':
        drink_potion(state, value_of(rank), label, card)


def build_deck():
    return [(r, s) for s in SUITS for r in RANKS]


def setup_game():
    deck = build_deck()
    random.shuffle(deck)

    kings = [c for c in deck if c[0] == 'K']
    aces = [c for c in deck if c[0] == 'A']
    jacks = [c for c in deck if c[0] == 'J']
    queens = [c for c in deck if c[0] == 'Q']
    regular = [c for c in deck if c[0] not in ('K', 'A', 'J', 'Q')]

    # Each floor is guaranteed exactly 1 boss, 1 magic item, 1 event, and 1
    # Queen's Gambit, assigned before the Health Pile is dealt (so none of
    # them can vanish into it).
    random.shuffle(kings)
    random.shuffle(aces)
    random.shuffle(jacks)
    random.shuffle(queens)
    random.shuffle(regular)

    # Health Pile: only the count (12) matters, identities are never revealed.
    floor_regular = regular[12:]

    floors = []
    for i in range(4):
        chunk = floor_regular[i * 6:(i + 1) * 6] + [aces[i], jacks[i], queens[i]]
        random.shuffle(chunk)
        floor_deck = chunk + [kings[i]]
        floors.append(floor_deck)
    return floors


def play_game():
    state = GameState()
    floors = setup_game()

    print("=== Deck Dungeon: Aggressive Auto-Play ===")
    print("Strategy: always delve, never retreat or flee the floor;")
    print("flee/avoid an individual enemy only when fighting it would be fatal.\n")
    print_status(state)

    for floor_num, floor_deck in enumerate(floors, start=1):
        if not state.alive:
            break
        print(f"\n--- Floor {floor_num}: Delving ---")
        queue = list(floor_deck)
        while queue and state.alive:
            card = queue.pop(0)
            resolve_card(card, queue, state, floor_num)
            if state.has_spyglass and queue and state.alive:
                print(f"  [Spyglass reveals next card: {label_of(queue[0])}]")
        if state.alive:
            state.floors_cleared += 1
            print(f"Floor {floor_num} cleared!")

    print("\n=== Run Summary ===")
    if state.alive:
        print("VICTORY! The dungeon is cleared.")
    else:
        print(f"DEFEATED partway through Floor {state.floors_cleared + 1}.")

    hp_bonus = state.health if state.alive else 0
    weapon_value = sum(w['value'] for w in state.weapons) if state.alive else 0
    score = state.points + hp_bonus + weapon_value

    print(f"Floors reached: {state.floors_cleared}/4")
    print(f"Trophy Pile points: {state.points}")
    print(f"Final HP: {hp_bonus}/{START_HP}")
    print(f"Weapons: {', '.join(w['label'] for w in state.weapons) if (state.alive and state.weapons) else 'none'}")
    print(f"Score: {score}")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        random.seed(int(sys.argv[1]))
    play_game()
