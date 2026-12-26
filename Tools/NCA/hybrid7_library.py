"""The hybrid library: every checkpoint of every hybrid run, scored by the scorecard (hybrid7_probe.py), kept as
living fossils, and the distinct ones picked for the lab page.

    python3 Tools/NCA/hybrid7_library.py score  --runs /mnt/project-files/hybrid3d/h7 [--threads 1]   # probe new checkpoints
    python3 Tools/NCA/hybrid7_library.py table                                                          # print the library
    python3 Tools/NCA/hybrid7_library.py pick   --out Tools/NCA/hybrid_viewer/library.json [--n 6]     # elites -> page

lib.jsonl (one line per checkpoint): run, step, model path, forms, the scorecard and every hybrid run's numbers.

ELITES. A rule is kept if it is the best in its niche, MAP-Elites style. Niches: how often hybrids stay mixed
(mixed_time in quarters) x what kind of surprise it makes most (twins / a third animal / runaway / none).
Quality inside a niche: fidelity of the pure animals (lower error) with dust as a heavy penalty
(Garrett: stray fragments break the illusion; weight them high even when tiny). The incumbent (h1 step 4000,
three animals) is always kept as the control.
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
LIB = "/mnt/project-files/hybrid3d/h7/lib.jsonl"
PROBES = "/mnt/project-files/hybrid3d/h7/probes"


def load(lib=LIB):
    if not os.path.isfile(lib):
        return []
    return [json.loads(l) for l in open(lib) if l.strip()]


def score_new(runs_root, threads=1, steps=600, extra=()):
    from hybrid7_probe import probe, sheet
    have = {(r["run"], r["step"]) for r in load()}
    todo = []
    for d in sorted(glob.glob(os.path.join(runs_root, "*"))) + list(extra):
        for m in sorted(glob.glob(os.path.join(d, "model_*.pt"))):
            st = int(re.findall(r"model_(\d+)", m)[0])
            run = os.path.basename(d.rstrip("/"))
            parent = json.load(open(os.path.join(d, "config.json"))).get("forked_from", {}) if os.path.isfile(os.path.join(d, "config.json")) else {}
            if parent and st <= parent.get("step", 0):
                continue                                   # a copy of the parent's checkpoint, scored under the parent
            if (run, st) not in have and st > 0:
                todo.append((run, st, m))
    for run, st, m in todo:
        forms = 3 if run.startswith("h1") else 7
        out, X, meta, names = probe(m, forms, steps, threads=threads)
        pd = os.path.join(PROBES, f"{run}_{st:05d}")
        os.makedirs(pd, exist_ok=True)
        sheet(X, meta, names, os.path.join(pd, "sheet.png"))
        json.dump(out, open(os.path.join(pd, "score.json"), "w"))
        row = {"run": run, "step": st, "model": m, "forms": forms, "score": out["score"],
               "runs": [{k: v for k, v in r.items() if k != "trace"} for r in out["runs"]]}
        with open(LIB, "a") as f:
            f.write(json.dumps(row) + "\n")
        s = out["score"]
        print(f"{run} {st}: fid {s['fid']:.5f} cut {s['cut_fid']:.5f} dust {s['dust_pure']:.1f}/{s['dust_hybrid']:.1f} "
              f"mixed {s['mixed_time']:.2f} end {s['mixed_end']:.2f} flips {s['flips']:.2f} third {s['third']:.2f} "
              f"twins {s['multi_body']:.2f} runaway {s['runaway']:.2f}", flush=True)


def niche(s):
    kind = max((("twins", s["multi_body"] + s["cut_multi"]), ("third", s["third"]), ("runaway", s["runaway"])), key=lambda t: t[1])
    return (min(3, int(s["mixed_time"] * 4)), kind[0] if kind[1] > 0.05 else "none")


_E0 = None


def rel(r):
    """(rel, cut_rel): pure-animal error as a share of an empty grid's error (1.0 = dead), back-filled for old rows."""
    global _E0
    s = r["score"]
    if "rel" in s:
        return s["rel"], s["cut_rel"]
    if _E0 is None:
        from hybrid7_probe import empty_err
        from hybrid7 import load_targets
        _, _, nm = load_targets(); _E0 = dict(zip(nm, empty_err()))
    pu = [x for x in r["runs"] if x["kind"] == "pure"]; cu = [x for x in r["runs"] if x["kind"] == "cut"]
    return (sum(x["fid"] / _E0[x["a"]] for x in pu) / len(pu), sum(x["fid"] / _E0[x["a"]] for x in cu) / len(cu))


SHORT = {"m1": "Seven, full-size hybrids", "m1s1": "Seven, full-size hybrids", "m2": "Seven, truer shapes",
         "m2c": "Seven, truer shapes", "m2a": "Seven, long-lived hybrids", "m2w": "Seven, wide (slower)",
         "m0": "Seven, no dust penalty", "m2t": "Seven, thick nettle"}
FULL = 0.4     # a hybrid body at least 40% the size of its bigger parent counts as a whole creature


def chimera(r):
    """Share of mixes that stay mixed in a WHOLE body: mixed_time weighted by full size. A hybrid that keeps both
    genomes by shrinking to a 50-cell blob scores 0 here (the hygiene arm's mixed share was mostly that)."""
    hy = [h for h in r["runs"] if h["kind"] in ("blend", "splice")]
    return sum(h["mixed_time"] * (FULL <= h["runaway"] <= 2.5) for h in hy) / max(len(hy), 1)


def quality(r):
    """Higher is better: pure animals close to their targets after 900 steps (and after a cut), dust weighted
    heavily (one stray speck per run costs as much as a whole animal's worth of shape error: Garrett wants them gone)."""
    s = r["score"]
    a, c = rel(r)
    return -(a + 0.5 * c) - 1.0 * (s["dust_pure"] + s["dust_hybrid"]) - 0.5 * s["dead"] + 0.5 * chimera(r)


def elites(rows):
    best = {}
    for r in rows:
        k = niche(r["score"])
        if k not in best or quality(r) > quality(best[k]):
            best[k] = r
    return best


def describe(h):
    a, b = h["a"], h["b"]
    bits = []
    if h["mixed_time"] > 0.5:
        bits.append(f"stays mixed {round(100 * h['mixed_time'])}% of the time")
    if h["flips"] >= 2:
        bits.append(f"the lead changes hands {h['flips']} times")
    if h["third"] > 0.15:
        bits.append(f"a {h['third_who']} appears ({round(100 * h['third'])}%) though neither parent is one")
    if h["bodies"] >= 2:
        bits.append(f"splits into {h['bodies']} bodies")
    if h["runaway"] > 2.5:
        bits.append(f"keeps growing ({h['runaway']:.1f}x the bigger parent)")
    share = sorted(zip(h.get("_names", []), h["share"]), key=lambda t: -t[1])[:2]
    tail = " Ends " + " / ".join(f"{n} {round(100 * v)}%" for n, v in share if v > 0.05) + "." if share else ""
    return (", ".join(bits).capitalize() + "." if bits else "Settles quickly.") + tail


def interest(h):
    if not FULL <= h["runaway"]:
        return -1.0                                     # a shrunken blob is not a creature to show
    return h["mixed_time"] + 0.25 * min(h["flips"], 4) + 2 * (h["third"] > 0.15) + 1.5 * (h["bodies"] >= 2) + 0.5 * (h["runaway"] > 2.5) - 0.002 * h["dust"]


def surprises(row, n=5):
    names = [r["a"] for r in row["runs"] if r["kind"] == "pure"]
    hy = [dict(r, _names=names) for r in row["runs"] if r["kind"] in ("blend", "splice")]
    hy.sort(key=interest, reverse=True)
    out, used = [], set()
    for h in hy:
        key = frozenset((h["a"], h["b"]))
        if key in used or interest(h) < 0.3:
            continue
        used.add(key)
        lab = f"{h['a'].capitalize()} + {h['b']} seed" if h["kind"] == "blend" else f"{h['a'].capitalize()} | {h['b']} splice"
        out.append({"label": lab, "kind": h["kind"], "a": h["a"], "b": h["b"], "t": 0.5 if h["kind"] == "blend" else None, "say": describe(h)})
        if len(out) >= n - 1:
            break
    cuts = [r for r in row["runs"] if r["kind"] == "cut" and r["bodies"] >= 2]
    if cuts:
        c = cuts[0]
        out.append({"label": f"Split a {c['a']}", "kind": "split", "a": c["a"], "say": f"Cut in two, the {c['a']} regrows as {c['bodies']} bodies."})
    else:
        out.append({"label": "Shoot a puffer", "kind": "shoot", "a": names[-1], "say": "Grown, then shot through: watch the tunnel close."})
    return [{k: v for k, v in s.items() if v is not None} for s in out]


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("score"); s.add_argument("--runs", default="/mnt/project-files/hybrid3d/h7"); s.add_argument("--threads", type=int, default=1)
    s.add_argument("--steps", type=int, default=600); s.add_argument("--extra", nargs="*", default=[])
    sub.add_parser("table")
    p = sub.add_parser("pick"); p.add_argument("--out", required=True); p.add_argument("--n", type=int, default=4); p.add_argument("--max-rel", type=float, default=0.75)
    a = ap.parse_args()
    if a.cmd == "score":
        score_new(a.runs, a.threads, a.steps, a.extra)
    elif a.cmd == "table":
        for r in sorted(load(), key=lambda r: (r["run"], r["step"])):
            s = r["score"]
            print(f"{r['run']:8s} {r['step']:5d} {str(niche(s)):18s} q {quality(r):.3f} rel {rel(r)[0]:.3f}/{rel(r)[1]:.3f} mixed {s['mixed_time']:.2f} "
                  f"third {s['third']:.2f} twins {s['multi_body']:.2f}/{s['cut_multi']:.2f} runaway {s['runaway']:.2f} dust {s['dust_pure']:.1f}/{s['dust_hybrid']:.1f}")
    else:
        rows = [r for r in load() if not r["run"].startswith("h1")]
        ok = [r for r in rows if rel(r)[0] <= a.max_rel and r["score"]["dead"] <= 0.1]
        pick = sorted(ok, key=quality, reverse=True)[:1]                 # the most faithful rule always
        for r in sorted(elites(ok).values(), key=quality, reverse=True):  # then the best of each other niche
            if len(pick) < a.n and all(niche(r["score"]) != niche(p_["score"]) for p_ in pick):
                pick.append(r)
        wide = lambda r_: r_["run"] == "m2w"
        pick.sort(key=wide)                                # the page opens on the first rule: keep it on the fast kernel
        spec = json.load(open(a.out))
        keep = [r for r in spec["rules"] if r["id"].startswith("h1-")]
        new = []
        arm = {"m1": "dust penalty", "m2": "dust + hybrid hygiene", "m0": "no dust penalty", "m1s1": "dust penalty, seed 2",
               "m2c": "dust + hybrid hygiene, 750 more steps", "m2t": "thickened nettle and dragonfly",
               "m2a": "long-lived hybrids with a size floor", "m2w": "twice as wide a rule; runs slower"}
        for i, r in enumerate(pick):
            s = r["score"]
            k = niche(s)
            ra, rc = rel(r)
            new.append({"id": f"{r['run']}-{r['step']}", "title": SHORT.get(r["run"], r["run"]) + f" ({r['step']})",
                        "model": r["model"], "forms": r["forms"],
                        "note": f"Seven animals, one rule ({arm.get(r['run'], r['run'])}, step {r['step']}). Shape error {ra:.2f} "
                                f"(0 = exact, 1 = no better than an empty grid; October's three-animal rule: 0.22). "
                                f"Across 42 mixes: {round(100 * chimera(r))}% stay a whole two-animal body; mixed genomes {round(100 * s['mixed_time'])}% of the time, "
                                f"{round(100 * s['third'])}% drift to a third animal's genome, {round(100 * s['multi_body'])}% become several bodies. "
                                f"Stray cells per run: {s['dust_pure'] + s['dust_hybrid']:.1f}.",
                        "surprises": surprises(r)})
        spec["rules"] = new + keep
        json.dump(spec, open(a.out, "w"), indent=1)
        print("library:", [r["id"] for r in spec["rules"]])


if __name__ == "__main__":
    main()
