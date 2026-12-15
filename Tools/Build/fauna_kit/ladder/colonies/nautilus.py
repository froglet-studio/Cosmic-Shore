"""Nautilus (Big: 3 to 10 crystals): a coiled, chambered, tiger-striped shell laid along a logarithmic spiral, a crown
of long tentacles streaming from its mouth, and the jet funnel under them.

THE REAL ANIMAL: the chambered nautilus (Nautilus pompilius) is a cephalopod in a planispiral shell divided by septa
into chambers; the animal lives in the last, the body chamber, and lays a new septum behind itself as it grows, each
chamber a constant ratio larger than the last, so the shell's coil is a logarithmic spiral (the whorl widens about
three times a turn: Raup 1966, J. Paleontol. 40:1178, on the whorl expansion rate W; the figure for Nautilus, W about
3, is from memory, not looked up). Its shell is cream crossed by rust-red tiger bands. Some ninety tentacles ring the
mouth; under them the funnel. It swims by jet: it pulls its head into the shell, squeezing the mantle cavity, and
water leaves through the funnel; pointed toward the tentacles, the jet drives it shell-first, its usual way.
A child draws: a striped spiral shell with a bunch of wiggly tentacles out of its mouth.
THE HYPERSEA'S: each chamber is one crystal, one length of bent tube (parts/nautilus_chamber.py), laid along the
spiral by the shell's own law: each turned 50 degrees and scaled by e^(b 50 deg) from the one inside it. EXAGGERATED:
the coil (seven chambers, every one banded twice each way: the tiger stripes are the domain bands), the crown (two
crowns of six sheaths and twelve tentacles each, longer than the shell is wide, flaring like a comet's tail), and
the funnel (a trumpet with its jet drawn streaming out of it). It travels shell first (+z), the crown trailing.

WHAT WITHERS: the innermost chambers first (the coil unwinds from its centre, so what is left is still a coil, only
younger), then the inner crown, two more chambers, the funnel, a chamber, the outer crown. So it is a nautilus at
10 (a whorl and a half of shell, two crowns, the funnel), at 3 (two chambers curling round, the crown) and at 2 (the
body chamber and its crown: a striped horn with a sheaf of tentacles); at 1, the body chamber alone.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import colony as CO  # noqa: E402

B = math.log(3.1) / (2 * math.pi)     # the spiral's growth: r = r0 e^(b theta), the whorl 3.1 times wider a turn (Raup's W, from memory)
STEP = math.radians(52.0)             # each chamber turned this far from the one inside it (chosen: seven chambers make a whorl and a sliver)
S7 = 3.0                              # the body chamber's scale (chosen): the shell about 200 u across
CENTRE = 35.8                         # NautilusChamber.CENTRE: its crystal stands this far out from the coil's centre, at scale 1
RC = 20.0                             # NautilusChamber.RC: the tube's centre line round the coil, at scale 1
END = math.radians(90.0)              # the aperture: where the body chamber's tube ends, facing straight back (-z)
CHAMBERS = 7
CROWN = (4.0, 3.3)                    # the outer and the inner crown's scales (chosen: the crown's sheaths fill the aperture)
FUNNEL = 3.0

# KEEP: the member that outlasts every other first, so layout(c) is KEEP[:c] and each count loses one (the wither
# order is this list read backwards: ch1, ch2, ch3, crown_b, ch4, ch5, funnel, ch6, crown_a).
KEEP = ["ch7", "crown_a", "ch6", "funnel", "ch5", "ch4", "crown_b", "ch3", "ch2", "ch1"]

# How it moves (science, and what is chosen). A nautilus jets by retracting its head into the shell, which squeezes the
# mantle cavity, and by the funnel's own wings; the cycle runs about once a second at cruise, with the shell surging
# forward in each jet and rocking (Chamberlain 1987 and O'Dor et al. on Nautilus jet locomotion; the period, about 1 s,
# is from memory, not looked up). So: the crowns and the funnel pull forward into the aperture together (the
# retraction), the funnel squeezes across its own axis (a quick squeeze over the first 0.3 of a cycle, a slow refill),
# and the whole shell surges forward a quarter cycle later, pushed by the jet. The tentacles' own sway carries their lash.
MOTION = {"kind": "jet", "frequency_hz": 1.0, "squeeze_share": 0.3, "retract": 0.05, "surge": 0.03, "funnel_squeeze": 0.7,
          "formula": "crowns and funnel: a = (0, 0, retract * L), lag 0; funnel sq = (1, funnel_squeeze); shell chambers: a = (0, 0, surge * L), lag 0.25 (all alike, so the coil stays rigid)",
          "source": "Chamberlain 1987 (Locomotion of Nautilus, in Saunders and Landman, Nautilus: The Biology and Paleobiology of a Living Fossil, Plenum); frequency and amplitudes from memory or chosen"}

COLONY = {"name": "Nautilus", "tier": "Big", "crystals": (3, 10), "hurt_to": 1, "symmetry": 2, "becomes": "small fauna (one shell chamber)",
          "premise": "A chambered nautilus of many crystals: a tiger-striped shell coiled along a logarithmic spiral, a comet's tail of tentacles and the jet that drives it shell-first.",
          "science": "A planispiral shell of septate chambers growing by a constant ratio (a logarithmic spiral); jet propulsion by head retraction squeezing the mantle cavity through the funnel (Chamberlain 1987).",
          "motion": MOTION}


def _dir(th):
    """Out from the coil's centre at spiral angle th: the coil lies in the side view's plane (y, z), the aperture below."""
    return (0.0, -math.sin(th), math.cos(th))


def _all():
    out = {}
    th7 = END - STEP / 2
    for i in range(1, CHAMBERS + 1):
        th = th7 - STEP * (CHAMBERS - i)
        s = S7 * math.exp(-B * (th7 - th))
        d = _dir(th)
        out[f"ch{i}"] = {"id": f"ch{i}", "part": "nautilus_chamber", "role": "shell", "p": [round(CENTRE * s * v, 2) for v in d],
                         "q": CO.quat_facing(d, (1.0, 0.0, 0.0)), "s": round(s, 4), "chain": "shell", "u": round((i - 1) / (CHAMBERS - 1), 4)}
    mouth = [RC * S7 * v for v in _dir(END)]            # the aperture's centre: the body chamber's tube ends here, facing -z
    ahead = CO.quat_facing((0.0, 0.0, 1.0), (1.0, 0.0, 0.0))
    turn = math.radians(30.0)
    out["crown_a"] = {"id": "crown_a", "part": "nautilus_crown", "role": "crown", "p": [0.0, round(mouth[1], 2), -6.0], "q": ahead,
                      "s": CROWN[0], "chain": "crown", "u": 0.0}
    out["crown_b"] = {"id": "crown_b", "part": "nautilus_crown", "role": "crown", "p": [0.0, round(mouth[1] + 4.0, 2), -34.0],
                      "q": CO.quat_facing((0.0, 0.0, 1.0), (math.cos(turn), math.sin(turn), 0.0)), "s": CROWN[1], "chain": "crown", "u": 1.0}
    out["funnel"] = {"id": "funnel", "part": "nautilus_funnel", "role": "funnel", "p": [0.0, round(mouth[1] - 40.0, 2), -14.0], "q": ahead,
                     "s": FUNNEL, "chain": "funnel", "u": 0.0}
    return out


ALL = _all()


def layout(c):
    return [dict(ALL[k], p=list(ALL[k]["p"])) for k in KEEP[:max(0, min(c, len(KEEP)))]]


def motion(c, sts):
    L = max(1.0, CO.length_of("nautilus", len(KEEP)))
    out = {}
    for st in sts:
        if st["role"] == "shell":
            out[st["id"]] = {"a": (0.0, 0.0, MOTION["surge"] * L), "lag": 0.25}
        elif st["role"] == "funnel":
            out[st["id"]] = {"a": (0.0, 0.0, MOTION["retract"] * L), "lag": 0.0, "sq": (1.0, MOTION["funnel_squeeze"])}
        else:
            out[st["id"]] = {"a": (0.0, 0.0, MOTION["retract"] * L), "lag": 0.0}
    return out


# What each crystal is made of (Garrett, 2026-12-13, item 5; ladder/recipes.py). First match wins.
# Time leads: the phragmocone is the shell's clock (one chamber laid down per growth step, the spiral is growth in
# time) and the funnel is the jet; Mass second: the body chamber and the one before it are the armour the animal
# lives in. The tiger stripes are the domains: chambers alternate Gold and Ruby round the coil.
EXPRESSES = ("Time", "Gold")
RECIPE = [
    ({"id": "ch7"}, "Mass", "Gold"),             # the body chamber: the armour it lives in, the cream-gold mouth of the shell
    ({"id": "ch6"}, "Mass", "Ruby"),             # the chamber behind it: armour, a rust stripe
    ({"id": "ch[135]"}, "Time", "Gold"),         # the phragmocone: the shell's clock of growth, banded gold ...
    ({"id": "ch[24]"}, "Time", "Ruby"),          # ... and rust (the tiger stripes)
    ({"part": "nautilus_funnel"}, "Time", "Gold"),   # the jet: Time, the quick one
    ({"id": "crown_a"}, "Charge", "Jade"),       # the outer crown carries the stings
    ({"id": "crown_b"}, "Space", "Blue"),        # the inner crown: reach
]
