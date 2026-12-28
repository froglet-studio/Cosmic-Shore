"""Every cell anybody has made or is making, and the ones most like yours: the reading behind `cell.py names` and `cell.py near`.

`near` was the landscapes thread's: a search by word misses a double whose text never names its subject ("They used to be joined on" is sea stacks).
It compares the name, the first line and the description by the words two cells share, and a rare word counts for more. On 2026-12-26 it found ten
doubles that word searches had passed.
"""
from __future__ import annotations

import collections
import functools
import math
import os
import re
import subprocess
import time

HERE = "Tools/Build/cell_kit/cells"
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
READ_IT, FREE = 0.28, 0.20                                                   # over the first, very likely the same subject; under the second, nearly always free
RARE = 5                                                                     # a word that no more cells than this use, in another cell's NAME, is worth a look whatever the score
PLAIN = frozenset("""the and with for was she they you his her its there one two three not has have had all from but out down into this what who will
are when which their them then very goes round core along fly that""".split())


def out(*args):
    r = subprocess.run(args, cwd=REPO, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f"{' '.join(args[:4])}: {r.stderr.strip()[:200]}")
    return r.stdout


def fetch(*what):
    """Two of these run side by side want the same refs, and git lets only one write each: the loser tries again."""
    for wait in (1, 2, 4, 8, 0):
        ran = subprocess.run(["git", "fetch", "-q", "origin", *what], capture_output=True, text=True, cwd=REPO)
        if not ran.returncode:
            return
        if "cannot lock ref" not in ran.stderr or not wait:
            raise SystemExit(f"git fetch: {ran.stderr.strip()[:200]}")
        time.sleep(wait)


def texts(ref, paths):
    """What each of the files says, read with a single git call: one call a file took minutes on a slow disk."""
    got = subprocess.run(("git", "cat-file", "--batch"), cwd=REPO, input="".join(f"{ref}:{p}\n" for p in paths).encode(), capture_output=True).stdout
    told, at = [], 0
    for path in paths:
        end = got.index(b"\n", at)
        head = got[at:end].split()
        size = int(head[2]) if head[-1] != b"missing" else -1
        told.append((path, got[end + 1:end + 1 + size].decode("utf-8") if size > 0 else ""))
        at = end + 1 + (size + 1 if size >= 0 else 0)
    return told


def cells():
    """(where, [(path, text)]) for bleeding-edge, then for each open pull request with a cell that nothing before it had, then for this folder."""
    def listed(ref):
        return [p for p in out("git", "ls-tree", "--name-only", ref, HERE + "/").split("\n") if p.endswith(".py")]

    fetch("bleeding-edge")
    trunk = listed("origin/bleeding-edge")
    yield f"bleeding-edge, {len(trunk)} cells", texts("origin/bleeding-edge", trunk)
    repo = re.sub(r"(\.git)?/?$", "", "/".join(out("git", "remote", "get-url", "origin").strip().replace(":", "/").split("/")[-2:]))
    pulls, page = [], 1
    while True:                                                              # a hundred to a page, and there have been more: the oldest were left out without a word
        got = out("gh", "api", f"repos/{repo}/pulls?state=open&base=bleeding-edge&per_page=100&page={page}", "--jq", '.[]|"\\(.number) \\(.title)"').splitlines()
        pulls += [line.split(" ", 1) for line in got]
        if len(got) < 100:
            break
        page += 1
    yield f"and {len(pulls)} open pull requests", []
    if pulls:
        fetch("--no-tags", *(f"+pull/{number}/head:refs/cells/pr{number}" for number, _title in pulls))
    told_of = set(trunk)                                                     # one pull request is often built on another: a cell is told once, under the first that has it
    for number, title in sorted(pulls, key=lambda pull: int(pull[0])):
        ref = f"refs/cells/pr{number}"
        new = [p for p in listed(ref) if p not in told_of]
        told_of.update(new)
        if new:
            yield f"#{number} {title}", texts(ref, new)
    mine = [p for p in sorted(os.listdir(os.path.join(REPO, HERE))) if p.endswith(".py") and f"{HERE}/{p}" not in told_of]
    if mine:                                                                 # drawn here and not in a pull request yet: one story was drawn twice in two days because nothing read these
        yield "in this folder only", [(f"{HERE}/{p}", open(os.path.join(REPO, HERE, p), encoding="utf-8").read()) for p in mine]


def older():
    """{key: textbook words} for the science cells made before there were SUBJECT lines."""
    with open(os.path.join(REPO, os.path.dirname(HERE), "subjects.txt"), encoding="utf-8") as f:
        return dict(line.strip().split(": ", 1) for line in f if ": " in line and not line.startswith("#"))


def says(path, text):
    """(name, what it is, description) as a cell file states them."""
    name = re.search(r'(?m)^NAME = (["\'])(.+?)\1', text)
    about = re.match(r'\s*(?:"""|\'\'\')(.*?)(?:"""|\'\'\')', text, re.S)
    told = re.search(r'(?m)^DESCRIPTION = (["\'])(.+?)\1$', text)
    return name.group(2) if name else path, " ".join(filter(None, (" ".join(about.group(1).split()) if about else "", plainly(text)))), told.group(2) if told else ""


def plainly(text):
    """What a cell is in textbook words, from its SUBJECT line. A story told round its subject never names it, so no other story finds it."""
    plain = re.search(r'(?m)^SUBJECT = (["\'])(.+?)\1$', text)
    return plain.group(2) if plain else ""


@functools.lru_cache(maxsize=None)                                         # `near` asks for the same thousands of stories again for every file it is given
def stems(text):
    """The telling words of a text, without their endings. A tuple, because the answer is remembered."""
    found = []
    for word in re.findall(r"[a-z]{3,}", text.lower()):
        if word in PLAIN:
            continue
        for end in ("ings", "ing", "ies", "es", "s", "ed"):
            if word.endswith(end) and len(word) - len(end) >= 3:
                word = word[:-len(end)]
                break
        found.append(word[:-1] if word.endswith("e") and len(word) > 3 else word)          # artichoke and artichokes, bake and baking
    return tuple(found)


def weigh(cell, common, total):
    """A cell as its words, each worth more the fewer cells use it. What it is counts three times what it says of itself."""
    name, about, told = cell
    many = collections.Counter(stems(about) * 3 + stems(name + " " + told))
    worth = {w: (1 + math.log(k)) * math.log(1 + total / (1 + common[w])) for w, k in many.items()}
    length = math.sqrt(sum(x * x for x in worth.values())) or 1.0
    return {w: x / length for w, x in worth.items()}


def nearest(mine, others, count=3):
    """[(score, key, name, about, the words they share)] for the `count` cells most like `mine`, nearest first. `others` is {key: (name, about, told)}."""
    common = collections.Counter(w for name, about, told in others.values() for w in set(stems(" ".join((name, about, told)))))
    me = weigh(mine, common, len(others))
    found = []
    for key, other in others.items():
        it = weigh(other, common, len(others))
        shared = sorted(((me[w] * it[w], w) for w in me if w in it), reverse=True)
        found.append((sum(s for s, _w in shared), key, other[0], other[1], [w for _s, w in shared[:4]]))
    return sorted(found, reverse=True)[:count]


def alike(plain, others, count=6):
    """[(weight, key, name, about, the words they share)]: the cells whose first line or SUBJECT holds the most, and the rarest, of these textbook words.

    Not a score between 0 and 1 like `nearest`: a story of a hundred words round one telling word hides it there. "The inside of a phone's battery" came
    nowhere near "Inside a lithium battery" (0.13), and a second battery was drawn.
    """
    said = {key: set(stems(about)) for key, (_name, about, _told) in others.items()}
    common = collections.Counter(w for words in said.values() for w in words)
    mine, found = set(stems(plain)), []
    for key, words in said.items():
        shared = sorted(mine & words, key=lambda w: common[w])
        if shared:
            found.append((sum(math.log(len(others) / common[w]) ** 2 for w in shared) / 10, key, others[key][0], others[key][1], shared))    # squared: one rare word beats three common ones
    return sorted(found, reverse=True)[:count]


def tell(found):
    for score, _key, name, about, shared in found:
        print(f"  {'SAME?' if score >= READ_IT else 'READ ' if score >= FREE else '     '} {score:.2f} {name}: {about[:110]} [{' '.join(shared)}]")


def near(files):
    """For each cell file, finished or only its first line, NAME and DESCRIPTION, the three cells most like it, and whether its key or its name is gone already."""
    known, words = {}, older()
    for _where, told in cells():
        for path, text in told:
            key = os.path.basename(path)[:-3]
            name, about, story = says(path, text)
            known[key] = name, f"{about} {words[key]}" if key in words else about, story
    seen = collections.Counter(w for name, about, told in known.values() for w in set(stems(" ".join((name, about, told)))))
    print(f"read {len(known)} cells. {READ_IT} or more: very likely the same subject. {FREE:.2f} or more: read that cell first. Under that: nearly always free.")
    for file in files:
        path = file if os.path.exists(file) else os.path.join(REPO, HERE, file + ".py")
        with open(path, encoding="utf-8") as f:
            text = f.read()
        stated = re.search(r'(?m)^KEY = (["\'])(.+?)\1', text)
        key = stated.group(2) if stated else os.path.basename(path)[:-3]
        mine = says(path, text)
        print(f"{mine[0]}: {mine[1][:120]}")
        drawn = os.path.dirname(os.path.realpath(path)) == os.path.realpath(os.path.join(REPO, HERE))
        if key in known and (not drawn or known[key][0] != mine[0]):
            print(f"  TAKEN  the key {key} is already {known[key][0]}: {known[key][1][:110]}")
        for other in sorted(k for k, v in known.items() if k != key and v[0] == mine[0]):
            print(f"  TAKEN  the name {mine[0]} is already {other}.py: {known[other][1][:110]}")
        said = set(stems(" ".join(mine)))
        for k, (name, about, _told) in sorted(known.items()):
            word = [w for w in set(stems(name)) if w in said and seen[w] <= RARE]
            if k != key and word:
                print(f"  READ  named after a rare word of yours, {' '.join(word)}: {name}: {about[:110]}")
        others = {k: v for k, v in known.items() if k != key}
        tell(nearest(mine, others))
        plain = plainly(text)
        if plain:
            print(f"  in plain words: {plain[:120]}\n  read each of these, whatever its place: they say most of those words themselves")
            for weight, _key, name, about, shared in alike(plain, others):
                print(f"        {weight:4.1f} {name}: {about[:130]} [{' '.join(shared[:5])}]")
        else:
            print('  Give it a line SUBJECT = "..." that says in textbook words what it is, and run this again: a story hides its subject.')
    return 0
