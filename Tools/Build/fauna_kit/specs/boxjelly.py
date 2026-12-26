"""The Box Jelly: a glass cube with a paddle at each lower corner, and from each paddle three ribbons longer than you want them to be.

THE REAL ANIMAL (Chironex fleckeri): it has twenty-four eyes and no brain, and it swims round obstacles on purpose.
THE HYPERSEA'S: N = 4, flying roof first. The Nettle and the Medusa are bells; this one has corners.

PRISMS: 3 down each corner (12) + a sting on each ribbon bunch (4) = 16.
MOTION (science): the cube squeezes from the bottom and the ribbons follow a beat behind.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 4, 30.0


def rib(name, parent, points, girth=(0.9, 0.7), step=1.8, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -10.0], [0, 0, -20.0], [0, 0, -LONG]], girth=(1.4, 0.9), design="core", step=2.8)
limbs, membranes, prisms = [], [], []

SQUEEZE = {"dir": [0, 0, 1], "amp": 0.6, "waves": 0.2, "pow": 1.2}
for k, a in enumerate(K.angles(N)):
    b = a + math.pi / 4          # the middle of the face after this corner
    P = lambda r, z, a=a: K.polar(r, a, z)
    pulse = {"dir": [math.cos(a), math.sin(a), 0], "amp": 2.4, "waves": 0.2, "pow": 1.8}
    trail = {"dir": [math.cos(a) - math.sin(a), math.sin(a) + math.cos(a), 0], "amp": 6.0, "waves": 1.0, "pow": 1.4, "phase": 0.6}
    post = rib(f"Post{k}", None, [P(1.6, -1.8), P(9.0, -2.2), P(16.0, -5.0), P(20.0, -11.0), P(21.0, -22.0), P(20.6, -34.0), P(19.4, -42.0)], (2.4, 2.0), 2.2, sway=pulse)          # a corner of the box
    limbs.append(post)
    nxt = K.angles(N)[(k + 1) % N]
    sill = rib(f"Sill{k}", f"Post{k}", [P(19.4, -42.0), K.lerp(P(19.4, -42.0), K.polar(19.4, nxt, -42.0), 0.25), K.polar(13.0, b, -39.6), K.lerp(P(19.4, -42.0), K.polar(19.4, nxt, -42.0), 0.75), K.polar(19.4, nxt, -42.0)], (1.4, 1.4), 2.2, sway=SQUEEZE)          # the lower edge of a face, arched up in the middle
    limbs.append(sill)
    lid = rib(f"Lid{k}", f"Post{k}", [P(16.0, -5.0), K.polar(11.9, b, -4.4), K.polar(16.0, nxt, -5.0)], (1.3, 1.3), 2.2)          # the upper edge
    limbs.append(lid)
    lamp = rib(f"Lamp{k}", f"Sill{k}", [K.polar(13.0, b, -39.6), K.polar(13.8, b, -36.0)] + [K.lerp(K.polar(14.4, b, -33.0), K.polar(14.4 + 0.0, b + 0.15 * math.sin(u * 2 * math.pi / 9), -33.0 - 2.4 * math.cos(u * 2 * math.pi / 9)), 1.0) for u in range(10)], (1.1, 1.3), 1.5)          # one of its eyes, in the middle of every face
    limbs.append(lamp)
    lobe = rib(f"Lobe{k}", "Core", [[0, 0, -8.0], P(5.0, -9.0), P(6.4, -16.0), P(3.0, -24.0), P(0.6, -27.0)], (1.4, 1.1), 2.0)          # what it had for lunch, inside
    limbs.append(lobe)
    oar = rib(f"Paddle{k}", f"Post{k}", [P(19.4, -42.0), P(22.6, -45.0), P(26.6, -51.0), P(27.0, -58.0), P(24.4, -57.0), P(21.0, -50.0), P(19.4, -42.0)], (1.8, 1.6), 2.0, sway=pulse)
    limbs.append(oar)
    p0 = min((K.along(oar, i / 60)[0] for i in range(61)), key=lambda e: math.dist(e, P(27.0, -58.0)))
    ribbons = []
    for j in range(3):
        c = a + (j - 1) * 0.30
        ribbons.append(rib(f"Ribbon{k}_{j}", f"Paddle{k}", [p0, K.polar(28.0, c, -68.0), K.polar(29.5, c, -84.0), K.polar(27.5, c, -102.0), K.polar(29.0, c, -120.0 + 9.0 * abs(j - 1)), K.polar(27.0, c, -138.0 + 16.0 * abs(j - 1))], (1.7, 0.8), 3.0, sway=dict(trail, phase=0.6 + 0.8 * j)))
    limbs += ribbons
    prisms += K.plates(post, (0.42, 0.62, 0.82), (0.6, 2.2, 4.2))
    p = K.along(ribbons[1], 1.0)[0]
    prisms.append({"name": f"Sting{k}", "spindle": ribbons[1]["name"], "kind": "danger", "role": "stinger", "at": [round(p[0], 4), round(p[1], 4), round(p[2] - 1.6, 3)], "size": [0.5, 0.5, 4.6], "axis": [0.0, 0.0, -1.0]})
posts = [f"Post{k}" for k in range(N)]
for k in range(N):          # the faces, flat from corner to corner
    membranes.append(K.web(posts[k], posts[(k + 1) % N], 4))
SKIN = ["Lamp{k}", "Lobe{k}", "Lid{k}"]
FORMS = {
    "Time": K.form(limbs, N, "one squeeze, and a very long goodbye.", grow=[("stream", "Ribbon{k}_0", 0.7, (0.5, 0.0, -1.0), 18.0)]),
    "Charge": K.form(limbs, N, "sixty ribbons' worth of regret.", grow=[("blade", "Post{k}", 0.5, (1.0, 0.0, -0.3), 6.0)], thorns=["Ribbon{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "a heavy glass crate.", grow=[("prop", "Post{k}", 0.5, (1.0, 0.0, -0.2), 6.0)]),
    "Space": K.form(limbs, N, "the box is here. The rest of it is still coming.", grow=[("thread", "Ribbon{k}_0", 0.8, (1.0, 0.0, 0.3), 24.0)]),
}


SPEC = {
    "species": "BoxJelly",
    "premise": "It has eyes on every wall and is looking at you with all of them.",
    "role": "predator",
    "symmetry": N,
    "lead": 2.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Box jellyfish (Chironex fleckeri)", "kept": ["a cube with four flat faces", "a paddle at every lower corner", "bunches of long ribbons"],
              "changed": ["it flies roof first, so there is no up", "a sting at the end of the longest ribbon of each bunch"], "vessel": "no hull is a glass box"},
    "spindles": [core] + limbs,
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 20.0, "mouth_reach": 18.0, "attack": "whip", "turn_rate": 3.2, "speed_ease": 1.4, "feel": "Squeeze and coast. Keep the ribbons behind you and everyone else in them."},
}
