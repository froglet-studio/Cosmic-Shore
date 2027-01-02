"""The Ichneumon: a thin wasp with a waist like a thread, long curling feelers, and behind it a drill and its two sheaths, twice as long as everything else.

THE REAL ANIMAL (Megarhyssa macrurus): it can feel a grub breathing inside a tree, and it drills down through the wood to it.
THE HYPERSEA'S: N = 2, seen from above. Its real drill is where every creature here carries its one sharp thing, so it needed no changing.

PRISMS: 2 on the front wing and 1 on the body a side, + 1 sting = 7.
MOTION (science): fast light wings; the drill trails and the two sheaths part and close.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 48.0
FORE = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -16.0], [0, 0, -32.0], [0, 0, -LONG]], girth=(1.5, 0.9), design="core", step=2.8)

WING = {"dir": [0.3, 1, 0], "amp": 7.0, "waves": 0.2, "pow": 1.2}
STILL = {"dir": [0, 1, 0], "amp": 0.5, "waves": 0.2, "pow": 1.4}
PART = {"dir": [1, 0, 0], "amp": 4.0, "waves": 0.4, "pow": 1.6}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 28.0], [0, 0, -LONG - 62.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 4.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    cap = rib(f"Cap{k}", None, [P(1.6, 2.0), P(4.4, 2.6), P(5.4, 5.0), P(4.4, 7.6), P(2.2, 8.8), P(0.3, 9.0)], (1.5, 1.2), 1.4)
    lamp = rib(f"Lamp{k}", f"Cap{k}", [K.along(cap, 0.36)[0]] + [P(*q) for q in loop(4.2, 5.2, 1.3, 2.0, 9)], (1.5, 1.4), 1.0)
    feel = rib(f"Feeler{k}", f"Cap{k}", [K.along(cap, 0.80)[0], P(5.0, 14.0), P(11.0, 20.0), P(19.0, 21.6), P(26.0, 17.0), P(27.4, 10.6)], (1.1, 0.5), 2.0, sway=FORE)
    side = rib(f"Side{k}", None, [P(1.6, 2.0), P(5.0, -1.4), P(5.8, -6.0), P(4.4, -11.4), P(0.9, -15.0)], (1.8, 1.4), 1.8)          # the chest, down to the thread
    belly = rib(f"Drum{k}", f"Side{k}", [P(0.9, -15.0), P(1.0, -20.0), P(2.8, -26.0), P(4.6, -34.0), P(4.4, -42.0), P(2.4, -48.0), P(0.5, -51.0)], (1.3, 1.1), 1.9)
    limbs += [cap, lamp, feel, side, belly]
    for n, s0, s1, top, low in (("Fore", 0.20, 0.44, ((14.0, 0.0), (26.0, -1.0), (35.0, -5.0), (39.0, -11.0)), ((13.0, -9.0), (23.0, -14.4), (32.0, -15.6), (39.0, -11.0))),
                                ("Rear", 0.50, 0.66, ((12.0, -12.4), (19.0, -18.0), (25.0, -25.0)), ((9.0, -18.0), (15.0, -25.0), (25.0, -25.0)))):
        lead = rib(f"{n}Sail{k}", f"Side{k}", [K.along(side, s0)[0]] + [P(*q) for q in top], (1.4, 0.9), 2.2, sway=WING)
        hem = rib(f"{n}Hem{k}", f"Side{k}", [K.along(side, s1)[0]] + [P(*q) for q in low], (0.9, 0.7), 2.2, sway=WING)
        limbs += [lead, hem]
        membranes.append(K.web(lead, hem, 3 if n == "Fore" else 2))
        if n == "Fore":
            prisms += K.plates(lead, (0.45, 0.68), (0.5, 1.5, 3.6))
    for j in range(5):          # bands on the belly
        z = -27.0 - 4.6 * j
        limbs.append(rib(f"Hoop{k}_{j}", "Core", [P(0.2, z), P((3.0, 4.2, 4.6, 4.3, 3.2)[j], z - 0.5)], (1.2, 1.1), 1.6))
    for j, (s, pts) in enumerate(((0.30, ((13.0, 6.0), (17.0, 11.0), (22.0, 9.0))), (0.72, ((13.0, -24.0), (20.0, -31.0), (29.0, -33.0))), (0.84, ((10.0, -31.0), (15.0, -43.0), (24.0, -52.0))))):
        limbs += K.leg(f"Stilt{k}_{j}", side, s, [(r, z - S) for r, z in pts], a, wide=0.8, hook=1.5, lift=0.10)
    sheath = rib(f"Sheath{k}", f"Drum{k}", [K.along(belly, 0.90)[0], P(5.0, -58.0), P(9.4, -70.0), P(12.0, -84.0), P(10.6, -98.0), P(6.6, -109.0)], (1.1, 0.7), 2.6, sway=PART)          # the two sheaths of the drill
    limbs.append(sheath)
    prisms += K.plates(belly, (0.52,), (0.5, 1.5, 3.4))
membranes += [K.web("Side0", "Side1", 2), K.web("Cap0", "Cap1", 2), K.web("Drum0", "Drum1", 2)]
prisms.append(K.sting(tail, -LONG - 61.6, 5.0))
K.stout_all(["Stilt#_#"], limbs, membranes, N, (1.6, 1.1), every=6.0)          # wide enough to see in the game
SKIN = ["Lamp{k}"] + [f"Hoop{{k}}_{j}" for j in range(5)] + [f"Stilt{{k}}_{j}Hook" for j in range(3)]
FORMS = {
    "Time": K.form(limbs, N, "it listens to the wood. Then it is very exact.", grow=[("stream", "Sheath{k}", 0.5, (0.5, 0.0, -1.0), 12.0)]),
    "Charge": K.form(limbs, N, "three needles, and only one of them is the needle.", grow=[("blade", "Drum{k}", 0.5, (1.0, 0.0, -0.3), 4.0)], thorns=["ForeSail{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a thin thing, grown stout, still on a thread.", grow=[("prop", "Side{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "a hair, a waist, a hair.", grow=[("thread", "Feeler{k}", 0.7, (1.0, 0.0, 0.3), 18.0)]),
}


SPEC = {
    "species": "Ichneumon",
    "premise": "The part you should worry about arrives last, and it is most of it.",
    "role": "predator",
    "symmetry": N,
    "lead": 17.6,
    "sway_hz": 1.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Giant ichneumon wasp (Megarhyssa macrurus)", "kept": ["a drill longer than its body", "a waist like a thread", "long curling feelers"],
              "changed": ["no up: two faces the same", "the drill is the sting"], "vessel": "no hull trails its weapon this far"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 26.0, "mouth_reach": 14.0, "attack": "whip", "turn_rate": 4.2, "speed_ease": 1.4, "feel": "Fly past it, not at it. The tail does the rest."},
}
