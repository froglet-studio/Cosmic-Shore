#!/usr/bin/env python3
"""The Dolphin's sling against Switchback's course, on paper.

A READER: it writes nothing. It reads the shipped numbers (the Dolphin's ChargeBoostAction and drift assets, its
prefab, SwitchbackCourse.cs, SwitchbackBlastRun.cs) and prints, per intensity, what a pilot who holds the drift from
ring to ring can do there: how fast the chain of slings settles, how far the nose can swing in a leg, how far one
boost carries, and how small the release aim has to be. Docs/ElementalLoop/DOLPHIN_KIT_PLAN.md section 1 uses it.

    py Tools/Build/dolphin_sling_model.py            # the table
    py Tools/Build/dolphin_sling_model.py --json     # the same numbers as JSON

The model (DOLPHIN_ENERGY_ECONOMY.md section 2; nothing here is measured in the game):
  - a drift freezes the course and the speed it started at, the nose turns at turnRate x Mult, the bank fills;
  - a release snaps the course to the nose and starts a discharge: speed = cruise x BoostMultiplier x ChargedBoostCharge,
    BoostMultiplier falling with the meter, ChargedBoostCharge pinned where the charge ended;
  - a pilot who drifts again at the top of the discharge keeps that speed for the next leg (Yash did this on 19 of 21
    re-drifts in his recorded race), so a course of legs L settles where one leg's drift banks what the next sling spends.
It is a perfect pilot with no prism hits: an upper bound on pace, and a fair reading of geometry.
"""
import json
import math
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
A = ROOT / "Assets"


def field(path, name):
    m = re.search(rf"^\s*{re.escape(name)}:\s*([-\d.]+)", path.read_text(encoding="utf-8"), re.M)
    if not m:
        raise SystemExit(f"{path.name}: no field {name}")
    return float(m.group(1))


def table(text, name):
    m = re.search(rf"{re.escape(name)}\s*=\s*new\[\]\s*\{{([^}}]*)\}}", text)
    if not m:
        raise SystemExit(f"no table {name}")
    return [float(x.strip().rstrip("f")) for x in m.group(1).split(",")]


def const(text, name):
    m = re.search(rf"const float {re.escape(name)}\s*=\s*([-\d.]+)f", text)
    if not m:
        raise SystemExit(f"no const {name}")
    return float(m.group(1))


def load():
    boost = A / "_SO_Assets/VesselActions/Dolphin/ChargeBoostAction.asset"
    drift = A / "_SO_Assets/VesselActions/Dolphin/DolphinDriftAction.asset"
    prefab = A / "_Prefabs/Spacevessels/Dolphin.prefab"
    course = (A / "_Scripts/Controller/Arcade/Switchback/SwitchbackCourse.cs").read_text(encoding="utf-8")
    blast = (A / "_Scripts/Controller/Arcade/Switchback/SwitchbackBlastRun.cs").read_text(encoding="utf-8")
    ring = re.search(r"new\[\]\s*\{\s*WidestRingRadius,\s*([^}]*)\}", course)
    bore = re.search(r"BoreRadius\(int intensity, bool gauntlet\)\s*=>\s*new\[\]\s*\{([^}]*)\}", blast)
    return {
        "cruise": field(prefab, "DefaultThrottleScaler"),
        "turn": field(prefab, "YawScaler") * field(drift, "Mult"),
        "maxBoost": field(boost, "maxBoostMultiplier"),
        "fillSeconds": field(boost, "chargeTimeToFull"),
        "drainSeconds": field(boost, "dischargeTimeToEmpty"),
        "rateRest": field(boost, "chargeRateMultiplierAtRestTime"),
        "rateFull": field(boost, "chargeRateMultiplierAtFullTime"),
        "minStep": table(course, "MinStep"), "maxStep": table(course, "MaxStep"),
        "hairpinEvery": table(course, "HairpinEvery"),
        "hairpinMin": table(course, "HairpinMinDegrees"), "hairpinMax": table(course, "HairpinMaxDegrees"),
        "slingShare": table(course, "SlingLegShare") if "SlingLegShare" in course else [0, 0, 0, 0],
        "ring": [const(course, "WidestRingRadius")] + [float(x.strip().rstrip("f")) for x in ring.group(1).split(",")],
        "bore": [float(x.strip().rstrip("f")) for x in bore.group(1).split(",")][:4],
        "eye": 18.0,   # BreakwaterCourseSettings.EyeRadius: the hole in every Blast Run door
        "keyShare": const(blast, "KeyLeadShare"), "keyMin": const(blast, "KeyLeadMin"),
        "keyMax": const(blast, "KeyLeadMax") - 2 * const(blast, "DoorSetback"),
    }


def rung(n, i, samples=20000, seed=45):
    time01 = 0.0 if i == 0 else 0.5          # ElementLadder: I2-I4 start at Time 5
    m = n["maxBoost"] - 1.0
    k = (n["rateRest"] + (n["rateFull"] - n["rateRest"]) * time01) / n["fillSeconds"]
    speed = lambda f: n["cruise"] * (1 + m * f) ** 2
    reach = lambda f: n["cruise"] * (1 + m * f) * (1 + m * f / 2) * n["drainSeconds"] * f

    def settle(leg):
        f = 0.5
        for _ in range(60):
            f = 0.5 * f + 0.5 * min(1.0, leg * k / speed(f))
        return f

    lo, hi = n["minStep"][i], n["maxStep"][i]
    mid = settle((lo + hi) / 2)
    out = {
        "intensity": i + 1, "timeLevel": 0 if i == 0 else 5,
        "bankSeconds": round(1 / k, 2), "peakSpeed": round(speed(1.0)),
        "legs": [lo, hi], "settledBank": round(mid, 2), "settledSpeed": round(speed(mid)),
        "legSeconds": round((lo + hi) / 2 / speed(mid), 2),
        "noseSwingInALeg": round(n["turn"] * (lo + hi) / 2 / speed(mid)),
        "slingReach": round(reach(mid)), "fullSlingReach": round(reach(1.0)),
        "aimDegrees": {
            "ring": round(math.degrees(math.atan(n["ring"][i] / ((lo + hi) / 2))), 1),
            "doorEye": round(math.degrees(math.atan(n["eye"] / ((lo + hi) / 2))), 1),
            "bore": round(math.degrees(math.atan(n["bore"][i] / ((lo + hi) / 2))), 1) if n["bore"][i] > 0 else 0.0,
        },
    }
    every = int(n["hairpinEvery"][i])
    if every:
        rng = random.Random(seed + i)
        late = over = spent = 0.0
        share = n["slingShare"][i]
        for _ in range(samples):
            leg_in = rng.uniform(lo, hi)
            leg_out = rng.uniform(lo + (hi - lo) * share, hi)
            turn = rng.uniform(n["hairpinMin"][i], n["hairpinMax"][i])
            f = settle(leg_in)
            v = speed(f)
            lead = min(max(n["keyShare"] * leg_in, n["keyMin"]), n["keyMax"])   # the nose is on the leg until the key
            short = turn / n["turn"] - lead / v
            if short > 0:
                late += 1
                over += short * v
            spent += min(1.0, leg_out / max(1.0, reach(f)))
        out["hairpin"] = {
            "degrees": [n["hairpinMin"][i], n["hairpinMax"][i]],
            "noseNotRoundByTheRing": round(late / samples, 2),
            "meanOverrun": round(over / max(1.0, late)),
            "legOut": [round(lo + (hi - lo) * share), hi],
            "boostSpentOnTheLegOut": round(spent / samples, 2),
        }
    return out


def main():
    n = load()
    rows = [rung(n, i) for i in range(4)]
    if "--json" in sys.argv:
        print(json.dumps({"numbers": n, "rungs": rows}, indent=1))
        return
    print(f"Dolphin: cruise {n['cruise']:.0f} u/s, peak {rows[0]['peakSpeed']} u/s (x{n['maxBoost']} squared), "
          f"drift nose {n['turn']:.0f} deg/s, drain {n['drainSeconds']} s")
    for r in rows:
        a = r["aimDegrees"]
        print(f"I{r['intensity']} (Time {r['timeLevel']}): bank {r['bankSeconds']} s, legs {r['legs'][0]:.0f}-{r['legs'][1]:.0f} u, "
              f"chain settles at {r['settledSpeed']} u/s (bank {r['settledBank']}), a leg lasts {r['legSeconds']} s "
              f"= {r['noseSwingInALeg']} deg of nose, one sling carries {r['slingReach']} u (full bank {r['fullSlingReach']}); "
              f"aim: ring {a['ring']} deg, door eye {a['doorEye']} deg, bore {a['bore']} deg")
        h = r.get("hairpin")
        if h:
            print(f"    hairpins {h['degrees'][0]:.0f}-{h['degrees'][1]:.0f} deg: nose not round by the ring on "
                  f"{h['noseNotRoundByTheRing']:.0%} (overrun {h['meanOverrun']} u); leg out {h['legOut'][0]:.0f}-{h['legOut'][1]:.0f} u "
                  f"holds {h['boostSpentOnTheLegOut']:.0%} of the sling")


if __name__ == "__main__":
    main()
