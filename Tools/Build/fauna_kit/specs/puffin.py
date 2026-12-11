"""Puffin: the stubby whirring colony bird of the murmuration, a keg with a great triangular bill.

THE REAL ANIMAL: a child draws a round keg body, a huge striped triangle of a bill, two tiny wings beaten to a blur.
It flies straight and low on whirring stubby wings and gathers in dense rafts.
STEP 1:
1. Child draws: a keg, a big triangle bill, two stubs.
2. Moves: a straight whirr - tiny wings beaten very fast.
3. Vessel: no hull is a puffin (the hummingbird's bill is a needle; this one is a broad three-sided wedge).
4. No up: the bill stays ON the axis as a three-faced pyramid ahead of the crystal (three ridge spars, a woven face
   between each pair - the stripes of a puffin bill); the keg is three bulging hoops round the core; the two stubby
   wings become three short feathered paddles that whirr. It still reads: wedge, keg, stubs.
PLAN: WEDGE-AND-KEG - a forward pyramid bill (lead), a barrel of bulging hoop ribs, short whirring paddles, a stub tail.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 3
core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -5.0], [0, 0, -9.0], [0, 0, -12.0]], girth=(1.6, 0.5), design="core")
tail = K.grown("Tail", "Core", [[0, 0, -12.0], [0, 0, -14.0], [0, 0, -16.5], [0, 0, -19.5]], girth=(0.5, 0.15), design="spar",
               sway={"dir": [0, 1, 0], "amp": 0.4, "waves": 0.5})
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    whirr = {"dir": "tangent", "amp": 2.2, "waves": 0.4, "pow": 1.2}
    ridge = K.grown(f"Ridge{k}", None, [P(2.2, -0.6), P(2.4, 0.8), P(1.7, 2.2), P(0.9, 3.4), P(0.2, 4.0)],
                    girth=(0.5, 0.15), design="spar")
    hoop = K.grown(f"Hoop{k}", "Core", [P(1.4, -2.5), P(5.5, -4.5), P(7.0, -7.5), P(5.5, -10.5), P(1.5, -12.0)],
                   girth=(0.45, 0.2), design="vein", sway={"dir": "tangent", "amp": 0.3, "waves": 0.4})
    paddle = K.grown(f"Paddle{k}", "Core", [P(1.4, -5.5), P(5.0, -5.8), P(8.5, -7.0), P(11.0, -8.6)],
                     girth=(0.6, 0.2), design="rachis", sway=whirr,
                     barbs={"count": 10, "length": [3.0, 1.2], "angle": 55.0, "sides": 2, "dir": [0, 0, -1], "flutter": 0.5})
    limbs += [ridge, hoop, paddle]
    at, axis = K.along(paddle, 0.85)
    prisms.append({"name": f"Plate{k}", "spindle": paddle["name"], "kind": "health", "at": at, "size": [0.5, 1.2, 2.2], "axis": axis})
for k in range(N):                                   # the bill's three striped faces
    membranes.append({"name": f"Face{k}", "a": f"Ridge{k}", "b": f"Ridge{(k + 1) % N}", "across": 4})
prisms.append({"name": "Sting", "spindle": "Tail", "kind": "danger", "role": "stinger", "at": [0, 0, -21.5],
               "size": [0.5, 0.5, 4.0], "axis": [0, 0, 1]})

SPEC = {
    "species": "Puffin",
    "premise": "A keg of light behind a great three-faced bill, whirring on stubs. Alone it looks absurd; in its "
               "colony rafts it is a dense, buzzing island that will not be pushed.",
    "role": "herbivore",
    "symmetry": N,
    "sway_hz": 3.2,
    "lead": 4.5,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Fratercula arctica (Atlantic puffin)", "kept": ["huge triangular bill", "round keg body",
                                                                      "short whirring wings"],
              "changed": ["the bill is a three-faced pyramid on the axis: no up", "three paddles, not two"],
              "vessel": "no hull is a puffin"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "possession": {"top_speed": 24.0, "mouth_reach": 36.0, "attack": "whip", "turn_rate": 5.0, "speed_ease": 3.5,
                   "feel": "Stout and straight: it whirrs up to speed fast, turns wide, and its stubs flail."},
}
