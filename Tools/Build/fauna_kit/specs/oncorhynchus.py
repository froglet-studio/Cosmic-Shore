"""The Oncorhynchus: two pink salmon, jaw to jaw.

THE REAL ANIMAL (Oncorhynchus gorbuscha, the humpback salmon): it lives exactly two years, so a river has two nations of them, the odd years and the even ones, who have never met. A year and a half at sea as a plain silver fish, and then it smells home. On the way it stops eating for good, raises a hump out of its own back, and grows its jaws into hooks that no longer shut. The forest beside the river is partly built of it.
THE HYPERSEA'S: N = 2. Two humped fish facing, hooked jaws agape and crossing at the heart, a back that rises straight out of the head into a hump, one fin beyond it and a nub of another, and a broad square tail.

PRISMS: 4 along the belly of each (8) + 1 at the tail of each (2) + 1 sting = 11.
MOTION (science): up. Up. Smell that? Up.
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
    top = rib(f"Fore{k}", None, [P(1.8, -1.6), P(2.2, 3.6), P(8.0, 7.0), P(17.0, 8.6), P(24.0, 11.0), P(29.0, 21.0), P(38.0, 29.0), P(50.0, 30.0), P(64.0, 22.0), P(82.0, 11.0), P(100.0, 4.0), P(116.0, 1.0)], (2.6, 1.8), 5.0)          # a hook of a nose, a head, a hump
    low = rib(f"Hind{k}", None, [P(1.8, -1.6), P(7.0, 2.0), P(15.0, 1.6), P(23.0, -2.0), P(27.0, -10.0), P(31.0, -18.0), P(42.0, -23.0), P(58.0, -22.0), P(76.0, -16.0), P(94.0, -9.0), P(106.0, -7.0), K.along(top, 0.985)[0]], (2.6, 1.8), 5.0)          # the roof of an open mouth, a throat, a belly
    limbs += [top, low]
    membranes.append(K.web(top, low, 2))
    prisms += K.plates(low, (0.46, 0.57, 0.68, 0.79), (0.5, 1.9, 4.6))
    prisms += K.plates(low, (0.92,), (0.5, 1.9, 4.6))
    limbs.append(rib(f"Lamp{k}", f"Fore{k}", [K.along(top, 0.13)[0]] + [P(17.0 - 1.8 * math.cos(q * 2 * math.pi / 6), 4.4 + 1.8 * math.sin(q * 2 * math.pi / 6)) for q in range(7)], (2.2, 2.2), 2.4, normal=out))
    gum = rib(f"Prop{k}", f"Hind{k}", [K.along(low, 0.185)[0], P(16.0, -6.4), P(8.0, -9.4), P(5.4, -7.0), P(5.0, -3.6)], (2.0, 1.2), 4.0, normal=out)          # the lower jaw, and its hook
    chin = rib(f"Claw{k}", f"Hind{k}", [K.along(low, 0.27)[0], P(20.0, -16.0), P(9.0, -15.0), P(3.0, -11.0), P(4.2, -4.4)], (2.4, 1.2), 4.0, normal=out)
    limbs += [gum, chin]
    membranes.append(K.web(gum, chin, 2))
    for w, par, side, t, u, pts, back in (("Crest", "Fore", "top", 0.60, 0.70, ((70.0, 32.0), (79.0, 31.0)), (81.0, 20.0)),):          # a fin beyond the hump
        edge = top if side == "top" else low
        lead = rib(f"{w}{k}", f"{par}{k}", [K.along(edge, t)[0]] + [P(r, z) for r, z in pts], (2.6, 1.0), 5.0, normal=out)
        trail = rib(f"{w}In{k}", f"{par}{k}", [K.along(edge, u)[0], P(*back), P(pts[1][0] + 0.8, pts[1][1] * 0.94)], (1.6, 0.8), 9.0, normal=out)
        limbs += [lead, trail]
        membranes.append(K.web(lead, trail, 2))
    limbs.append(rib(f"Fringe{k}", f"Hind{k}", [K.along(low, 0.72)[0], P(82.0, -26.0), P(91.0, -27.0), P(91.0, -17.0), K.along(low, 0.84)[0]], (2.2, 1.6), 6.0, normal=out))          # and one below
    limbs.append(rib(f"Barb{k}", f"Fore{k}", [K.along(top, 0.86)[0], P(106.0, 9.0)], (3.0, 1.6), 6.0, normal=out))          # the nub
    TZ = 0.0
    for w, z0, z1 in (("Wake", 9.0, 20.0), ("Wisp", -9.0, -22.0)):          # a forked tail
        edge = rib(f"{w}{k}", f"Fore{k}", [K.along(top, 0.94)[0], P(123.0, z0), P(133.0, z1)], (2.6, 1.0), 5.0, normal=out, sway=WAG)
        notch = rib(f"{w}In{k}", f"Fore{k}", [K.along(top, 0.985)[0], P(127.0, z0 * 0.3), P(131.0, z1 * 0.95 + TZ * 0.05)], (1.8, 0.8), 5.0, normal=out, sway=WAG)
        limbs += [edge, notch]
        membranes.append(K.web(edge, notch, 2))
    for i, up in enumerate((1.0, -1.0)):
        limbs.append(rib(f"Mask{k}_{i}", f"Hind{k}", [K.along(low, 0.44)[0], V(34.0, 8.0 * up, -14.0), V(44.0, 15.0 * up, -18.0)], (3.4, 1.2), 5.0, sway=WALK))          # a side fin
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}", "Fringe{k}"] + [f"{w}{{k}}_{i}" for w in ("Mask",) for i in range(2)]
FORMS = {
    "Time": K.form(limbs, N, "up. up.", grow=[("stream", "Crest{k}", 0.6, (0.5, 0.0, -1.0), 5.0)]),
    "Charge": K.form(limbs, N, "jaws that no longer shut.", grow=[("blade", "Mask{k}_1", 0.4, (1.0, 0.0, -0.3), 5.0)], thorns=["Mask{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "what it is made of.", grow=[("prop", "Hind{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "smell that? up.", grow=[("thread", "Fore{k}", 0.6, (1.0, 0.0, 0.3), 8.0)]),
}


SPEC = {
    "species": "Oncorhynchus",
    "premise": "Two pink salmon, jaw to jaw, humped and hooked.",
    "role": "predator",
    "symmetry": N,
    "lead": 34.0,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Pink salmon (Oncorhynchus gorbuscha)", "kept": ["two humped fish facing, hooked jaws agape and crossing", "a back that rises straight out of the head into a hump", "one fin beyond it and a nub of another, a broad square tail"],
              "changed": ["the heart is between their mouths", "a sting between the two of them"], "vessel": "no hull is a pair"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 13.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.0, "speed_ease": 1.4, "feel": "Up. Up. Smell that? Up."},
}
