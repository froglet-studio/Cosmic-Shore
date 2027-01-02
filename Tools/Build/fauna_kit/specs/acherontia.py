"""The Acherontia: a hawk moth with a skull on its back, and it squeaks.

THE REAL ANIMAL (Acherontia atropos, the death's-head hawk moth): it goes into beehives at night and drinks the honey. It smells like a bee, so the bees let it by, and if they do not it squeaks at them like a mouse until they do. On its back, between the wings, there is a pale mark: two eye holes, a nose and a row of teeth. Nobody knows what the mark is for. People were so frightened of it that they never asked what it wanted. It wanted honey.
THE HYPERSEA'S: N = 2. Two long narrow fore wings swept back to a point, two small hind wings, a fat ringed body that tapers to nothing, and between the wings a skull, half on each side: a round brow, a deep eye hole, a cheek and a row of teeth.

PRISMS: 3 on each fore wing (6) + 1 on each hind wing (2) + 1 on each side of the body (2) + 1 sting = 11.
MOTION (science): fast shallow beats, and it hangs where it likes.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 108.0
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -10.0], [0, 0, -84.0], [0, 0, -LONG]], girth=(1.8, 0.9), design="core", step=2.8)

BEAT = {"dir": [0, 1, 0], "amp": 24.0, "waves": 0.10, "pow": 1.1}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 36.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    U = lambda r, z, a=a: K.lifted(r, a, z - S, 0.10 * r)
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    body = rib(f"Side{k}", None, [P(1.8, 34.4), P(8.0, 34.0), P(17.0, 24.0), P(20.0, 6.0), P(16.0, -12.0), P(14.0, -26.0), P(10.0, -46.0), P(5.0, -62.0), P(0.8, -72.0)], (3.0, 2.4), 4.6)          # broad shoulders, then a fat taper
    limbs.append(body)
    limbs.append(rib(f"Horn{k}", f"Side{k}", [K.along(body, 0.06)[0], P(13.0, 42.0), P(22.0, 46.0), P(29.0, 45.0)], (2.6, 1.4), 5.0))          # a short thick feeler
    e = K.along(body, 0.09)[0]
    limbs.append(rib(f"Lamp{k}", f"Side{k}", [e] + [P(12.0 - 4.4 * math.cos(q * 2 * math.pi / 8), 36.4 + 4.4 * math.sin(q * 2 * math.pi / 8)) for q in range(9)], (2.4, 2.4), 3.4, normal=out))          # a round dark eye
    for i, x in enumerate((0.60, 0.70, 0.80)):          # rings round the body
        e = K.along(body, x)[0]
        r0, z0 = K.rz(e)
        limbs.append(rib(f"Band{k}_{i}", f"Side{k}", [e, P(0.55 * r0, z0 + S - 1.6), P(0.5, z0 + S - 2.0)], (2.6, 2.6), 5.0))
    brow = rib(f"Face{k}", None, [P(1.8, 34.4), P(1.2, 24.0), P(8.0, 21.6), P(12.6, 14.0), P(12.0, 5.0), P(8.0, 0.4), P(7.0, -8.0), P(0.6, -9.6)], (2.4, 2.4), 3.4)          # half a skull
    limbs.append(brow)
    e = K.along(brow, 0.62)[0]
    limbs.append(rib(f"Hole{k}", f"Face{k}", [e] + [P(5.8 + 3.6 * math.cos(q * 2 * math.pi / 8), 10.4 + 3.8 * math.sin(q * 2 * math.pi / 8)) for q in range(9)], (2.4, 2.4), 2.8, normal=out))          # an eye hole
    for i, r in enumerate((2.0, 4.6)):          # teeth
        limbs.append(rib(f"Fang{k}_{i}", f"Face{k}", [P(r, -9.0), P(r, -3.0)], (1.8, 1.8), 4.0))
    fore = rib(f"ForeSail{k}", f"Side{k}", [K.along(body, 0.17)[0]] + [U(*q) for q in ((34.0, 24.0), (58.0, 14.0), (80.0, -4.0), (98.0, -26.0))], (3.8, 1.8), 6.0, sway=BEAT)          # long, narrow, swept back
    fhem = rib(f"ForeHem{k}", f"Side{k}", [K.along(body, 0.36)[0]] + [U(*q) for q in ((36.0, -6.0), (56.0, -16.0), (76.0, -25.0), (96.0, -28.0))], (2.4, 1.6), 6.0, sway=BEAT)
    hind = rib(f"HindSail{k}", f"Side{k}", [K.along(body, 0.40)[0]] + [U(*q) for q in ((34.0, -14.0), (50.0, -24.0), (55.0, -34.0))], (2.4, 1.6), 6.0, sway=BEAT)          # a small wing behind it
    hhem = rib(f"HindHem{k}", f"Side{k}", [K.along(body, 0.50)[0]] + [U(*q) for q in ((26.0, -32.0), (40.0, -41.0), (54.0, -36.0))], (2.4, 1.6), 6.0, sway=BEAT)
    limbs += [fore, fhem, hind, hhem]
    membranes += [K.web(fore, fhem, 2), K.web(hind, hhem, 2)]
    prisms += K.plates(fhem, (0.40, 0.62, 0.84), (0.5, 2.0, 5.0)) + K.plates(hhem, (0.62,), (0.5, 1.8, 4.6)) + K.plates(body, (0.75,), (0.5, 1.9, 4.6))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Band{k}_0", "Band{k}_1", "Band{k}_2", "Lamp{k}", "Hole{k}", "Fang{k}_0", "Fang{k}_1"]

K.stout_all(["Side#", "Horn#"], limbs, membranes, N, (1.6, 1.0), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "it squeaks, and the bees let it by.", grow=[("stream", "ForeSail{k}", 0.95, (0.5, 0.0, -1.0), 14.0)]),
    "Charge": K.form(limbs, N, "two eye holes, a nose and a row of teeth.", grow=[("blade", "ForeSail{k}", 0.95, (1.0, 0.0, -0.3), 8.0)], thorns=["ForeSail{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "people were too frightened to ask what it wanted.", grow=[("prop", "Side{k}", 0.5, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "it wanted honey.", grow=[("thread", "ForeSail{k}", 0.95, (1.0, 0.0, 0.3), 16.0)]),
}


SPEC = {
    "species": "Acherontia",
    "premise": "A skull on its back, and all it wants is honey.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 16.0,
    "sway_hz": 2.2,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Death's-head hawk moth (Acherontia atropos)", "kept": ["long narrow fore wings swept back to a point", "a fat ringed body that tapers to nothing", "a skull between the wings, half on each side"],
              "changed": ["the skull shows on both faces, because there is no back", "a sting beyond the end"], "vessel": "no hull wears a face on its back"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 24.0, "mouth_reach": 34.0, "attack": "whip", "turn_rate": 3.6, "speed_ease": 1.4, "feel": "Fast shallow beats. Hang where you like."},
}
