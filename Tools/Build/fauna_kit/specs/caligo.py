"""The Caligo: an owl butterfly, brown and quiet, and it is looking at you with its back.

THE REAL ANIMAL (Caligo memnon): it flies at dusk, low, in short hops, and spends the day on a tree trunk with its wings shut. On the hind wing is an eye the size of a coin: a black pupil, a yellow ring, a dark ring round that, and a white glint in just the place where a real one would have it. A lizard that has run up the trunk to eat it stops there and thinks. It drinks from rotten bananas.
THE HYPERSEA'S: N = 2. Four very broad round wings, and on each hind wing one huge eye: a solid pupil, a ring, a wider ring, and a glint. A thin body, and two feelers with a knob on the end.

PRISMS: 2 on each fore wing (4) + 3 round the rim of each hind wing (6) + 1 sting = 11.
MOTION (science): a slow open and a slow shut. The eyes go with it.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 104.0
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -10.0], [0, 0, -86.0], [0, 0, -LONG]], girth=(1.6, 0.9), design="core", step=2.8)

BEAT = {"dir": [0, 1, 0], "amp": 24.0, "waves": 0.12, "pow": 1.1}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 14.0], [0, 0, -LONG - 24.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

S = 26.0
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z - S)
    U = lambda r, z, a=a: K.lifted(r, a, z - S, 0.10 * r)
    flat = K.polar(1.0, a + math.pi / 2, 0.0)
    body = rib(f"Side{k}", None, [P(1.8, 24.4), P(7.0, 23.0), P(6.6, 17.0), P(3.6, 13.0), P(6.4, 4.0), P(3.2, -4.0), P(4.4, -20.0), P(0.8, -44.0)], (2.6, 2.0), 4.0)          # thin
    limbs.append(body)
    horn = rib(f"Horn{k}", None, [P(1.8, 24.4), P(8.0, 36.0), P(16.0, 47.0), P(20.0, 52.0)], (1.4, 1.4), 4.0)          # a feeler
    limbs.append(horn)
    limbs.append(rib(f"Knob{k}", f"Horn{k}", [K.along(horn, 0.97)[0]] + [P(*q) for q in loop(21.0, 54.0, 1.8, 3.0, 7)], (2.0, 2.0), 1.8))
    e = K.along(body, 0.20)[0]
    fore = rib(f"ForeSail{k}", f"Side{k}", [e] + [U(*q) for q in ((26.0, 28.0), (52.0, 40.0), (74.0, 42.0), (87.0, 34.0), (89.0, 22.0), (82.0, 8.0))], (3.2, 2.0), 5.4, sway=BEAT)
    fhem = rib(f"ForeHem{k}", f"Side{k}", [K.along(body, 0.34)[0]] + [U(*q) for q in ((22.0, 1.0), (42.0, -4.0), (62.0, -5.0), (74.0, 0.0), (82.0, 7.0))], (2.0, 1.4), 5.4, sway=BEAT)
    e = K.along(body, 0.46)[0]
    hind = rib(f"HindSail{k}", f"Side{k}", [e] + [U(*q) for q in ((26.0, -6.0), (50.0, -10.0), (68.0, -20.0), (76.0, -38.0), (70.0, -58.0), (54.0, -72.0), (36.0, -76.0))], (2.8, 2.0), 5.4, sway=BEAT)
    hhem = rib(f"HindHem{k}", f"Side{k}", [K.along(body, 0.62)[0]] + [U(*q) for q in ((8.0, -26.0), (10.0, -42.0), (14.0, -58.0), (22.0, -71.0), (35.0, -76.0))], (2.0, 1.4), 5.4, sway=BEAT)
    limbs += [fore, fhem, hind, hhem]
    membranes += [K.web(fore, fhem, 2), K.web(hind, hhem, 2)]
    prisms += K.plates(fhem, (0.42, 0.72), (0.5, 2.0, 5.0)) + K.plates(hind, (0.40, 0.62, 0.84), (0.5, 2.0, 5.0))
    def ring(name, rr, host, x, girth, step, r0=43.0, z0=-40.0):          # a ring that lies flat in the wing
        pts = [U(r0 + rr * math.cos(0.675 + q * 2 * math.pi / 12), z0 + rr * math.sin(0.675 + q * 2 * math.pi / 12)) for q in range(13)]
        return rib(name, host, [x] + pts, (girth, girth), step, normal=flat)
    def near(host, r0, z0):          # the strand between two rings runs straight
        return min((K.along(host, 0.01 * q)[0] for q in range(1, 100)), key=lambda p: sum((p[h] - U(r0, z0)[h]) ** 2 for h in range(3)))
    outer = ring(f"Ring{k}_0", 21.0, f"HindSail{k}", near(hind, 69.0, -19.0), 3.0, 4.4)
    inner = ring(f"Ring{k}_1", 13.5, f"Ring{k}_0", near(outer, 59.4, -26.9), 3.0, 3.6)
    pupil = ring(f"Ring{k}_2", 7.4, f"Ring{k}_1", near(inner, 53.5, -31.6), 3.0, 3.0)
    dot = ring(f"Ring{k}_3", 2.0, f"Ring{k}_2", near(pupil, 48.8, -35.4), 2.6, 1.8)
    limbs += [outer, inner, pupil, dot]
    membranes += [K.web(pupil, dot, 2)]
membranes.append(K.web("Side0", "Side1", 2))
prisms.append(K.sting(tail, -LONG - 23.6, 5.0))
SKIN = ["Horn{k}", "Knob{k}", "ForeHem{k}", "HindHem{k}"] + [f"Ring{{k}}_{i}" for i in range(4)]
FORMS = {
    "Time": K.form(limbs, N, "a short low hop, at dusk.", grow=[("stream", "ForeSail{k}", 0.95, (0.5, 0.0, -1.0), 16.0)]),
    "Charge": K.form(limbs, N, "you stopped to look back at it. Good.", grow=[("blade", "HindSail{k}", 0.95, (1.0, 0.0, -0.3), 8.0)], thorns=["ForeSail{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "it is only a wing. You are nearly sure.", grow=[("prop", "Side{k}", 0.5, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "two eyes, and neither of them can see.", grow=[("thread", "HindSail{k}", 0.5, (1.0, 0.0, 0.3), 16.0)]),
}


SPEC = {
    "species": "Caligo",
    "premise": "Brown and quiet, and it is looking at you with its back.",
    "role": "pollinator",
    "symmetry": N,
    "lead": 32.0,
    "sway_hz": 0.8,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Owl butterfly (Caligo memnon)", "kept": ["one huge ringed eye on each hind wing", "four very broad round wings", "two feelers with a knob on the end"],
              "changed": ["no top and no underside, because there is no up", "a sting beyond the wings"], "vessel": "no hull looks back"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 16.0, "mouth_reach": 28.0, "attack": "whip", "turn_rate": 3.0, "speed_ease": 1.4, "feel": "A slow open, a slow shut. The eyes go with it."},
}
