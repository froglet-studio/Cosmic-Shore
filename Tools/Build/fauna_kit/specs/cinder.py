"""The Cinder: a magpie. Short round wings with a pale window in every long feather, and a tail like a great stepped wedge, longer than the bird.

THE REAL ANIMAL (Pica pica): one of the few animals that knows itself in a mirror. In flight the wings open into two pale fans with dark edges, and the long tail trails behind in steps.
THE HYPERSEA'S: N = 2, seen from above. It was a three-sided sketch of a hawk, then a frigatebird until the Fregata was drawn; it keeps its thirteen prisms.

PRISMS: 3 on the front edge, 2 on the rear hem, 1 on the tail, a side (12) + 1 sting = 13.
MOTION (science): four quick beats and a glide; the tail opens to brake and shuts to go.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 30.0
STROKE = {"dir": [1, 0, 0], "amp": 9.0, "waves": 0.35, "pow": 1.6}
FAN = {"dir": [1, 0, 0], "amp": 2.0, "waves": 0.2, "pow": 1.4}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.6, "pow": 1.8}


def loop(r, z, rr, rz, n=8):
    """A closed ring of (r, z) round a centre, starting at the side nearest the axis."""
    return [(r - rr * math.cos(2 * math.pi * i / n), z + rz * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -10.0], [0, 0, -20.0], [0, 0, -LONG]], girth=(1.5, 0.8), design="core", step=2.8)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 28.0], [0, 0, -LONG - 54.0]], girth=(0.5, 0.15), design="spar", step=3.2, sway=SWING)
limbs, membranes, prisms = [tail], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    U = lambda r, z, h=0.10, a=a: K.lifted(r, a, z - 6.0, h * r)
    crown = rib(f"Crown{k}", None, [P(0.3, -1.8), P(0.3, 4.0), P(2.6, 3.4), P(3.9, 0.4), P(3.6, -3.6), P(3.4, -7.0)], (1.3, 1.1), 1.5)
    bill = rib(f"Bill{k}", f"Crown{k}", [K.along(crown, 0.34)[0], P(1.5, 6.4), P(0.9, 9.4), P(0.2, 11.0)], (1.2, 0.8), 1.3)
    lamp = rib(f"Lamp{k}", f"Crown{k}", [K.along(crown, 0.60)[0]] + [P(*q) for q in loop(2.1, 0.6, 0.7, 0.8)], (0.9, 0.9), 0.7)
    side = rib(f"Side{k}", "Core", [P(0.8, -5.0), P(5.2, -8.0), P(7.0, -14.0), P(6.2, -21.0), P(3.6, -27.0), P(1.4, -LONG + 0.4)], (1.5, 1.1), 1.9)
    hoops = [K.hoop(f"Hoop{k}_{j}", side, a, (-9.0, -15.0, -22.0)[j], 0.95, (1.0, 1.0), 2.6) for j in range(3)]
    lead = rib(f"Pinion{k}", "Core", [P(0.6, -8.6), U(8.0, -1.6), U(16.0, 1.6), U(23.0, 0.8), U(28.0, -2.4)], (2.0, 1.4), 2.2, sway=STROKE)          # the arm, dark
    rear = rib(f"Strake{k}", "Core", [P(0.6, -24.0), U(8.0, -20.6), U(16.0, -20.0), U(23.0, -18.0), U(28.0, -3.4)], (1.3, 0.9), 2.2, sway=STROKE)
    limbs += [crown, bill, lamp, side] + hoops + [lead, rear]
    membranes.append(K.web(lead, rear, 4))
    for j in range(6):          # the hand: six long round-ended feathers, each a dark rim round a pale window
        b = 0.62 - 0.40 * j
        L = (22.0, 27.0, 29.0, 28.0, 25.0, 20.0)[j]
        w = 2.5
        E = lambda u, s, b=b, L=L: U(28.0 - 0.9 * j + L * u * math.cos(b) - s * w * math.sin(b), -3.2 - 2.4 * j + L * u * math.sin(b) + s * w * math.cos(b))
        limbs.append(rib(f"Quill{k}_{j}", f"Strake{k}", [K.along(rear, 0.98 - 0.062 * j)[0], E(0.16, 0.7), E(0.55, 1.0), E(0.88, 0.9), E(1.0, 0.0), E(0.88, -0.9), E(0.55, -1.0), E(0.20, -0.7)], (1.0, 0.9), 2.6, sway=dict(STROKE, phase=-0.12 * j)))
    edge = [P(0.6, -LONG + 5.0), P(4.0, -LONG - 1.0)]
    for r, z in ((7.6, 12.0), (7.0, 20.0), (5.8, 28.0), (4.2, 36.0), (2.2, 43.0)):          # the tail, in steps
        edge += [P(r, -LONG - z), P(r - 1.5, -LONG - z - 0.8)]
    vane = rib(f"Fork{k}", "Core", edge + [P(0.3, -LONG - 46.0)], (1.4, 0.9), 2.0, sway=FAN)
    limbs.append(vane)
    prisms += K.plates(lead, (0.30, 0.56, 0.82), (0.5, 1.7, 3.8)) + K.plates(rear, (0.30, 0.55), (0.5, 1.6, 3.6)) + K.plates(vane, (0.34,), (0.5, 1.6, 3.6))
membranes += [K.web("Crown0", "Crown1", 2), K.web("Side0", "Side1", 2), K.web("Fork0", "Fork1", 2)]
prisms.append(K.sting(tail, -LONG - 53.6, 5.0))
SKIN = ["Strake{k}", "Side{k}", "Crown{k}", "Bill{k}", "Lamp{k}"] + [f"Quill{{k}}_{j}" for j in range(6)] + [f"Hoop{{k}}_{j}" for j in range(3)]
FORMS = {
    "Time": K.form(limbs, N, "it was here a moment ago. So was your spoon.", grow=[("stream", "Fork{k}", 0.97, (0.3, 0.0, -1.0), 26.0)]),
    "Charge": K.form(limbs, N, "it has decided that is a shiny thing you have.", grow=[("blade", "Strake{k}", 0.45, (0.1, 0.0, -1.0), 9.0)], thorns=["Pinion{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "well fed, well dressed, and on the best branch.", grow=[("prop", "Strake{k}", 0.30, (0.1, 0.0, -1.0), 7.0)]),
    "Space": K.form(limbs, N, "one of it is over there. That is two.", grow=[("thread", "Pinion{k}", 0.97, (0.5, 0.0, -1.0), 28.0)]),
}


SPEC = {
    "species": "Cinder",
    "premise": "Black, white, and a tail longer than its own argument. It knows itself in a mirror and approves.",
    "role": "omnivore",
    "symmetry": N,
    "lead": 12.6,
    "sway_hz": 1.3,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Eurasian magpie (Pica pica)", "kept": ["a stepped wedge of a tail longer than the body", "short round wings with pale windows", "a stout straight bill"],
              "changed": ["no up: two faces the same", "a sting past the tail"], "vessel": "no hull collects spoons"},
    "possession": {"top_speed": 40.0, "mouth_reach": 40.0, "attack": "whip", "turn_rate": 4.6, "speed_ease": 1.8, "feel": "Four quick beats and a glide. The tail opens, and it has stopped."},
    "spindles": [core] + limbs,
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
}
