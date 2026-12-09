"""Ember Swarm: a flickering spark of the HyperSea that lives in hot swarms, a crown of flame tongues round its Etherion.

THE REAL ANIMAL (a spark thrown off a fire, a flame's licking tongues): 1. a child draws a bright dot with wavy
pointed tongues of flame flaring off it. 2. It moves in ONE motion: a flicker, quick darting jinks, tongues lashing.
3. No vessel is an ember; the Nettle is a bell with hanging lines, the Lantern a lit woven body.
4. With no up, the flame repeats: four S-curved tongues flare wide off the Etherion like a crown, each a pair of
wavering edges with a sheet of fire between, licking out and back. A short wisp of smoke trails on the axis with the sting.
THE HYPERSEA'S: body plan "flared crown of flame tongues": a stub core, four woven tongues (an outer and an inner
wavering edge, a membrane between) flaring wide and curling at the tip, a flicker spark off each tip, a smoke wisp.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

N = 4

core = K.grown("Core", None, [[0, 0, -1.6], [0, 0, -5.0], [0, 0, -9.0]], girth=(1.1, 0.4), design="core")
wisp = K.grown("Wisp", "Core", [[0, 0, -9.0], [0, 0, -15.0], [0, 0, -22.0]], girth=(0.3, 0.08), design="whip",
               sway={"dir": [0, 1, 0], "amp": 2.5, "waves": 1.6})
limbs, membranes, prisms = [], [], []
for k, a in enumerate(K.angles(N)):
    P = lambda r, z, a=a, k=k: K.polar(r, a, z)
    Q = lambda r, z, a=a: K.polar(r, a + 16.0, z)
    outer = K.grown(f"Tongue{k}", "Core", [P(1.2, -2.0), P(7.0, -2.5), P(14.0, -4.0), Q(22.0, -5.0), Q(28.0, -9.0)],
                    girth=(0.7, 0.2), design="spar", sway={"dir": "radial", "amp": 2.0, "waves": 1.1, "phase": 0.3 * k})
    inner = K.grown(f"Lick{k}", "Core", [P(1.1, -5.0), P(6.0, -7.5), P(12.0, -11.0), Q(20.0, -11.0), Q(27.0, -12.0)],
                    girth=(0.45, 0.15), design="vein", sway={"dir": "radial", "amp": 2.0, "waves": 1.1, "phase": 0.3 * k})
    spark = K.grown(f"Spark{k}", f"Tongue{k}", [Q(28.0, -9.0), Q(31.0, -12.0), K.polar(32.0, a + 28.0, -16.0),
                    K.polar(31.0, a + 40.0, -21.0)], girth=(0.25, 0.05), design="tendril",
                    sway={"dir": [0, 1, 0], "amp": 2.5, "waves": 2.0, "phase": 0.5 + 0.3 * k})
    limbs += [outer, inner, spark]
    membranes.append({"name": f"Flame{k}", "a": f"Tongue{k}", "b": f"Lick{k}", "across": 4})
    for tag, limb, t in (("a", spark, 0.5), ("b", outer, 0.8)):
        at, axis = K.along(limb, t)
        prisms.append({"name": f"Coal{k}{tag}", "spindle": limb["name"], "kind": "health", "at": at,
                       "size": [0.5, 1.2, 2.6], "axis": axis})
prisms.append({"name": "Sting", "spindle": "Wisp", "kind": "danger", "role": "stinger", "at": [0, 0, -26.0],
               "size": [0.5, 0.5, 5.0], "axis": [0, 0, 1]})

# ---- THE FOUR ELEMENT FORMS (elements.py): the Ember's own anatomy for each element (fauna-maker step 6.5) ----
# Each tongue crosses the axis and licks out on the far side (its tip about 28 u out at z -9, its spark 31 u out at
# z -21), so a form works from where each limb really ends, never from its angle. Nothing may reach behind z -23
# (the sting's front), and the body is heavy (4,943 vertices): every form adds a little, and Mass re-spaces it.
tongues = [(k, K.find(limbs, f"Tongue{k}"), K.find(limbs, f"Lick{k}"), K.find(limbs, f"Spark{k}")) for k in range(N)]
FLOOR = -22.5                                          # the furthest back anything added may reach


def flung(p, out, back, lift=0.0):
    """Four points from p, flung `out` further from the axis, `back` along it and `lift` round it (never past FLOOR)."""
    r = (p[0] ** 2 + p[1] ** 2) ** 0.5
    ux, uy = p[0] / r, p[1] / r
    pts = []
    for f in (0.0, 0.3, 0.6, 1.0):
        pts.append([round(p[0] + ux * out * f - uy * lift * f * f, 6), round(p[1] + uy * out * f + ux * lift * f * f, 6),
                    round(max(FLOOR, p[2] - back * f), 6)])
    return pts


def flare():
    """TIME, the flare: delight. A streamer flies off each tongue tip, swept round the axis and whipping, so the
    crown spins a pinwheel of light wider than its body. (Flung straight out the streamers read as the Shark, 0.50;
    swept round, 0.55 from the Clawfish.)"""
    add = []
    for k, tongue, lick, spark in tongues:
        add.append(K.grown(f"Stream{k}", tongue["name"], flung(tongue["path"][-1], 18.0, 4.0, 20.0), girth=(0.16, 0.03), design="whip",
                           sway={"dir": [0, 0, 1], "amp": 3.5, "waves": 2.2, "pow": 1.3, "phase": 1.0 + 0.4 * k}))
    return {"feeling": "the flare: delight. Streamers whirl off it, a pinwheel of light.", "add": add}


def brand():
    """CHARGE, the brand: lovely and it burns. Each tongue tip runs on into a long hooked claw curling forward round
    the crown, and the licks bristle outward."""
    add, change = [], {}
    for k, tongue, lick, spark in tongues:
        p = tongue["path"][-1]
        hook = flung(p, 14.0, -7.0, 8.0)[:3] + [flung(p, 12.0, -8.5, 14.0)[3]]     # out and forward, the tip turned in round the crown
        add.append(K.grown(f"Claw{k}", tongue["name"], hook,
                           girth=(0.45, 0.05), design="spar", barbs=False))
        change[lick["name"]] = {"barbs": {"count": 5, "length": [2.0, 0.6], "angle": 64.0, "sides": 1, "dir": "tangent", "flutter": 0.9}}
    return {"feeling": "the brand: lovely and it burns. Hooked claws curl off every tongue.",
            "add": add, "change": change}


def hearth():
    """MASS, the hearth: old, slow heat. A strut braces each tongue tip to the next tongue's lick, so the crown is
    a ring and not a burst, and each tip spreads into a short broad spade; nothing on it flickers."""
    add, change, webs = [], {}, []
    for k, tongue, lick, spark in tongues:
        nxt = K.find(limbs, f"Lick{(k + 1) % N}")
        p, q = tongue["path"][-1], K.along(nxt, 0.9)[0]
        mid = [(p[c] + q[c]) / 2 * 1.08 for c in range(2)] + [(p[2] + q[2]) / 2 - 1.0]
        brace = K.grown(f"Brace{k}", tongue["name"], [p, mid, q], girth=(0.45, 0.35), design="rib", step=2.2)
        brace["to_limb"] = nxt["name"]
        add.append(brace)
        # a short broad spade at each tongue tip: two stubs splayed forward and back, webbed
        add.append(K.grown(f"SpadeA{k}", tongue["name"], flung(p, 10.0, -5.0, 4.0)[::2] + [flung(p, 11.0, -6.0, 4.0)[3]], girth=(0.55, 0.35), design="spar", step=2.0))
        add.append(K.grown(f"SpadeB{k}", tongue["name"], flung(p, 10.0, 9.0, -4.0)[::2] + [flung(p, 11.0, 10.0, -4.0)[3]], girth=(0.55, 0.35), design="spar", step=2.0))
        webs.append({"name": f"Spade{k}", "a": f"SpadeA{k}", "b": f"SpadeB{k}", "across": 3})
        for lim in (tongue, lick):
            change[lim["name"]] = {"step": 1.8}
    return {"feeling": "the hearth: old, slow heat. Braced into one ring; it smoulders.",
            "add": add, "change": change, "membranes": webs}


def cinder():
    """SPACE, the drift: far from the fire. Two thin threads hang from each spark, leaning apart with wide gaps,
    like ash lifted a long way off."""
    add = []
    for k, tongue, lick, spark in tongues:
        for i, (at, out, back, lift) in enumerate(((spark["path"][-1], 6.0, 1.0, 14.0), (spark["path"][2], 8.0, 6.0, -14.0))):
            add.append(K.grown(f"Drift{k}{i}", spark["name"], flung(at, out, back, lift), girth=(0.12, 0.02), design="vein",
                               sway={"dir": [0, 0, 1], "amp": 3.0, "waves": 1.4, "pow": 1.2, "phase": 0.7 + 0.45 * i + 0.3 * k}))
    return {"feeling": "the drift: far from the fire. Lone threads lean off every spark.", "add": add}


SPEC = {
    "species": "Ember",
    "premise": "An Ember Swarm spark: a crown of flame tongues round its Etherion, flickering through hot swarms. "
               "It is for the joy of speed in a crowd: dart, jink, scatter like sparks off a fire.",
    "role": "herbivore",
    "symmetry": N,
    "sway_hz": 1.6,
    "steering_up": "carried",
    "mouth": "front",
    "clade": {"real": "a spark thrown off a fire and a flame's licking tongues",
              "kept": ["the bright core", "wavy pointed tongues of flame", "a quick flicker"],
              "changed": ["four tongues round the axis: no up", "each tongue a woven sheet between two edges",
                          "a smoke wisp and sting on the axis"],
              "vessel": "no hull is an ember"},
    "spindles": [core] + limbs + [wisp],
    "membranes": membranes,
    "prisms": prisms,
    "elements": K.elements(prisms),
    "forms": {"Time": flare(), "Charge": brand(), "Mass": hearth(), "Space": cinder()},
    "possession": {"top_speed": 32.0, "mouth_reach": 30.0, "attack": "whip", "turn_rate": 8.0, "speed_ease": 4.0,
                   "feel": "Quick and jittery: snaps to full speed and jinks hard. Flicker through the swarm, never stop."},
}
