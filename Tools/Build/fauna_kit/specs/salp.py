"""Salp: a wheel of translucent jet-pulsing barrels, linked at their ends round one short hub.

THE REAL ANIMAL (Thalia, Salpa): a clear barrel with muscle hoops that squeezes water out of its back end to jet
forward; aggregates link into chains and wheels. A child draws a ring of little barrels joined in the middle.
THE HYPERSEA'S: the wheel is the design. Five barrels (each two hoop-lines woven into a clear sheet) ride five
sideways stalks from a short hub, so end-on it is a five-spoked wheel and from the side a fan of barrels. It jets:
kick, glide, kick.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 5
core = K.grown("Hub", None, [[0, 0, -1.6], [0, 0, -5.0], [0, 0, -9.0], [0, 0, -13.0]], girth=(1.4, 0.5), design="core")
tail = K.grown("Jet", "Hub", [[0, 0, -13.0], [0, 0, -19.0], [0, 0, -25.0], [0, 0, -30.0]], girth=(0.3, 0.08), design="whip",
               sway={"dir": [0, 1, 0], "amp": 1.5, "waves": 1.0})
limbs, prisms, webs = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, d=0.0, a=a: K.polar(r, a + d, z)
    stalk = K.grown(f"Stalk{k}", "Hub", [P(1.0, -5.0), P(6.0, -5.5), P(11.0, -7.5), P(16.0, -8.0)], girth=(0.7, 0.3),
                    design="spar", sway={"dir": "radial", "amp": 1.5, "waves": 0.5})
    hoop_a = K.grown(f"HoopA{k}", f"Stalk{k}", [P(16.0, -8.0), P(21.0, -5.5, 0.10), P(28.0, -6.0, 0.13), P(34.0, -9.0, 0.10)],
                     girth=(0.5, 0.15), design="spar", sway={"dir": "radial", "amp": 2.5, "waves": 0.6})
    hoop_b = K.grown(f"HoopB{k}", f"Stalk{k}", [P(16.0, -8.0), P(21.0, -11.0, -0.10), P(28.0, -12.5, -0.13), P(34.0, -10.0, -0.10)],
                     girth=(0.5, 0.15), design="spar", sway={"dir": "radial", "amp": 2.5, "waves": 0.6})
    limbs += [stalk, hoop_a, hoop_b]
    webs.append({"name": f"Barrel{k}", "a": f"HoopA{k}", "b": f"HoopB{k}", "across": 6})
    at, axis = K.along(hoop_a, 0.75)
    prisms.append({"name": f"HoopPlateA{k}", "spindle": f"HoopA{k}", "kind": "health", "at": at, "size": [0.5, 1.4, 3.0], "axis": axis})
    at, axis = K.along(hoop_b, 0.5)
    prisms.append({"name": f"HoopPlateB{k}", "spindle": f"HoopB{k}", "kind": "health", "at": at, "size": [0.5, 1.4, 3.0], "axis": axis})
prisms.append({"name": "Sting", "spindle": "Jet", "kind": "danger", "role": "stinger", "at": [0, 0, -33.0],
               "size": [0.5, 0.5, 6.0], "axis": [0, 0, 1]})


def _tip(name, t=1.0):
    return K.rz(K.along(K.find(limbs, name), t)[0])


def pulse():
    """TIME, the pulse: delight. A ribbon flies from every barrel's mouth, flung out and round, so the wheel spins a
    pinwheel of light behind each kick."""
    add = []
    for k, a in enumerate(K.angles(N)):
        P = lambda r, z, d=0.0, a=a: K.polar(r, a + d, z)
        add.append(K.grown(f"Ribbon{k}", f"HoopA{k}", [P(34.0, -9.0, 0.10), P(41.0, -12.0, 0.20), P(48.0, -16.0, 0.32),
                                                      P(54.0, -21.0, 0.44), P(58.0, -27.0, 0.55)],
                           girth=(0.22, 0.03), design="whip", sway={"dir": [0, 1, 0], "amp": 4.5, "waves": 2.2, "pow": 1.3, "phase": 0.5 * k}))
    return {"feeling": "the pulse: delight. Each kick throws a pinwheel of ribbons.", "add": add}


def crown():
    """CHARGE, the crown: a beautiful danger. Every barrel's mouth grows one great hooked spur raked forward and out,
    thorned along its outer edge, so end-on the gentle wheel is a ring of blades."""
    add = []
    for k, a in enumerate(K.angles(N)):
        P = lambda r, z, d=0.0, a=a: K.polar(r, a + d, z)
        add.append(K.grown(f"Spur{k}", f"HoopA{k}", [P(34.0, -9.0, 0.10), P(41.0, -7.0, 0.06), P(48.0, -4.5, 0.0),
                                                    P(53.0, -2.0, -0.08), P(55.0, -0.5, -0.16)],
                           girth=(0.45, 0.04), design="spar", step=2.0,
                           barbs={"count": 3, "length": [2.2, 0.8], "angle": 55.0, "sides": 1, "dir": [0, 0, 1], "flutter": 0.1}))
    return {"feeling": "the crown: beautiful and dangerous. A ring of hooked blades.", "add": add}


def raft():
    """MASS, the raft: calm. Every barrel is braced to the next by a heavy hoop, so the wheel becomes one rim, and a
    broad fin stands out past every barrel's mouth."""
    add, webs = [], []
    for k, a in enumerate(K.angles(N)):
        P = lambda r, z, d=0.0, a=a: K.polar(r, a + d, z)
        nxt = (k + 1) % N
        r0, z0 = _tip(f"HoopA{k}", 0.9)
        b = K.along(K.find(limbs, f"HoopB{nxt}"), 0.9)[0]
        r1, z1 = K.rz(b)
        step = 6.283185307179586 / N
        rim = K.grown(f"Rim{k}", f"HoopA{k}", [K.along(K.find(limbs, f"HoopA{k}"), 0.9)[0], P((r0 + r1) / 2 + 3.0, (z0 + z1) / 2, step / 2), b],
                      girth=(0.5, 0.4), design="rib", step=2.0)
        rim["to_limb"] = f"HoopB{nxt}"
        add.append(rim)
        # A broad fin flung OUT past every barrel's mouth (a hub fan filled the wheel in and read as the Ripple Midge).
        ra, za = _tip(f"HoopA{k}", 0.97)
        rb, zb = _tip(f"HoopB{k}", 0.97)
        add.append(K.grown(f"FanA{k}", f"HoopA{k}", [K.along(K.find(limbs, f"HoopA{k}"), 0.97)[0], P(ra + 8.0, za + 1.0, 0.12),
                                                    P(ra + 17.0, za + 0.5, 0.14)], girth=(0.4, 0.2), design="spar", step=2.0))
        add.append(K.grown(f"FanB{k}", f"HoopB{k}", [K.along(K.find(limbs, f"HoopB{k}"), 0.97)[0], P(rb + 8.0, zb - 2.0, -0.12),
                                                    P(rb + 15.0, zb - 4.0, -0.14)], girth=(0.4, 0.2), design="spar", step=2.0))
        webs.append({"name": f"Fan{k}", "a": f"FanA{k}", "b": f"FanB{k}", "across": 4})
    return {"feeling": "the raft: calm and old. One braced rim, slow as a tide.", "add": add, "membranes": webs}


def drift():
    """SPACE, the drift: lonely. Long threads hang from the outer rim of every barrel and trail away, each pair a gap
    apart, so the wheel leaves a wide ring of falling strands."""
    add = []
    for k, a in enumerate(K.angles(N)):
        P = lambda r, z, d=0.0, a=a: K.polar(r, a + d, z)
        for i, (limb, d0, drop) in enumerate(((f"HoopA{k}", 0.10, 19.0), (f"HoopB{k}", -0.10, 15.0))):
            r, z = _tip(limb)
            add.append(K.grown(f"Thread{k}{i}", limb, [P(r, z, d0), P(r + 4.0, z - drop * 0.35, d0 * 1.4), P(r + 7.0, z - drop * 0.7, d0 * 1.8),
                                                      P(r + 9.0, z - drop, d0 * 2.2)],
                               girth=(0.12, 0.02), design="vein", sway={"dir": [0, 1, 0], "amp": 4.0, "waves": 1.4, "pow": 1.2, "phase": 0.7 * k + i}))
    return {"feeling": "the drift: lonely. A wide ring of falling threads.", "add": add}


SPEC = {
    "species": "Salp",
    "premise": "A wheel of clear barrels linked round one short hub, jetting through the HyperSea in pulses. "
               "It is for the quiet pleasure of a thing that breathes as it swims.",
    "role": "herbivore",
    "symmetry": N,
    "sway_hz": 0.55,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "Thaliacea (salps, salp wheels)", "kept": ["clear barrels with hoops", "linked into a wheel", "jet pulses"],
              "changed": ["five barrels round the axis: no up", "a short jet trails the sting"],
              "vessel": "no hull is this"},
    "spindles": [core] + limbs + [tail],
    "membranes": webs,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": {"Time": pulse(), "Charge": crown(), "Mass": raft(), "Space": drift()},
    "possession": {"top_speed": 24.0, "mouth_reach": 32.0, "attack": "whip", "turn_rate": 7.0,
                   "suction": {"shape": "ram", "radius": 18.0},
                   "motion": {"kind": "pulse", "period": 1.4, "kick": 1.9, "glide": 0.6, "glide_turn": 9.0},
                   "feel": "It jets: a hard kick, then a glide you steer in. Hold RT to filter what passes through the wheel."},
}
