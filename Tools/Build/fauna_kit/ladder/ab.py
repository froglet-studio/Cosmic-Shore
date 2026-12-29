#!/usr/bin/env python3
"""The blind A/B a REDESIGN has to win: the body as it was against the body as it is, side by side, unlabelled.

    python3 Tools/Build/fauna_kit/ladder/ab.py make <key> [<key>..] [--before <git ref>] [--out DIR] [--judges 2]
    python3 Tools/Build/fauna_kit/ladder/ab.py score [--out DIR]
    python3 Tools/Build/fauna_kit/ladder/ab.py --self-test

A key is a colony (ladder/colonies/) or a one-crystal body (specs/). BEFORE is the kit at a git ref (HEAD by default:
what you have not committed yet is the AFTER), drawn by that ref's own code. Each judge gets their own ids and their
own left and right, in <out>/judge_<k>/, with one CONTROL pair that is the same picture twice; the key goes to the
sibling folder <out>key/, never beside the pictures. Default out: /tmp/ladder/ab.

A JUDGE (a fresh agent or person who has never seen the kit) gets their folder and nothing else. The brief is in
.claude/skills/fauna-ladder/references/brief_look.md. They write <out>/judge_<k>/answers.json:
{"<id>": {"pick": 1 | 2 | 0, "strength": "slight" | "clear", "why": "..."}}  (0 = I see no difference).

THE RULE (stated before any answer is read): a redesign is KEPT only when EVERY judge picks it over the current body.
A split or a loss goes back: the file is restored, the reason is written down, and the next try is a different idea.
A judge who picks a side of the control pair "clear" is guessing: replace that judge.
"""
import io
import json
import os
import random
import secrets
import subprocess
import sys
import tarfile
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.dirname(HERE)
REPO = os.path.dirname(os.path.dirname(os.path.dirname(KIT)))
REL = os.path.relpath(KIT, REPO)
CONTROL = "(control)"
DRAW = """
import os, sys
kit, key, out = sys.argv[1:4]
sys.path[:0] = [os.path.join(kit, "ladder"), kit]
from PIL import ImageDraw
ImageDraw.ImageDraw.text = lambda *a, **k: None          # no title, no name, no count on a blind picture
import colony as CO
if key in CO.colony_keys():
    CO.sheet_colony(key, CO.load_colony(key).COLONY["crystals"][1], out)
else:
    import ladder as L, view as V
    spec, why = L.load(key)
    if spec is None:
        sys.exit(f"{key}: {why}")
    V.draw(spec, out, blind=True)
"""


def draw(kit, key, out):
    r = subprocess.run([sys.executable, "-c", DRAW, kit, key, out], capture_output=True, text=True)
    if r.returncode or not os.path.exists(out):
        sys.exit(f"{key} does not draw from {kit}:\n{r.stderr.strip()[-600:]}")


def kit_at(ref, into):
    """The kit as it was at a ref, unpacked: the before picture is drawn by the before code."""
    r = subprocess.run(["git", "-C", REPO, "archive", ref, REL, os.path.join(os.path.dirname(REL), "fbx_binary.py")], capture_output=True)
    if r.returncode:
        sys.exit(f"git archive {ref}: {r.stderr.decode()[-300:]}")
    tarfile.open(fileobj=io.BytesIO(r.stdout)).extractall(into, filter="data")
    os.symlink(os.path.join(REPO, "Assets"), os.path.join(into, "Assets"))      # the kit reads the game's own wire and prism meshes
    return os.path.join(into, REL)


def lay_out(pairs, out, judges, rnd):
    """pairs: {key: (before png bytes, after png bytes)}. Writes each judge's folder; returns the key."""
    key = {}
    for j in range(1, judges + 1):
        d = os.path.join(out, f"judge_{j}")
        os.makedirs(d, exist_ok=True)
        for f in os.listdir(d):
            os.remove(os.path.join(d, f))
        some = sorted(pairs)[(j - 1) % len(pairs)]
        for k, (old, new) in list(pairs.items()) + [(CONTROL, (pairs[some][0],) * 2)]:
            i, after = secrets.token_hex(4), rnd.choice((1, 2))
            for side in (1, 2):
                with open(os.path.join(d, f"{i}_{side}.png"), "wb") as f:
                    f.write(new if side == after else old)
            key[i] = {"judge": j, "name": k, "after": after}
    return key


def verdicts(key, answers):
    """{name: (kept, [each judge's line])} by the rule above, and the judges whose control says they guess."""
    out, guessing = {}, []
    for i, k in key.items():
        a = answers.get(k["judge"], {}).get(i)
        if k["name"] == CONTROL:
            if a and a.get("pick") and a.get("strength") == "clear":
                guessing.append(k["judge"])
            continue
        won = bool(a) and a.get("pick") == k["after"]
        said = "no answer" if not a else "no difference" if not a.get("pick") else ("AFTER" if won else "BEFORE") + f" ({a.get('strength', '?')}): {a.get('why', '')}"
        kept, lines = out.get(k["name"], (True, []))
        out[k["name"]] = (kept and won, lines + [f"judge {k['judge']}: {said}"])
    return out, guessing


def self_test():
    pairs = {"a": (b"old", b"new"), "b": (b"old2", b"new2")}
    with tempfile.TemporaryDirectory() as d:
        key = lay_out(pairs, d, 2, random.Random(3))
        for i, k in key.items():
            two = [open(os.path.join(d, f"judge_{k['judge']}", f"{i}_{s}.png"), "rb").read() for s in (1, 2)]
            assert two[0] == two[1] if k["name"] == CONTROL else two[k["after"] - 1].startswith(b"new"), "a pair is laid out wrong"
    said = lambda f: {j: {i: f(k) for i, k in key.items() if k["judge"] == j} for j in (1, 2)}
    both = said(lambda k: {"pick": 0 if k["name"] == CONTROL else k["after"], "strength": "clear"})
    assert all(v[0] for v in verdicts(key, both)[0].values()) and not verdicts(key, both)[1]
    split = said(lambda k: {"pick": k["after"] if k["judge"] == 1 else 3 - k["after"], "strength": "clear"})
    v, guess = verdicts(key, split)
    assert not any(x[0] for x in v.values()), "a split vote was kept"
    assert guess == [1, 2], "a judge who prefers one of two equal pictures was not seen"
    assert not any(x[0] for x in verdicts(key, {})[0].values()), "no answer was read as a win"
    print("OK - layout, a win, a split, a guessing judge and a missing answer")


def main(argv):
    opt = lambda n, d: argv[argv.index(n) + 1] if n in argv else d
    out = opt("--out", "/tmp/ladder/ab")
    kd = out.rstrip("/") + "key"
    if "--self-test" in argv:
        return self_test()
    if argv[:1] == ["score"]:
        key = json.load(open(os.path.join(kd, "key.json")))
        answers = {}
        for j in {k["judge"] for k in key.values()}:
            p = os.path.join(out, f"judge_{j}", "answers.json")
            answers[j] = json.load(open(p)) if os.path.exists(p) else {}
        v, guessing = verdicts(key, answers)
        for name, (kept, lines) in sorted(v.items()):
            print(f"{name}: {'KEEP the redesign' if kept else 'RESTORE the current body'}")
            print("".join(f"    {ln}\n" for ln in lines), end="")
        for j in guessing:
            print(f"judge {j} clearly preferred one of two identical pictures: replace that judge and ask again")
        return 1 if guessing else 0
    if argv[:1] == ["make"]:
        names, skip = [], False
        for a in argv[1:]:
            if skip or a.startswith("--"):
                skip = a.startswith("--") and not skip
                continue
            names.append(a)
        if not names:
            print(__doc__)
            return 2
        pairs = {}
        with tempfile.TemporaryDirectory() as d:
            old = kit_at(opt("--before", "HEAD"), d)
            for n in names:
                a, b = os.path.join(d, "a.png"), os.path.join(d, "b.png")
                for f in (a, b):
                    if os.path.exists(f):
                        os.remove(f)
                draw(old, n, a)
                draw(KIT, n, b)
                pairs[n] = (open(a, "rb").read(), open(b, "rb").read())
                if pairs[n][0] == pairs[n][1]:
                    sys.exit(f"{n}: before and after are the same picture. Is the change committed? Name the ref before it: --before <ref>")
        os.makedirs(kd, exist_ok=True)
        key = lay_out(pairs, out, int(opt("--judges", "2")), random.SystemRandom())
        json.dump(key, open(os.path.join(kd, "key.json"), "w"), indent=1, sort_keys=True)
        print(f"{len(pairs)} redesigns and a control for each judge: {out}/judge_1 ...; the key is in {kd}/key.json")
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
