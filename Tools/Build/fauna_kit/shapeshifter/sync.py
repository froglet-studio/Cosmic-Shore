#!/usr/bin/env python3
"""KEEP THE SHAPESHIFTER CURRENT: one command from "a fauna was added or reshaped" to "the game's shapeshifter can be it".

    python3 Tools/Build/fauna_kit/shapeshifter/sync.py              # what is out of date, and what `run` would do
    python3 Tools/Build/fauna_kit/shapeshifter/sync.py run [procs]  # do it: fit, add, export, author the cell, prove it
    python3 Tools/Build/fauna_kit/shapeshifter/sync.py --check      # the gate: nothing is out of date (fits nothing; about a minute)

A shapeshifter can be a fauna only when that fauna is a FORM: a body of the ladder (fauna_kit/ladder: every spec in
fauna_kit/specs/ with 1 to 20 prisms, the shipped bodies, the larvae) or a colony member part, with a genome in the
corpus (corpus.py). So keeping it current is six steps, and this runs them in order and stops at the first that fails:

  1  corpus.py fit      a genome for every form that has none, and again for every form whose BODY changed since its
                        genome was fitted (about ten minutes a body a core: the only slow step)
  2  corpus.py add      the new genomes, brought to the corpus's own correspondence; no older genome moves
  3  unity_export.py    the game's library (ShapeshifterLibrary.bytes): forms, seats, lines, paces, element sizes, colonies
                        then transitions/choose_reference.py: which colony a crowd picks (bar B25)
  4  murmuration/fields.py  a mimic field for every colony that is new or reshaped, so a free swarm can take its shape
  5  author_shapeshifter_cell.py   the prefabs, the species a shapeshifter can be converted to, the cell and its ladder
  6  shapeshifter_harness/run.sh   the game's C# decoder held to the lab's Python (every bar, B1 up)

WHAT "THE BODY CHANGED" MEANS. corpus/bodies.json keeps a fingerprint of the mesh each genome was fitted to. A form
whose mesh no longer has that fingerprint was reshaped: its genome describes a body that is gone, and nothing else
would say so (the game would show the old shape under the new prisms). `run` fits it again. A body this checkout
cannot build (a shipped creature whose model is not checked out) keeps the fingerprint it has.

WHAT IT DOES NOT DO. It makes no body (/fauna-maker, /fauna-ladder), edits no law, and runs nothing in Unity: what the
editor must show is in Docs/UNITY_VERIFICATION_CHECKLIST.md.
"""
import contextlib
import hashlib
import io
import json
import os
import re
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.dirname(HERE)
BUILD = os.path.dirname(KIT)
REPO = os.path.dirname(os.path.dirname(BUILD))
for p in (HERE, KIT, os.path.join(KIT, "eigen"), os.path.join(KIT, "ladder")):
    if p not in sys.path:
        sys.path.insert(0, p)
os.environ.setdefault("GENOME_OUT", "/tmp/ss/fits")

import corpus as CORPUS  # noqa: E402

BODIES = os.path.join(CORPUS.DIR, "bodies.json")
LIFEFORMS = os.path.join(REPO, "Assets", "_SO_Assets", "Lifeforms")
EXPORT = os.path.join(HERE, "unity_export.py")
CHOOSE = os.path.join(HERE, "transitions", "choose_reference.py")      # which colony a crowd picks: a new colony changes the answers
AUTHOR = os.path.join(BUILD, "author_shapeshifter_cell.py")
FIELDS = os.path.join(HERE, "murmuration", "fields.py")
HARNESS = os.path.join(BUILD, "shapeshifter_harness", "run.sh")
PER_BODY_MINUTES = 10


def quiet(fn, *a):
    """The kit prints as it loads specs; a status line should not be buried under it."""
    with contextlib.redirect_stdout(io.StringIO()):
        return fn(*a)


def _fingerprint(i):
    """(name, fingerprint) of one form, or (name, None) where this checkout cannot build its mesh."""
    import forms as FO
    f = _ALL_FORMS[i]
    try:
        v, t = quiet(FO.mesh_of, f)
    except Exception:
        return f["name"], None          # a shipped body whose model is not checked out here: it keeps what is recorded
    return f["name"], hashlib.md5(np.round(np.asarray(v, np.float64), 3).astype("<f4").tobytes() + np.asarray(t, "<i4").tobytes()).hexdigest()[:16]


def fingerprints():
    """{form name: a fingerprint of the mesh its genome is fitted to}, for every form this checkout can build.

    One mesh takes about half a second and there are over nine hundred, so they are built on every core: the
    forms are loaded once and the workers inherit them (fork), since a spec holds functions that cannot be sent."""
    global _ALL_FORMS
    import multiprocessing as mp
    import forms as FO
    _ALL_FORMS = quiet(FO.all_forms)
    with mp.get_context("fork").Pool(os.cpu_count() or 1) as pool:
        return {n: h for n, h in pool.imap(_fingerprint, range(len(_ALL_FORMS)), chunksize=8) if h}


def recorded():
    return json.load(open(BODIES)) if os.path.exists(BODIES) else {}


def record(names=None):
    """Write the fingerprint of every form in the corpus (or of `names`) beside its genome."""
    now, have, old = fingerprints(), set(quiet(CORPUS.load)), recorded()
    for n in (names if names is not None else have):
        if n in now and n in have:
            old[n] = now[n]
    old = {n: h for n, h in old.items() if n in have}
    with open(BODIES, "w") as fh:
        json.dump(old, fh, sort_keys=True, indent=0)
        fh.write("\n")


def game_species():
    """Every fauna species the game has element configs for (Lifeforms/<Name> Fauna <Element>.asset)."""
    out = set()
    if os.path.isdir(LIFEFORMS):
        for f in os.listdir(LIFEFORMS):
            m = re.match(r"^(.+) Fauna (Charge|Mass|Space|Time)\.asset$", f)
            if m and not m.group(1).startswith("Shapeshifter"):
                out.add(m.group(1))
    return out


def state():
    """Everything `status`, `run` and `--check` decide on, measured once."""
    rows, extra = quiet(CORPUS.status)
    now, old = fingerprints(), recorded()
    in_corpus = {r[0] for r in rows if r[3] == "corpus"}
    reshaped = sorted(n for n in in_corpus if n in now and n in old and now[n] != old[n])
    unrecorded = sorted(n for n in in_corpus if n in now and n not in old)
    names = {r[0] for r in rows if r[1] == "small"}
    import colony as CO
    colonies = {CO.load_colony(k).COLONY.get("name", k.title()) for k in CO.colony_keys()}
    species = game_species()
    return dict(rows=rows, extra=extra, reshaped=reshaped, unrecorded=unrecorded,
                no_fit=[r[0] for r in rows if r[3] == "no fit"], fitted=[r[0] for r in rows if r[3] == "fitted"],
                species=species, as_form=sorted(species & names), as_colony=sorted((species - names) & colonies),
                uncovered=sorted(species - names - colonies), lab_only=sorted(names - species))


def step(title, cmd, env=None):
    print(f"\n== {title}\n   {' '.join(os.path.relpath(c, REPO) if os.path.isabs(c) and os.path.exists(c) else c for c in cmd)}", flush=True)
    r = subprocess.run(cmd, cwd=REPO, env=env)
    if r.returncode:
        print(f"\nSTOPPED at: {title} (exit {r.returncode}). Nothing after it ran.")
        sys.exit(r.returncode)


def check_of(cmd):
    r = subprocess.run(cmd, cwd=REPO, capture_output=True, text=True)
    tail = [ln for ln in (r.stdout + r.stderr).splitlines() if ln.strip() and "no form" not in ln]
    return r.returncode == 0, (tail[-1] if tail else "")


def report(s):
    n = len(s["rows"])
    print(f"forms: {n} ({sum(r[1] == 'small' for r in s['rows'])} one-crystal bodies, {sum(r[1] == 'part' for r in s['rows'])} colony parts); "
          f"{n - len(s['no_fit']) - len(s['fitted'])} have a genome in the corpus")
    for label, names, what in (
            ("NEW, no genome", s["no_fit"], f"fit (about {PER_BODY_MINUTES} minutes a body a core)"),
            ("FITTED, not in the corpus", s["fitted"], "add"),
            ("RESHAPED since its genome was fitted", s["reshaped"], f"fit again (about {PER_BODY_MINUTES} minutes a body a core)"),
            ("no fingerprint recorded yet", s["unrecorded"], "record (instant)"),
            ("in the corpus, no longer in the ladder", s["extra"], "drop")):
        if names:
            print(f"  {label}: {', '.join(names)}  ->  {what}")
    sp = s["species"]
    print(f"game fauna with element configs: {len(sp)}; a shapeshifter can be {len(s['as_form'])} of them as one body"
          + (f", and {', '.join(s['as_colony'])} as a colony of members" if s["as_colony"] else ""))
    for name in s["uncovered"]:
        print(f"  NOT A FORM: {name}. Its body is not in the ladder (ladder.keys(): a spec in fauna_kit/specs/ with 1 to 20 prisms, "
              f"or a shipped body in specs/shipped/ named in ladder.SHIPPED). See /shapeshifter-sync, 'a fauna that is not a form'.")
    print(f"forms that are not yet a fauna of the game (a shapeshifter can take them; it cannot be converted to them): {len(s['lab_only'])}")


def stale(s):
    return bool(s["no_fit"] or s["fitted"] or s["reshaped"] or s["extra"] or s["unrecorded"])


def main(argv):
    cmd = argv[1] if len(argv) > 1 else "status"
    s = state()
    if cmd == "--check":
        report(s)
        problems = []
        if s["no_fit"] or s["fitted"] or s["extra"]:
            problems.append("the corpus does not hold exactly the ladder's forms")
        if s["reshaped"]:
            problems.append("reshaped since their genomes were fitted: " + ", ".join(s["reshaped"]))
        if s["unrecorded"]:
            problems.append("no fingerprint recorded: " + ", ".join(s["unrecorded"]))
        if s["uncovered"]:
            problems.append("game fauna a shapeshifter cannot be: " + ", ".join(s["uncovered"]))
        for title, c in (("the game's library", [sys.executable, EXPORT, "--check"]), ("the crowd's choices (bar B25)", [sys.executable, CHOOSE, "--check"]), ("the mimic fields", [sys.executable, FIELDS, "--check"]), ("the prefabs and the cell", [sys.executable, AUTHOR, "--check"])):
            ok, last = check_of(c)
            print(f"  {title}: {last}")
            if not ok:
                problems.append(f"{title} is not what the corpus makes")
        if problems:
            print("\nFAIL")
            for p in problems:
                print("  - " + p)
            print("  run: python3 Tools/Build/fauna_kit/shapeshifter/sync.py run")
            return 1
        print("\nOK - every fauna of the ladder is a form of the game's shapeshifter, and the library, prefabs and cell are current.")
        return 0

    if cmd == "run":
        procs = argv[2] if len(argv) > 2 else str(max(1, (os.cpu_count() or 2) - 1))
        report(s)
        for n in s["extra"]:
            step(f"drop {n} (its body left the ladder)", [sys.executable, os.path.join(HERE, "corpus.py"), "drop", n])
        for n in s["reshaped"]:
            # its genome and its fits describe a body that is gone
            for seed_fit in [f for f in os.listdir(os.environ["GENOME_OUT"])] if os.path.isdir(os.environ["GENOME_OUT"]) else []:
                if seed_fit.startswith(CORPUS.safe(n) + ".") and seed_fit.endswith(".npz"):
                    os.rename(os.path.join(os.environ["GENOME_OUT"], seed_fit), os.path.join(os.environ["GENOME_OUT"], seed_fit + ".reshaped"))
            step(f"drop {n} (reshaped: it is fitted again)", [sys.executable, os.path.join(HERE, "corpus.py"), "drop", n])
        todo = len(s["no_fit"]) + len(s["reshaped"])
        if todo:
            print(f"\n{todo} bodies to fit: about {PER_BODY_MINUTES * todo / max(1, int(procs)):.0f} minutes on {procs} cores. Keep the session in this turn until it ends.")
            step("1 fit", [sys.executable, os.path.join(HERE, "corpus.py"), "fit", procs])
        if todo or s["fitted"]:
            step("2 add", [sys.executable, os.path.join(HERE, "corpus.py"), "add"])
        record()
        step("3 the game's library", [sys.executable, EXPORT])
        step("3b the crowd's choices the game is checked against", [sys.executable, CHOOSE])
        step("4 the mimic fields", [sys.executable, FIELDS, "build", "--stale"])
        step("5 the prefabs, the species table and the cell", [sys.executable, AUTHOR])
        step("6 the decoder against the lab", ["bash", HARNESS])
        ok = main([argv[0], "--check"]) == 0
        print("\nNext: the gates in /shapeshifter (section 'Before you commit'), then commit the corpus, the library and the assets together.")
        return 0 if ok else 1

    report(s)
    if stale(s):
        print("\nOUT OF DATE. Run: python3 Tools/Build/fauna_kit/shapeshifter/sync.py run")
    else:
        print("\nThe corpus is current. `--check` also proves the library, the prefabs and the cell (about a minute).")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
