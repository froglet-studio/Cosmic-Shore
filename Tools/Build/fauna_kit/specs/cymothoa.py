"""The Cymothoa: a fish with somebody else for a tongue.

THE REAL ANIMAL (Cymothoa exigua): a small louse swims in through the gills of a snapper. It takes hold of the tongue and drinks from it until there is no tongue. Then it turns round, settles down on the stump, and is the tongue. The fish uses it to hold its food against its teeth, and it works. They go on like that for years. When someone opens the mouth, it looks out.
THE HYPERSEA'S: N = 2. A deep plain fish with its jaws wide open, and in the mouth, facing you, a small fat ringed louse with two black eyes and hooked legs, sitting where the tongue should be.

PRISMS: 4 down each side of the fish (8) + 1 on each half of the tail (2) + 1 sting = 11.
MOTION (science): the fish swims. The tongue looks about.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 136.0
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -10.0], [0, 0, -104.0], [0, 0, -LONG]], girth=(1.8, 0.9), design="core", step=2.8)

SWIM = {"dir": [0, 1, 0], "amp": 10.0, "waves": 0.5, "pow": 1.2}
ROW = {"dir": [0, 0, 1], "amp": 8.0, "waves": 0.3, "pow": 1.1}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 44.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z - S)
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    louse = rib(f"Pup{k}", None, [P(1.8, 42.4), P(5.4, 40.0), P(9.0, 32.0), P(10.6, 22.0), P(9.0, 10.0), P(5.0, 2.0), P(3.0, -4.0)], (2.6, 2.2), 4.0)          # somebody else
    limbs.append(louse)
    limbs.append(rib(f"Lamp{k}", f"Pup{k}", [K.along(louse, 0.09)[0]] + [P(4.4 - 1.9 * math.cos(q * 2 * math.pi / 6), 36.6 + 1.9 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.0, 2.0), 3.0, normal=out))
    for i, x in enumerate((0.28, 0.43, 0.58, 0.73)):          # its rings, and hooked legs
        e = K.along(louse, x)[0]
        r0, z0 = K.rz(e)
        limbs.append(rib(f"Ring{k}_{i}", f"Pup{k}", [e, K.polar(0.4, a, z0 + 1.6)], (1.8, 1.8), 6.0))
        limbs.append(rib(f"Claw{k}_{i}", f"Pup{k}", [e, K.polar(r0 + 4.4, a, z0 + 2.4), K.polar(r0 + 4.0, a, z0 - 2.0)], (1.2, 0.5), 4.0, sway=dict(ROW, amp=1.6, phase=i * 1.3)))
    body = rib(f"Side{k}", f"Pup{k}", [K.along(louse, 0.97)[0], P(12.0, 8.0), P(19.0, 26.0), P(25.0, 46.0), P(29.0, 50.0), P(33.0, 42.0), P(37.0, 22.0), P(41.0, 0.0), P(38.0, -24.0), P(28.0, -46.0), P(13.0, -64.0), P(8.0, -76.0)], (3.0, 2.4), 4.6)          # a mouth, wide open, and then a fish
    limbs.append(body)
    prisms += K.plates(body, (0.42, 0.54, 0.66, 0.78), (0.5, 2.1, 5.0))
    gill = rib(f"Gill{k}", f"Side{k}", [K.along(body, 0.485)[0], P(30.0, 4.0), P(18.0, -4.0), P(6.0, -5.0)], (2.4, 2.4), 6.0)
    limbs.append(gill)
    limbs.append(rib(f"Mask{k}", f"Side{k}", [K.along(body, 0.40)[0]] + [P(29.0 - 5.0 * math.cos(q * 2 * math.pi / 9), 22.0 + 5.0 * math.sin(q * 2 * math.pi / 9)) for q in range(10)], (2.6, 2.6), 3.2, normal=out))          # the fish's own eye
    inner = rib(f"JawHem{k}", f"Side{k}", [K.along(body, x)[0] for x in (0.02, 0.08, 0.14, 0.20, 0.25)], (0.8, 0.8), 14.0)
    outer = rib(f"Jaw{k}", f"Side{k}", [K.along(body, x)[0] for x in (0.48, 0.42, 0.36, 0.31, 0.27)], (0.8, 0.8), 14.0)
    limbs += [inner, outer]
    membranes.append(K.web(inner, outer, 2))
    for i in range(3):          # teeth
        e = K.along(body, 0.155 + 0.035 * i)[0]
        r0, z0 = K.rz(e)
        limbs.append(rib(f"Fang{k}_{i}", f"Side{k}", [e, K.polar(r0 - 3.4, a, z0 + 1.8)], (1.8, 0.4), 4.0))
    flank = rib(f"Flank{k}", f"Side{k}", [K.along(body, x)[0] for x in (0.49, 0.58, 0.67, 0.76, 0.85, 0.94, 0.985)], (1.0, 1.0), 9.0)
    limbs.append(flank)
    fin = rib(f"Sail{k}", f"Side{k}", [K.along(body, 0.52)[0], P(53.0, -4.0), P(54.0, -20.0), P(46.0, -36.0), P(34.0, -54.0), K.along(body, 0.86)[0]], (2.4, 1.6), 5.0)
    root = rib(f"SailHem{k}", f"Side{k}", [K.along(body, x)[0] for x in (0.52, 0.60, 0.68, 0.76, 0.85)], (1.0, 1.0), 9.0)
    limbs += [fin, root]
    membranes.append(K.web(fin, root, 2))
    fan = rib(f"Fan{k}", f"Side{k}", [K.along(body, 0.985)[0], P(18.0, -88.0), P(27.0, -100.0)], (2.8, 1.6), 5.0, sway=SWIM)
    fhem = rib(f"FanHem{k}", f"Side{k}", [K.along(body, 0.99)[0], P(5.0, -86.0), P(14.0, -98.0), P(26.0, -101.0)], (1.4, 1.4), 7.0, sway=SWIM)
    limbs += [fan, fhem]
    membranes.append(K.web(fan, fhem, 2))
    prisms += K.plates(fan, (0.55,), (0.5, 1.8, 4.6))
membranes.append(K.web("Flank0", "Flank1", 2))
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Flank{k}", "Gill{k}", "SailHem{k}", "FanHem{k}", "Lamp{k}", "Mask{k}"] + [f"{w}{{k}}_{i}" for w in ("Ring", "Claw") for i in range(4)] + [f"Fang{{k}}_{i}" for i in range(3)] + ["JawHem{k}", "Jaw{k}"]
FORMS = {
    "Time": K.form(limbs, N, "it holds the food against the teeth.", grow=[("stream", "Sail{k}", 0.5, (0.5, 0.0, -1.0), 8.0)]),
    "Charge": K.form(limbs, N, "open the mouth. It looks out.", grow=[("blade", "Sail{k}", 0.5, (1.0, 0.0, -0.3), 7.0)], thorns=["Fan{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "it was a perfectly good tongue.", grow=[("prop", "Side{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "they go on like that for years.", grow=[("thread", "Sail{k}", 0.5, (1.0, 0.0, 0.3), 10.0)]),
}


SPEC = {
    "species": "Cymothoa",
    "premise": "A fish with somebody else for a tongue.",
    "role": "predator",
    "symmetry": N,
    "lead": 12.0,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Tongue-eating louse in a snapper (Cymothoa exigua)", "kept": ["a deep fish with its jaws wide open", "a fat ringed louse with hooked legs where the tongue should be"],
              "changed": ["the heart is the louse's, not the fish's", "a sting beyond the tail"], "vessel": "no hull has a tenant in its mouth"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 15.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "The fish swims. The tongue looks about."},
}
K.solid(SPEC, hoops=2, line=False)          # drawn flat, then given its thickness
