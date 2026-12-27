"""The Stethacanthus: a small shark with an ironing board on its back, and here one on its front as well.

THE REAL ANIMAL (Stethacanthus altonensis): a shark of the coal seas. Its back fin was not a fin but a flat-topped anvil covered in teeth, with more teeth on the top of its head to match. Only the males had it. You may draw your own conclusions, and people have.
THE HYPERSEA'S: N = 2. In one plane, two anvils, each a narrow stem that opens into a wide flat brush set with teeth. In the other, two broad side fins each with a long whip. A blunt head and a crescent tail.

PRISMS: 2 along the top of each anvil (4) + 3 down each side (6) + 1 sting = 11.
MOTION (science): the tail does the work; the anvils do not bend, which is the point of them, whatever the point is.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 128.0
FORE = {"dir": [0, 0, 1], "amp": 4.0, "waves": 0.2, "pow": 1.4}
HIND = {"dir": [0, 0, 1], "amp": 2.4, "waves": 0.2, "pow": 1.4, "phase": 2.6}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}


def loop(r, z, rr, rz, n=10):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def MID(p, q):
    return [(x + y) / 2 for x, y in zip(p, q)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -42.0], [0, 0, -84.0], [0, 0, -LONG]], girth=(2.2, 0.9), design="core", step=2.8)

BEAT = {"dir": [1, 0, 0], "amp": 7.0, "waves": 0.3, "pow": 1.3}
WHIP = {"dir": [0, 0, 1], "amp": 5.0, "waves": 0.8, "pow": 1.5}
STIFF = {"dir": [1, 0, 0], "amp": 0.8, "waves": 0.2, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 6.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 14.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    Q = lambda r, z, a=a: K.polar(r, a + math.pi / 2, z - S)          # the other plane: the side fins, and the width of the body
    side = rib(f"Side{k}", None, [P(1.8, 12.4), P(1.0, 24.0), P(6.0, 25.0), P(10.4, 17.0), P(12.6, 4.0), P(13.6, -16.0), P(11.4, -42.0), P(7.4, -66.0), P(3.6, -88.0), P(2.4, -100.0)], (2.3, 1.8), 2.4)
    flank = rib(f"Case{k}", None, [Q(1.8, 12.4), Q(1.0, 23.0), Q(6.6, 22.0), Q(10.8, 12.0), Q(12.0, -4.0), Q(11.0, -26.0), Q(7.6, -54.0), Q(4.0, -80.0), Q(2.4, -100.0)], (2.2, 1.7), 2.6)
    limbs += [side, flank]
    limbs.append(rib(f"Lamp{k}", f"Case{k}", [K.along(flank, 0.20)[0]] + [Q(*q) for q in loop(9.0, 15.0, 1.6, 1.9, 8)], (1.4, 1.4), 1.0))
    for j in range(2):          # gill slits
        z = 5.0 - 4.0 * j
        limbs.append(rib(f"Slit{k}_{j}", "Core", [[0, 0, z - S], P(6.4, z + 0.6), P(10.0, z - 2.4)], (1.3, 1.0), 2.4))
    stem = [K.along(side, t)[0] for t in (0.40, 0.56)]
    front = rib(f"Vane{k}_0", f"Side{k}", [stem[0], P(20.0, -11.0), P(27.0, -8.0), P(32.0, 0.0), P(35.0, 7.0)], (2.2, 1.5), 2.2, sway=STIFF)          # the anvil: a stem that opens wide
    rear = rib(f"Vane{k}_1", f"Side{k}", [stem[1], P(20.0, -31.0), P(27.0, -35.0), P(32.0, -42.0), P(35.0, -47.0)], (2.2, 1.5), 2.2, sway=STIFF)
    flat = rib(f"Block{k}", f"Vane{k}_0", [K.along(front, 1.0)[0], P(37.4, -4.0), P(38.6, -20.0), P(37.4, -36.0), P(35.0, -47.0)], (2.8, 2.6), 2.4, sway=STIFF)          # and its flat top
    limbs += [front, rear, flat]
    membranes.append(K.web(f"Vane{k}_0", f"Vane{k}_1", 4))
    for j in range(5):          # the teeth on it
        q = K.along(flat, 0.08 + 0.21 * j)[0]
        r0, z0 = K.rz(q)[0], q[2] + S
        limbs.append(rib(f"Spike{k}_{j}", f"Block{k}", [q, P(r0 + 5.0, z0 - 1.6)], (1.7, 0.4), 2.4, sway=STIFF))
    for j in range(3):          # and the ones on its forehead to match
        q = K.along(side, 0.17 + 0.05 * j)[0]
        r0, z0 = K.rz(q)[0], q[2] + S
        limbs.append(rib(f"Crest{k}_{j}", f"Side{k}", [q, P(r0 + 3.6, z0 - 1.0)], (1.4, 0.4), 2.0))
    fin = rib(f"Fin{k}_0", f"Case{k}", [K.along(flank, 0.42)[0], Q(24.0, -10.0), Q(34.0, -20.0), Q(39.0, -32.0)], (2.2, 1.0), 2.4)
    back = rib(f"Fin{k}_1", f"Case{k}", [K.along(flank, 0.55)[0], Q(18.0, -28.0), Q(28.0, -30.0), Q(39.0, -32.0)], (1.6, 0.9), 2.6)
    whip = rib(f"Whip{k}", f"Case{k}", [K.along(flank, 0.56)[0], Q(20.0, -36.0), Q(28.0, -50.0), Q(33.0, -68.0), Q(34.0, -90.0)], (1.3, 0.4), 3.0, sway=WHIP)          # the long whip behind each fin
    limbs += [fin, back, whip]
    membranes.append(K.web(f"Fin{k}_0", f"Fin{k}_1", 2))
    lobe = rib(f"Fluke{k}_0", f"Side{k}", [K.along(side, 0.985)[0], P(12.0, -103.0), P(24.0, -113.0), P(33.0, -128.0)], (2.2, 0.8), 2.4, sway=BEAT)
    trail = rib(f"Fluke{k}_1", f"Side{k}", [K.along(side, 0.995)[0], P(7.0, -110.0), P(17.0, -116.0), P(33.0, -128.0)], (1.6, 0.8), 2.6, sway=BEAT)
    limbs += [lobe, trail]
    membranes.append(K.web(f"Fluke{k}_0", f"Fluke{k}_1", 2))
    prisms += K.plates(flat, (0.30, 0.70), (0.5, 2.2, 4.8)) + K.plates(side, (0.62, 0.72, 0.82), (0.5, 2.0, 4.6))
membranes += [K.web("Side0", "Side1", 2)]
prisms.append(K.sting(tail, -LONG - 15.6, 5.0))
SKIN = ["Lamp{k}"] + [f"Slit{{k}}_{j}" for j in range(2)] + [f"Crest{{k}}_{j}" for j in range(3)] + [f"Spike{{k}}_{j}" for j in (1, 3)] + ["Fin{k}_1", "Fluke{k}_1"]
FORMS = {
    "Time": K.form(limbs, N, "the anvil was there first.", grow=[("stream", "Fluke{k}_0", 0.95, (0.5, 0.0, -1.0), 16.0)]),
    "Charge": K.form(limbs, N, "there are teeth on the furniture.", grow=[("blade", "Block{k}", 0.5, (1.0, 0.0, -0.3), 7.0)], thorns=["Fin{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "something was ironed on it, and then eaten.", grow=[("prop", "Side{k}", 0.55, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "it has been measuring you for shelves.", grow=[("thread", "Whip{k}", 0.95, (1.0, 0.0, 0.3), 22.0)]),
}


SPEC = {
    "species": "Stethacanthus",
    "premise": "Only the males had one. It was not for ironing.",
    "role": "predator",
    "symmetry": N,
    "lead": 11.6,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Stethacanthus altonensis, Carboniferous", "kept": ["an anvil on its back, its flat top set with teeth", "teeth on its forehead to match", "a whip behind each side fin"],
              "changed": ["an anvil on both sides, because there is no up", "a sting between the tail lobes"], "vessel": "no hull carries an anvil"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 22.0, "mouth_reach": 30.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 1.4, "feel": "Cruise. Bank. Show it the anvil."},
}
