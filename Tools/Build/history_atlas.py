#!/usr/bin/env python3
"""The History Atlas: who did what in Cosmic Shore, and how much time went where, from the whole git history.

    python3 Tools/Build/history_atlas.py build                 # git + the PR cache -> Docs/LoopAtlas/history-out/
    python3 Tools/Build/history_atlas.py build --git-dir D     # read history from another clone (a bare one is fine)
    python3 Tools/Build/history_atlas.py build --no-churn      # skip line counts (fast; no blob reads)
    python3 Tools/Build/history_atlas.py report                # print the studio summary from the last build
    python3 Tools/Build/history_atlas.py person Garrett        # one person: effort by area and month
    python3 Tools/Build/history_atlas.py path Assets/_Scripts/Controller/Vessel   # who and how much, for a path
    python3 Tools/Build/history_atlas.py page /tmp/history   # the History explorer page + its data, ready to publish
    python3 Tools/Build/history_atlas.py self-test

Feeds the Froglet Atlas People and Time views (froglet-tools atlas/froglet_atlas/views/people.py, time.py; contract
froglet-tools atlas/VIEWS.md) and the History explorer page. The method, and how far to trust each number, is in
Docs/LoopAtlas/HISTORY.md. In short:

WHO. Most commits are written by Claude, so a commit's git author rarely names the person who drove it. Each commit
gets one **person** and one **mode**:
  human   a person's own commit (no Claude co-author)
  paired  a person's commit co-authored by Claude, or a Claude commit committed from a person's machine: a person
          was at the keyboard steering a session
  agent   a Claude commit made in the cloud; the person is the one who asked for the pull request it landed in
          ("Requested by" in the body), else its GitHub author, else whoever merged it, else the branch prefix owner
          (Docs/TEAM.json), else "unattributed"
Identities merge by Docs/TEAM.json names and emails, then by shared emails; GitHub logins map to people through
TEAM.json noreply emails and through the commits each login's pull requests carry.

HOW MUCH. Effort is estimated, never measured; three separate numbers, never added together:
  attended hours   per person, every human and paired commit, review and merge they made, in time order; events less
                   than 2 h apart are one sitting, and an event costs the gap since the last one (capped at 2 h), the
                   first event of a sitting 30 min (the git-hours method)
  agent hours      per Claude session (the Claude-Session trailer, else person + branch), the same rule with a 1 h gap
                   and 15 min for a first commit: wall-clock time a cloud session spent, credited to its person
  pr days          created -> merged, per pull request: calendar time a change was open
A commit's hours are spread over the files it touched by weight 1 + log2(1 + lines changed) (a .meta file 0.2, a
binary 1), so a folder's hours are the share of sittings spent on it. A review's hours go to the files of its PR.

WHERE. Every file is placed on: its folder tree (Code Atlas ids f:/d:), a kind (game code, tests, tools, docs,
scenes, prefabs, data assets, art, audio, shaders, engine, skills, CI), the swim lanes (vessels, games, shell
sections, systems; .claude/skills/swimlanes/lanes.json), the owned areas (Docs/TEAM.json `owners`), the shared areas
(Docs/Reports/areas.json) and the Loop Atlas loops (the Code Atlas build's `code` links when code-out/ exists).

Writes Docs/LoopAtlas/history-out/ (ignored): history.json (people, lenses, sessions, PRs, summary) and facts.json
(the commit and file tables the explorer slices client-side). Reads Docs/LoopAtlas/history-cache/prs.jsonl, written by
Tools/Build/history_atlas_github.py fetch; without it the PR, review and requester data are simply absent.
A READER: it changes nothing in the repo.
"""
from __future__ import annotations

import argparse
import base64
import collections
import concurrent.futures as cf
import datetime as dt
import fnmatch
import gzip
import importlib.util
import json
import math
import os
import re
import subprocess
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
ATLAS = REPO / "Docs" / "LoopAtlas"
OUT = ATLAS / "history-out"
CACHE = ATLAS / "history-cache"

# -- the method's knobs (Docs/LoopAtlas/HISTORY.md "Effort") ------------------------------------------------------
SESSION_GAP_H = 2.0      # attended: events closer than this are one sitting
FIRST_EVENT_H = 0.5      # attended: what the first event of a sitting costs
AGENT_GAP_H = 1.0        # agent: commits closer than this are one stretch of a session
AGENT_FIRST_H = 0.25     # agent: the first commit of a stretch
REVIEW_FIRST_H = 0.25    # a review or merge that opens a sitting
META_WEIGHT = 0.2
SWEEP_FILES = 400        # a commit touching more files is a sweep (a re-bake, a rename, an import): flagged
CLAUDE_EMAILS = {"noreply@anthropic.com", "claude@anthropic.com"}
BOT_RE = re.compile(r"\[bot\]$|^github-actions|^dependabot|^Grok Bot$", re.I)
PR_MERGE_RE = re.compile(r"^Merge pull request #(\d+) from ([^/\s]+)/(\S+)")
PR_ANY_MERGE_RE = re.compile(r"^(?:Merge PR #(\d+)|Merge pull request #(\d+)|.*\(#(\d+)\)\s*$)")
BRANCH_MERGE_RE = re.compile(r"^Merge (?:remote-tracking )?branch '([^']+)'(?: into (\S+))?")
SESSION_RE = re.compile(r"claude\.ai/code/(session_[A-Za-z0-9]+)")
COAUTHOR_CLAUDE_RE = re.compile(r"co-authored-by:\s*claude", re.I)
REQUESTED_RE = re.compile(r"_Requested by \*\*([^*]+)\*\*")

THIRD_PARTY = ("Assets/Plugins/", "Assets/NiceVibrations/", "Assets/ExternalDependencyManager/", "Assets/Samples/",
               "Assets/Effects Library/", "Assets/Unity Assests/", "Assets/YethGameDev/", "Assets/Adaptive Performance/",
               "Assets/TextMesh Pro/", "Assets/Obvious/", "Assets/FMOD/", "Assets/Plugins")

# kinds, first match wins: (key, label, colour, test)
EXT = lambda *e: (lambda p, x: x in e)  # noqa: E731
KINDS = [
    ("third", "Third-party", "#6b7280", lambda p, x: p.startswith(THIRD_PARTY)),
    ("engine", "Amoebius engine", "#a978f2", lambda p, x: p.startswith("Port/")),
    ("skills", "Claude skills & hooks", "#ff8fb1", lambda p, x: p.startswith((".claude/", ".junie/", "AGENTS.md", "CLAUDE.md"))),
    ("ci", "CI & repo config", "#9aa7b8", lambda p, x: p.startswith((".github/", ".git")) or p in (".gitignore", ".gitattributes")),
    ("tools", "Build tools", "#f39a4f", lambda p, x: p.startswith("Tools/")),
    ("atlas", "Atlas & models", "#4fc1c6", lambda p, x: p.startswith("Docs/LoopAtlas/")),
    ("docs", "Docs", "#f7c948", lambda p, x: x in (".md", ".txt", ".pdf", ".rst") or p.startswith("Docs/")),
    ("tests", "Tests", "#5bd38a", lambda p, x: x == ".cs" and ("/Tests/" in p or p.endswith("Tests.cs"))),
    ("editor", "Editor tools", "#e8a13c", lambda p, x: x == ".cs" and "/Editor/" in p),
    ("code", "Game code", "#58b4f0", lambda p, x: x == ".cs"),
    ("shaders", "Shaders & VFX", "#c46cf0", lambda p, x: x in (".shader", ".hlsl", ".cginc", ".shadergraph", ".shadersubgraph", ".compute", ".vfx")),
    ("scenes", "Scenes", "#e478c0", lambda p, x: x == ".unity"),
    ("prefabs", "Prefabs", "#8f7cf6", lambda p, x: x == ".prefab"),
    ("assets", "Data assets", "#3fbf7f", lambda p, x: x in (".asset", ".json", ".yaml", ".yml", ".csv", ".playable", ".signal")),
    ("materials", "Materials", "#b0d36b", lambda p, x: x in (".mat", ".physicmaterial", ".renderTexture", ".lighting")),
    ("audio", "Audio", "#f06c6c", lambda p, x: x in (".wav", ".ogg", ".mp3", ".bank", ".fspro", ".xml", ".aif", ".aiff") or "/FMOD" in p or "Audio" in p.split("/")[0:3]),
    ("art", "Art: textures & UI", "#f0a35e", lambda p, x: x in (".png", ".jpg", ".jpeg", ".psd", ".tga", ".exr", ".tif", ".tiff", ".svg", ".gif", ".webp", ".hdr", ".spriteatlas", ".ttf", ".otf")),
    ("models", "Art: models & animation", "#d98b5f", lambda p, x: x in (".fbx", ".blend", ".obj", ".anim", ".controller", ".overrideController", ".mask", ".mesh", ".glb", ".gltf")),
    ("ui", "UI layouts", "#6c8cff", lambda p, x: x in (".uxml", ".uss", ".tss")),
    ("settings", "Project settings & packages", "#8a96a8", lambda p, x: p.startswith(("ProjectSettings/", "Packages/", "UserSettings/"))),
    ("other", "Other", "#7c8696", lambda p, x: True),
]
KIND_KEYS = [k[0] for k in KINDS]


def ext_of(path: str) -> str:
    base = path.rsplit("/", 1)[-1]
    if base.endswith(".meta"):
        base = base[:-5]
    i = base.rfind(".")
    return base[i:].lower() if i > 0 else ""


def kind_of(path: str) -> int:
    x = ext_of(path)
    for i, (_, _, _, test) in enumerate(KINDS):
        if test(path, x):
            return i
    return len(KINDS) - 1


# -- small helpers -------------------------------------------------------------------------------------------
def git(git_dir: str, *args: str, check=True) -> str:
    r = subprocess.run(["git", "--git-dir", git_dir, *args], capture_output=True, text=True, encoding="utf-8",
                       errors="replace")
    if check and r.returncode:
        raise RuntimeError(f"git {' '.join(args[:3])}: {r.stderr[:400]}")
    return r.stdout


def git_dir_of(path: str) -> str:
    p = Path(path)
    if (p / ".git").exists():
        return str(p / ".git")
    return str(p)


def iso(ts: float) -> str:
    return dt.datetime.fromtimestamp(ts, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def day(ts: float) -> str:
    return dt.datetime.fromtimestamp(ts, dt.timezone.utc).strftime("%Y-%m-%d")


def month(ts: float) -> str:
    return dt.datetime.fromtimestamp(ts, dt.timezone.utc).strftime("%Y-%m")


def week(ts: float) -> str:
    y, w, _ = dt.datetime.fromtimestamp(ts, dt.timezone.utc).isocalendar()
    return f"{y}-W{w:02d}"


def parse_ts(s: str | None) -> float | None:
    if not s:
        return None
    return dt.datetime.strptime(s.replace("Z", "+0000"), "%Y-%m-%dT%H:%M:%S%z").timestamp()


def load_module(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# -- 1. the log ----------------------------------------------------------------------------------------------
FMT = "%x1e@@%H%x1f%P%x1f%an%x1f%ae%x1f%at%x1f%cn%x1f%ce%x1f%ct%x1f%s%x1f%b"


def read_log(git_dir: str, ref: str) -> list[dict]:
    """Every commit reachable from ref, oldest first, with its raw file changes (blob ids, no contents)."""
    raw = git(git_dir, "log", "--raw", "--no-renames", "--no-abbrev", "--reverse", f"--format={FMT}", ref)
    out = []
    for chunk in raw.split("\x1e@@")[1:]:
        head, _, rest = chunk.partition("\x1f")
        sha = head
        fields = [sha] + rest.split("\x1f", 8)
        if len(fields) < 10:
            continue
        sha, parents, an, ae, at, cn, ce, ct, subj, tail = fields
        body, files = tail, []
        # the raw lines follow the body after a blank line; they start with ':'
        lines = tail.split("\n")
        body_lines = []
        for ln in lines:
            if ln.startswith(":") and "\t" in ln and re.match(r"^:\d{6} \d{6} ", ln):
                meta, _, path = ln.partition("\t")
                parts = meta.split()
                files.append((parts[2], parts[3], parts[4][0], path))
            else:
                body_lines.append(ln)
        body = "\n".join(body_lines).strip()
        out.append({"sha": sha, "parents": parents.split(), "an": an, "ae": ae.lower(), "at": int(at), "cn": cn,
                    "ce": ce.lower(), "ct": int(ct), "s": subj, "b": body, "files": files})
    return out


# -- 2. line churn -------------------------------------------------------------------------------------------
def _present_objects(git_dir: str, ref: str) -> set[str]:
    """Blobs this clone actually holds (a partial clone leaves big ones out); never triggers a fetch."""
    missing = git(git_dir, "rev-list", "--objects", "--missing=print", ref, check=False)
    return {ln[1:] for ln in missing.splitlines() if ln.startswith("?")}


def _churn_worker(args):
    git_dir, pairs = args
    p = subprocess.Popen(["git", "--git-dir", git_dir, "cat-file", "--batch"], stdin=subprocess.PIPE,
                         stdout=subprocess.PIPE, env={**os.environ, "GIT_NO_LAZY_FETCH": "1"})
    cache: dict[str, collections.Counter] = {}
    order: collections.deque = collections.deque()

    def lines(sha):
        if sha in cache:
            return cache[sha]
        p.stdin.write((sha + "\n").encode())
        p.stdin.flush()
        hdr = p.stdout.readline().split()
        if len(hdr) < 3:
            return None
        n = int(hdr[2])
        data = p.stdout.read(n)
        p.stdout.read(1)
        if b"\0" in data[:8000]:
            c = None
        else:
            c = collections.Counter(data.split(b"\n"))
        cache[sha] = c
        order.append(sha)
        if len(order) > 64:
            cache.pop(order.popleft(), None)
        return c

    res = {}
    for old, new in pairs:
        a = lines(old) if old else collections.Counter()
        b = lines(new) if new else collections.Counter()
        if a is None or b is None:
            res[old + ":" + new] = None
            continue
        adds = sum((b - a).values())
        dels = sum((a - b).values())
        res[old + ":" + new] = (adds, dels)
    p.stdin.close()
    p.wait()
    return res


def churn(git_dir: str, ref: str, commits: list[dict], workers: int = 4, say=print) -> dict:
    """Lines added and removed per (old blob, new blob), as a multiset difference of lines (a moved line is no
    change). Cached in history-cache/churn.json; blobs a partial clone lacks are left as None (binary or large)."""
    CACHE.mkdir(parents=True, exist_ok=True)
    cpath = CACHE / "churn.json"
    known = json.loads(cpath.read_text()) if cpath.exists() else {}
    zero = "0" * 40
    missing = None
    todo = []
    seen = set(known)
    for c in commits:
        if len(c["parents"]) > 1:
            continue
        for old, new, st, path in c["files"]:
            if path.endswith(".meta"):
                continue
            o = "" if old == zero else old
            n = "" if new == zero else new
            key = o + ":" + n
            if key in seen:
                continue
            seen.add(key)
            todo.append((o, n))
    if todo:
        missing = _present_objects(git_dir, ref)
        ok, skip = [], 0
        for o, n in todo:
            if (o and o in missing) or (n and n in missing):
                known[o + ":" + n] = None
                skip += 1
            else:
                ok.append((o, n))
        say(f"  churn: {len(ok)} blob pairs to diff, {skip} not in this clone (counted as binary)")
        chunks = [ok[i::workers * 4] for i in range(workers * 4)]
        t0 = time.time()
        with cf.ProcessPoolExecutor(workers) as ex:
            for i, res in enumerate(ex.map(_churn_worker, [(git_dir, ch) for ch in chunks if ch])):
                known.update(res)
                say(f"    {i + 1}/{len(chunks)} ({time.time() - t0:.0f}s)")
        tmp = cpath.with_suffix(".tmp")
        tmp.write_text(json.dumps(known, separators=(",", ":")))
        tmp.replace(cpath)
    return known


# -- 3. people -----------------------------------------------------------------------------------------------
class People:
    """Identities -> people. TEAM.json first, then shared emails; GitHub logins learned from PRs."""

    def __init__(self, team: dict, extra: dict):
        self.team = team
        self.by_name, self.by_email, self.prefixes, self.login = {}, {}, [], {}
        self.core = set(team.get("core", []))
        self.info: dict[str, dict] = {}
        for p in team.get("people", []):
            self.info[p["name"]] = {"name": p["name"], "role": p.get("role", ""), "confirmed": p.get("confirmed", False),
                                    "team": True}
            for n in p.get("names", []):
                self.by_name[n.lower()] = p["name"]
            for e in p.get("emails", []):
                self.by_email[e.lower()] = p["name"]
                m = re.match(r"^\d+\+([^@]+)@users\.noreply\.github\.com$", e.lower())
                if m:
                    self.login[m.group(1)] = p["name"]
            for n in p.get("names", []):
                if " " not in n:
                    self.login.setdefault(n.lower(), p["name"])
            for pre in p.get("branch_prefixes", []):
                self.prefixes.append((pre, p["name"]))
        for k, v in (extra.get("logins") or {}).items():
            self.login[k.lower()] = v
        for k, v in (extra.get("names") or {}).items():
            self.by_name[k.lower()] = v
        for k, v in (extra.get("emails") or {}).items():
            self.by_email[k.lower()] = v
        self.prefixes.sort(key=lambda x: -len(x[0]))

    def learn(self, commits: list[dict]):
        """Unknown authors: one person per connected group of names and emails."""
        parent: dict[str, str] = {}

        def find(x):
            while parent.setdefault(x, x) != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        def union(a, b):
            ra, rb = find(a), find(b)
            if ra != rb:
                parent[ra] = rb

        counts = collections.Counter()
        for c in commits:
            for nm, em in ((c["an"], c["ae"]), (c["cn"], c["ce"])):
                if em in CLAUDE_EMAILS or nm == "GitHub" or em == "noreply@github.com":
                    continue
                if self.known(nm, em):
                    continue
                union("n:" + nm.lower(), "e:" + em)
                m = re.match(r"^\d+\+([^@]+)@users\.noreply\.github\.com$", em)
                if m:
                    union("n:" + nm.lower(), "l:" + m.group(1))
                counts[nm] += 1
        groups = collections.defaultdict(list)
        for key in list(parent):
            groups[find(key)].append(key)
        for keys in groups.values():
            names = [k[2:] for k in keys if k.startswith("n:")]
            if not names:
                continue
            best = max((n for n in counts if n.lower() in names), key=lambda n: counts[n], default=names[0])
            for k in keys:
                if k.startswith("n:"):
                    self.by_name[k[2:]] = best
                elif k.startswith("e:"):
                    self.by_email[k[2:]] = best
                elif k.startswith("l:"):
                    self.login.setdefault(k[2:], best)
            self.info.setdefault(best, {"name": best, "role": "", "confirmed": False, "team": False})

    def known(self, name: str, email: str) -> str | None:
        return self.by_email.get(email.lower()) or self.by_name.get(name.lower())

    def of(self, name: str, email: str) -> str | None:
        if email.lower() in CLAUDE_EMAILS or name == "Claude":
            return None
        if name == "GitHub" or email == "noreply@github.com":
            return None
        return self.known(name, email)

    def of_login(self, login: str | None) -> str | None:
        if not login or BOT_RE.search(login):
            return None
        return self.login.get(login.lower())

    def of_branch(self, branch: str | None) -> str | None:
        for pre, who in self.prefixes:
            if branch and branch.startswith(pre):
                return who
        return None


# -- 4. lenses on paths ----------------------------------------------------------------------------------------
class Places:
    """Where a path belongs: swim lanes, owned areas, shared areas, loops."""

    def __init__(self, repo: Path, code_out: Path | None, say=print):
        self.lanes, self.areas, self.shared = [], [], []
        try:
            sl = load_module(repo / ".claude/skills/swimlanes/swimlanes.py", "swimlanes_for_history")
            catalog = json.loads((repo / ".claude/skills/swimlanes/lanes.json").read_text())
            self.lanes = sl.load_lanes(str(repo), catalog)
        except Exception as e:  # noqa: BLE001
            say(f"  lanes unavailable: {e}")
        team = json.loads((repo / "Docs/TEAM.json").read_text())
        for o in team.get("owners", []):
            self.areas.append({"id": "area:" + slugify(o["area"]), "name": o["area"], "owner": o.get("owner", ""),
                               "paths": [p.rstrip("/") for p in o.get("paths", [])]})
        try:
            ar = json.loads((repo / "Docs/Reports/areas.json").read_text())["areas"]
            for k, a in ar.items():
                self.shared.append({"id": "report:" + k, "name": a.get("title", k), "owner": a.get("owner", ""),
                                    "paths": [p.rstrip("/") for p in a.get("paths", [])]})
        except Exception:  # noqa: BLE001
            pass
        self.loop_files, self.loop_dirs, self.loop_names, self.loop_parent = {}, [], {}, {}
        if code_out and (code_out / "index.json").exists():
            self._loops_from_code(code_out, say)
        self._loops_from_model(repo)

    def _loops_from_code(self, code_out: Path, say):
        idx = json.loads((code_out / "index.json").read_text())
        n = idx.get("shards", 0)
        pat = idx.get("shardFile", "{n}.gz.txt")
        hits = 0
        for i in range(n):
            f = code_out / "shards" / pat.replace("{n}", f"{i:03d}")
            if not f.exists():
                f = code_out / "shards" / pat.replace("{n}", str(i))
            if not f.exists():
                continue
            recs = json.loads(gzip.decompress(base64.b64decode(f.read_text())))
            for rid, r in recs.items():
                if not rid.startswith("L:"):
                    continue
                self.loop_names[rid] = r.get("n", rid)
                if r.get("p", "").startswith("L:"):
                    self.loop_parent[rid] = r["p"]
                for cid in (r.get("r") or {}).get("code", []):
                    if cid.startswith("f:"):
                        self.loop_files.setdefault(cid[2:], set()).add(rid)
                        hits += 1
                    elif cid.startswith("d:"):
                        self.loop_dirs.append((cid[2:].rstrip("/") + "/", rid))
                        hits += 1
        say(f"  loops: {len(self.loop_names)} loops, {hits} code links from the Code Atlas build")

    def _loops_from_model(self, repo: Path):
        """Without a Code Atlas build: loop names and parents from model.json, vessels by name tokens."""
        try:
            m = json.loads((repo / "Docs/LoopAtlas/model.json").read_text())
        except Exception:  # noqa: BLE001
            return
        for n in m.get("nodes", []):
            lid = "L:" + n["id"]
            self.loop_names.setdefault(lid, n["name"])
            if n.get("parent"):
                self.loop_parent.setdefault(lid, "L:" + n["parent"])
        for V in m.get("fleetOrder", []):
            vid = "L:vessel/" + V
            self.loop_names.setdefault(vid, m["fleet"][V].get("label", V))
            self.loop_parent.setdefault(vid, "L:fleet" if "L:fleet" in self.loop_names else "L:era")
        self.vessel_rx = [(re.compile(r"(?:^|[/_\-. ]|(?<=[a-z]))" + re.escape(V) + r"(?:$|[/_\-. A-Z]|s\b)"), "L:vessel/" + V)
                          for V in m.get("fleetOrder", [])]

    def of(self, path: str) -> dict:
        lanes = [ln.key for ln in self.lanes if ln.matches(path)]
        areas = [a["id"] for a in self.areas if any(path == p or path.startswith(p + "/") for p in a["paths"])]
        shared = [a["id"] for a in self.shared if any(path == p or path.startswith(p + "/") for p in a["paths"])]
        loops = set(self.loop_files.get(path, ()))
        for d, rid in self.loop_dirs:
            if path.startswith(d):
                loops.add(rid)
        if not loops:
            for rx, vid in getattr(self, "vessel_rx", []):
                if rx.search(path):
                    loops.add(vid)
        # the era root links the whole of Assets/_Scripts: keep only the most specific loops a path has
        if len(loops) > 1 and "L:era" in loops:
            loops.discard("L:era")
        return {"lanes": lanes, "areas": areas, "shared": shared, "loops": sorted(loops)}


def slugify(s: str) -> str:
    s = re.sub(r"[^A-Za-z0-9]+", "-", str(s)).strip("-").lower()
    return s or "x"


# -- 5. the build --------------------------------------------------------------------------------------------
def load_prs() -> dict[int, dict]:
    p = CACHE / "prs.jsonl"
    if not p.exists():
        return {}
    out = {}
    for line in p.read_text(encoding="utf-8").splitlines():
        if line.strip():
            r = json.loads(line)
            if not r.get("missing"):
                out[r["number"]] = r
    return out


def pr_membership(git_dir: str, ref: str, commits: list[dict], prs: dict[int, dict], say=print):
    """sha -> the PR that brought it into the branch, and sha -> the mainline merge commit that carried it.

    Every merge on the first-parent chain of `ref` carries the commits between its two parents. Its PR number comes from
    its subject ("Merge pull request #N", "Merge PR #N: ...", "... (#N)"); a squash or rebase merge's own commit is
    placed through the PR's merge_commit_sha. A commit carried inside a nested branch merge keeps the mainline carrier,
    so a stacked PR's commits belong to the PR that landed them."""
    by_sha = {c["sha"]: c for c in commits}
    member: dict[str, int] = {}
    carrier: dict[str, str] = {}
    mainline = git(git_dir, "rev-list", "--first-parent", "--merges", ref, check=False).split()
    npr = 0
    for msha in mainline:
        c = by_sha.get(msha)
        if not c or len(c["parents"]) < 2:
            continue
        m = PR_ANY_MERGE_RE.match(c["s"])
        n = next((int(g) for g in (m.groups() if m else ()) if g), None)
        if n is not None:
            npr += 1
        carrier[msha] = msha
        p1 = c["parents"][0]
        for p2 in c["parents"][1:]:
            for s in git(git_dir, "rev-list", f"{p1}..{p2}", check=False).split():
                if s in by_sha and s not in carrier:
                    carrier[s] = msha
    # every merge anywhere that names a PR claims the commits between its parents, oldest merge first, so a commit
    # carried by a stacked chain belongs to the PR that first merged it (into its parent branch or the trunk)
    for c in commits:
        if len(c["parents"]) != 2 or c["sha"] in member:
            continue
        m = PR_ANY_MERGE_RE.match(c["s"])
        n = next((int(g) for g in (m.groups() if m else ()) if g), None)
        if n is None:
            continue
        member[c["sha"]] = n
        for s in git(git_dir, "rev-list", f"{c['parents'][0]}..{c['parents'][1]}", check=False).split():
            if s in by_sha and s not in member:
                member[s] = n
    for n, pr in prs.items():
        ms = pr.get("merge_sha")
        if pr.get("merged") and ms in by_sha and ms not in member and len(by_sha[ms]["parents"]) == 1:
            member[ms] = n
    say(f"  PRs: {len(mainline)} mainline merges ({npr} name a PR), {len(member)} commits placed in a PR, "
        f"{len(carrier)} carried by a merge")
    return member, carrier


def build(git_dir: str, ref: str, do_churn: bool = True, code_out: Path | None = None, workers: int = 4,
          say=print) -> dict:
    t0 = time.time()
    team = json.loads((REPO / "Docs/TEAM.json").read_text())
    extra_p = ATLAS / "history.people.json"
    extra = json.loads(extra_p.read_text()) if extra_p.exists() else {}
    commits = read_log(git_dir, ref)
    say(f"  log: {len(commits)} commits ({time.time() - t0:.1f}s)")
    prs = load_prs()
    say(f"  PR cache: {len(prs)} pull requests")
    people = People(team, extra)
    people.learn(commits)
    member, carrier = pr_membership(git_dir, ref, commits, prs, say)

    # learn logins from PRs: a login's PRs carry its person's own commits
    votes = collections.defaultdict(collections.Counter)
    by_sha = {c["sha"]: c for c in commits}
    pr_shas = collections.defaultdict(list)
    for s, n in member.items():
        pr_shas[n].append(s)
    for n, pr in prs.items():
        lg = (pr.get("author") or "").lower()
        if not lg or lg in people.login or BOT_RE.search(lg):
            continue
        for s in pr_shas.get(n, []):
            c = by_sha[s]
            who = people.of(c["an"], c["ae"]) or people.of(c["cn"], c["ce"])
            if who:
                votes[lg][who] += 1
        if pr.get("merged_by") and pr["merged_by"].lower() == lg:
            pass
    for lg, cnt in votes.items():
        who, k = cnt.most_common(1)[0]
        if k >= 2 or len(cnt) == 1:
            people.login[lg] = who
    for n, pr in prs.items():  # any login still unknown becomes its own person
        for lg in [pr.get("author"), pr.get("merged_by")] + [r["by"] for r in pr.get("reviews", [])]:
            if lg and not BOT_RE.search(lg) and lg.lower() not in people.login:
                people.login[lg.lower()] = lg
                people.info.setdefault(lg, {"name": lg, "role": "", "confirmed": False, "team": False})

    # -- attribute every commit
    zero = "0" * 40
    ch = churn(git_dir, ref, commits, workers, say) if do_churn else {}
    files_idx: dict[str, int] = {}
    file_list: list[str] = []

    def fid(path):
        i = files_idx.get(path)
        if i is None:
            i = files_idx[path] = len(file_list)
            file_list.append(path)
        return i

    pending = []       # rows whose person is settled after the first pass (sessions, carriers)
    rows = []          # one per commit: dict
    touches = []       # (commit row, file id, adds, dels, weight)
    unattributed = collections.Counter()
    for c in commits:
        merge = len(c["parents"]) > 1
        author = people.of(c["an"], c["ae"])
        committer = people.of(c["cn"], c["ce"])
        is_claude = c["ae"] in CLAUDE_EMAILS or c["an"] == "Claude"
        co_claude = bool(COAUTHOR_CLAUDE_RE.search(c["b"]))
        sess = SESSION_RE.search(c["b"])
        n = member.get(c["sha"])
        pr = prs.get(n) if n else None
        how = None
        if author and not is_claude:
            who, mode, how = author, ("paired" if co_claude else "human"), "author"
        elif is_claude and committer:
            who, mode, how = committer, "paired", "committer"
        else:
            who, mode = None, ("agent" if is_claude else "human")
            if pr:
                for cand, h in ((pr.get("requested"), "requested"), (people.of_login(pr.get("author")), "pr-author"),
                                (people.of_login(pr.get("merged_by")), "merger"), (people.of_branch(pr.get("head")), "branch")):
                    if cand:
                        cand = people.by_name.get(cand.lower(), cand)
                        who, how = cand, h
                        break
            if not who:
                m = PR_MERGE_RE.match(c["s"]) or BRANCH_MERGE_RE.match(c["s"])
                if m:
                    who, how = people.of_branch(m.group(3) if m.re is PR_MERGE_RE else m.group(1)), "branch"
            if not who:
                pending.append(len(rows))
        if merge and author:
            mode = "merge"
        elif merge:
            mode = "merge"
        row = {"i": len(rows), "sha": c["sha"], "t": c["at"], "ct": c["ct"], "who": who, "mode": mode, "how": how,
               "pr": n, "s": c["s"][:160], "sess": sess.group(1) if sess else None, "merge": merge,
               "files": 0, "adds": 0, "dels": 0, "sweep": False, "an": c["an"]}
        if not merge:
            fl = c["files"]
            row["files"] = len(fl)
            row["sweep"] = len(fl) > SWEEP_FILES
            for old, new, st, path in fl:
                o = "" if old == zero else old
                nn = "" if new == zero else new
                if path.endswith(".meta"):
                    a = d = None
                    w = META_WEIGHT
                else:
                    v = ch.get(o + ":" + nn) if ch else None
                    if v:
                        a, d = v
                        w = 1 + math.log2(1 + a + d)
                    else:
                        a = d = None
                        w = 1.0
                if a:
                    row["adds"] += a
                if d:
                    row["dels"] += d
                touches.append([row["i"], fid(path), a, d, w, st])
        rows.append(row)
    # the oldest merge made by a person that absorbed a still-unplaced commit (a branch merged into development, a
    # session's branch pulled by its person): a person took that work in
    absorbed: dict[str, str] = {}
    want = {rows[i]["sha"] for i in pending}
    if want:
        for c in commits:
            if len(c["parents"]) < 2 or not want:
                continue
            mw = people.of(c["an"], c["ae"])
            if not mw:
                continue
            got = [x for x in git(git_dir, "rev-list", f"{c['parents'][0]}..{c['parents'][1]}", check=False).split()
                   if x in want]
            for x in got:
                absorbed[x] = mw
                want.discard(x)
    # second pass: a Claude session's other commits name its person; else the merge that carried it into the branch
    sess_votes = collections.defaultdict(collections.Counter)
    for r in rows:
        if r["sess"] and r["who"]:
            sess_votes[r["sess"]][r["who"]] += 1
    by_sha_row = {r["sha"]: r for r in rows}
    for i in pending:
        r = rows[i]
        who = how = None
        if r["sess"] and sess_votes.get(r["sess"]):
            who, how = sess_votes[r["sess"]].most_common(1)[0][0], "session"
        if not who:
            cs = carrier.get(r["sha"])
            cm = by_sha.get(cs) if cs else None
            if cm and cs != r["sha"]:
                mw = people.of(cm["an"], cm["ae"]) or people.of(cm["cn"], cm["ce"])
                if not mw:
                    m = BRANCH_MERGE_RE.match(cm["s"]) or PR_MERGE_RE.match(cm["s"])
                    if m:
                        mw = people.of_branch(m.group(1) if m.re is BRANCH_MERGE_RE else m.group(3))
                if mw:
                    who, how = mw, "carrier"
        if not who and r["sha"] in absorbed:
            who, how = absorbed[r["sha"]], "absorbed"
        if not who:
            who, how = "unattributed", "none"
            unattributed[r["an"]] += 1
        r["who"], r["how"] = who, how
    say(f"  attributed: {len(rows)} commits, {len(touches)} file changes, {len(file_list)} paths "
        f"({time.time() - t0:.1f}s)")

    # -- events: commits, reviews, merges, in each person's attended stream; agent commits in session streams
    events = []  # (person, ts, kind, ref) kind in commit/review/merge
    for r in rows:
        if r["merge"]:
            if r["pr"] is None and r["who"] not in (None, "unattributed") and r["mode"] == "merge":
                events.append((r["who"], r["t"], "merge-local", r["i"]))
            continue
        if r["mode"] in ("human", "paired"):
            events.append((r["who"], r["t"], "commit", r["i"]))
    review_rows = []
    for n, pr in prs.items():
        for rv in pr.get("reviews", []):
            who = people.of_login(rv.get("by"))
            ts = parse_ts(rv.get("at"))
            if who and ts:
                review_rows.append({"who": who, "t": ts, "pr": n, "state": rv.get("state")})
                events.append((who, ts, "review", len(review_rows) - 1))
        mb = people.of_login(pr.get("merged_by"))
        ts = parse_ts(pr.get("merged"))
        if mb and ts:
            review_rows.append({"who": mb, "t": ts, "pr": n, "state": "MERGED"})
            events.append((mb, ts, "merge", len(review_rows) - 1))
    events.sort(key=lambda e: (e[0], e[1]))
    sittings = []
    last: dict[str, float] = {}
    cur: dict[str, dict] = {}
    for who, ts, kind, ref_i in events:
        prev = last.get(who)
        gap = (ts - prev) / 3600 if prev is not None else None
        if gap is None or gap > SESSION_GAP_H:
            h = FIRST_EVENT_H if kind in ("commit", "merge-local") else REVIEW_FIRST_H
            cur[who] = {"who": who, "mode": "attended", "start": ts, "end": ts, "h": 0.0, "n": 0, "reviews": 0}
            sittings.append(cur[who])
        else:
            h = min(gap, SESSION_GAP_H)
        s = cur[who]
        s["end"] = ts
        s["h"] += h
        if kind == "commit" or kind == "merge-local":
            s["n"] += 1
            rows[ref_i]["h"] = rows[ref_i].get("h", 0) + h
            rows[ref_i]["sit"] = len(sittings) - 1
        else:
            s["reviews"] += 1
            review_rows[ref_i]["h"] = h
            review_rows[ref_i]["sit"] = len(sittings) - 1
        last[who] = ts
    # agent streams
    agent_key = {}
    for r in rows:
        if r["mode"] == "agent" and not r["merge"]:
            key = r["sess"] or f"{r['who']}|pr{r['pr']}"
            agent_key.setdefault(key, []).append(r)
    for key, rs in agent_key.items():
        rs.sort(key=lambda r: r["t"])
        prev = None
        s = None
        for r in rs:
            gap = (r["t"] - prev) / 3600 if prev is not None else None
            if gap is None or gap > AGENT_GAP_H:
                s = {"who": r["who"], "mode": "agent", "start": r["t"], "end": r["t"], "h": 0.0, "n": 0,
                     "sess": r["sess"], "reviews": 0}
                sittings.append(s)
                h = AGENT_FIRST_H
            else:
                h = min(gap, AGENT_GAP_H)
            s["end"] = r["t"]
            s["h"] += h
            s["n"] += 1
            r["h"] = h
            r["sit"] = len(sittings) - 1
            prev = r["t"]
    say(f"  effort: {len(sittings)} sittings and session stretches, {len(review_rows)} reviews and merges")

    # -- spread each commit's hours over its files
    wsum = collections.defaultdict(float)
    for t in touches:
        wsum[t[0]] += t[4]
    for t in touches:
        r = rows[t[0]]
        t.append(r.get("h", 0.0) * t[4] / wsum[t[0]] if wsum[t[0]] else 0.0)
    # PR -> files (for review hours) and PR -> people
    pr_files = collections.defaultdict(collections.Counter)
    for t in touches:
        r = rows[t[0]]
        if r["pr"]:
            pr_files[r["pr"]][t[1]] += t[4]

    # -- places
    places = Places(REPO, code_out, say)
    head_files = set(git(git_dir, "ls-tree", "-r", "--name-only", ref).splitlines())
    file_meta = []
    for p in file_list:
        pl = places.of(p)
        file_meta.append({"k": kind_of(p), "live": p in head_files, **pl})
    say(f"  places: {len(file_list)} paths classified ({time.time() - t0:.1f}s)")

    return assemble(rows, touches, review_rows, sittings, prs, pr_files, file_list, file_meta, people, places,
                    unattributed, ref, git_dir, t0, say)


def assemble(rows, touches, review_rows, sittings, prs, pr_files, file_list, file_meta, people, places, unattributed,
             ref, git_dir, t0, say):
    """Roll the tables up into lenses and summaries; return {"history": ..., "facts": ...}."""
    persons = sorted({r["who"] for r in rows if r["who"]} | {r["who"] for r in review_rows})
    pid = {p: i for i, p in enumerate(persons)}
    modes = ["human", "paired", "agent", "merge"]

    # per path (file + every folder): attended h, agent h, review h, commits, adds, dels, by person, first/last
    def dirs_of(p):
        parts = p.split("/")
        return ["/".join(parts[:i]) for i in range(1, len(parts))]

    acc = collections.defaultdict(lambda: {"ha": 0.0, "hg": 0.0, "hr": 0.0, "c": set(), "a": 0, "d": 0,
                                           "by": collections.Counter(), "byc": collections.Counter(),
                                           "first": None, "last": None, "lastwho": None})
    for ci, fi, a, d, w, st, h in touches:
        r = rows[ci]
        path = file_list[fi]
        keys = ["f:" + path] + ["d:" + x for x in dirs_of(path)] + ["code"]
        for k in keys:
            x = acc[k]
            if r["mode"] == "agent":
                x["hg"] += h
            else:
                x["ha"] += h
            x["c"].add(ci)
            x["a"] += a or 0
            x["d"] += d or 0
            x["by"][r["who"]] += h
            x["byc"][r["who"]] += 1
            if x["first"] is None or r["t"] < x["first"]:
                x["first"] = r["t"]
            if x["last"] is None or r["t"] >= x["last"]:
                x["last"], x["lastwho"] = r["t"], r["who"]
    for rv in review_rows:
        h = rv.get("h", 0.0)
        fs = pr_files.get(rv["pr"])
        if not fs or not h:
            continue
        tot = sum(fs.values())
        for fi, w in fs.items():
            path = file_list[fi]
            for k in ["f:" + path] + ["d:" + x for x in dirs_of(path)] + ["code"]:
                acc[k]["hr"] += h * w / tot
                acc[k]["by"][rv["who"]] += h * w / tot

    # lens tables keyed by Code Atlas ids (live paths only for files; folders always)
    live = {"f:" + p for p, m in zip(file_list, file_meta) if m["live"]}
    live_dirs = set()
    for p in live:
        for x in dirs_of(p[2:]):
            live_dirs.add("d:" + x)

    def keep(k):
        return k in live or k in live_dirs or k == "code"

    def r1(x):
        return round(x, 1)

    lens = {"effort": {}, "attended": {}, "agent": {}, "review": {}, "commits": {}, "lines": {}, "first": {},
            "last": {}, "people": {}, "top": {}, "busfactor": {}, "lastwho": {}}
    lens_by = {"effort": {}, "commits": {}}
    for k, x in acc.items():
        if not keep(k):
            continue
        tot = x["ha"] + x["hg"] + x["hr"]
        lens["effort"][k] = r1(tot)
        lens["attended"][k] = r1(x["ha"] + x["hr"])
        lens["agent"][k] = r1(x["hg"])
        lens["review"][k] = r1(x["hr"])
        lens["commits"][k] = len(x["c"])
        lens["lines"][k] = x["a"] + x["d"]
        lens["first"][k] = day(x["first"]) if x["first"] else None
        lens["last"][k] = day(x["last"]) if x["last"] else None
        lens["lastwho"][k] = x["lastwho"]
        ppl = [p for p, v in x["by"].most_common() if v > 0]
        lens["people"][k] = len(ppl)
        if ppl:
            lens["top"][k] = ppl[0]
            # bus factor: fewest people holding half the effort
            s, n, half = 0.0, 0, sum(x["by"].values()) / 2
            for p, v in x["by"].most_common():
                s += v
                n += 1
                if s >= half:
                    break
            lens["busfactor"][k] = n
        lens_by["effort"][k] = {"P:" + p: r1(v) for p, v in x["by"].most_common(6) if v >= 0.05}
        lens_by["commits"][k] = {"P:" + p: v for p, v in x["byc"].most_common(6)}

    # -- per person summaries
    pers = {}
    for p in persons:
        info = people.info.get(p, {"name": p, "role": "", "confirmed": False, "team": False})
        pers[p] = {"name": p, "team": info.get("team", False), "core": p in people.core, "role": info.get("role", ""),
                   "commits": collections.Counter(), "hours": collections.Counter(), "first": None, "last": None,
                   "months": collections.defaultdict(lambda: collections.Counter()),
                   "kinds": collections.Counter(), "lanes": collections.Counter(), "loops": collections.Counter(),
                   "areas": collections.Counter(), "dirs": collections.Counter(), "adds": 0, "dels": 0,
                   "prs_authored": 0, "prs_merged": 0, "reviews": 0, "reviewed_for": collections.Counter(),
                   "sittings": 0, "agent_sessions": set(), "how": collections.Counter(),
                   "hours_of_day": [0] * 24, "weekday": [0] * 7}
    for r in rows:
        P = pers.get(r["who"])
        if not P:
            continue
        P["commits"][r["mode"]] += 1
        P["how"][r["how"] or "?"] += 1
        h = r.get("h", 0.0)
        P["hours"]["agent" if r["mode"] == "agent" else "attended"] += h
        mo = month(r["t"])
        P["months"][mo]["agent" if r["mode"] == "agent" else "attended"] += h
        P["months"][mo]["commits"] += 1
        P["first"] = r["t"] if P["first"] is None else min(P["first"], r["t"])
        P["last"] = r["t"] if P["last"] is None else max(P["last"], r["t"])
        P["adds"] += r["adds"]
        P["dels"] += r["dels"]
        if r["mode"] != "agent":
            tm = dt.datetime.fromtimestamp(r["t"], dt.timezone.utc)
            P["hours_of_day"][tm.hour] += 1
            P["weekday"][tm.weekday()] += 1
        if r["sess"]:
            P["agent_sessions"].add(r["sess"])
    for ci, fi, a, d, w, st, h in touches:
        r = rows[ci]
        P = pers.get(r["who"])
        if not P or not h:
            continue
        m = file_meta[fi]
        P["kinds"][KIND_KEYS[m["k"]]] += h
        for ln in m["lanes"]:
            P["lanes"][ln] += h / max(1, len(m["lanes"]))
        for lp in m["loops"]:
            P["loops"][lp] += h / max(1, len(m["loops"]))
        for ar in m["areas"]:
            P["areas"][ar] += h
        parts = file_list[fi].split("/")
        P["dirs"]["/".join(parts[:3]) if len(parts) > 3 else "/".join(parts[:-1]) or parts[0]] += h
    for rv in review_rows:
        P = pers.get(rv["who"])
        if not P:
            continue
        P["hours"]["review"] += rv.get("h", 0.0)
        P["months"][month(rv["t"])]["review"] += rv.get("h", 0.0)
        if rv["state"] == "MERGED":
            P["prs_merged"] += 1
        else:
            P["reviews"] += 1
            pr = prs.get(rv["pr"])
            au = people.of_login(pr.get("author")) if pr else None
            if au and au != rv["who"]:
                P["reviewed_for"][au] += 1
    for n, pr in prs.items():
        au = people.of_login(pr.get("author"))
        if au in pers:
            pers[au]["prs_authored"] += 1
    for s in sittings:
        P = pers.get(s["who"])
        if P and s["mode"] == "attended":
            P["sittings"] += 1

    def top(cnt, n=12, nd=1):
        return [[k, round(v, nd)] for k, v in cnt.most_common(n) if v > 0]

    people_out = []
    for p, P in pers.items():
        tot_c = sum(P["commits"].values())
        people_out.append({
            "id": "P:" + p, "name": p, "team": P["team"], "core": P["core"], "role": P["role"],
            "first": iso(P["first"]) if P["first"] else None, "last": iso(P["last"]) if P["last"] else None,
            "commits": dict(P["commits"]), "commitsTotal": tot_c,
            "hours": {k: round(v, 1) for k, v in P["hours"].items()},
            "adds": P["adds"], "dels": P["dels"], "prsAuthored": P["prs_authored"], "prsMerged": P["prs_merged"],
            "reviews": P["reviews"], "reviewedFor": top(P["reviewed_for"], 8, 0), "sittings": P["sittings"],
            "agentSessions": len(P["agent_sessions"]), "how": dict(P["how"]),
            "months": {m: {k: round(v, 1) for k, v in c.items()} for m, c in sorted(P["months"].items())},
            "kinds": top(P["kinds"], 30), "lanes": top(P["lanes"], 25), "loops": top(P["loops"], 25),
            "areas": top(P["areas"], 12), "dirs": top(P["dirs"], 20),
            "hoursOfDay": P["hours_of_day"], "weekday": P["weekday"],
        })
    people_out.sort(key=lambda x: -(x["hours"].get("attended", 0) + x["hours"].get("agent", 0) + x["hours"].get("review", 0)))

    # -- time: per month and week, per person, per kind, per lane
    months = collections.defaultdict(lambda: {"h": collections.Counter(), "c": collections.Counter(),
                                              "kinds": collections.Counter(), "lanes": collections.Counter(),
                                              "loops": collections.Counter(), "mode": collections.Counter(),
                                              "prs": 0, "adds": 0, "dels": 0})
    weeks = collections.defaultdict(lambda: {"h": collections.Counter(), "c": collections.Counter(),
                                             "lanes": collections.Counter(), "kinds": collections.Counter()})
    days = collections.defaultdict(lambda: {"h": 0.0, "c": 0, "who": collections.Counter()})
    for r in rows:
        if r["merge"] and r["mode"] == "merge" and not r.get("h"):
            continue
        mo, wk, dy = month(r["t"]), week(r["t"]), day(r["t"])
        h = r.get("h", 0.0)
        months[mo]["h"][r["who"]] += h
        months[mo]["c"][r["who"]] += 1
        months[mo]["mode"][r["mode"]] += h
        months[mo]["adds"] += r["adds"]
        months[mo]["dels"] += r["dels"]
        weeks[wk]["h"][r["who"]] += h
        weeks[wk]["c"][r["who"]] += 1
        days[dy]["h"] += h
        days[dy]["c"] += 1
        days[dy]["who"][r["who"]] += h
    for rv in review_rows:
        mo = month(rv["t"])
        months[mo]["h"][rv["who"]] += rv.get("h", 0.0)
        months[mo]["mode"]["review"] += rv.get("h", 0.0)
        weeks[week(rv["t"])]["h"][rv["who"]] += rv.get("h", 0.0)
        days[day(rv["t"])]["h"] += rv.get("h", 0.0)
        days[day(rv["t"])]["who"][rv["who"]] += rv.get("h", 0.0)
    for ci, fi, a, d, w, st, h in touches:
        r = rows[ci]
        m = file_meta[fi]
        mo, wk = month(r["t"]), week(r["t"])
        months[mo]["kinds"][KIND_KEYS[m["k"]]] += h
        weeks[wk]["kinds"][KIND_KEYS[m["k"]]] += h
        for ln in m["lanes"]:
            months[mo]["lanes"][ln] += h / len(m["lanes"])
            weeks[wk]["lanes"][ln] += h / len(m["lanes"])
        for lp in m["loops"]:
            months[mo]["loops"][lp] += h / len(m["loops"])
    for n, pr in prs.items():
        ts = parse_ts(pr.get("merged"))
        if ts:
            months[month(ts)]["prs"] += 1

    def cnt(c, nd=1, n=None):
        items = c.most_common(n) if n else c.most_common()
        return {k: round(v, nd) for k, v in items if v and round(v, nd)}

    time_out = {
        "months": {m: {"h": cnt(x["h"]), "c": dict(x["c"]), "kinds": cnt(x["kinds"]), "lanes": cnt(x["lanes"], 1, 40),
                       "loops": cnt(x["loops"], 1, 40), "mode": cnt(x["mode"]), "prs": x["prs"], "adds": x["adds"],
                       "dels": x["dels"]} for m, x in sorted(months.items())},
        "weeks": {w: {"h": cnt(x["h"]), "c": dict(x["c"]), "lanes": cnt(x["lanes"], 1, 12), "kinds": cnt(x["kinds"])}
                  for w, x in sorted(weeks.items())},
        "days": {d: {"h": round(x["h"], 2), "c": x["c"], "who": cnt(x["who"], 2)} for d, x in sorted(days.items())},
    }

    # -- lanes, areas, loops summaries (effort, people, first/last)
    def group_summary(key):
        g = collections.defaultdict(lambda: {"h": 0.0, "ha": 0.0, "hg": 0.0, "c": set(), "by": collections.Counter(),
                                             "first": None, "last": None, "months": collections.Counter(),
                                             "files": set()})
        for ci, fi, a, d, w, st, h in touches:
            ks = file_meta[fi][key]
            if not ks:
                continue
            r = rows[ci]
            for k in ks:
                x = g[k]
                share = h / len(ks)
                x["h"] += share
                x["hg" if r["mode"] == "agent" else "ha"] += share
                x["c"].add(ci)
                x["by"][r["who"]] += share
                x["months"][month(r["t"])] += share
                x["files"].add(fi)
                x["first"] = r["t"] if x["first"] is None else min(x["first"], r["t"])
                x["last"] = r["t"] if x["last"] is None else max(x["last"], r["t"])
        # "touched": every hour of every commit that touched the group, counted whole (an upper bound; "h" is the
        # group's own share of those commits, a lower bound: a commit that also touched shared code is split)
        return {k: {"h": round(x["h"], 1), "attended": round(x["ha"], 1), "agent": round(x["hg"], 1),
                    "touched": round(sum(rows[ci].get("h", 0.0) for ci in x["c"]), 1),
                    "touchedAttended": round(sum(rows[ci].get("h", 0.0) for ci in x["c"] if rows[ci]["mode"] != "agent"), 1),
                    "commits": len(x["c"]), "files": len(x["files"]),
                    "by": {p: round(v, 1) for p, v in x["by"].most_common(10) if v >= 0.05},
                    "first": day(x["first"]) if x["first"] else None, "last": day(x["last"]) if x["last"] else None,
                    "months": {m: round(v, 1) for m, v in sorted(x["months"].items())}}
                for k, x in g.items()}

    lanes_out = group_summary("lanes")
    lane_meta = {ln.key: {"name": ln.name, "kind": ln.kind} for ln in places.lanes}
    for k, v in lanes_out.items():
        v.update(lane_meta.get(k, {"name": k, "kind": "?"}))
    areas_out = group_summary("areas")
    for a in places.areas:
        if a["id"] in areas_out:
            areas_out[a["id"]].update({"name": a["name"], "owner": a["owner"]})
    shared_out = group_summary("shared")
    for a in places.shared:
        if a["id"] in shared_out:
            shared_out[a["id"]].update({"name": a["name"], "owner": a["owner"]})
    loops_out = group_summary("loops")
    for k, v in loops_out.items():
        v["name"] = places.loop_names.get(k, k)
        if k in places.loop_parent:
            v["parent"] = places.loop_parent[k]
    # kinds
    kinds_out = {}
    for i, (key, label, color, _) in enumerate(KINDS):
        kinds_out[key] = {"label": label, "color": color, "h": 0.0, "commits": set(), "by": collections.Counter()}
    for ci, fi, a, d, w, st, h in touches:
        x = kinds_out[KIND_KEYS[file_meta[fi]["k"]]]
        x["h"] += h
        x["commits"].add(ci)
        x["by"][rows[ci]["who"]] += h
    for x in kinds_out.values():
        x["h"] = round(x["h"], 1)
        x["commits"] = len(x["commits"])
        x["by"] = {p: round(v, 1) for p, v in x["by"].most_common(10) if v >= 0.05}

    # -- PRs
    pr_out = []
    for n, pr in sorted(prs.items()):
        cs = [r for r in rows if r["pr"] == n] if False else None
        created, merged = parse_ts(pr.get("created")), parse_ts(pr.get("merged"))
        pr_out.append({
            "n": n, "title": (pr.get("title") or "")[:160], "author": people.of_login(pr.get("author")) or pr.get("author"),
            "requested": pr.get("requested"), "mergedBy": people.of_login(pr.get("merged_by")),
            "state": "merged" if merged else ("open" if pr.get("state") == "open" else "closed"),
            "created": pr.get("created"), "merged": pr.get("merged"), "closed": pr.get("closed"),
            "days": round((merged - created) / 86400, 2) if merged and created else None,
            "head": pr.get("head"), "base": pr.get("base"), "adds": pr.get("additions"), "dels": pr.get("deletions"),
            "files": pr.get("files"), "commits": pr.get("commits"),
            "reviewers": sorted({people.of_login(r["by"]) or r["by"] for r in pr.get("reviews", []) if r.get("by")}),
            "comments": sum((pr.get("review_comments") or {}).values()) + sum((pr.get("issue_comments") or {}).values()),
        })
    # PR lanes: from its files
    pr_lanes = collections.defaultdict(collections.Counter)
    for t in touches:
        r = rows[t[0]]
        if r["pr"]:
            for ln in file_meta[t[1]]["lanes"]:
                pr_lanes[r["pr"]][ln] += t[4]
    for p in pr_out:
        p["lanes"] = [k for k, _ in pr_lanes.get(p["n"], collections.Counter()).most_common(4)]

    # -- sessions (agent sessions merged per Claude session id; sittings kept compact)
    sess_out = []
    for s in sittings:
        sess_out.append([s["who"], s["mode"][0], int(s["start"]), int(s["end"]), round(s["h"], 2), s["n"],
                         s.get("reviews", 0), s.get("sess")])

    # -- summary
    total = collections.Counter()
    for r in rows:
        total["agent" if r["mode"] == "agent" else "attended"] += r.get("h", 0.0)
        total["commits_" + r["mode"]] += 1
    total["review"] = sum(rv.get("h", 0.0) for rv in review_rows)
    first_ts = min(r["t"] for r in rows)
    last_ts = max(r["t"] for r in rows)
    summary = {
        "commits": len(rows), "files": len(file_list), "liveFiles": sum(1 for m in file_meta if m["live"]),
        "prs": len(prs), "people": len(persons), "from": iso(first_ts), "to": iso(last_ts),
        "attendedHours": round(total["attended"] + total["review"], 1), "commitHours": round(total["attended"], 1),
        "reviewHours": round(total["review"], 1), "agentHours": round(total["agent"], 1),
        "byMode": {m: total["commits_" + m] for m in modes},
        "adds": sum(r["adds"] for r in rows), "dels": sum(r["dels"] for r in rows),
        "unattributed": {k: v for k, v in unattributed.most_common(15)},
        "sweeps": sum(1 for r in rows if r["sweep"]),
        "sittings": sum(1 for s in sittings if s["mode"] == "attended"),
        "agentStretches": sum(1 for s in sittings if s["mode"] == "agent"),
        "agentSessions": len({s.get("sess") for s in sittings if s["mode"] == "agent" and s.get("sess")}),
    }
    method = {
        "sessionGapH": SESSION_GAP_H, "firstEventH": FIRST_EVENT_H, "agentGapH": AGENT_GAP_H,
        "agentFirstH": AGENT_FIRST_H, "reviewFirstH": REVIEW_FIRST_H, "metaWeight": META_WEIGHT,
        "sweepFiles": SWEEP_FILES, "doc": "Docs/LoopAtlas/HISTORY.md",
        "churn": "multiset line difference per file change; blobs the clone lacks count as binary",
    }
    head = git(git_dir, "rev-parse", ref).strip()
    history = {
        "schema": 1, "built": iso(time.time()), "ref": ref, "head": head, "method": method, "summary": summary,
        "kinds": {k: v for k, v in kinds_out.items()}, "people": people_out, "time": time_out,
        "lanes": lanes_out, "areas": areas_out, "shared": shared_out, "loops": loops_out, "prs": pr_out,
        "lenses": lens, "lensBy": lens_by,
        "logins": {k: v for k, v in sorted(people.login.items())},
    }
    # -- facts for the explorer: columnar
    lane_ids = sorted({ln for m in file_meta for ln in m["lanes"]})
    loop_ids = sorted({lp for m in file_meta for lp in m["loops"]})
    area_ids = sorted({a for m in file_meta for a in m["areas"]})
    li = {k: i for i, k in enumerate(lane_ids)}
    lo = {k: i for i, k in enumerate(loop_ids)}
    ai = {k: i for i, k in enumerate(area_ids)}
    # file paths as a dir table + names
    dir_idx, dir_list = {}, []
    fdir, fname = [], []
    for p in file_list:
        d, _, nm = p.rpartition("/")
        if d not in dir_idx:
            dir_idx[d] = len(dir_list)
            dir_list.append(d)
        fdir.append(dir_idx[d])
        fname.append(nm)
    modes_all = ["human", "paired", "agent", "merge"]
    facts = {
        "schema": 1, "persons": persons, "modes": modes_all, "kinds": KIND_KEYS,
        "lanes": lane_ids, "laneNames": [lane_meta.get(k, {}).get("name", k) for k in lane_ids],
        "laneKinds": [lane_meta.get(k, {}).get("kind", "?") for k in lane_ids],
        "loops": loop_ids, "loopNames": [places.loop_names.get(k, k) for k in loop_ids],
        "loopParents": [places.loop_parent.get(k) for k in loop_ids],
        "areas": area_ids,
        "dirs": dir_list,
        "file": {"d": fdir, "n": fname, "k": [m["k"] for m in file_meta], "live": [1 if m["live"] else 0 for m in file_meta],
                 "ln": [[li[x] for x in m["lanes"]] for m in file_meta],
                 "lp": [[lo[x] for x in m["loops"]] for m in file_meta],
                 "ar": [[ai[x] for x in m["areas"]] for m in file_meta]},
        "commit": {"sha": [r["sha"][:10] for r in rows], "t": [r["t"] for r in rows],
                   "who": [pid.get(r["who"], -1) for r in rows], "mode": [modes_all.index(r["mode"]) for r in rows],
                   "pr": [r["pr"] or 0 for r in rows], "h": [round(r.get("h", 0.0), 3) for r in rows],
                   "s": [r["s"] for r in rows], "adds": [r["adds"] for r in rows], "dels": [r["dels"] for r in rows],
                   "sit": [r.get("sit", -1) for r in rows]},
        "touch": {"c": [t[0] for t in touches], "f": [t[1] for t in touches],
                  "a": [t[2] if t[2] is not None else -1 for t in touches],
                  "d": [t[3] if t[3] is not None else -1 for t in touches],
                  "h": [round(t[6], 4) for t in touches], "st": "".join(t[5] for t in touches)},
        "review": {"who": [pid.get(rv["who"], -1) for rv in review_rows], "t": [int(rv["t"]) for rv in review_rows],
                   "pr": [rv["pr"] for rv in review_rows], "h": [round(rv.get("h", 0.0), 3) for rv in review_rows],
                   "st": [(rv["state"] or "?")[0] for rv in review_rows]},
        "prFiles": {str(n): [[fi, round(w, 2)] for fi, w in fs.most_common(400)] for n, fs in pr_files.items()},
        "sessions": sess_out,
    }
    say(f"  assembled ({time.time() - t0:.1f}s)")
    return {"history": history, "facts": facts}


def write(out: dict, dest: Path = OUT, say=print):
    dest.mkdir(parents=True, exist_ok=True)
    h = out["history"]
    if "lenses" in h:
        out = dict(out)
        out["lenses"] = {"lenses": h["lenses"], "lensBy": h["lensBy"], "head": h["head"], "built": h["built"]}
        out["history"] = {k: v for k, v in h.items() if k not in ("lenses", "lensBy")}
    for name in ("history", "facts", "lenses"):
        p = dest / f"{name}.json"
        tmp = p.with_suffix(".tmp")
        tmp.write_text(json.dumps(out[name], separators=(",", ":"), ensure_ascii=False))
        tmp.replace(p)
        say(f"  wrote {p.relative_to(REPO) if p.is_relative_to(REPO) else p} ({p.stat().st_size / 1e6:.1f} MB)")


def load(dest: Path = OUT, lenses: bool = True) -> dict:
    h = json.loads((dest / "history.json").read_text())
    if lenses and (dest / "lenses.json").exists():
        h.update({k: v for k, v in json.loads((dest / "lenses.json").read_text()).items() if k in ("lenses", "lensBy")})
    return h


# -- reports -------------------------------------------------------------------------------------------------
def page(dest: Path, src: Path = OUT):
    """The History explorer, ready to publish: the page plus history.json and facts.json.gz.txt (base64 gzip;
    claude.ai serves no .gz files)."""
    import shutil
    dest.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(ATLAS / "page" / "history.html", dest / "index.html")
    shutil.copyfile(src / "history.json", dest / "history.json")
    raw = (src / "facts.json").read_bytes()
    (dest / "facts.json.gz.txt").write_text(base64.b64encode(gzip.compress(raw, 9)).decode())
    for f in ("index.html", "history.json", "facts.json.gz.txt"):
        print(f"  {dest / f} ({(dest / f).stat().st_size / 1e6:.1f} MB)", file=sys.stderr)


def report(h: dict):
    s = h["summary"]
    print(f"History Atlas, {s['from'][:10]} to {s['to'][:10]} ({h['head'][:10]})")
    print(f"  {s['commits']} commits ({s['byMode']}), {s['prs']} PRs, {s['people']} people, {s['files']} paths "
          f"({s['liveFiles']} live)")
    print(f"  attended {s['attendedHours']} h (commits {s['commitHours']} h + reviews {s['reviewHours']} h) in "
          f"{s['sittings']} sittings; agent {s['agentHours']} h in {s['agentStretches']} stretches of "
          f"{s['agentSessions']} named sessions")
    print(f"  lines +{s['adds']} -{s['dels']}; {s['sweeps']} sweep commits; unattributed: {s['unattributed']}")
    print("\nPeople (attended h / agent h / review h, commits by mode):")
    for p in h["people"][:25]:
        hh = p["hours"]
        print(f"  {p['name']:<22} {hh.get('attended', 0):>8.1f} {hh.get('agent', 0):>8.1f} {hh.get('review', 0):>7.1f}  "
              f"{p['commits']}  {p['first'][:10] if p['first'] else ''}..{p['last'][:10] if p['last'] else ''}")
    print("\nKinds (h):", ", ".join(f"{v['label']} {v['h']}" for v in sorted(h["kinds"].values(), key=lambda v: -v["h"])[:14]))
    print("\nTop lanes (h):")
    for k, v in sorted(h["lanes"].items(), key=lambda kv: -kv[1]["h"])[:20]:
        print(f"  {v.get('name', k):<34} {v['h']:>8.1f}  {v['kind']:<7} {list(v['by'].items())[:3]}")


def person_report(h: dict, name: str):
    p = next((x for x in h["people"] if x["name"].lower() == name.lower()), None)
    if not p:
        sys.exit(f"no person {name!r}; known: {', '.join(x['name'] for x in h['people'][:30])}")
    print(json.dumps({k: v for k, v in p.items() if k not in ("months",)}, indent=1)[:6000])
    print("months:", {m: v for m, v in list(p["months"].items())[-12:]})


def path_report(h: dict, path: str):
    k = ("d:" if not Path(REPO / path).is_file() else "f:") + path.strip("/")
    L = h["lenses"]
    if k not in L["effort"]:
        sys.exit(f"{k}: no history")
    print(f"{k}\n  effort {L['effort'][k]} h (attended {L['attended'][k]}, agent {L['agent'][k]}, review "
          f"{L['review'][k]}), {L['commits'][k]} commits, {L['lines'][k]} lines changed")
    print(f"  first {L['first'][k]}, last {L['last'][k]} by {L['lastwho'][k]}; {L['people'][k]} people, bus factor "
          f"{L['busfactor'].get(k)}")
    print("  by person (h):", h["lensBy"]["effort"].get(k))


def self_test() -> int:
    fails = 0

    def ok(cond, msg):
        nonlocal fails
        if not cond:
            fails += 1
            print("FAIL", msg)

    ok(KIND_KEYS[kind_of("Assets/_Scripts/Controller/Vessel/Foo.cs")] == "code", "game code")
    ok(KIND_KEYS[kind_of("Assets/_Scripts/Tests/Editor/FooTests.cs")] == "tests", "tests")
    ok(KIND_KEYS[kind_of("Assets/_Scripts/Editor/Tool.cs")] == "editor", "editor")
    ok(KIND_KEYS[kind_of("Port/src/X.cs")] == "engine", "engine")
    ok(KIND_KEYS[kind_of("Docs/LoopAtlas/model/x.yaml")] == "atlas", "atlas")
    ok(KIND_KEYS[kind_of("Assets/_Prefabs/A.prefab.meta")] == "prefabs", "meta follows its asset")
    ok(KIND_KEYS[kind_of("Assets/Plugins/x.cs")] == "third", "third party")
    team = {"core": ["A"], "people": [{"name": "A", "names": ["Ann A", "annx"], "emails": ["a@x.io",
            "1+AnnGH@users.noreply.github.com"], "branch_prefixes": ["ann-"]}]}
    pp = People(team, {})
    ok(pp.of("Ann A", "zzz@y") == "A", "name maps")
    ok(pp.of("Claude", "noreply@anthropic.com") is None, "Claude is nobody")
    ok(pp.of_login("AnnGH") == "A", "login from noreply email")
    ok(pp.of_branch("ann-fix") == "A", "branch prefix")
    pp.learn([{"an": "Bob", "ae": "b@x", "cn": "Bob B", "ce": "b@x"}, {"an": "Bob", "ae": "b2@x", "cn": "Bob", "ce": "b2@x"}])
    ok(pp.of("Bob B", "b@x") == pp.of("Bob", "b2@x") == "Bob", "unknown identities merge by name and email")
    # sittings: 3 commits 30 min apart then one 5 h later -> 0.5 + 0.5 + 0.5 + 0.5
    print("self-test:", "ok" if not fails else f"{fails} failed")
    return 1 if fails else 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("--git-dir", default=str(REPO))
    b.add_argument("--ref", default="HEAD")
    b.add_argument("--no-churn", action="store_true")
    b.add_argument("--code-out", default=str(ATLAS / "code-out"))
    b.add_argument("--out", default=str(OUT))
    b.add_argument("--workers", type=int, default=4)
    sub.add_parser("report")
    pr = sub.add_parser("person")
    pr.add_argument("name")
    pa = sub.add_parser("path")
    pa.add_argument("path")
    sub.add_parser("self-test")
    pg = sub.add_parser("page")
    pg.add_argument("dest")
    a = ap.parse_args(argv)
    if a.cmd == "page":
        page(Path(a.dest))
        return 0
    if a.cmd == "build":
        gd = git_dir_of(a.git_dir)
        out = build(gd, a.ref, not a.no_churn, Path(a.code_out), a.workers,
                    say=lambda m: print(m, file=sys.stderr, flush=True))
        write(out, Path(a.out), say=lambda m: print(m, file=sys.stderr))
        report(out["history"])
        return 0
    if a.cmd == "report":
        report(load())
        return 0
    if a.cmd == "person":
        person_report(load(), a.name)
        return 0
    if a.cmd == "path":
        path_report(load(), a.path)
        return 0
    if a.cmd == "self-test":
        return self_test()
    return 1


if __name__ == "__main__":
    sys.exit(main())
