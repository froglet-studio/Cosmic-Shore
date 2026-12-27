"""The Vultur: it has not flapped since this morning.

THE REAL ANIMAL (Vultur gryphus): the Andean condor, the heaviest bird that soars, with wings three metres across and long
fingers at the ends of them. The cock wears a comb of dark flesh over his beak, and both wear a white ruff like a scarf round the
bottom of a bare neck. One that was followed with a recorder flew for five hours and a hundred and seventy kilometres without a
single wingbeat. It lives sixty years and raises one chick every second year.

THE HYPERSEA'S: N = 2, one from in front, arriving: the bald head with its lump of flesh over a hooked beak, staring ringed eyes,
wrinkles in rows down the neck, a thick ruff, a pale body, and dark wings held out to dry with their fingers spread.

PRISMS: 1 on each cheek (2) + 5 along each wing (10) + 1 sting = 13.
MOTION (science): the wings stay open. The flesh wobbles.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 92.0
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
    head = rib(f"Pad{k}", None, [P(0.3, 1.8), P(8.0, 0.8), P(13.4, -4.0), P(14.6, -10.6), P(12.4, -18.0), P(10.4, -24.0), P(11.0, -33.0)], (2.0, 1.7), 2.4, sway=BOB)
    limbs.append(head)
    cheek = rib(f"Mask{k}", "Core", [near(core, P(0.0, -2.6)), P(4.0, -2.4), P(7.0, -7.0), P(6.6, -14.0), P(5.8, -21.0), P(5.4, -31.0)], (1.6, 1.3), 2.2, sway=BOB)
    limbs.append(cheek)
    membranes.append(K.web(head, cheek, 2, every=2.4))
    limbs.append(ring(f"Lamp{k}", head, 10.4, -9.0, 2.2, a, (1.9, 1.9), step=1.0))
    lump = shape(f"Crown{k}", core, [P(0.4, -5.0), P(3.0, -4.6), P(5.2, -7.6), P(3.8, -10.4), P(5.2, -13.4), P(3.0, -15.6), P(0.4, -14.8)], (3.0, 2.4), 1.8, sway=BOB)          # the flesh
    limbs.append(lump)
    beak = shape(f"Beak{k}", core, [P(0.4, -16.8), P(4.2, -17.4), P(4.6, -23.0), P(2.6, -28.0), P(0.4, -33.0)], (2.8, 2.2), 1.8)
    limbs.append(beak)
    ruff = rib(f"Ruff{k}", "Core", [near(core, P(0.0, -41.0)), P(7.0, -39.6), P(13.0, -34.6), P(17.0, -28.0), P(20.4, -31.0), P(19.6, -38.0), P(13.0, -46.0), P(0.5, -49.6)], (2.0, 1.7), 2.4)
    limbs.append(ruff)
    body = rib(f"Side{k}", "Core", [near(core, P(0.0, -52.4)), P(9.0, -50.6), P(16.0, -47.0), P(19.0, -54.0), P(18.6, -64.0), P(14.0, -74.0), P(7.0, -80.0), P(0.5, -81.0)], (2.0, 1.6), 3.0)
    limbs.append(body)
    arm = rib(f"Fore{k}", "Ruff" + str(k), [near(ruff, P(19.6, -36.4)), P(30.0, -30.0), P(42.0, -25.0), P(54.0, -24.0), P(66.0, -29.0), P(76.0, -38.0)], (2.2, 1.6), 3.2, sway=SWING)
    edge = rib(f"Hem{k}", f"Side{k}", [near(body, P(19.0, -56.0)), P(27.0, -60.0), P(31.0, -55.0), P(37.0, -60.0), P(41.0, -53.0), P(48.0, -57.0), P(52.0, -49.0), P(58.0, -50.0)], (1.6, 1.2), 3.0, sway=SWING)
    limbs += [arm, edge]
    membranes.append(K.web(arm, edge, 4, every=3.2))
    for j, (r, z, u, v) in enumerate(((60.0, -70.0, 52.0, -45.0), (71.0, -70.0, 61.0, -41.0), (82.0, -66.0, 69.0, -36.0), (91.0, -57.0, 75.0, -31.0))):          # the fingers
        limbs.append(shape(f"Finger{k}_{j}", arm, [near(arm, P(u, v + 14.0)), P((u + r) / 2 + 3.4, (v + z) / 2 + 2.0), P(r + 0.6, z), P((u + r) / 2 - 3.0, (v + z) / 2 - 1.0)], (1.7, 1.3), 4.2, sway=SWING))
    shank = shape(f"Shank{k}", body, [near(body, P(9.0, -78.0)), P(9.0, -86.0), P(4.0, -93.0), P(11.0, -91.6), P(18.0, -93.0), P(12.6, -86.0), near(body, P(12.6, -75.4))], (2.2, 1.8), 2.4)
    limbs.append(shank)
    prisms += K.plates(head, (0.60,), (0.6, 1.8, 3.2)) + K.plates(arm, (0.22, 0.38, 0.54, 0.70, 0.86), (0.6, 2.0, 4.2))
membranes += [K.web("Side0", "Side1", 4, every=3.2)]
for k in range(N):
    for part in (f"Crown{k}", f"Beak{k}", f"Shank{k}", f"Ruff{k}", f"Finger{k}_0", f"Finger{k}_1", f"Finger{k}_2", f"Finger{k}_3"):
        K.fill(part, limbs, membranes, prisms)
K.round_out(membranes, ["WebSide0Side1"], 0.9)
prisms.append(K.sting(tail, -LONG - 16.4, 5.0))
SKIN = ["Lamp{k}", "Beak{k}", "Crown{k}"]
FORMS = {
    "Time": K.form(limbs, N, "one wingbeat.", grow=[("stream", "Side{k}", 0.50, (1.0, 0.0, -0.3), 18.0)]),
    "Charge": K.form(limbs, N, "a hooked beak.", grow=[("blade", "Side{k}", 0.40, (1.0, 0.3, 0.4), 10.0)], thorns=["Pad{k}"], bare=SKIN),
    "Mass": K.form(limbs, N, "a heavier scarf.", grow=[("prop", "Side{k}", 0.68, (1.0, 0.0, -0.2), 7.0)]),
    "Space": K.form(limbs, N, "wider wings.", grow=[("thread", "Side{k}", 0.58, (1.0, 0.0, 0.2), 26.0)]),
}


SPEC = {
    "species": "Vultur",
    "premise": "A very large black bird with a white scarf, a bare head and fingers on the ends of its wings. It holds them open and waits for the air to do something.",
    "role": "predator",
    "symmetry": N,
    "lead": 5.0,
    "sway_hz": 0.7,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Vultur gryphus (Andean condor)", "kept": ["a comb over the beak", "a white ruff", "long fingers on the wings"],
              "changed": ["the heart on its brow", "one bird made of two mirrored halves"], "vessel": "Squirrel"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 54.0, "mouth_reach": 24.0, "attack": "whip", "turn_rate": 4.6, "speed_ease": 1.8, "feel": "Wide slow circles. Then down."},
}
