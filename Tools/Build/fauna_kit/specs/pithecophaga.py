"""The Pithecophaga: it looks at you as if you had asked for the bill.

THE REAL ANIMAL (Pithecophaga jefferyi, the Philippine eagle): one of the largest eagles there are, with a mane it raises like a crown and one of the deepest beaks of any bird of prey. A pair raises one
chick every second year, and a few hundred pairs are left, on four islands. It is the national bird of the Philippines.

THE HYPERSEA'S: N = 2, one from in front, standing: a crown of long pointed feathers fanned round the top and sides of the head, a dark face with two pale staring eyes, a very
deep hooked beak, a pale body, dark wings folded at each side, and thick legs with long claws.

PRISMS: 4 on each side of the body (8) + 2 on each wing (4) + 1 sting = 13.
MOTION (science): the crown goes up. Nothing else needs to.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 96.0
BOB = {"dir": [0, 0, 1], "amp": 3.0, "waves": 0.2, "pow": 1.2}
SWING = {"dir": [0, 1, 0], "amp": 3.0, "waves": 0.5, "pow": 1.8}

def shape(name, parent, points, girth=(1.4, 1.1), step=2.8, **own):
    """One closed outline, rooted on its parent where its first point falls. K.fill names it afterwards."""
    root = near(parent, points[0]) if parent else points[0]
    return rib(name, parent["name"] if parent else None, [root] + points[1:] + [root], girth, step, **own)



def ring(name, parent, r, z, size, a, girth=(1.0, 1.0), step=1.4):
    """A round outline at (r, z): an eye, a pupil."""
    pts = [K.polar(r + size * math.cos(t * math.pi / 4), a, z + size * math.sin(t * math.pi / 4)) for t in range(9)]
    return shape(name, parent, pts[:-1], girth, step)




def rib(name, parent, points, girth=(1.4, 1.0), step=3.0, **own):
    return K.grown(name, parent, points, girth=girth, design="rib", section=2, step=step, **own)


def near(limb, p):
    """The point of a limb nearest to p: where a part is rooted on it."""
    return min((K.along(limb, v / 120)[0] for v in range(121)), key=lambda q: math.dist(p, q))


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -0.3 * LONG], [0, 0, -0.7 * LONG], [0, 0, -LONG]], girth=(1.4, 0.9), design="core", step=2.8)
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 9.0], [0, 0, -LONG - 16.0]], girth=(0.8, 0.3), design="spar", step=2.2, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    face = rib(f"Pad{k}", None, [P(0.4, 1.0), P(5.0, 0.0), P(8.6, -4.0), P(8.6, -10.0), P(7.4, -14.6)], (1.7, 1.4), 1.8, sway=BOB)
    inner = rib(f"Mask{k}", None, [P(0.4, -0.4), P(0.8, -3.6), P(0.9, -7.0), P(4.0, -9.8), P(6.0, -14.0)], (1.3, 1.1), 1.8, sway=BOB)
    limbs += [face, inner]
    membranes.append(K.web(face, inner, 2, every=1.2))
    limbs.append(ring(f"Lamp{k}", face, 5.0, -5.8, 1.6, a, (1.7, 1.7), step=0.6))
    beak = shape(f"Nose{k}", core, [P(0.5, -8.6), P(2.6, -9.0), P(4.8, -12.0), P(4.6, -16.0), P(2.6, -19.0), P(1.6, -23.0), P(0.5, -26.0)], (1.9, 1.6), 1.4, sway=BOB)
    limbs.append(beak)
    for j, (u, v, w) in enumerate(((8.0, -27.6, -37.0),)):
        limbs.append(shape(f"Cheek{j}{k}", core, [P(u - 2.2, v), P(u + 0.6, v + 0.6), P(u + 3.0, w), P(u + 0.4, w - 4.0), P(u - 1.8, w)], (1.5, 1.2), 1.7, sway=BOB))
    for j, (r0, z0, r1, z1) in enumerate(((4.0, 1.6, 7.0, 12.0), (9.0, 0.0, 18.0, 8.0), (11.4, -5.0, 25.0, -0.6), (11.4, -11.0, 26.6, -11.6), (9.6, -16.6, 24.0, -22.0))):
        dr, dz = r1 - r0, z1 - z0
        n = math.hypot(dr, dz); u, v = -dz / n * 2.7, dr / n * 2.7
        root = near(face, P(min(r0, 8.4), z0))
        limbs.append(shape(f"Lock{j}{k}", face, [root, P(r0 + u, z0 + v), P(r0 + dr * 0.55 + u * 0.7, z0 + dz * 0.55 + v * 0.7), P(r1, z1), P(r0 + dr * 0.55 - u * 0.7, z0 + dz * 0.55 - v * 0.7), P(r0 - u, z0 - v)], (1.4, 1.1), 1.5, sway=BOB))
    body = rib(f"Dome{k}", core["name"], [P(0.5, -43.0), P(5.0, -42.6), P(10.0, -41.6), P(15.4, -40.0), P(18.6, -46.0), P(18.0, -57.0), P(13.0, -66.0), P(6.0, -70.6), P(0.5, -71.6)], (1.8, 1.5), 2.2)
    mid = rib(f"Rim{k}", core["name"], [P(0.5, -43.0), P(0.8, -44.0), P(0.8, -46.6), P(0.8, -50.0), P(0.8, -56.0), P(0.8, -64.0), P(0.5, -71.2)], (1.4, 1.2), 3.2)
    limbs += [body, mid]
    membranes.append(K.web(body, mid, 2, every=1.8))
    wing = shape(f"Side{k}", body, [near(body, P(16.0, -39.6)), P(23.0, -40.0), P(27.0, -48.0), P(27.0, -58.0), P(23.6, -68.0), P(17.0, -78.0), P(20.6, -66.0), P(22.0, -56.0), P(21.4, -47.0)], (1.8, 1.5), 3.6)
    limbs.append(wing)
    leg = shape(f"Fore{k}", body, [near(body, P(4.0, -71.0)), P(5.0, -80.0), P(12.6, -80.0), near(body, P(14.0, -65.0))], (1.6, 1.3), 1.8)
    limbs.append(leg)
    for j, (u, v) in enumerate(((3.0, -91.0), (9.0, -93.0), (16.0, -90.0))):
        c = (6.0, 8.8, 11.6)[j]
        limbs.append(shape(f"Claw{j}{k}", leg, [near(leg, P(c - 1.0, -79.6)), P((c + u) / 2 - 1.3, (v - 80.0) / 2 - 1.0), P(u, v), P((c + u) / 2 + 1.3, (v - 80.0) / 2 - 1.0)], (1.4, 1.1), 1.5))
    prisms += K.plates(body, (0.40, 0.52, 0.64, 0.76), (0.5, 1.5, 2.8)) + K.plates(wing, (0.22, 0.34), (0.6, 1.6, 3.0))
for k in range(N):
    for part in [f"Nose{k}", f"Fore{k}"] + [f"Cheek{j}{k}" for j in range(1)] + [f"Claw{j}{k}" for j in range(3)] + [f"Lock{j}{k}" for j in range(5)]:
        K.fill(part, limbs, membranes, prisms)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Nose{k}"]
FORMS = {
    "Time": K.form(limbs, N, "the crown goes up.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "one look.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a deeper beak.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "the whole crown, all the way round.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Pithecophaga",
    "premise": "A very large eagle with a crown of feathers and a very deep beak. It raises the crown to think. You will know when it has finished thinking.",
    "role": "predator",
    "symmetry": N,
    "lead": 12.4,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Pithecophaga jefferyi (Philippine eagle)", "kept": ["a crown of long pointed feathers", "a very deep hooked beak", "long claws"],
              "changed": ["the heart on its crown", "one bird made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 66.0, "mouth_reach": 22.0, "attack": "whip", "turn_rate": 8.0, "speed_ease": 0.45, "feel": "Crown up. Look. Crown down."},
}
