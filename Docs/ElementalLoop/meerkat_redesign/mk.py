"""Meerkat redesign measurement: Regatta shuffle + Warpline I1-I4 through the real judge."""
import sys, json, math, os, argparse, concurrent.futures as cf
ROOT = "/home/user/Cosmic-Shore"
sys.path.insert(0, ROOT + "/Tools/Compute/evaluators")
import regatta_judge as rj

def regatta(overrides=None, seeds=(1, 2), start="card", which="shuffle", limit=400):
    out = {}
    courses = rj.shipped_courses(which)
    def one(nc):
        n, g = nc
        r = rj.judge(g, ["Meerkat"], list(seeds), limit_s=limit, overrides=overrides, start=start, workers=1)
        return n, [s.get("finish_s") for race in r["races"] for s in race["seats"]], r["notes"]
    with cf.ThreadPoolExecutor(3) as ex:
        for n, ts, notes in ex.map(one, courses):
            out[n] = ts
            if notes: print(n, notes, file=sys.stderr)
    return out

def warpline(overrides=None, seeds=(1, 2), start="card", limit=400):
    out = {}
    def one(i):
        r = rj.judge({"version": 1, "intensity": i}, ["Meerkat"], list(seeds), limit_s=limit, overrides=overrides,
                     start=start, mode="Warpline", intensity=i, workers=1)
        return i, [s.get("finish_s") for race in r["races"] for s in race["seats"]], r["notes"]
    with cf.ThreadPoolExecutor(3) as ex:
        for i, ts, notes in ex.map(one, (1, 2, 3, 4)):
            out[f"I{i}"] = ts
            if notes: print(i, notes, file=sys.stderr)
    return out

def summary(d, limit=400):
    return {"geo": round(rj.balance_score({k: [t if t else limit for t in v] for k, v in d.items()}), 1),
            "dnf": sum(1 for v in d.values() for t in v if t is None), "by": d}

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", required=True)
    ap.add_argument("--ov", default="[]", help="overrides JSON list")
    ap.add_argument("--seeds", default="1,2")
    ap.add_argument("--start", default="card")
    ap.add_argument("--which", default="shuffle")
    ap.add_argument("--game", default="regatta")
    ap.add_argument("--limit", type=float, default=400)
    a = ap.parse_args()
    ov = json.loads(a.ov) or None
    seeds = [int(s) for s in a.seeds.split(",")]
    st = a.start if a.start in ("card", "rest", "L5") else json.loads(a.start)
    d = (regatta(ov, seeds, st, a.which, a.limit) if a.game == "regatta" else warpline(ov, seeds, st, a.limit))
    s = summary(d, a.limit)
    s.update(name=a.name, game=a.game, start=a.start, seeds=seeds, ov=ov)
    print(json.dumps(s))
    with open("results.jsonl", "a") as f: f.write(json.dumps(s) + "\n")
