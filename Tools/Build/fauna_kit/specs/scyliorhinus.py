"""The Scyliorhinus: a mermaid's purse, and there is somebody in it.

THE REAL ANIMAL (Scyliorhinus canicula, the catshark): she swims round and round a weed until four long strings are wound tight, and then she goes. What she leaves is a leather purse the size of a thumb. Inside is one very small shark with a very large lunch. It has nine months. It swims the whole time, to keep the water moving, and if something large comes near it stops, and holds its breath.
THE HYPERSEA'S: N = 2. A long flat purse with a waist, a fine rib down each edge, a long curling string from every corner, and through the wall of it a small shark with its fins out, asleep on a round bag of yolk.

PRISMS: 4 down each edge (8) + 1 at the root of each long string (2) + 1 sting = 11.
MOTION (science): the purse only drifts. The one inside never stops swimming.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 124.0
FORE = {"dir": [0, 0, 1], "amp": 2.6, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -10.0], [0, 0, -92.0], [0, 0, -LONG]], girth=(1.6, 0.9), design="core", step=2.8)

CURL = {"dir": [0, 1, 0], "amp": 9.0, "waves": 0.9, "pow": 1.3}
SWIM = {"dir": [0, 1, 0], "amp": 5.0, "waves": 0.8, "pow": 1.2}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 48.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    case = rib(f"Case{k}", None, [P(1.8, 46.4), P(14.0, 44.0), P(27.0, 45.0), P(29.0, 32.0), P(26.0, 12.0), P(25.0, -8.0), P(28.0, -28.0), P(29.0, -45.0), P(16.0, -44.0), P(0.8, -46.0)], (3.6, 3.0), 4.6)          # a leather purse with a waist
    limbs.append(case)
    prisms += K.plates(case, (0.36, 0.46, 0.56, 0.66), (0.5, 2.0, 5.0))
    limbs.append(rib(f"Hem{k}", f"Case{k}", [K.along(case, 0.19)[0], P(23.6, 32.0), P(20.6, 12.0), P(19.6, -8.0), P(22.6, -28.0), K.along(case, 0.835)[0]], (1.4, 1.4), 7.0))          # a rib down the edge
    fore = rib(f"Fore{k}", f"Case{k}", [K.along(case, 0.215)[0], P(33.0, 53.0), P(43.0, 57.0), P(53.0, 52.0), P(56.0, 41.0), P(50.0, 33.0), P(42.0, 36.0), P(43.0, 44.0), P(49.0, 44.0)], (2.8, 0.8), 4.6, sway=CURL)          # a short string, curled up
    hind = rib(f"Hind{k}", f"Case{k}", [K.along(case, 0.80)[0], P(33.0, -56.0), P(42.0, -66.0), P(44.0, -78.0), P(36.0, -86.0), P(28.0, -80.0), P(32.0, -72.0), P(43.0, -74.0), P(52.0, -86.0), P(52.0, -100.0), P(43.0, -107.0), P(36.0, -100.0), P(41.0, -93.0)], (2.8, 0.8), 4.6, sway=CURL)          # and a long one
    limbs += [fore, hind]
    prisms += K.plates(hind, (0.14,), (0.5, 1.8, 4.6))
    pup = rib(f"Pup{k}", None, [P(1.8, 46.4), P(0.8, 40.0), P(2.6, 36.0), P(5.8, 29.0), P(6.4, 20.0), P(5.6, 8.0), P(3.6, -8.0), P(2.4, -22.0), P(1.6, -34.0)], (2.4, 1.6), 5.0)          # somebody
    limbs.append(pup)
    limbs.append(rib(f"Lamp{k}", f"Pup{k}", [K.along(pup, 0.22)[0]] + [P(4.0 + 1.8 * math.cos(q * 2 * math.pi / 6), 28.0 + 1.8 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (1.6, 1.6), 3.0, normal=out))
    oar = rib(f"Oar{k}", f"Pup{k}", [K.along(pup, 0.36)[0], P(13.0, 9.0), P(16.0, 1.0)], (1.8, 1.0), 5.0, sway=SWIM)
    ohem = rib(f"OarHem{k}", f"Pup{k}", [K.along(pup, 0.48)[0], P(9.0, 4.0), P(15.0, 0.0)], (1.4, 1.0), 5.0, sway=SWIM)
    limbs += [oar, ohem]
    membranes.append(K.web(oar, ohem, 2))
    limbs.append(rib(f"Pod{k}", f"Pup{k}", [K.along(pup, 0.56)[0], P(10.0, -2.0), P(14.0, -11.0), P(11.0, -21.0), P(4.0, -26.0), K.along(pup, 0.93)[0]], (2.0, 2.0), 4.6))          # its lunch
    V = lambda r, up, z, a=a: [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z - S]
    limbs.append(rib(f"Yolk{k}", f"Pup{k}", [K.along(pup, 0.56)[0], V(1.0, 10.0, -3.0), V(0.0, 13.0, -12.0), V(1.0, 10.0, -21.0), K.along(pup, 0.93)[0]], (2.0, 2.0), 4.6))          # round, both ways
    for i, up in enumerate((13.0, -13.0)):
        limbs.append(rib(f"Dome{k}_{i}", f"Case{k}", [K.along(case, 0.19)[0], V(20.0, up * 0.8, 28.0), V(17.0, up, 6.0), V(17.0, up, -12.0), V(20.0, up * 0.8, -32.0), K.along(case, 0.835)[0]], (2.4, 2.4), 7.0))          # plump
membranes.append(K.web("Pup0", "Pup1", 2))
for k in range(N):          # solid, or it is under a pixel wide in the game (view.py --in-game)
    for outline in (f"Fore{k}",):
        K.fill(outline, limbs, membranes, prisms)
membranes.append(K.web(f"Case0", f"Case1", 4, every=2.6))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Hem{k}", "Yolk{k}", "Dome{k}_0", "Dome{k}_1", "Pup{k}", "Lamp{k}", "Pod{k}", "Oar{k}", "OarHem{k}"]

K.stout_all(["Hind#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "round and round the weed, until it holds.", grow=[("stream", "Hind{k}", 0.95, (0.5, 0.0, -1.0), 8.0)]),
    "Charge": K.form(limbs, N, "stop swimming. Hold your breath.", grow=[("blade", "Case{k}", 0.5, (1.0, 0.0, -0.3), 7.0)], thorns=["Fore{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "one very small shark with a very large lunch.", grow=[("prop", "Case{k}", 0.5, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "nine months, and then out of the end.", grow=[("thread", "Hind{k}", 0.95, (1.0, 0.0, 0.3), 12.0)]),
}


SPEC = {
    "species": "Scyliorhinus",
    "premise": "A leather purse, and there is somebody in it.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 11.0,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Catshark egg case, a mermaid's purse (Scyliorhinus canicula)", "kept": ["a long flat purse with a waist", "a long curling string from every corner", "a small shark inside, on a bag of yolk"],
              "changed": ["the shark faces the way the purse is going", "a sting between the strings"], "vessel": "no hull has somebody asleep in it"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 10.0, "mouth_reach": 16.0, "attack": "whip", "turn_rate": 3.4, "speed_ease": 1.4, "feel": "Drift. The one inside never stops."},
}
