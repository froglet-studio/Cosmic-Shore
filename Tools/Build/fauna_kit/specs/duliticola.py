"""The Duliticola: a trilobite beetle, who decided not to grow up and has the armour to keep it that way.

THE REAL ANIMAL (Duliticola hoiseni and her kin): from the forest floors of Borneo and Malaya. The female never becomes a beetle. She stays in the shape of a grub all her life, flat, black and orange, in plates like a trilobite's with a row of spikes down each side, and draws her tiny head right in under the front shield when spoken to. The male is an ordinary beetle a tenth of her length. He was not matched to her until 1925.
THE HYPERSEA'S: N = 2. In one plane, a great blunt three-cornered shield with a very small head peeping out of it, two broad plates, and then a long narrow run of hoops, each with a spike at the side. In the other, six short legs and a line of studs.

PRISMS: 1 at the edge of each big plate (6) + 2 on the hoops of each side (4) + 1 sting = 11.
MOTION (science): she walks like a small tank with nowhere to be.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 112.0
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -28.0], [0, 0, -64.0], [0, 0, -LONG]], girth=(2.0, 0.9), design="core", step=2.8)

TREAD = {"dir": [0, 0, 1], "amp": 5.0, "waves": 0.2, "pow": 1.2}
WAG = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 16.0], [0, 0, -LONG - 26.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 18.0
def on(m, z):
    """The point of a limb nearest height z."""
    return min((K.along(m, i / 160.0)[0] for i in range(161)), key=lambda p: abs(p[2] + S - z))
def plate(k, P, name, inner, outer, spike, spine):
    """One plate of the armour: a front edge, a hind edge, and a corner drawn out into a spike."""
    (z0, z1), (r, zr0, zr1), (rs, zs) = inner, outer, spike
    front = rib(f"{name}{k}", f"Spine{k}", [on(spine, z0), P(0.55 * r, z0 + 0.3 * (zr0 - z0)), P(r, zr0), P(rs - 1.0, 0.45 * zr0 + 0.55 * zs), P(rs, zs)], (2.3, 0.6), 3.4)
    rear = rib(f"{name}Hem{k}", f"Spine{k}", [on(spine, z1), P(0.55 * r, z1 + 0.3 * (zr1 - z1)), P(r, zr1), P(rs, zs)], (1.7, 0.6), 3.6)
    membranes.append(K.web(front, rear, 2))
    return [front, rear]
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z - S)          # the other plane: the legs and the studs
    spine = rib(f"Spine{k}", None, [P(1.8, 16.4), P(2.4, 0.0), P(2.2, -50.0), P(1.0, -100.0)], (1.5, 0.9), 6.0)
    limbs.append(spine)
    face = rib(f"Face{k}", None, [P(1.8, 16.4), P(3.6, 30.0), P(4.4, 35.0), P(3.0, 40.0), P(0.3, 42.0)], (1.8, 1.3), 2.4)          # a very small head
    limbs.append(face)
    limbs.append(rib(f"Feeler{k}", f"Face{k}", [K.along(face, 0.84)[0], P(6.4, 44.0), P(8.4, 47.0)], (1.4, 0.8), 2.4))
    shield = rib(f"Shield{k}", f"Face{k}", [K.along(face, 0.50)[0], P(9.0, 32.0), P(18.0, 23.0), P(28.0, 10.0), P(37.0, -4.0)], (2.6, 0.8), 3.0)          # the great three-cornered shield
    hem = rib(f"ShieldHem{k}", f"Spine{k}", [on(spine, -1.0), P(14.0, -2.0), P(28.0, -3.0), P(37.0, -4.0)], (1.8, 0.8), 3.4)
    limbs += [shield, hem]
    membranes.append(K.web(shield, hem, 2))
    prisms += K.plates(shield, (0.80,), (0.5, 1.9, 4.4))
    ps = plate(k, P, "Plate", (-5.0, -19.0), (34.0, -7.0, -20.0), (40.0, -23.0), spine) + plate(k, P, "Tile", (-23.0, -36.0), (31.0, -25.0, -38.0), (37.0, -41.0), spine)
    limbs += ps
    prisms += K.plates(ps[0], (0.66,), (0.5, 1.9, 4.4)) + K.plates(ps[2], (0.66,), (0.5, 1.9, 4.4))
    for j in range(8):          # the hoops, each with a spike at the side
        z0, r = -42.0 - 7.4 * j, 17.0 - 1.35 * j
        hoop = rib(f"Hoop{k}_{j}", f"Spine{k}", [on(spine, z0), P(0.6 * r, z0 - 1.0), P(r, z0 - 1.6), P(r + 7.0 - 0.4 * j, z0 - 7.0)], (2.4, 0.4), 4.0, sway=WAG)
        limbs.append(hoop)
        if j in (2, 5):
            prisms += K.plates(hoop, (0.40,), (0.5, 1.7, 3.6))
    rim = rib(f"Rim{k}", f"Spine{k}", [on(spine, -39.0), P(12.0, -39.6), P(17.0, -44.0), P(12.0, -72.0), P(6.0, -98.0), on(spine, -99.6)], (1.4, 0.9), 4.6, sway=WAG)          # the edge the hoops run out to
    keel = rib(f"Keel{k}", f"Spine{k}", [on(spine, -39.0), on(spine, -99.6)], (0.8, 0.8), 12.0, sway=WAG)
    limbs += [rim, keel]
    membranes.append(K.web(keel, rim, 2))
    flank = rib(f"Case{k}", None, [Q(1.8, 16.4), Q(6.4, 8.0), Q(7.0, -14.0), Q(6.0, -40.0), Q(4.0, -76.0), Q(1.0, -100.0)], (1.9, 1.4), 7.0)
    limbs.append(flank)
    for j in range(3):          # six short legs
        q = K.along(flank, 0.08 + 0.11 * j)[0]
        z0 = q[2] + S
        limbs.append(rib(f"Stub{k}_{j}", f"Case{k}", [q, Q(14.0, z0 + 2.0), Q(20.0, z0 - 3.0)], (2.2, 0.8), 3.0, sway=dict(TREAD, phase=2.1 * j + 3.1 * k)))
membranes.append(K.web("Face0", "Face1", 2))
prisms.append(K.sting(tail, -LONG - 25.6, 5.0))
SKIN = ["Case{k}", "Feeler{k}", "ShieldHem{k}", "PlateHem{k}", "TileHem{k}", "Rim{k}", "Keel{k}"] + [f"Stub{{k}}_{j}" for j in range(3)] + [f"Hoop{{k}}_{j}" for j in (1, 3, 4, 6, 7)]
FORMS = {
    "Time": K.form(limbs, N, "the shield has gone by. There are eight hoops still to come.", grow=[("stream", "Hoop{k}_7", 0.95, (0.5, 0.0, -1.0), 18.0)]),
    "Charge": K.form(limbs, N, "a spike to a plate, and no gaps.", grow=[("blade", "Plate{k}", 0.95, (1.0, 0.0, -0.3), 7.0)], thorns=["Tile{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "she is not going to be a beetle. She has said so.", grow=[("prop", "Shield{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "a very small head, somewhere under all this.", grow=[("thread", "Shield{k}", 0.95, (1.0, 0.0, 0.3), 20.0)]),
}


SPEC = {
    "species": "Duliticola",
    "premise": "She decided not to grow up. She has the armour to keep it that way.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 29.4,
    "sway_hz": 0.4,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Trilobite beetle (Duliticola)", "kept": ["a great three-cornered shield with a tiny head", "broad plates, then a narrow run of hoops", "a spike at the side of every plate"],
              "changed": ["spikes left and right, legs above and below", "a sting past the last hoop"], "vessel": "no hull refuses to grow up"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 8.0, "mouth_reach": 14.0, "attack": "whip", "turn_rate": 2.0, "speed_ease": 1.4, "feel": "Tread. Pull the head in. Tread."},
}
