"""The Edestus: a shark with a pair of pinking shears where the mouth goes.

THE REAL ANIMAL (Edestus heinrichi): other sharks drop their old teeth. This one kept them, on two curved blades, one in the upper jaw and one in the lower, and pushed new ones up from behind until the old ones stuck out in front of its face. For a hundred years people found the blades and could not agree which end of the animal they came from. It lived in the seas over Illinois, and it did not bite so much as saw.
THE HYPERSEA'S: N = 2. In one plane, two blades that curl apart ahead of the snout with great triangular saw teeth along the inner edge of each, a heavy streamlined body, a tall fin above and its twin below and a crescent of a tail. In the other, a narrow back and two long swept side fins.

PRISMS: 3 on each edge of the body (6) + 1 on each tall fin (2) + 1 on each side fin (2) + 1 sting = 11.
MOTION (science): open. Swim forward. Close.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 186.0
FORE = {"dir": [0, 0, 1], "amp": 3.8, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.4, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -30.0], [0, 0, -130.0], [0, 0, -LONG]], girth=(2.0, 0.9), design="core", step=2.8)

FAN = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.2}
SNIP = {"dir": [0, 0, 1], "amp": 2.0, "waves": 0.2, "pow": 1.2}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 16.0], [0, 0, -LONG - 26.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 24.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z - S)          # the other plane: the back and the side fins
    edge = rib(f"Side{k}", None, [P(1.8, 22.4), P(13.0, 28.0), P(20.0, 12.0), P(23.0, -8.0), P(22.0, -32.0), P(16.0, -60.0), P(9.0, -86.0), P(4.4, -108.0), P(3.6, -120.0)], (2.8, 1.8), 3.8)
    limbs.append(edge)
    prisms += K.plates(edge, (0.32, 0.46, 0.60), (0.5, 2.1, 5.2))
    jaw = rib(f"Shear{k}", f"Side{k}", [K.along(edge, 0.10)[0], P(17.0, 36.0), P(17.0, 46.0), P(20.0, 55.0), P(27.0, 63.0), P(37.0, 69.4)], (3.4, 2.2), 2.8, sway=SNIP)          # one blade of the shears
    limbs.append(jaw)
    zig = [K.along(jaw, 0.14)[0]]          # its teeth, cut into the inner edge
    for j in range(15):
        u = 0.17 + 0.052 * j
        q, e = K.along(jaw, u)[0], K.along(jaw, u + 0.03)[0]
        r0, z0, dr, dz = K.rz(q)[0], q[2] + S, K.rz(e)[0] - K.rz(q)[0], e[2] - q[2]
        n = math.hypot(dr, dz)
        L = 11.5 if j % 2 else 1.6
        zig.append(P(max(0.6, r0 - L * dz / n), z0 + L * dr / n))
    limbs.append(rib(f"Saw{k}", f"Shear{k}", zig + [K.along(jaw, 0.985)[0]], (2.0, 1.4), 2.0, sway=SNIP))
    limbs.append(rib(f"Lamp{k}", f"Side{k}", [K.along(edge, 0.17)[0]] + [P(*q) for q in loop(12.0, 19.0, 2.4, 2.6, 10)], (1.8, 1.8), 1.4))
    for j in range(4):          # gill slits
        limbs.append(rib(f"Slit{k}_{j}", f"Side{k}", [K.along(edge, 0.262 + 0.022 * j)[0], P(13.0, 5.0 - 5.0 * j), P(9.0, 6.0 - 5.0 * j)], (1.2, 0.8), 3.4))
    fin = [rib(f"Fin{k}_{j}", f"Side{k}", [K.along(edge, t)[0], P(r1, z1), P(r, z)], (2.4, 0.8), 3.4, sway=FAN) for j, (t, r1, z1, r, z) in enumerate(((0.42, 40.0, -28.0, 54.0, -44.0), (0.53, 34.0, -44.0, 51.0, -48.0)))]
    limbs += fin
    membranes.append(K.web(fin[0], fin[1], 2))
    prisms += K.plates(fin[0], (0.50,), (0.5, 1.8, 4.4))
    lobe = [rib(f"Fan{k}_{j}", f"Side{k}", [K.along(edge, 0.985)[0], P(r1, z1), P(r, z)], (2.6, 0.6), 3.4, sway=FAN) for j, (r1, z1, r, z) in enumerate(((22.0, -128.0, 46.0, -154.0), (12.0, -134.0, 28.0, -144.0)))]
    limbs += lobe
    membranes.append(K.web(lobe[0], lobe[1], 2))
    flank = rib(f"Case{k}", None, [Q(1.8, 22.4), Q(11.0, 14.0), Q(15.0, -6.0), Q(12.0, -40.0), Q(5.0, -86.0), Q(2.0, -116.0)], (2.2, 1.5), 4.4)
    limbs.append(flank)
    palm = [rib(f"Palm{k}_{j}", f"Case{k}", [K.along(flank, t)[0], Q(r1, z1), Q(r, z)], (2.4, 0.7), 3.4, sway=FAN) for j, (t, r1, z1, r, z) in enumerate(((0.24, 34.0, -12.0, 54.0, -34.0), (0.36, 28.0, -26.0, 50.0, -38.0)))]
    limbs += palm
    membranes.append(K.web(palm[0], palm[1], 2))
    prisms += K.plates(palm[0], (0.50,), (0.5, 1.8, 4.4))
membranes += [K.web("Side0", "Side1", 2)]
prisms.append(K.sting(tail, -LONG - 25.6, 5.0))
SKIN = ["Case{k}", "Lamp{k}", "Palm{k}_1", "Fin{k}_1", "Fan{k}_1"] + [f"Slit{{k}}_{j}" for j in range(4)]
FORMS = {
    "Time": K.form(limbs, N, "open.", grow=[("stream", "Fan{k}_0", 0.95, (0.5, 0.0, -1.0), 16.0)]),
    "Charge": K.form(limbs, N, "it kept every tooth it ever had.", grow=[("blade", "Fin{k}_0", 0.95, (1.0, 0.0, -0.3), 8.0)], thorns=["Palm{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "it does not bite. It saws.", grow=[("prop", "Side{k}", 0.45, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "the oldest teeth arrive first.", grow=[("thread", "Fan{k}_0", 0.95, (1.0, 0.0, 0.3), 24.0)]),
}


SPEC = {
    "species": "Edestus",
    "premise": "A shark with a pair of pinking shears where the mouth goes.",
    "role": "predator",
    "symmetry": N,
    "lead": 51.6,
    "sway_hz": 1.1,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Edestus heinrichi", "kept": ["two saw-toothed blades that curl apart ahead of the snout", "a tall fin above and its twin below", "a crescent of a tail"],
              "changed": ["the blades open to both sides, because there is no up", "a sting between the lobes of the tail"], "vessel": "no hull keeps its old teeth"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 26.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 2.4, "speed_ease": 1.4, "feel": "Open. Forward. Close."},
}
