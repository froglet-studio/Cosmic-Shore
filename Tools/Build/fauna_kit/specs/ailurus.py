"""The Ailurus: two red pandas up one tree, nose to nose round the trunk.

THE REAL ANIMAL (Ailurus fulgens, the red panda): it had the name first. The big black and white one was named after it, forty-eight years later, because both eat bamboo and both have a false thumb to hold it with. It is nobody's near cousin: a family of one. The soles of the feet are furred for the snow, the belly is black so that nobody looking up can see it against the leaves, and the ringed tail goes round it at night like a scarf. When it is frightened it stands up and holds both arms in the air.
THE HYPERSEA'S: N = 2. Two round-faced animals climbing opposite sides of one trunk, noses touching, pointed ears with white tufts, a masked face, thick arms and legs round the bark, and a great thick tail each, ringed from end to end, hanging clear below.

PRISMS: 3 down the back of each (6) + 2 down the tail of each (4) + 1 sting = 11.
MOTION (science): climb. Stop. Both arms up.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 138.0
FORE = {"dir": [0, 0, 1], "amp": 2.8, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -8.0], [0, 0, -100.0], [0, 0, -LONG]], girth=(1.2, 0.9), design="core", step=2.8)

CLIMB = {"dir": [0, 0, 1], "amp": 3.4, "waves": 0.2, "pow": 1.5}
BRUSH = {"dir": [1, 0, 0], "amp": 5.0, "waves": 0.4, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 5.0], [0, 0, -LONG - 8.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(3.6, 4.0), P(9.0, 6.0), P(13.0, 14.0), P(22.0, 16.0), P(30.0, 10.0), P(34.0, -3.0), P(41.0, -18.0), P(46.0, -34.0), P(45.0, -50.0), P(37.0, -61.0)], (2.6, 2.4), 4.2)          # a short nose, a round brow, a nape, a round back
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(3.0, -8.0), P(9.0, -13.0), P(18.0, -16.0), P(21.0, -25.0), P(20.0, -40.0), P(22.0, -54.0), P(29.0, -62.0)], (2.6, 2.4), 4.2)          # a cheek, a chest, a belly
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(top, (0.52, 0.66, 0.80), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.12)[0]] + [P(13.0 - 1.6 * math.cos(q * 2 * math.pi / 6), 3.6 + 1.6 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.4, 2.4), 2.4, normal=out))
    limbs.append(rib(f"Band{k}", f"Hind{k}", [K.along(low, 0.15)[0], P(13.0, -3.4), P(19.0, 0.6), K.along(top, 0.27)[0]], (2.2, 2.2), 4.0, normal=out))          # a stripe from the eye down the cheek
    bush = rib(f"Wake{k}", f"Fore{k}", [K.along(top, 0.985)[0], P(46.0, -68.0), P(58.0, -78.0), P(67.0, -92.0), P(71.0, -108.0), P(68.0, -121.0)], (2.6, 1.6), 5.0, sway=BRUSH)          # a great thick tail
    hem = rib(f"Fluke{k}", f"Hind{k}", [K.along(low, 0.985)[0], P(38.0, -76.0), P(47.0, -87.0), P(54.0, -99.0), P(58.0, -112.0), P(65.0, -121.0)], (2.6, 1.6), 5.0, sway=BRUSH)
    limbs += [bush, hem]
    membranes.append(K.web(bush, hem, 2))
    prisms += K.plates(bush, (0.38, 0.66), (0.5, 1.8, 4.6))
    for q, t in enumerate((0.10, 0.25, 0.40, 0.55, 0.70, 0.85)):          # its rings, standing out from it all round
        b, c = K.along(bush, t)[0], K.along(hem, t)[0]
        m = [(b[j] + c[j]) / 2 for j in range(3)]
        side = [-math.sin(a) * 5.6, math.cos(a) * 5.6, 0.0]
        limbs.append(rib(f"Knob{k}_{q}", f"Wake{k}", [b, [m[j] + side[j] for j in range(3)], c, [m[j] - side[j] for j in range(3)], b], (3.6, 3.6), 5.0, sway=BRUSH))
    for i, up in enumerate((1.0, -1.0)):
        limbs.append(rib(f"Mask{k}_{i}", f"Fore{k}", [K.along(top, 0.20)[0], V(20.0, 9.0 * up, 20.0), V(24.0, 14.0 * up, 22.0), V(28.0, 11.0 * up, 14.0), K.along(top, 0.29)[0]], (2.8, 2.4), 3.2))          # a pointed ear
        limbs.append(rib(f"Flank{k}_{i}", f"Fore{k}", [K.along(top, 0.13)[0], V(16.0, 9.0 * up, 1.0), V(26.0, 9.0 * up, -10.0), V(33.0, 12.0 * up, -36.0), V(33.0, 8.0 * up, -52.0), K.along(top, 0.96)[0]], (2.0, 2.0), 6.0))
        arm = rib(f"Prop{k}_{i}", f"Hind{k}", [K.along(low, 0.36)[0], V(18.0, 8.0 * up, -24.0), V(10.0, 7.0 * up, -20.0 + 5.0 * up), V(4.0, 4.0 * up, -14.0 + 5.0 * up)], (4.4, 3.0), 4.0, sway=CLIMB)          # a thick arm round the bark
        leg = rib(f"Stride{k}_{i}", f"Hind{k}", [K.along(low, 0.80)[0], V(20.0, 10.0 * up, -44.0), V(12.0, 9.0 * up, -56.0 - 4.0 * up), V(4.0, 4.0 * up, -52.0 - 4.0 * up)], (4.8, 3.2), 4.0, sway=CLIMB)
        limbs += [arm, leg]
        for w, l in (("Claw", arm), ("ClawB", leg)):
            e = K.along(l, 0.985)[0]
            limbs.append(rib(f"{w}{k}_{i}", l["name"], [e, V(2.6, 0.6 * up, e[2] + 4.0), V(3.0, -2.6 * up, e[2] + 6.0)], (2.4, 1.2), 3.0))
for k, a in enumerate(K.angles(N)):          # legs with some width, or they are under a pixel in the game (view.py --in-game)
    K.stout([f"Stride{k}_0", f"Stride{k}_1", f"Prop{k}_0", f"Prop{k}_1"], limbs, membranes, a, (6.0, 4.1))
prisms.append(K.sting(tail, -LONG - 7.6, 5.0))
SKIN = ["Lamp{k}", "Band{k}", "Fluke{k}"] + ["Knob{k}_%d" % q for q in range(6)] + [f"{w}{{k}}_{i}" for w in ("Mask", "Flank", "Claw", "ClawB") for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "up, and up, and out along the branch.", grow=[("stream", "Stride{k}_0", 0.6, (0.5, 0.0, -1.0), 8.0)]),
    "Charge": K.form(limbs, N, "both arms in the air.", grow=[("blade", "Prop{k}_0", 0.6, (1.0, 0.0, -0.3), 6.0)], thorns=["Stride{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "the tail goes round like a scarf.", grow=[("prop", "Hind{k}", 0.5, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "a family of one.", grow=[("thread", "Prop{k}_0", 0.6, (1.0, 0.0, 0.3), 10.0)]),
}


SPEC = {
    "species": "Ailurus",
    "premise": "Two red pandas up one tree, nose to nose.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 30.0,
    "sway_hz": 0.9,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Red pandas (Ailurus fulgens)", "kept": ["two round-faced animals climbing opposite sides of one trunk, noses touching", "pointed ears and a masked face", "a great thick tail each, ringed from end to end"],
              "changed": ["the heart is where the noses touch", "the trunk is the sting"], "vessel": "no hull lives on a tree"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 10.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Climb. Stop. Both arms up."},
}
