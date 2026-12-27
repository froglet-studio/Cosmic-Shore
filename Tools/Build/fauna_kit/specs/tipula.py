"""The Tipula: a crane fly, a splinter with two narrow wings and six legs that belong to something much larger.

THE REAL ANIMAL (Tipula maxima): it cannot bite, cannot sting, and flies as though it had been told about flying once, by letter.
THE HYPERSEA'S: N = 2, seen from above. The Midge is short and drinks; the Harvestman has legs and no wings. This has both, and control of neither.

PRISMS: 2 along the front of the wing and 3 on the back legs a side (10) + 1 sting = 11.
MOTION (science): the legs trail and dangle a beat behind whatever the body decided.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 50.0
FORE = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -17.0], [0, 0, -33.0], [0, 0, -LONG]], girth=(1.2, 0.9), design="core", step=2.8)

BEAT = {"dir": [0.1, 1, 0], "amp": 6.0, "waves": 0.2, "pow": 1.4}
STILL = {"dir": [0, 1, 0], "amp": 0.6, "waves": 0.2, "pow": 1.4}
DANGLE = {"dir": [0, 1, 0.3], "amp": 7.0, "waves": 0.5, "pow": 1.7}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 6.0], [0, 0, -LONG - 13.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 6.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    chest = rib(f"Chest{k}", None, [P(1.7, 4.8), P(4.4, 3.6), P(5.6, 0.0), P(5.0, -5.0), P(2.4, -9.0)], (1.9, 1.6), 1.6)
    cap = rib(f"Cap{k}", f"Chest{k}", [K.along(chest, 0.05)[0], P(2.8, 7.4), P(2.4, 10.2), P(0.9, 13.0), P(0.3, 15.4)], (1.5, 1.2), 1.5)          # a small head with a snout
    lamp = rib(f"Lamp{k}", f"Cap{k}", [K.along(cap, 0.36)[0]] + [P(*q) for q in loop(3.4, 8.6, 1.4, 1.6, 8)][1:], (1.4, 1.4), 1.1)
    feeler = rib(f"Feeler{k}", f"Cap{k}", [K.along(cap, 0.62)[0], P(4.2, 14.6), P(8.0, 17.6)], (0.8, 0.4), 1.6, sway=STILL)
    side = rib(f"Side{k}", f"Chest{k}", [P(2.4, -9.0), P(2.6, -14.0), P(2.3, -24.0), P(2.2, -34.0), P(3.2, -40.0), P(1.6, -46.0), P(0.3, -50.0)], (1.4, 1.2), 2.1, sway=STILL)          # a long thin body
    limbs += [chest, cap, lamp, feeler, side]
    for j in range(2):
        limbs.append(K.hoop(f"Band{k}_{j}", chest, a, 2.0 - S - 5.0 * j, 1.1, (1.3, 1.3)))          # a humped chest
    for j in range(4):
        limbs.append(K.hoop(f"Hoop{k}_{j}", side, a, -14.0 - S - 8.5 * j, 1.0, sway=STILL))
    limbs.append(K.ridge(f"Ridge{k}", [h for h in limbs if h["name"].startswith((f"Band{k}", f"Hoop{k}_"))], -2.4, -LONG + 2.0, sway=STILL))
    lead = rib(f"Sail{k}", f"Chest{k}", [K.along(chest, 0.42)[0], P(16.0, 1.6), P(32.0, 0.0), P(48.0, -6.0), P(57.0, -13.0)], (1.8, 1.2), 2.1, sway=BEAT)          # narrow wings, half open
    hem = rib(f"Hem{k}", f"Chest{k}", [K.along(chest, 0.62)[0], P(12.0, -5.0), P(26.0, -10.4), P(42.0, -16.4), P(53.0, -17.0), P(57.0, -13.0)], (1.1, 0.9), 2.1, sway=BEAT)
    limbs += [lead, hem]
    membranes.append(K.web(lead, hem, 4))
    for j in range(3):          # veins
        limbs.append(rib(f"Vein{k}_{j}", f"Sail{k}", [K.along(lead, 0.30 + 0.20 * j)[0], MID(K.along(lead, 0.40 + 0.20 * j)[0], K.along(hem, 0.46 + 0.18 * j)[0]), K.along(hem, 0.52 + 0.17 * j)[0]], (0.7, 0.7), 1.8, sway=BEAT))
    drum = rib(f"Drum{k}", f"Chest{k}", [K.along(chest, 0.80)[0], P(8.0, -10.4), P(10.4, -12.4)], (0.7, 2.6), 1.4, sway=BEAT)          # the little clubs that keep a fly level
    limbs.append(drum)
    stilts = []
    for j, (knee, shin, foot) in enumerate((((26.0, 13.0), (41.0, 21.0), (63.0, 19.0)), ((36.0, -20.0), (57.0, -30.0), (74.0, -48.0)), ((22.0, -34.0), (34.0, -58.0), (38.0, -86.0)))):
        root = K.along(chest, (0.20, 0.52, 0.74)[j])[0]
        stilts.append(rib(f"Stilt{k}_{j}", f"Chest{k}", [root, P((knee[0] + 5.0) / 2, knee[1] * 0.45), P(*knee), P((knee[0] * 0.55 + shin[0] * 0.45) + 1.0, knee[1] * 0.55 + shin[1] * 0.45), P(*shin), P((shin[0] + foot[0]) / 2 + 1.0, (shin[1] + foot[1]) / 2 + 1.0), P(*foot)], (1.1, 0.4), 2.2, sway=dict(DANGLE, phase=1.7 * j)))
    limbs += stilts
    prisms += K.plates(lead, (0.46, 0.76), (0.5, 1.7, 3.8)) + K.plates(stilts[1], (0.32,), (0.5, 1.6, 3.8)) + K.plates(stilts[2], (0.32, 0.60), (0.5, 1.6, 3.8))
membranes += [K.web("Side0", "Side1", 2), K.web("Chest0", "Chest1", 2)]
prisms.append(K.sting(tail, -LONG - 12.6, 5.0))
K.stout_all(["Stilt#_#"], limbs, membranes, N, (1.5, 1.1), every=6.0)          # wide enough to see in the game
SKIN = ["Ridge{k}", "Lamp{k}", "Drum{k}", "Feeler{k}", "Band{k}_0", "Band{k}_1"] + [f"Vein{{k}}_{j}" for j in range(3)] + [f"Hoop{{k}}_{j}" for j in range(4)]
FORMS = {
    "Time": K.form(limbs, N, "the legs arrive a little later.", grow=[("stream", "Stilt{k}_1", 0.9, (0.5, 0.0, -1.0), 14.0)]),
    "Charge": K.form(limbs, N, "harmless, it says, going round your head again.", grow=[("blade", "Sail{k}", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Side{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a crane, with a crane's reach.", grow=[("prop", "Side{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "more leg. There was always going to be more leg.", grow=[("thread", "Stilt{k}_2", 0.9, (1.0, 0.0, 0.3), 22.0)]),
}


SPEC = {
    "species": "Tipula",
    "premise": "It is not after you. It is not after anything. It is just here, in the lamp.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 17.0,
    "sway_hz": 1.2,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Crane fly (Tipula maxima)", "kept": ["six enormous thin legs", "two narrow wings", "a long splinter of a body", "small clubs behind the wings"],
              "changed": ["no up: two faces the same", "a sting it does not have in life"], "vessel": "no hull has legs this long"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 20.0, "mouth_reach": 14.0, "attack": "whip", "turn_rate": 4.2, "speed_ease": 1.4, "feel": "Bob, dangle, bump into things. Your legs will catch up."},
}
