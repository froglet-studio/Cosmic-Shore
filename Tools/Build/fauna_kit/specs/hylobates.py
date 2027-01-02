"""The Hylobates: two gibbons hanging from one hold, each by one long arm.

THE REAL ANIMAL (Hylobates lar, the white-handed gibbon): the arms are longer than the legs and longer than the back, and the wrist is a ball and socket like a shoulder, so it can swing right round without letting go. It crosses fifteen metres of nothing at fifty kilometres an hour, and has usually broken a bone or two in its life learning how. In the morning the pair sing, the two of them, one long duet that climbs and climbs, and it carries for miles and says: we are here, and we are together. It has no tail.
THE HYPERSEA'S: N = 2. Two slim apes, each hanging by one very long arm from the same hold, the other arm flung wide, a round face in a ring of pale fur, a small body, knees drawn up, long hooked hands and feet, and no tail.

PRISMS: 2 down the hanging arm of each (4) + 2 down the back of each (4) + 1 on the free arm of each (2) + 1 sting = 11.
MOTION (science): swing. Let go of nothing.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N, LONG = 2, 126.0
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


core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -8.0], [0, 0, -96.0], [0, 0, -LONG]], girth=(1.2, 0.9), design="core", step=2.8)

SWING = {"dir": [1, 0, 0], "amp": 7.0, "waves": 0.2, "pow": 1.4}
tail = K.grown("Tail", "Core", [[0, 0, -LONG], [0, 0, -LONG - 6.0], [0, 0, -LONG - 9.0]], girth=(0.8, 0.4), design="spar", step=2.0, sway=SWING)
limbs, membranes, prisms = [], [], []

for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a: K.polar(r, a, z)
    def V(r, up, z, a=a):
        return [r * math.cos(a) - up * math.sin(a), r * math.sin(a) + up * math.cos(a), z]
    out = K.polar(1.0, a + math.pi / 2, 0.0)
    arm = rib(f"Stride{k}", None, [P(1.8, -1.6), P(6.0, 3.0), P(10.0, -4.0), P(16.0, -24.0), P(21.0, -31.0), P(29.0, -50.0), P(35.0, -62.0)], (2.6, 4.4), 4.4)          # a hooked hand, a forearm, an elbow, an upper arm
    limbs.append(arm)
    prisms += K.plates(arm, (0.46, 0.68), (0.5, 1.8, 4.6))
    neck = K.along(arm, 0.985)[0]
    back = rib(f"Fore{k}", f"Stride{k}", [neck, P(28.0, -70.0), P(26.0, -82.0), P(31.0, -96.0), P(41.0, -103.0)], (3.0, 2.4), 4.4)          # a small round-shouldered back
    front = rib(f"Hind{k}", f"Stride{k}", [neck, P(44.0, -68.0), P(48.0, -80.0), P(48.0, -92.0), P(42.0, -102.0)], (3.0, 2.4), 4.4)
    limbs += [back, front]
    membranes.append(K.web(back, front, 2))
    prisms += K.plates(back, (0.40, 0.70), (0.5, 1.9, 4.6))
    crown = rib(f"Mask{k}", f"Stride{k}", [neck, P(35.0, -52.0), P(39.0, -43.0), P(47.0, -40.0), P(54.0, -45.0), P(56.0, -53.0)], (3.0, 2.4), 4.0)          # a round head
    chin = rib(f"Jaw{k}", f"Stride{k}", [neck, P(44.0, -63.0), P(52.0, -62.0), P(57.0, -57.0), P(56.4, -53.6)], (3.0, 2.4), 4.0)
    limbs += [crown, chin]
    membranes.append(K.web(crown, chin, 2))
    ring = [P(49.5 + 5.6 * math.cos(q * math.tau / 8), -52.0 + 6.4 * math.sin(q * math.tau / 8)) for q in range(9)]
    limbs.append(rib(f"Band{k}", f"Mask{k}", [K.along(crown, 0.90)[0]] + ring, (2.0, 2.0), 3.6, normal=out))          # a ring of pale fur round the face
    limbs.append(rib(f"Lamp{k}", f"Mask{k}", [K.along(crown, 0.985)[0]] + [P(51.0 + 1.3 * math.cos(q * math.tau / 6), -50.0 + 1.3 * math.sin(q * math.tau / 6)) for q in range(7)], (1.6, 1.6), 2.4, normal=out))
    for i, up in enumerate((1.0, -1.0)):
        limbs.append(rib(f"Flank{k}_{i}", f"Stride{k}", [neck, V(37.0, 9.0 * up, -70.0), V(38.0, 9.0 * up, -86.0), K.along(front, 0.985)[0]], (2.2, 2.2), 6.0))
        leg = rib(f"Prop{k}_{i}", f"Hind{k}", [K.along(front, 0.93)[0], V(56.0, 7.0 * up, -90.0), V(66.0, 7.0 * up, -84.0 - 6.0 * i), V(60.0, 7.0 * up, -101.0 - 6.0 * i), V(58.0, 6.0 * up, -111.0 - 6.0 * i)], (3.8, 2.2), 4.6, sway=SWING)          # a knee drawn up
        limbs.append(leg)
        e = K.along(leg, 0.985)[0]
        limbs.append(rib(f"Claw{k}_{i}", leg["name"], [e, [e[0] + 8.0 * math.cos(a), e[1] + 8.0 * math.sin(a), e[2] - 1.0], [e[0] + 11.0 * math.cos(a), e[1] + 11.0 * math.sin(a), e[2] + 4.0]], (2.6, 1.2), 3.6, normal=out))          # a long hooked foot
    free = rib(f"Sail{k}", f"Fore{k}", [K.along(back, 0.10)[0], V(40.0, 9.0, -66.0), V(64.0, 14.0, -72.0), V(72.0, 14.0, -66.0), V(92.0, 10.0, -40.0), V(97.0, 8.0, -33.0)], (4.0, 2.2), 4.6, sway=SWING)          # the other arm flung wide
    limbs.append(free)
    prisms += K.plates(free, (0.64,), (0.5, 1.7, 4.4))
    e = K.along(free, 0.985)[0]
    for q, (dr, dz) in enumerate(((9.0, 5.0), (3.0, 10.0))):          # long hooked fingers
        limbs.append(rib(f"Barb{k}_{q}", f"Sail{k}", [e, [e[0] + dr * math.cos(a), e[1] + dr * math.sin(a), e[2] + dz], [e[0] + (dr + 3.0) * math.cos(a), e[1] + (dr + 3.0) * math.sin(a), e[2] + dz - 4.0]], (2.0, 1.0), 3.4, normal=out))
prisms.append(K.sting(tail, -LONG - 8.6, 5.0))
K.stout_all(["Sail#", "Stride#"], limbs, membranes, N, (2.2, 1.6), every=6.0)          # wide enough to see in the game
SKIN = ["Band{k}", "Lamp{k}", "Jaw{k}"] + ["Barb{k}_%d" % q for q in range(2)] + [f"{w}{{k}}_{i}" for w in ("Flank", "Claw") for i in range(2)]

K.stout_all(["Prop#_#", "Flank#_#"], limbs, membranes, N, (2.4, 1.6), every=8.0, light=True)          # wide enough to see in the game

FORMS = {
    "Time": K.form(limbs, N, "fifteen metres of nothing.", grow=[("stream", "Sail{k}", 0.7, (0.5, 0.0, -1.0), 8.0)]),
    "Charge": K.form(limbs, N, "arm over arm.", grow=[("blade", "Sail{k}", 0.7, (1.0, 0.0, -0.3), 6.0)], thorns=["Prop{k}_0"], bare=SKIN),
    "Mass": K.form(limbs, N, "small, and all shoulder.", grow=[("prop", "Fore{k}", 0.6, (1.0, 0.0, -0.2), 4.0)]),
    "Space": K.form(limbs, N, "a duet that climbs and climbs.", grow=[("thread", "Stride{k}", 0.4, (1.0, 0.0, 0.3), 10.0)]),
}


SPEC = {
    "species": "Hylobates",
    "premise": "Two gibbons hanging from one hold, each by one long arm.",
    "role": "herbivore",
    "symmetry": N,
    "lead": 24.0,
    "sway_hz": 1.0,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "White-handed gibbons (Hylobates lar)", "kept": ["two slim apes each hanging by one very long arm from the same hold", "the other arm flung wide, knees drawn up", "a round face in a ring of pale fur, and no tail"],
              "changed": ["the heart is the hold they share", "a sting hangs between them"], "vessel": "no hull hangs by an arm"},
    "spindles": [core] + limbs + [tail],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": FORMS,
    "possession": {"top_speed": 18.0, "mouth_reach": 26.0, "attack": "whip", "turn_rate": 6.0, "speed_ease": 1.4, "feel": "Swing. Let go of nothing."},
}
