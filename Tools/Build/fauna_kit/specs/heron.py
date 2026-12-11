"""Heron: the Gyre Heron, a stilt-spar wading hunter with a spear bill straight ahead on the axis.

THE REAL ANIMAL: a child draws a long dagger beak, a small body and two tall bent stilts. It stands still, then
strikes in one fast stab.
THE HYPERSEA'S: the bill is its signature, so it goes ON the axis, straight ahead of the crystal (the lead). The
stilts cannot be on the axis, so they are three: tall jointed spars thrown wide and forward to a knee, then raked far
back to a splayed toe, a tripod you could stand on. A short plumed shank trails behind and carries the sting.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 3
bill = K.grown("Bill", None, [[0, 0, 1.6], [0, 0, 4.5], [0, 0, 7.5], [0, 0, 10.0]], girth=(0.7, 0.12), design="spar")
core = K.grown("Keel", None, [[0, 0, -1.6], [0, 0, -7.0], [0, 0, -13.0]], girth=(1.2, 0.5), design="core")
shank = K.grown("Shank", "Keel", [[0, 0, -13.0], [0, 0, -22.0], [0, 0, -32.0], [0, 0, -42.0]], girth=(0.4, 0.1), design="whip",
                barbs={"count": 10, "length": [2.2, 0.6], "angle": 60.0, "sides": 2, "dir": [0, 0, -1], "flutter": 0.5},
                sway={"dir": [0, 1, 0], "amp": 1.5, "waves": 0.8})
limbs, prisms = [], []
# each stilt is thrown forward of the crystal to a knee swung ~17 degrees round the axis, then back to a splayed toe
STILT = lambda P: [P(1.6, -2.0), P(9.0, 2.0, 0.15), P(19.0, 6.0, 0.3), P(26.0, 5.0, 0.3), P(31.0, -2.0, 0.15), P(34.0, -8.0)]
TOE = lambda P: [P(34.0, -8.0), P(39.0, -7.0, 0.12), P(43.0, -9.5, 0.12), P(46.0, -8.5)]
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, d=0.0, a=a: K.polar(r, a + d, z)
    stilt = K.grown(f"Stilt{k}", None, STILT(P),
                    girth=(0.55, 0.15), design="spar", sway={"dir": "radial", "amp": 1.2, "waves": 0.5, "phase": 0.9 * k})
    toe = K.grown(f"Toe{k}", f"Stilt{k}", TOE(P),
                  girth=(0.3, 0.08), design="spar", sway={"dir": "tangent", "amp": 0.8, "waves": 0.6})
    limbs += [stilt, toe]
    at, axis = K.along(toe, 0.5)
    prisms.append({"name": f"Spur{k}", "spindle": f"Toe{k}", "kind": "health", "at": at, "size": [0.5, 1.4, 3.0], "axis": axis})
    at, axis = K.along(stilt, 0.93)
    prisms.append({"name": f"Shin{k}", "spindle": f"Stilt{k}", "kind": "health", "at": at, "size": [0.6, 1.4, 3.6], "axis": axis})
prisms.append({"name": "Sting", "spindle": "Shank", "kind": "danger", "role": "stinger", "at": [0, 0, -45.0],
               "size": [0.5, 0.5, 6.0], "axis": [0, 0, 1]})

stilts = [K.find(limbs, f"Stilt{k}") for k in range(N)]
toes = [K.find(limbs, f"Toe{k}") for k in range(N)]
STEP = 360.0 / N


def flight():
    """TIME, the flight: a heron lifting off. From each splayed toe a long streamer is flung out wide and back, the
    tripod written large in the drift behind it. Nothing of the body changes."""
    add = []
    for k, a in enumerate(K.angles(N)):
        P = lambda r, z, a=a: K.polar(r, a, z)
        tip = K.rz(toes[k]["to"])
        add.append(K.grown(f"Stream{k}", toes[k]["name"], [P(*tip), P(50.0, -30.0), P(58.0, -34.0), P(65.0, -37.5), P(70.0, -41.0)],
                           girth=(0.2, 0.03), design="whip", sway={"dir": "tangent", "amp": 4.5, "waves": 2.2, "pow": 1.3, "phase": 0.9 * k}))
    return {"feeling": "the flight: joy. Three streamers fling wide from its toes as it lifts.", "add": add}


def gaff():
    """CHARGE, the gaff: each toe grows a great hooked spur that sweeps forward round the stilt, and the stilts bristle
    with thorns pointing forward. The bill is not the only blade any more."""
    add, change = [], {}
    for k, a in enumerate(K.angles(N)):
        P = lambda r, z, a=a: K.polar(r, a, z)
        tip = K.rz(toes[k]["to"])
        add.append(K.grown(f"Gaff{k}", toes[k]["name"], [P(*tip), P(49.0, -22.0), P(52.0, -14.0), P(50.0, -6.0), P(45.0, -1.5)],
                           girth=(0.5, 0.05), design="spar", barbs=False))
        change[stilts[k]["name"]] = {"barbs": {"count": 10, "length": [2.6, 0.8], "angle": 60.0, "sides": 1, "dir": [0, 0, 1], "flutter": 0.1}}
    return {"feeling": "the gaff: beauty with a blade. Hooked spurs sweep forward from its toes.",
            "add": add, "change": change}


def plinth():
    """MASS, the plinth: braces run knee to knee so the tripod is one frame, and each foot spreads a short broad web.
    It stands where it stands."""
    add, webs = [], []
    for k, a in enumerate(K.angles(N)):
        P = lambda r, z, a=a: K.polar(r, a, z)
        nxt = stilts[(k + 1) % N]
        p, q = K.along(stilts[k], 0.42)[0], K.along(nxt, 0.42)[0]
        mid = [(p[c] + q[c]) / 2 for c in range(2)] + [(p[2] + q[2]) / 2 - 2.0]
        brace = K.grown(f"Brace{k}", stilts[k]["name"], [p, mid, q], girth=(0.5, 0.4), design="rib", step=2.0)
        brace["to_limb"] = nxt["name"]
        add.append(brace)
        tip = K.rz(toes[k]["to"])
        W = lambda r, z, d, a=a: K.polar(r, a + __import__("math").radians(d), z)
        add.append(K.grown(f"Web{k}A", toes[k]["name"], [P(*tip), W(tip[0] + 4.0, tip[1] - 1.0, 9.0), W(tip[0] + 7.0, tip[1] - 2.0, 15.0)],
                           girth=(0.5, 0.3), design="spar", step=2.0))
        add.append(K.grown(f"Web{k}B", toes[k]["name"], [P(*tip), W(tip[0] + 4.0, tip[1] - 1.0, -9.0), W(tip[0] + 7.0, tip[1] - 2.0, -15.0)],
                           girth=(0.5, 0.3), design="spar", step=2.0))
        webs.append({"name": f"Foot{k}", "a": f"Web{k}A", "b": f"Web{k}B", "across": 5})
    return {"feeling": "the plinth: calm. Braced knee to knee, broad-footed, unmoved.",
            "add": add, "membranes": webs}


def mist():
    """SPACE, the mist: long threads hang from the knees and the toes and drift behind, apart from each other. A
    wader in fog, standing in nothing."""
    add = []
    for k, a in enumerate(K.angles(N)):
        kp = K.along(stilts[k], 0.4)[0]
        P = lambda r, z, a=__import__("math").atan2(kp[1], kp[0]): K.polar(r, a, z)
        kr, kz = K.rz(kp)
        add.append(K.grown(f"Mist{k}K", stilts[k]["name"], [P(kr, kz), P(kr + 2.0, kz - 12.0), P(kr - 1.0, kz - 24.0), P(kr + 1.5, kz - 37.0)],
                           girth=(0.12, 0.02), design="vein", sway={"dir": "tangent", "amp": 4.0, "waves": 1.4, "phase": 0.6 * k}))
        for i, (t, off) in enumerate(((0.45, 3.0), (1.0, 8.0))):
            tp = K.along(toes[k], t)[0]
            tr, tz = K.rz(tp)
            P = lambda r, z, a=__import__("math").atan2(tp[1], tp[0]): K.polar(r, a, z)
            add.append(K.grown(f"Mist{k}{i}", toes[k]["name"], [P(tr, tz), P(tr + off * 0.5, tz - 6.0), P(tr + off, tz - 11.0), P(tr + off * 0.8, tz - 16.0)],
                               girth=(0.12, 0.02), design="vein", sway={"dir": "tangent", "amp": 4.5, "waves": 1.5, "phase": 0.9 + 0.5 * i}))
    return {"feeling": "the mist: loneliness. Threads drift from its knees and toes; it stands in nothing.",
            "add": add}


SPEC = {
    "species": "Heron",
    "premise": "The Gyre Heron: a spear bill on a tripod of tall raked stilts. It waits almost still in the drift, sees "
               "only close, and strikes with sudden, violent speed.",
    "role": "predator",
    "symmetry": N,
    "lead": 10.0,
    "sway_hz": 0.35,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "herons, egrets (Ardeidae)", "kept": ["the dagger bill straight ahead", "tall bent stilts", "a still wait then a stab"],
              "changed": ["three stilts round the axis: no up", "the stilts splay to toes, a tripod"],
              "vessel": "no hull is a wading bird"},
    "spindles": [bill, core] + limbs + [shank],
    "membranes": [],
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": {"Time": flight(), "Charge": gaff(), "Mass": plinth(), "Space": mist()},
    "possession": {"top_speed": 30.0, "mouth_reach": 32.0, "attack": "lunge", "turn_rate": 7.0, "speed_ease": 5.0,
                   "aim_cone": 30.0,
                   "feel": "Short senses, narrow aim: hang still, then the strike flings you to full speed at once down the bill."},
}
