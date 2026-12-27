"""The Capra: two Alpine ibex, brow to brow.

THE REAL ANIMAL (Capra ibex): it walks up dams. At Cingino in the Italian Alps it climbs a nearly sheer wall of stone, fifty metres of it, to lick the salt out of the joints, and stands about up there as if on a lawn. By 1820 there were perhaps a hundred left, all in one valley, and every ibex in the Alps today comes from those. The horns never stop growing, and the rings on them count the winters.
THE HYPERSEA'S: N = 2. Two ibex facing, long straight faces touching at the heart, two horns each sweeping up and back like scimitars, a beard hanging from the chin, ears held out sideways, a level back with a deep belly, a little tail flipped up, and four thin legs on neat hooves.

PRISMS: 4 down the back of each (8) + 1 under the chest of each (2) + 1 sting = 11.
MOTION (science): step. Stand on nothing. Lick the wall.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 124.0
FORE = {"dir": [0, 0, 1], "amp": 2.4, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.0, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -8.0], [0, 0, -94.0], [0, 0, -LONG]], girth=(1.2, 0.9), design="core", step=2.8)

WALK = {"dir": [1, 0, 0], "amp": 5.0, "waves": 0.2, "pow": 1.4}
WAG = {"dir": [0, 1, 0], "amp": 8.0, "waves": 0.3, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 10.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(6.0, 3.4), P(14.0, 8.6), P(21.0, 13.6), P(28.0, 14.0), P(34.0, 8.0), P(40.0, -2.0), P(47.0, -10.0), P(57.0, -13.0), P(70.0, -14.0), P(84.0, -12.0), P(95.0, -13.0), P(101.0, -20.0), P(103.0, -32.0)], (2.4, 2.4), 5.0)          # a long straight face, a brow, a neck held up, a level back
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(3.6, -6.0), P(10.0, -7.0), P(20.0, -4.0), P(27.0, -6.0), P(31.0, -17.0), P(36.0, -32.0), P(44.0, -42.0), P(56.0, -48.0), P(70.0, -51.0), P(83.0, -47.0), P(94.0, -40.0), K.along(top, 0.985)[0]], (2.4, 2.4), 5.0)          # a small chin, a jaw, a throat, a deep belly
    limbs += [top, low]
    membranes.append(K.web(top, low, 2, every=4.0))
    prisms += K.plates(top, (0.52, 0.62, 0.72, 0.82), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.55,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.17)[0]] + [P(20.0 - 1.5 * math.cos(q * 2 * math.pi / 6), 6.0 + 1.5 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.2, 2.2), 2.4, normal=out))
    limbs.append(rib(f"Wake{k}", f"Fore{k}", [K.along(top, 0.86)[0], P(103.0, -10.0), P(109.0, -3.0), P(110.0, 4.0)], (4.0, 1.4), 4.4, sway=WAG))          # a little tail, flipped up
    beard = [rib(f"Barb{k}_{q}", f"Hind{k}", [K.along(low, t)[0], P(r, -17.0), P(r - 2.0, z)], (2.2, 0.7), 4.4, normal=out, sway=WAG) for q, (t, r, z) in enumerate(((0.050, 5.0, -29.0), (0.085, 9.0, -35.0), (0.12, 13.0, -29.0)))]          # a beard
    limbs += beard
    for i, up in enumerate((1.0, -1.0)):
        horn = rib(f"Crest{k}_{i}", f"Fore{k}", [K.along(top, 0.15)[0], V(24.0, 4.0 * up, 20.0), V(32.0, 7.0 * up, 27.0), V(44.0, 10.0 * up, 29.0), V(56.0, 13.0 * up, 24.0), V(64.0, 15.0 * up, 14.0)], (4.6, 0.8), 5.0)          # a scimitar of a horn
        under = rib(f"Case{k}_{i}", f"Fore{k}", [K.along(top, 0.20)[0], V(30.0, 5.0 * up, 18.0), V(36.0, 7.0 * up, 22.4), V(45.0, 10.0 * up, 23.0), V(54.0, 12.6 * up, 19.6), V(63.4, 14.8 * up, 14.4)], (2.0, 0.8), 5.0)
        limbs += [horn, under]
        membranes.append(K.web(horn, under, 2, every=4.0))
        limbs.append(rib(f"Mask{k}_{i}", f"Fore{k}", [K.along(top, 0.22)[0], V(29.0, 10.0 * up, 8.0), V(29.0, 20.0 * up, 4.0), V(26.0, 10.0 * up, 3.0), K.along(top, 0.19)[0]], (2.0, 1.4), 4.6))          # an ear held out sideways
        limbs.append(rib(f"Flank{k}_{i}", f"Fore{k}", [K.along(top, 0.52)[0], V(50.0, 10.0 * up, -22.0), V(58.0, 14.0 * up, -31.0), V(76.0, 12.0 * up, -30.0), V(94.0, 11.0 * up, -28.0), V(102.0, 6.0 * up, -26.0), K.along(top, 0.96)[0]], (2.0, 2.0), 7.0))
        s = 3.0 * up
        for w, c, t, r0 in (("Prop", "Claw", 0.42, 47.0), ("Stride", "ClawB", 0.85, 95.0)):          # a thin leg on a neat hoof
            leg = rib(f"{w}{k}_{i}", f"Hind{k}", [K.along(low, t)[0], V(r0, 10.0 * up, -56.0), V(r0 + (6.0 if w == "Stride" else 0.0), 10.0 * up, -72.0), V(r0 - s, 9.0 * up, -98.0)], (5.0, 1.8), 5.0, sway=WALK)
            limbs.append(leg)
            limbs.append(rib(f"{c}{k}_{i}", leg["name"], [K.along(leg, 0.98)[0], V(r0 - 6.0 - s, 9.6 * up, -103.0)], (2.8, 2.8), 3.6))
for k, a in enumerate(K.angles(N)):          # legs with some width, or they are under a pixel in the game (view.py --in-game)
    K.stout([f"Stride{k}_0", f"Stride{k}_1", f"Prop{k}_0", f"Prop{k}_1"], limbs, membranes, a, (6.2, 4.2), every=5.5)
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}", "Wake{k}"] + [f"{w}{{k}}_{i}" for w in ("Mask", "Case", "Flank", "Claw", "ClawB") for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "up a dam, for the salt.", grow=[("stream", "Stride{k}_0", 0.6, (0.5, 0.0, -1.0), 6.0)]),
    "Charge": K.form(limbs, N, "a hundred left, once.", grow=[("blade", "Prop{k}_0", 0.6, (1.0, 0.0, -0.3), 5.0)], thorns=["Stride{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "a deep, thoughtful belly.", grow=[("prop", "Hind{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "count the winters.", grow=[("thread", "Fore{k}", 0.7, (1.0, 0.0, 0.3), 10.0)]),
}


SPEC = {
    "species": "Capra",
    "premise": "Two Alpine ibex, brow to brow.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 30.5,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Alpine ibex (Capra ibex)", "kept": ["two ibex facing, long straight faces touching", "two horns each, sweeping up and back like scimitars, and a beard", "a level back, a deep belly, a little tail flipped up, four thin legs"],
              "changed": ["the heart is between their noses", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 20.0, "attack": "whip", "turn_rate": 5.0, "speed_ease": 1.4, "feel": "Step. Stand on nothing. Lick the wall."},
}
