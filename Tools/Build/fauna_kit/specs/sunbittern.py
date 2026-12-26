"""The Sunbittern: a thin-necked bird that opens its wings and shows you two setting suns.

THE REAL ANIMAL (Eurypyga helias): a quiet barred bird of forest streams, until something comes too close to the nest.
THE HYPERSEA'S: N = 2, seen from above. The Butterfly has spots because it is a butterfly; this one is hiding a sunset.

PRISMS: 4 along the front of the wing a side, + 1 sting = 9.
MOTION (science): it holds the wings wide open and tips them, so that the suns flash.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 66.0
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -20.0], [0, 0, -42.0], [0, 0, -LONG]], girth=(1.8, 0.9), design="core", step=2.8)

BEAT = {"dir": [0.2, 1, 0], "amp": 8.0, "waves": 0.2, "pow": 1.5}
STILL = {"dir": [0, 1, 0], "amp": 0.5, "waves": 0.2, "pow": 1.4}
VANE = {"dir": [0.3, 1, 0], "amp": 1.6, "waves": 0.2, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 14.0], [0, 0, -LONG - 30.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 6.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    cap = rib(f"Cap{k}", None, [P(1.8, 4.2), P(3.6, 2.8), P(3.4, 6.2), P(1.7, 8.8), P(1.2, 14.0), P(0.2, 21.0)], (1.6, 1.3), 1.5)          # a small head and a dagger of a bill
    lamp = rib(f"Lamp{k}", f"Cap{k}", [K.along(cap, 0.18)[0]] + [P(*q) for q in loop(2.9, 4.0, 1.0, 1.1, 7)], (1.5, 1.4), 1.0)
    side = rib(f"Side{k}", None, [P(1.8, 4.2), P(1.6, -4.0), P(1.6, -11.0), P(3.6, -16.0), P(5.8, -23.0), P(5.8, -33.0), P(4.0, -41.0), P(2.4, -46.0)], (1.6, 1.2), 2.0)          # the thin neck, then the body
    limbs += [cap, lamp, side]
    lead = rib(f"Sail{k}", f"Side{k}", [K.along(side, 0.36)[0], P(9.0, -13.4), P(17.0, -9.0), P(26.0, -7.4), P(35.0, -10.4), P(41.0, -17.0)], (2.1, 1.2), 2.1, sway=BEAT)
    hem = rib(f"Hem{k}", f"Side{k}", [K.along(side, 0.80)[0], P(12.0, -39.0), P(22.0, -40.6), P(32.0, -37.0), P(39.6, -29.0), P(41.0, -17.0)], (1.2, 0.9), 2.1, sway=BEAT)
    limbs += [lead, hem]
    membranes.append(K.web(lead, hem, 6))
    for j in range(9):          # feather tips past the hem
        p = K.along(hem, 0.16 + 0.095 * j)[0]
        c = P(10.0, -16.0)
        n = math.dist(p, c)
        q = [p[i] + (p[i] - c[i]) * (4.4 + 0.25 * j) / n for i in range(3)]
        limbs.append(rib(f"Plume{k}_{j}", f"Hem{k}", [p, [p[i] * 0.5 + q[i] * 0.5 for i in range(3)], q], (1.5, 0.9), 1.6, sway=VANE))
    for j, (r, z, w) in enumerate(((17.0, -24.6, 5.4), (31.0, -22.0, 5.0))):          # the suns: a disc inside a ring, with a dark bar beyond
        root = hem
        e = min((K.along(root, i / 90)[0] for i in range(91)), key=lambda p: math.dist(p, P(r, z - 16)))
        limbs.append(rib(f"Sun{k}_{j}", f"Hem{k}", [e, P(r, z - w)] + [P(r + w * math.sin(u * 2 * math.pi / 12), z - w * math.cos(u * 2 * math.pi / 12)) for u in range(1, 13)], (1.0, 2.0), 1.6, sway=STILL))
        limbs.append(rib(f"Disc{k}_{j}", f"Sun{k}_{j}", [P(r, z - w), P(r, z - w * 0.45)] + [P(r + w * 0.45 * math.sin(u * 2 * math.pi / 7), z - w * 0.45 * math.cos(u * 2 * math.pi / 7)) for u in range(1, 8)], (0.8, 2.0), 1.6, sway=STILL))
    for j in range(4):          # a square barred tail
        x = 1.6 + 2.5 * j
        limbs.append(rib(f"Quill{k}_{j}", f"Side{k}", [K.along(side, 0.97 - 0.02 * j)[0], P(x + 0.8, -56.0), P(x * 1.35 + 0.6, -67.0 + 0.5 * j)], (1.5, 2.2), 2.4, sway=STILL))
    for j in range(2):
        z = -53.0 - 6.4 * j
        limbs.append(rib(f"Bar{k}_{j}", "Core", [[0, 0, z - S], P(5.4, z), P(10.2 + 1.6 * j, z + 0.6)], (1.9, 1.7), 2.4, sway=STILL))
    prisms += K.plates(lead, (0.28, 0.46, 0.64, 0.82), (0.5, 1.7, 3.8))
membranes += [K.web("Side0", "Side1", 2), K.web("Cap0", "Cap1", 2)]
prisms.append(K.sting(tail, -LONG - 29.6, 5.0))
SKIN = ["Lamp{k}", "Sun{k}_0", "Sun{k}_1", "Disc{k}_0", "Disc{k}_1", "Bar{k}_0", "Bar{k}_1"]
FORMS = {
    "Time": K.form(limbs, N, "two suns go down and come up again.", grow=[("stream", "Sail{k}", 0.7, (0.5, 0.0, -1.0), 14.0)]),
    "Charge": K.form(limbs, N, "this is the warning. It is also the whole attack.", grow=[("blade", "Side{k}", 0.4, (1.0, 0.0, -0.3), 4.0)], thorns=["Sail{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "broad wings, held open like a book.", grow=[("prop", "Side{k}", 0.4, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "sunset, and then more sunset.", grow=[("thread", "Hem{k}", 0.6, (1.0, 0.0, 0.3), 18.0)]),
}


SPEC = {
    "species": "Sunbittern",
    "premise": "It keeps two sunsets under its coat for emergencies.",
    "role": "predator",
    "symmetry": N,
    "lead": 15.2,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Sunbittern (Eurypyga helias)", "kept": ["a sun on each half of each wing", "a thin neck and a dagger bill", "a square barred tail"],
              "changed": ["no up: two faces the same", "a sting past the tail"], "vessel": "no hull is a disguise with a sunset in it"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 22.0, "mouth_reach": 12.0, "attack": "whip", "turn_rate": 3.8, "speed_ease": 1.4, "feel": "Glide with everything open. Tip to flash."},
}


K.solid(SPEC, hoops=4, line=False)          # drawn flat, then given its thickness
