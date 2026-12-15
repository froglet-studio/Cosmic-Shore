#!/usr/bin/env python3
"""THE CORPUS: every form's matched genome, kept in the repository, one small file a form.

    python3 Tools/Build/fauna_kit/shapeshifter/corpus.py status            # every form: in the corpus, fitted but not added, or not fitted
    python3 Tools/Build/fauna_kit/shapeshifter/corpus.py fit [n_procs]     # fit a genome to every form that has none (about 10 minutes a body a core)
    python3 Tools/Build/fauna_kit/shapeshifter/corpus.py add [name ...]    # bring fitted forms into the corpus (default: every one that is missing)
    python3 Tools/Build/fauna_kit/shapeshifter/corpus.py drop <name> ...   # take a form out (its body left the ladder)
    python3 Tools/Build/fauna_kit/shapeshifter/corpus.py --check           # every form of the ladder is in the corpus, and nothing else is

WHY IT IS HERE. A shapeshifter can take a form only when that form has a GENOME in the same correspondence as every
other form (strand i of one body is strand i of every body, so a line between two bodies moves like with like). The
lab made that correspondence once, over all fits together (eigen/basis.match), and kept it in /tmp. The game reads
it (unity_export.py), so it lives in the repository: `corpus/<name>.npz` for each form and `corpus/lines.json`, the
measured viability of every line (a cache: delete it and it is measured again, about five minutes).

ADDING A FORM NEVER MOVES ANOTHER. `add` brings a new fit to the corpus's own mean body (basis._assign: the strand
order, the flip and the roll that put it nearest), exactly as the last round of the lab's match did for every body, and
writes that one file. Every older genome is untouched, so the game's library changes only by the new form and the
lines that reach it.

A fit is `$GENOME_OUT/<name>.<seed>.npz` (eigen/genome.py; forms.py fit writes them). GENOME_OUT defaults to
/tmp/ss/fits: fits are scratch, the corpus is the record.
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.dirname(HERE)
for p in (HERE, KIT, os.path.join(KIT, "eigen"), os.path.join(KIT, "ladder")):
    if p not in sys.path:
        sys.path.insert(0, p)
os.environ.setdefault("GENOME_OUT", "/tmp/ss/fits")

DIR = os.path.join(HERE, "corpus")
LINES = os.path.join(DIR, "lines.json")
KEYS = ("width", "roll", "trunk", "u", "off")           # ctrl is these, put together (basis.absolute_np)


def safe(name):
    return "".join(ch if ch.isalnum() else "_" for ch in name)


def path_of(name):
    return os.path.join(DIR, safe(name) + ".npz")


def save(name, g):
    os.makedirs(DIR, exist_ok=True)
    np.savez_compressed(path_of(name), name=np.array(name), centre=np.asarray(g["centre"], np.float64), L=np.float64(g["L"]),
                        err=np.array(json.dumps(g.get("err") or {}, sort_keys=True)),
                        **{k: np.asarray(g[k], np.float32) for k in KEYS})


def load():
    """{name: genome} for every form in the corpus, in one correspondence."""
    import basis as B
    out = {}
    if not os.path.isdir(DIR):
        return out
    for f in sorted(os.listdir(DIR)):
        if not f.endswith(".npz"):
            continue
        z = np.load(os.path.join(DIR, f))
        g = {k: np.array(z[k], np.float64) for k in KEYS}
        g["centre"], g["L"], g["err"] = np.array(z["centre"]), float(z["L"]), json.loads(str(z["err"]))
        g["ctrl"] = B.absolute_np(g)
        out[str(z["name"])] = g
    return out


def reference(gs):
    """The corpus's mean body: what a new form is brought to."""
    return {k: np.mean([g[k] for g in gs.values()], 0) for k in ("ctrl", "width", "roll", "trunk", "u", "off")}


def status():
    import forms as FO
    import basis as B
    import genome as G
    G.OUT = os.environ["GENOME_OUT"]
    have = set(load())
    fits = set(B.load_fits()) if os.path.isdir(G.OUT) else set()
    rows = []
    for f in FO.all_forms():
        state = "corpus" if f["name"] in have else ("fitted" if f["name"] in fits else "no fit")
        rows.append((f["name"], f["kind"], f["prisms"], state))
    wanted = {r[0] for r in rows}
    return rows, sorted(have - wanted)


def add(names=None):
    """Bring fitted forms into the corpus. Returns the names added."""
    import basis as B
    import genome as G
    G.OUT = os.environ["GENOME_OUT"]
    gs = load()
    if not gs:
        raise SystemExit("the corpus is empty: it is made by the lab's match (shapeshifter.py match), then corpus.py migrate")
    ref = reference(gs)
    fits = B.load_fits()
    rows, _ = status()
    todo = names or [r[0] for r in rows if r[3] == "fitted"]
    done = []
    for n in todo:
        if n not in fits:
            print(f"  {n}: no fit in {G.OUT} (corpus.py fit)")
            continue
        ok = B._respect_space(fits[n])
        alts = [B._assign(f, ref) + (i,) for i, f in enumerate(fits[n]) if i in ok]
        h, cost, i = min(alts, key=lambda a: a[1])
        h["err"], h["centre"], h["L"] = fits[n][i]["err"], fits[n][i]["centre"], fits[n][i]["L"]
        save(n, h)
        done.append(n)
        print(f"  {n}: added (seed {fits[n][i]['seed']}, strand distance {cost:.4f}, body error {h['err'].get('body_verts', 0):.2f}%)")
    return done


def prune_lines(names):
    """Take a dropped form's measured lines out of the cache, so nothing of it is left in the repository."""
    if not os.path.exists(LINES):
        return
    d = json.load(open(LINES))
    keep = {k: v for k, v in d.items() if not (set(k.split("|")) & names)}
    if len(keep) != len(d):
        fmt = open(LINES).read()
        compact = "\n" not in fmt.strip()
        with open(LINES, "w") as fh:
            json.dump(keep, fh, sort_keys=True, separators=(",", ":")) if compact else json.dump(keep, fh, sort_keys=True, indent=0)


def migrate(npy):
    """One time: the lab's matched.npy (shapeshifter.py match) into corpus files."""
    gs = np.load(npy, allow_pickle=True).item()
    for n, g in gs.items():
        save(n, g)
    print("wrote", len(gs), "forms to", os.path.relpath(DIR, os.getcwd()))


def main(argv):
    cmd = argv[1] if len(argv) > 1 else "status"
    if cmd == "migrate":
        migrate(argv[2])
        return 0
    if cmd == "fit":
        import forms as FO
        rows, _ = status()
        need = {r[0] for r in rows if r[3] == "no fit"}
        FO.fit_missing(int(argv[2]) if len(argv) > 2 else 4, only=need)
        left = [r[0] for r in status()[0] if r[3] == "no fit"]
        if left:
            print("NO FIT for: " + ", ".join(left) + " (the body does not build, or no start gave a finite fit)")
            return 1
        print("Next: python3 Tools/Build/fauna_kit/shapeshifter/corpus.py add")
        return 0
    if cmd == "add":
        done = add(argv[2:] or None)
        print(f"{len(done)} added. Next: python3 Tools/Build/fauna_kit/shapeshifter/unity_export.py")
        return 0
    if cmd == "drop":
        for n in argv[2:]:
            if os.path.exists(path_of(n)):
                os.remove(path_of(n))
                print("dropped", n)
        prune_lines(set(argv[2:]))
        return 0
    rows, extra = status()
    missing = [r for r in rows if r[3] != "corpus"]
    if cmd == "--check":
        for r in missing:
            print(f"  NOT IN THE CORPUS: {r[0]} ({r[1]}, {r[2]} prisms): {r[3]}")
        for n in extra:
            print(f"  IN THE CORPUS, NOT IN THE LADDER: {n} (corpus.py drop \"{n}\")")
        ok = not missing and not extra
        print("OK - every form of the ladder is in the corpus" if ok else "FAIL - run /shapeshifter-sync")
        return 0 if ok else 1
    for name, kind, prisms, state in rows:
        print(f"  {name:<28} {kind:<6} {prisms:>3} prisms   {state}")
    print(f"{len(rows)} forms: {len(rows) - len(missing)} in the corpus, {sum(r[3] == 'fitted' for r in rows)} fitted and waiting (corpus.py add), "
          f"{sum(r[3] == 'no fit' for r in rows)} with no fit (corpus.py fit)" + (f"; {len(extra)} no longer in the ladder: {', '.join(extra)}" if extra else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
