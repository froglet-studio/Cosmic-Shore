"""Lionfish (Big: 3 to 10 crystals): a deep striped trunk crowned with long separate venom spines, two pairs of huge
feathery fans spread like wings, a blunt head with feathered tufts, and a rounded tail fan.

THE REAL ANIMAL: Pterois volitans: 13 long, separate dorsal spines joined only near the base, 3 anal and 2 pelvic
spines, every one grooved with venom glands; pectoral fins so large they reach past the anal fin, their rays free
and feathery at the tips; a laterally compressed body banded red and white (Morris 2009, NOAA Tech. Memo NOS NCCOS
99). It hunts by spreading its pectorals wide and herding small fish into a corner, then engulfs them in one strike
(Albins and Lyons 2012, Mar. Ecol. Prog. Ser. 448:1). A child draws: a stripy fish with a crown of needles and two
big frilly fans.
THE HYPERSEA'S: with no up, the dorsal crown and the anal/pelvic spines are the same crown twice: each trunk band
carries two venom spines on each deep side, the head one more (nine a side at the top count), and two soft-fin bands
behind them each a venom spine leading a rounded webbed sail (the soft dorsal and the anal fin). The
exaggerations (chosen): the spines are three times the trunk's depth and the first ones the longest; the fans are
doubled (two shoulder members, rolled 18 degrees either way, so each side carries an upper and a lower fan) and each
spans three and a half trunk depths; the trunk's bands are painted by domain, ruby and gold.

WHAT WITHERS (ORDER): crown4, crown3, soft2, fan2, crown2, soft1, tail, crown1, fan1; the head is last. So at 4
crystals it is head, fans, one crown of needles and the tail fan; at 3 a head with spread fans and its crown of
needles (still a lionfish); at 2 a bristling head with fans; at 1 the head alone, its first spines and tufts.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import colony as CO  # noqa: E402

HEAD = 2.5
FANS = [2.5, 2.4]                                   # the two shoulder members, by place
FAN_ROLL = [32.0, -32.0]                            # degrees each fan pair is rolled about the axis: an upper and a lower fan a side (chosen)
CROWNS = [2.4, 2.55, 2.5, 2.3]                       # each crown band's scale, by place: the needles rise to their tallest at the second band, then fall
SOFTS = [2.1, 1.85]                                  # the soft-fin bands behind the crown, the trunk tapering to the tail
TAIL = 2.1
ORDER = ["crown4", "crown3", "soft2", "fan2", "crown2", "soft1", "tail", "crown1", "fan1"]     # first to wither first; the head is last
assert len(ORDER) == 9 and len(set(ORDER)) == 9

# How it moves (science and chosen numbers). A lionfish cruises slowly, hovering and creeping on its pectoral and
# soft median fins, and swims faster with a body-and-tail (subcarangiform) wave; hunting, it holds its pectorals
# flared wide and edges toward the prey (Albins and Lyons 2012; Morris 2009). One sine a station: the body carries a
# lateral wave (the member's own x, across the crown's plane) that grows with the square of the share along it,
# 0.08 L at the tail (chosen), a wave 1.2 L long (chosen) at 0.6 Hz (chosen: a slow creep, from memory, not looked
# up); the fan members flare and fold (scaled across by 1.0 to 0.82, the squeeze a third of the cycle, chosen) a
# tenth of a cycle after the head: the herding display. A fan cannot beat out of step with its own trunk band (one
# sine a station).
MOTION = {"kind": "wave", "frequency_hz": 0.6, "squeeze_share": 0.33, "plane": "lateral (the member's own x)",
          "amplitude_tail": 0.08, "amplitude_pow": 2.0, "wavelength": 1.2, "fan_sq": [1.0, 0.82], "fan_lag": 0.1,
          "formula": "x(u, t) = amplitude_tail * L * u^2 * sin(2 pi (u / wavelength - frequency_hz * t)); fans scaled across by fan_sq over squeeze_share",
          "source": "Albins and Lyons 2012, Invasive red lionfish Pterois volitans blow directed jets of water at prey fish, Mar. Ecol. Prog. Ser. 448:1 (the flared-pectoral herding); amplitudes and frequency chosen"}

COLONY = {"name": "Lionfish", "tier": "Big", "crystals": (3, 10), "hurt_to": 1, "symmetry": 2, "becomes": "tadpole",
          "premise": "A lionfish of many crystals: a crown of long venom spines, two pairs of feathery fans spread like wings, a striped trunk and a round tail fan.",
          "science": "Pterois volitans: separate venomous dorsal, pelvic and anal spines; huge pectorals flared to corral prey; a slow creeping swim.",
          "motion": MOTION}


def members(c):
    have = set(ORDER[len(ORDER) - (c - 1):]) if c > 1 else set()
    out = [("head", "lionfish_head", "head", HEAD)]
    for i, s in enumerate(FANS):
        if f"fan{i + 1}" in have:
            out.append((f"fan{i + 1}", "lionfish_fan", "body", s))
    for i, s in enumerate(CROWNS):
        if f"crown{i + 1}" in have:
            out.append((f"crown{i + 1}", "lionfish_crown", "body", s))
    for i, s in enumerate(SOFTS):
        if f"soft{i + 1}" in have:
            out.append((f"soft{i + 1}", "lionfish_soft", "body", s))
    if "tail" in have:
        out.append(("tail", "lionfish_tail", "tail", TAIL))
    return out


def layout(c):
    out = CO.chain(members(c), lap=0.0, name="spine")
    for st in out:
        if st["id"].startswith("fan"):
            a = math.radians(FAN_ROLL[int(st["id"][3:]) - 1])
            st["q"] = CO.quat_facing((0.0, 0.0, 1.0), (math.cos(a), math.sin(a), 0.0))
    return out


def motion(c, sts):
    front = sts[0]["p"][2] + CO.load_part(sts[0]["part"])["front"] * sts[0]["s"]
    L = max(1.0, front - CO.tail_point(sts[-1])[2])
    out = {}
    for st in sts:
        part = CO.load_part(st["part"])
        u = min(1.0, (front - (st["p"][2] - 0.5 * part["rear"] * st["s"])) / L)
        amp = MOTION["amplitude_tail"] * L * u ** MOTION["amplitude_pow"]
        slope = amp * 2 * math.pi / (MOTION["wavelength"] * L)
        m = {"a": (amp, 0.0, 0.0), "lag": u / MOTION["wavelength"], "tilt": math.atan(slope), "hinge": (0.0, 1.0, 0.0)}
        if st["id"].startswith("fan"):
            m["sq"] = tuple(MOTION["fan_sq"])
        out[st["id"]] = m
    return out


# What each crystal is made of (Garrett, 2026-12-13, item 5; ladder/recipes.py). Charge is the venom crown, Space the
# fans, the bands are ruby and gold like the real animal's red and white, the fans and tail blue.
EXPRESSES = ("Charge", "Ruby")
RECIPE = [
    ({"part": "lionfish_head"}, "Mass", "Ruby"),          # the blunt bow: the one heavy thing it owns
    ({"part": "lionfish_fan"}, "Space", "Blue"),          # the feathery fans: membranes, reach
    ({"id": "crown[24]"}, "Charge", "Gold"),              # the pale bands between the red
    ({"part": "lionfish_crown"}, "Charge", "Ruby"),       # the venom crown: Charge
    ({"part": "lionfish_soft"}, "Charge", "Ruby"),        # the soft fins, each led by a venom spine (the anal spines)
    ({"part": "lionfish_tail"}, "Time", "Blue"),          # the tail fan gives the strike's burst
]
