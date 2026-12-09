#!/usr/bin/env python3
"""tool_census.py - every tool in the repo with the signals that say what it is worth, weakest first.

A READER tool: it reads the working tree and git history and writes nothing into the repo. It never deletes,
moves or retires anything. Its ranking is a list of QUESTIONS for a person ("is this still worth keeping?"),
never a verdict: nothing records who opens an editor window or types a console word, so a low score means
"nothing in the repo points at this", not "nobody uses this".

    py Tools/Build/tool_census.py                    # the counts and the 40 weakest tools
    py Tools/Build/tool_census.py --top 100          # more of the list
    py Tools/Build/tool_census.py --kind gate        # one kind (script, gate, generator, one-shot, harness, test,
                                                     #   menu, console, workflow, skill, hook)
    py Tools/Build/tool_census.py --band candidate   # one band (candidate, look, keep, protected)
    py Tools/Build/tool_census.py --match amoebius   # only tools whose name or path contains the text
    py Tools/Build/tool_census.py --tool colour_trace  # everything known about one tool, and who points at it
    py Tools/Build/tool_census.py --json out.json    # every record (the cleanup board reads this)
    py Tools/Build/tool_census.py --md out.md        # the candidates and the look list as a table
    py Tools/Build/tool_census.py --probe            # also run each script's own --self-test (slow, opt-in); a script
                                                     #   that can write files is skipped unless --probe-writers, and that
                                                     #   one only when nothing else has the checkout open
    py Tools/Build/tool_census.py --ci               # also read each workflow's last runs with gh (opt-in)
    py Tools/Build/tool_census.py --who 30           # also name the PR author who added each of the 30 weakest
    py Tools/Build/tool_census.py --self-test

What counts as a tool
  script     a file directly under Tools/<area>/ or Port/tools/ (.py .sh .cjs .js .ps1 .bat); by its name it is
             shown as a gate (check_*), a generator (author_*, gen_*, bake_*, render_*), a one-shot (fix_*,
             migrate_*, convert_*, rename_*) or a test (test_*)
  harness    a FOLDER under those roots that holds code: one tool, however many files
  menu       a [MenuItem("FrogletTools/...")] in Assets (validate twins are skipped)
  console    a word registered with DiagnosticsHUD.RegisterCommand
  workflow   a file in .github/workflows
  skill      a folder in .claude/skills with a SKILL.md
  hook       a file in .claude/hooks

The signals (each is evidence, none is proof)
  wired      who points at it, by the file that names it: ci (.github, the /ship gate list), hooks (.claude/hooks, .claude/settings),
             rules (CLAUDE.md, Docs/claude), skills (.claude/skills), code (another script imports or runs it),
             docs (any other .md). A tool's own files never count. A workflow that starts by itself (push, pull
             request, schedule) counts as wired.
  fresh      days since a commit last touched it
  kept       how many commits touched it: a tool changed many times is one somebody came back to
  checks     it carries its own --self-test or --check
  flags      orphan (nothing points at it), single commit, one-shot name, manual only, twin (another tool with
             the same name), self-test failed, ci red, never ran

Score = wired (0-50) + fresh (0-25) + kept (0-15) + checks (0-10). Bands: protected (CLAUDE.md names it; never
proposed), keep (45 and up), look (20-44), candidate (under 20). A failed probe or a red workflow drops a tool
one band, never below candidate, and never out of protected: a broken protected tool is a repair, not a removal.

Exit 0; 1 when --self-test fails; 2 on a setup error.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

SCRIPT_EXT = (".py", ".sh", ".cjs", ".js", ".ps1", ".bat")
CODE_EXT = SCRIPT_EXT + (".cs",)
READ_EXT = SCRIPT_EXT + (".md", ".yml", ".yaml")
MAX_READ = 2_000_000
# A name this common says nothing when it shows up in a doc, so such a tool is looked up by its full path.
GENERIC = {"run", "build", "main", "test", "tests", "setup", "common", "utils", "util", "lib", "config", "verify",
           "check", "report", "sync", "install", "tools", "scripts", "data", "docs", "src"}

# Each pattern starts with a literal so the scan jumps from hit to hit; the name before it is read backwards.
EXT_AT = re.compile(r"\.(?:py|sh|cjs|js|ps1|bat|yml|yaml)\b")
NOT_NAME = re.compile(r"[^A-Za-z0-9_\-]")
PATHSEG = re.compile(r"(?:Tools/[A-Za-z]+|Port/tools)/([A-Za-z0-9_\-]+)")
SKILLTOK = re.compile(r"/(?<![\w./\-]/)([a-z][a-z0-9\-]*[a-z0-9])(?![\w/\-]|\.\w)")
IMPORT = re.compile(r"^\s*(?:from|import)\s+([A-Za-z_][\w.]*)", re.M)
BARE = re.compile(r"[A-Za-z_][A-Za-z0-9_]{5,}")
MENU = re.compile(r'MenuItem\(\s*"(FrogletTools/[^"]+)"\s*(,\s*true)?')
FROGLET_TOOL = re.compile(r"FrogletTool\((.*?)\)\s*\]")
SKILL_FAMILY = re.compile(r"/(?<![\w./\-]/)([a-z][a-z0-9\-]*-)<")  # "/handoff-to-<person>" names the whole family
STRING = re.compile(r'"((?:[^"\\]|\\.)*)"')
REGISTER = re.compile(r'RegisterCommand\(\s*("([^"]+)"|[A-Za-z_]\w*)')
CONST = re.compile(r'const\s+string\s+(\w+)\s*=\s*"([^"]+)"')
# Any way a script can change a file. A self-test of such a script is never run by a plain --probe.
WRITES = re.compile(r"""write_text|write_bytes|write_quiet|\.write\(|open\([^)\n]*["'][wax]b?\+?["']|shutil\.|os\.(?:remove|rename|replace|unlink|makedirs)|\.unlink\(|\.mkdir\(""")
DOCSTRING = re.compile(r'^(?:\s*#[^\n]*\n|\s*\n|\s*from __future__[^\n]*\n)*\s*[rRuU]?("""|\'\'\')(.*?)\1', re.S)

SHIP_GATES = ("Tools/Build/ship_gates.py", ".claude/skills/ship/gates.sh")
BANDS = ("candidate", "look", "keep", "protected")
BUCKETS = ("ci", "hooks", "rules", "skills", "code", "docs")


def bucket_of(path: str) -> str:
    """Which kind of file is doing the pointing."""
    if path.startswith(".github/") or path in SHIP_GATES:
        return "ci"  # what /ship runs before every push is as wired as a workflow
    if path.startswith(".claude/hooks/") or path.startswith(".claude/settings"):
        return "hooks"
    if path == "CLAUDE.md" or path.startswith("Docs/claude/"):
        return "rules"
    if path.startswith(".claude/"):
        return "skills"
    if path.endswith(".md"):
        return "docs"
    return "code"


def script_unit(path: str):
    """(unit path, is a folder) for a path under a script root, else None."""
    if path.startswith("Port/tools/"):
        base, rest = "Port/tools/", path[len("Port/tools/"):]
    elif path.startswith("Tools/"):
        parts = path.split("/")
        if len(parts) == 2:
            return path, False
        base, rest = "Tools/" + parts[1] + "/", "/".join(parts[2:])
    else:
        return None
    head, sep, _ = rest.partition("/")
    if not head or head.startswith(("__", ".")):
        return None
    return base + head, bool(sep)


def script_kind(name: str, folder: bool) -> str:
    stem = name.rsplit(".", 1)[0].lower() if not folder else name.lower()
    if folder:
        return "harness"
    if stem.startswith(("check_", "lint_")) or stem.endswith(("_gate", "_check")):
        return "gate"
    if stem.startswith(("fix_", "migrate_", "convert_", "rename_", "retire_", "port_")):
        return "one-shot"
    if stem.startswith(("author_", "gen_", "generate_", "bake_", "render_")):
        return "generator"
    if stem.startswith("test_") or stem.endswith("_test"):
        return "test"
    return "script"


def first_words(text: str, name: str) -> str:
    """The tool's own one-line account of itself: its docstring's first line, or its first comment."""
    line = ""
    m = DOCSTRING.match(text)
    if m:
        line = next((l.strip() for l in m.group(2).splitlines() if l.strip()), "")
    else:
        for l in text.splitlines()[:12]:
            s = l.strip()
            if s.startswith("#!") or not s:
                continue
            if s.startswith(("#", "//", "REM ", "::")):
                line = s.lstrip("#/: ").removeprefix("REM ").strip()
            break
    stem = name.rsplit(".", 1)[0]
    for lead in (name, stem):
        if line.lower().startswith(lead.lower()):
            line = line[len(lead):].lstrip(" -:,.")
            break
    return line[:200]


def frontmatter(text: str, key: str) -> str:
    m = re.search(r"^%s:\s*(.+)$" % re.escape(key), text[:4000], re.M)
    return m.group(1).strip().strip("\"'")[:200] if m else ""


def attribute_block(text: str, at: int) -> str:
    """The run of [Attribute] lines around position `at`: the attributes that sit on the same method."""
    lines = text.splitlines()
    row = len(text[:at].splitlines()) - 1 if at else 0
    row = max(0, min(row, len(lines) - 1))
    lo = hi = row
    while lo > 0 and lines[lo - 1].lstrip().startswith("["):
        lo -= 1
    while hi + 1 < len(lines) and lines[hi + 1].lstrip().startswith("["):
        hi += 1
    return " ".join(lines[lo:hi + 1])


# ----------------------------------------------------------------------------------------------- discovery

def discover(paths, texts):
    """Every tool the tree holds. `paths` is every file; `texts` holds the text of the ones that were read."""
    tools = {}

    def add(tid, **kw):
        t = dict(id=tid, files=set(), keys=set(), phrases=set(), path_phrases=set(), what="", flags=[], auto=None)
        t.update(kw)
        tools[tid] = t
        return t

    # scripts and harness folders
    folders = {}
    for p in paths:
        unit = script_unit(p)
        if not unit:
            continue
        upath, is_folder = unit
        if is_folder:
            folders.setdefault(upath, []).append(p)
        elif p.endswith(SCRIPT_EXT):
            name = p.rsplit("/", 1)[1]
            stem = name.rsplit(".", 1)[0]
            if stem.startswith("__"):
                continue
            t = add("script:" + p, kind=script_kind(name, False), name=name, where=p, files={p},
                    what=first_words(texts.get(p, ""), name))
            if stem.lower() in GENERIC or len(stem) < 4:
                t["path_phrases"].add(p.lower())
            else:
                t["keys"].add(name)
            src = texts.get(p, "")
            t["selftest"] = "--self-test" in src
            # A generator writes by definition, often through a shared library its own text never shows.
            t["writes"] = t["kind"] in ("generator", "one-shot") or bool(WRITES.search(src))
            t["check"] = '"--check"' in src or "'--check'" in src
    for upath, members in folders.items():
        if not any(m.endswith(CODE_EXT) for m in members):
            continue
        name = upath.rsplit("/", 1)[1]
        lead = next((m for n in ("README.md", "run.sh", "run.py") for m in members if m == upath + "/" + n), None)
        t = add("script:" + upath + "/", kind="harness", name=name + "/", where=upath + "/", files=set(members),
                what=first_words(texts.get(lead, ""), name) if lead and not lead.endswith(".md") else "")
        if name.lower() in GENERIC or len(name) < 5:
            t["path_phrases"].add(upath.lower())
        else:
            t["keys"].add(name + "/")
        joined = "".join(texts.get(m, "") for m in members)
        t["selftest"] = "--self-test" in joined
        t["check"] = '"--check"' in joined or "'--check'" in joined

    for p in paths:
        text = texts.get(p, "")
        if p.startswith("Assets/") and p.endswith(".cs") and text:
            stem = p.rsplit("/", 1)[1][:-3]
            for m in MENU.finditer(text):
                if m.group(2):
                    continue  # the validate twin of a menu item is not a tool
                menu = m.group(1)
                tid = "menu:" + menu
                if tid in tools:
                    continue
                near = FROGLET_TOOL.search(attribute_block(text, m.start()))
                said = STRING.findall(near.group(1)) if near else []
                leaf = menu.rsplit("/", 1)[1]
                t = add(tid, kind="menu", name=menu.replace("/", " > "), where=p, files={p},
                        what=(said[-1] if len(said) > 1 else "")[:200])
                if len(stem) >= 6:
                    t["keys"].add(stem)
                if len(leaf) >= 12 or leaf.count(" ") >= 2:
                    t["phrases"].add(leaf.lower())
            consts = dict(CONST.findall(text))
            for m in REGISTER.finditer(text):
                word = m.group(2) or consts.get(m.group(1))
                if not word or "console:" + word in tools:
                    continue
                t = add("console:" + word, kind="console", name=word, where=p, files={p})
                t["phrases"].update({"`%s`" % word, "`%s " % word})
        elif p.startswith(".github/workflows/") and p.endswith((".yml", ".yaml")):
            name = p.rsplit("/", 1)[1]
            title = frontmatter(text, "name")
            t = add("workflow:" + name, kind="workflow", name=name, where=p, files={p}, what=title)
            t["keys"].add(name)
            if len(title) >= 8:
                t["phrases"].add(title.lower())
            t["auto"] = bool(re.search(r"^\s*(schedule|push|pull_request|pull_request_target|workflow_run)\s*:", text, re.M)
                             or re.search(r"^on:\s*\[?[^\n]*\b(push|pull_request|schedule)\b", text, re.M))
        elif p.startswith(".claude/skills/") and p.endswith("/SKILL.md") and p.count("/") == 3:
            name = p.split("/")[2]
            folder = ".claude/skills/" + name + "/"
            t = add("skill:" + name, kind="skill", name="/" + name, where=folder,
                    files={q for q in paths if q.startswith(folder)}, what=frontmatter(text, "description"))
            t["keys"].add("/" + name)
        elif p.startswith(".claude/hooks/") and p.count("/") == 2 and p.endswith(SCRIPT_EXT):
            name = p.rsplit("/", 1)[1]
            t = add("hook:" + name, kind="hook", name=name, where=p, files={p}, what=first_words(text, name))
            t["keys"].add(name)
    return tools


def owner_index(tools):
    """A function: path -> the ids of the tools that own it (a file, or any file inside a tool's folder)."""
    by_file, by_folder = {}, {}
    for t in tools.values():
        if t["where"].endswith("/"):
            by_folder[t["where"]] = t["id"]
        for f in t["files"]:
            by_file.setdefault(f, []).append(t["id"])

    def owners(path):
        ids = list(by_file.get(path, ()))
        cut = path.rfind("/")
        while cut > 0 and not ids:
            fid = by_folder.get(path[:cut + 1])
            if fid:
                ids.append(fid)
            cut = path.rfind("/", 0, cut)
        return ids
    return owners


# ----------------------------------------------------------------------------------------------- references

def name_tokens(text: str) -> set:
    """Every "name.ext" (a script or workflow file) and every "name/" (a folder) the text writes."""
    out = set()
    for m in EXT_AT.finditer(text):
        at = m.start()
        stem = NOT_NAME.split(text[max(0, at - 80):at])[-1]
        if stem:
            out.add(stem + m.group(0))
    at = text.find("/")
    while at != -1:
        stem = NOT_NAME.split(text[max(0, at - 80):at])[-1]
        if stem:
            out.add(stem + "/")
        at = text.find("/", at + 1)
    return out


def find_references(tools, texts):
    """Fill each tool's refs: bucket -> the files that name it (its own files left out)."""
    by_key, doc_phrases, path_phrases = {}, {}, {}
    for t in tools.values():
        t["refs"] = {}
        for k in t["keys"]:
            by_key.setdefault(k, []).append(t)
        for ph in t["phrases"]:
            doc_phrases.setdefault(ph, []).append(t)
        for ph in t["path_phrases"]:
            path_phrases.setdefault(ph, []).append(t)
    bare_keys = {k: re.compile(r"(?<![A-Za-z0-9_])%s(?![A-Za-z0-9_])" % re.escape(k))
                 for k in by_key if BARE.fullmatch(k)}
    keys = set(by_key)
    skill_keys = [k for k in keys if k.startswith("/")]

    def hit(t, path, bucket):
        if path not in t["files"]:
            t["refs"].setdefault(bucket, set()).add(path)

    for path, text in texts.items():
        if not text:
            continue
        bucket = bucket_of(path)
        toks = name_tokens(text)
        toks.update(s + "/" for s in PATHSEG.findall(text))
        toks.update("/" + s for s in SKILLTOK.findall(text))
        for family in set(SKILL_FAMILY.findall(text)):
            toks.update(k for k in skill_keys if k.startswith("/" + family))
        if path.endswith(".py"):
            for name in IMPORT.findall(text):
                root = name.split(".")[0]
                toks.add(root + ".py")
                toks.add(root + "/")
        if bucket != "code":
            toks.update(k for k, whole in bare_keys.items() if k in text and whole.search(text))
        for k in toks & keys:
            for t in by_key[k]:
                hit(t, path, bucket)
        if not (doc_phrases or path_phrases):
            continue
        low = text.lower()
        for ph, owners in path_phrases.items():
            if ph in low:
                for t in owners:
                    hit(t, path, bucket)
        if bucket != "code":
            for ph, owners in doc_phrases.items():
                if ph in low:
                    for t in owners:
                        hit(t, path, bucket)
    for t in tools.values():
        t["refs"] = {b: sorted(v) for b, v in t["refs"].items()}


def find_twins(tools):
    """Two tools of the same kind family whose names are the same once a version tail is dropped."""
    seen = {}
    for t in tools.values():
        if t["kind"] in ("menu", "console", "skill", "workflow", "hook"):
            continue
        stem = re.sub(r"(_v?\d+|_old|_new|_copy|\d+)$", "", t["name"].rstrip("/").rsplit(".", 1)[0].lower())
        seen.setdefault(stem, []).append(t)
    for group in seen.values():
        if len(group) > 1:
            for t in group:
                t["twins"] = sorted(o["where"] for o in group if o is not t)


# ----------------------------------------------------------------------------------------------- scoring

def score(tools, history, now):
    """history: tool id -> dict(first=ts, last=ts, commits=n, sha=first commit)."""
    for t in tools.values():
        h = history.get(t["id"]) or {}
        t["commits"] = h.get("commits", 0)
        t["first_sha"] = h.get("sha", "")
        t["age_days"] = int((now - h["first"]) / 86400) if h.get("first") else 0
        t["idle_days"] = int((now - h["last"]) / 86400) if h.get("last") else 0
        r = t["refs"]
        wired = (20 * bool(r.get("ci")) + 20 * bool(r.get("hooks")) + 15 * bool(r.get("rules"))
                 + 10 * bool(r.get("skills")) + 8 * bool(r.get("code")) + min(6, 2 * len(r.get("docs", ()))))
        if t["auto"]:
            wired += 20
        wired = min(50, wired)
        idle = t["idle_days"]
        fresh = 25 if idle <= 14 else 18 if idle <= 30 else 12 if idle <= 60 else 6 if idle <= 120 else 0
        kept = min(15, 3 * max(0, t["commits"] - 1))
        checks = 10 if (t.get("selftest") or t.get("check")) else 0
        t["parts"] = dict(wired=wired, fresh=fresh, kept=kept, checks=checks)
        t["score"] = wired + fresh + kept + checks

        flags = []
        if not any(r.values()) and not t["auto"]:
            flags.append("orphan")
        if t["commits"] == 1:
            flags.append("single commit")
        if t["commits"] == 0:
            flags.append("not committed")
        if t["kind"] == "one-shot":
            flags.append("one-shot name")
        if t["kind"] == "workflow" and t["auto"] is False:
            flags.append("manual only")
        if t.get("twins"):
            flags.append("twin")
        probe = t.get("probe") or {}
        if any(v in ("fail", "timeout") for v in probe.values()):
            flags.append("self-test " + next(v for v in probe.values() if v in ("fail", "timeout")))
        ci = t.get("ci") or {}
        if ci.get("state") in ("red", "never ran"):
            flags.append("ci " + ci["state"] if ci["state"] == "red" else "never ran")
        t["flags"] = flags

        t["protected"] = "CLAUDE.md" in r.get("rules", ())
        level = 2 if t["score"] >= 45 else 1 if t["score"] >= 20 else 0
        if any(f.startswith(("self-test", "ci red", "never ran")) for f in flags):
            level = max(0, level - 1)
        t["band"] = "protected" if t["protected"] else BANDS[level]


def ranked(tools):
    order = {b: i for i, b in enumerate(BANDS)}
    return sorted(tools.values(), key=lambda t: (order[t["band"]], t["score"], -t["idle_days"], t["id"]))


# ----------------------------------------------------------------------------------------------- the repo

def git(*args):
    p = subprocess.run(["git", "-c", "core.quotepath=off", *args], cwd=ROOT, capture_output=True)
    if p.returncode != 0:
        raise SystemExit("git %s failed: %s" % (args[0], p.stderr.decode("utf-8", "replace").strip()[:300]))
    return p.stdout.decode("utf-8", "replace")


def load_tree():
    roots = ["Tools", "Port/tools", ".github/workflows", ".claude", "CLAUDE.md", "Docs", "Port/*.md", "*.md"]
    paths = [p for p in git("ls-files", "-z", "-c", "-o", "--exclude-standard", "--", *roots).split("\0") if p]
    cs = set()
    for pattern in (r'MenuItem\("FrogletTools/|RegisterCommand\(',
                    r'(^|[^A-Za-z])Tools/[A-Za-z]+/[A-Za-z0-9_]+\.(py|sh)'):
        p = subprocess.run(["git", "-c", "core.quotepath=off", "grep", "-l", "-z", "-E", pattern, "--", "Assets/*.cs"],
                           cwd=ROOT, capture_output=True)
        cs.update(x for x in p.stdout.decode("utf-8", "replace").split("\0") if x)
    paths = sorted(set(paths) | cs)
    texts = {}
    for p in paths:
        readable = p.endswith(READ_EXT) or p in cs or (p.startswith(".claude/") and p.endswith(".json"))
        if p.startswith("Docs/") and not p.endswith(".md"):
            readable = False  # a page's script under Docs is content, not a tool and not a caller
        full = os.path.join(ROOT, p)
        if not readable or not os.path.isfile(full) or os.path.getsize(full) > MAX_READ:
            continue
        with open(full, encoding="utf-8", errors="replace") as f:
            texts[p] = f.read()
    return paths, texts, sorted(cs)


HISTORY_ROOTS = ("Tools/", "Port/tools/", ".github/workflows/", ".claude/", "Assets/")


def load_history(tools):
    owners = owner_index(tools)
    history = {}
    # One pass over the whole history: a path list of a few hundred C# files is ten times slower than no list.
    sha, ts, seen = "", 0, set()
    for line in git("log", "--no-renames", "--format=%x01%H%x02%ct", "--name-only").splitlines():
        if line.startswith("\x01"):
            sha, ts = line[1:].split("\x02")
            ts, seen = int(ts), set()
        elif line and line.startswith(HISTORY_ROOTS):
            for tid in owners(line):
                if tid in seen:
                    continue
                seen.add(tid)
                h = history.setdefault(tid, dict(first=ts, last=ts, commits=0, sha=sha))
                h["commits"] += 1
                if ts <= h["first"]:
                    h["first"], h["sha"] = ts, sha
                h["last"] = max(h["last"], ts)
    return history


def run_probes(tools, jobs, writers=False):
    """Run each script's own --self-test. Only scripts that declare one; nothing else is ever executed.

    A script that can write files is skipped unless `writers` is set. The generators' self-tests break a real
    asset on disk and restore it (author_jewel_wasp_assets.py, author_swordfish_assets.py and
    author_tigermoth_assets.py rewrote eight assets that way on 2026-12-01, while a Unity run shared the
    checkout), so a probe of those is safe only when nothing else has the checkout open.
    """
    todo = []
    for t in tools:
        if not (t.get("selftest") and t["where"].endswith(".py")):
            continue
        if t.get("writes") and not writers:
            t["probe"] = {"self-test": "skipped: it can write files"}
        else:
            todo.append(t)

    def one(t):
        try:
            p = subprocess.run([sys.executable, os.path.join(ROOT, t["where"]), "--self-test"], cwd=ROOT,
                               capture_output=True, timeout=180)
            t["probe"] = {"self-test": "pass" if p.returncode == 0 else "fail"}
        except subprocess.TimeoutExpired:
            t["probe"] = {"self-test": "timeout"}
    with ThreadPoolExecutor(max_workers=max(1, jobs)) as pool:
        list(pool.map(one, todo))
    return len(todo)


def gh(*args):
    try:
        p = subprocess.run(["gh", *args], cwd=ROOT, capture_output=True, timeout=60)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return p.stdout.decode("utf-8", "replace") if p.returncode == 0 else None


def read_ci(tools):
    for t in tools:
        if t["kind"] != "workflow":
            continue
        out = gh("run", "list", "--workflow", t["name"], "--limit", "15", "--json", "conclusion,createdAt")
        if out is None:
            continue
        runs = [r for r in json.loads(out or "[]") if r.get("conclusion") not in ("", "skipped", "cancelled", None)]
        good = sum(r["conclusion"] == "success" for r in runs)
        state = "never ran" if not runs else "red" if good == 0 and len(runs) >= 3 else "ok"
        t["ci"] = dict(state=state, runs=len(runs), passed=good, last=runs[0]["createdAt"][:10] if runs else "")


def read_creators(tools):
    url = git("remote", "get-url", "origin").strip()
    m = re.search(r"github\.com[:/](.+?)(?:\.git)?$", url)
    if not m:
        return
    for t in tools:
        if not t["first_sha"]:
            continue
        out = gh("api", "repos/%s/commits/%s/pulls" % (m.group(1), t["first_sha"]),
                 "--jq", '.[0] | "#\\(.number) \\(.user.login)"')
        t["added_by"] = (out or "").strip() or "no PR found"


# ----------------------------------------------------------------------------------------------- output

def refs_text(t):
    parts = []
    for b in BUCKETS:
        n = len(t["refs"].get(b, ()))
        if n:
            parts.append(b if n == 1 else "%s:%d" % (b, n))
    if t["auto"]:
        parts.insert(0, "auto")
    return " ".join(parts) or "-"


def public(t):
    keep = ("id", "kind", "name", "where", "what", "band", "score", "parts", "flags", "protected", "refs",
            "commits", "age_days", "idle_days", "first_sha", "twins", "probe", "ci", "added_by", "selftest", "check")
    return {k: t[k] for k in keep if k in t and t[k] not in (None, "")}


def print_table(rows):
    print("%-5s %-10s %-9s %-46s %5s %4s  %-30s %s" % ("score", "band", "kind", "tool", "idle", "cmts", "pointed at by", "flags"))
    for t in rows:
        name = t["name"] if len(t["name"]) <= 46 else t["name"][:43] + "..."
        extra = ", ".join(t["flags"]) + ("  [" + t["added_by"] + "]" if t.get("added_by") else "")
        print("%-5d %-10s %-9s %-46s %4dd %4d  %-30s %s" % (t["score"], t["band"], t["kind"], name, t["idle_days"],
                                                            t["commits"], refs_text(t)[:30], extra))


def print_one(t):
    print("%s  (%s)\n  where   %s\n  what    %s" % (t["name"], t["kind"], t["where"], t["what"] or "-"))
    print("  band    %s, score %d  %s" % (t["band"], t["score"], t["parts"]))
    print("  history %d commits, added %d days ago, last touched %d days ago" % (t["commits"], t["age_days"], t["idle_days"]))
    print("  flags   %s" % (", ".join(t["flags"]) or "-"))
    for k in ("twins", "probe", "ci", "added_by"):
        if t.get(k):
            print("  %-7s %s" % (k, t[k]))
    for b in BUCKETS:
        files = t["refs"].get(b, ())
        if files:
            print("  %s (%d)" % (b, len(files)))
            for f in files[:12]:
                print("      " + f)
            if len(files) > 12:
                print("      ... and %d more" % (len(files) - 12))


def write_md(path, rows, counts):
    out = ["# Tool census, %s" % time.strftime("%Y-%m-%d"), "",
           "A list of questions, not verdicts: a low score means nothing in the repo points at the tool.", "",
           "Bands: " + ", ".join("%s %d" % (b, counts.get(b, 0)) for b in BANDS), ""]
    for band in ("candidate", "look"):
        out += ["## %s" % band.capitalize(), "", "| score | kind | tool | idle | commits | pointed at by | flags | what |",
                "|---|---|---|---|---|---|---|---|"]
        for t in rows:
            if t["band"] == band:
                out.append("| %d | %s | `%s` | %dd | %d | %s | %s | %s |" % (
                    t["score"], t["kind"], t["where"] if t["kind"] not in ("menu", "console") else t["name"],
                    t["idle_days"], t["commits"], refs_text(t), ", ".join(t["flags"]), t["what"].replace("|", "/")))
        out.append("")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(out))


# ----------------------------------------------------------------------------------------------- self-test

def self_test() -> int:
    day = 86400
    now = 1_000 * day
    texts = {
        "CLAUDE.md": "Run `python3 Tools/Build/keep_gate.py --check`. Skill: /alpha. Type `zap` in the HUD. "
                     "Hand off with `/handoff-to-<person>`.",
        ".claude/skills/handoff-to-ann/SKILL.md": "---\nname: handoff-to-ann\ndescription: Hand a lane to Ann.\n---\n",
        ".github/workflows/ci.yml": "name: Trunk guard\non:\n  push:\njobs:\n  a:\n    run: python3 Tools/Build/check_wired.py\n",
        ".github/workflows/manual.yml": "name: Manual thing\non:\n  workflow_dispatch:\n",
        "Tools/Build/check_wired.py": '"""check_wired.py - fails when a wire is loose."""\nimport sys\nARGS = ["--self-test", "--check"]\n',
        "Tools/Build/keep_gate.py": '#!/usr/bin/env python3\n"""Keeps the gate."""\n',
        "Tools/Build/orphan.py": '"""orphan.py - names only itself: Tools/Build/orphan.py."""\n',
        "Tools/Build/lib_used.py": "# a shared library\n",
        "Tools/Build/uses_lib.py": "import lib_used\n",
        "Tools/Build/fix_once.py": "",
        "Tools/Build/run.py": "",
        "Tools/Build/foo_harness/run.sh": "#!/bin/bash\n# Flies the foo.\n",
        "Tools/Build/notes_only/README.md": "no code here",
        ".claude/skills/alpha/SKILL.md": "---\nname: alpha\ndescription: Alpha skill.\n---\nRun bash Tools/Build/foo_harness/run.sh and Tools/Build/run.py\n",
        ".claude/skills/alpha/references/MORE.md": "See /alpha again.",
        ".claude/skills/beta/SKILL.md": "---\nname: beta\ndescription: Beta skill.\n---\n",
        ".claude/hooks/nudge.py": "",
        ".claude/hooks/lonely.py": "",
        ".claude/settings.json": '{"hooks": "python .claude/hooks/nudge.py"}',
        "Assets/_Scripts/Editor/MyWindow.cs": '[MenuItem("FrogletTools/Build/My Window Tool")]\n[FrogletTool("Build", 4, "Shows my window.")]\n'
                                              'static void Open() {}\n[MenuItem("FrogletTools/Build/My Window Tool", true)]\n'
                                              'static bool Can() => true;\n[MenuItem("FrogletTools/Build/Quiet")]\nstatic void Quiet() {}\n',
        "Assets/_Scripts/X/Cmd.cs": 'const string CommandName = "zap"; DiagnosticsHUD.RegisterCommand(CommandName, H); '
                                    'DiagnosticsHUD.RegisterCommand("pow", H);',
        "Docs/a.md": "Open FrogletTools > Build > My Window Tool. The shared lib is lib_used.py.",
    }
    paths = sorted(list(texts) + ["Tools/Build/foo_harness/Prog.cs"])
    tools = discover(paths, texts)
    find_references(tools, texts)
    find_twins(tools)
    old = dict(first=now - 200 * day, last=now - 200 * day, commits=1, sha="a")
    history = {tid: dict(old) for tid in tools}
    history["script:Tools/Build/check_wired.py"] = dict(first=now - 90 * day, last=now - 3 * day, commits=7, sha="b")
    owners = owner_index(tools)
    score(tools, history, now)
    order = [t["id"] for t in ranked(tools)]
    g = tools.get
    checks = [
        ("a folder with code is one tool", "script:Tools/Build/foo_harness/" in tools and g("script:Tools/Build/foo_harness/")["kind"] == "harness"),
        ("a folder with no code is not a tool", not any("notes_only" in k for k in tools)),
        ("a file inside a folder belongs to the folder", owners("Tools/Build/foo_harness/Prog.cs") == ["script:Tools/Build/foo_harness/"]),
        ("a tool naming itself is still an orphan", "orphan" in g("script:Tools/Build/orphan.py")["flags"] and g("script:Tools/Build/orphan.py")["band"] == "candidate"),
        ("a workflow that runs a script wires it", g("script:Tools/Build/check_wired.py")["refs"].get("ci") == [".github/workflows/ci.yml"]),
        ("a wired, kept, self-checking gate is kept", g("script:Tools/Build/check_wired.py")["band"] == "keep"),
        ("CLAUDE.md protects what it names", g("script:Tools/Build/keep_gate.py")["band"] == "protected"),
        ("an import is a reference", g("script:Tools/Build/lib_used.py")["refs"].get("code") == ["Tools/Build/uses_lib.py"]),
        ("a generic name is matched by its path", g("script:Tools/Build/run.py")["refs"].get("skills") == [".claude/skills/alpha/SKILL.md"]),
        ("the harness is found through its path", ".claude/skills/alpha/SKILL.md" in g("script:Tools/Build/foo_harness/")["refs"].get("skills", [])),
        ("a skill's own files do not count", "skills" not in g("skill:alpha")["refs"] and g("skill:alpha")["protected"]),
        ("an unnamed skill is an orphan", "orphan" in g("skill:beta")["flags"]),
        ("settings wires a hook", bool(g("hook:nudge.py")["refs"].get("hooks")) and "orphan" in g("hook:lonely.py")["flags"]),
        ("the validate twin is skipped", sum(k.startswith("menu:") for k in tools) == 2),
        ("a skill family is named by its pattern", g("skill:handoff-to-ann")["refs"].get("rules") == ["CLAUDE.md"]),
        ("a menu reads its own description and its doc", g("menu:FrogletTools/Build/My Window Tool")["what"] == "Shows my window." and g("menu:FrogletTools/Build/Quiet")["what"] == "" and g("menu:FrogletTools/Build/My Window Tool")["refs"].get("docs") == ["Docs/a.md"]),
        ("console words resolve a constant", "console:zap" in tools and "console:pow" in tools and g("console:zap")["protected"]),
        ("a push workflow is wired, a manual one is flagged", g("workflow:ci.yml")["auto"] and "manual only" in g("workflow:manual.yml")["flags"]),
        ("a one-shot name is flagged", "one-shot name" in g("script:Tools/Build/fix_once.py")["flags"]),
        ("the orphan ranks before the wired gate", order.index("script:Tools/Build/orphan.py") < order.index("script:Tools/Build/check_wired.py")),
        ("the first words drop the file name", g("script:Tools/Build/check_wired.py")["what"] == "fails when a wire is loose."),
    ]
    probe = g("script:Tools/Build/check_wired.py")
    probe["probe"] = {"self-test": "fail"}
    score(tools, history, now)
    checks.append(("a failed self-test drops a band", probe["band"] == "look" and "self-test fail" in probe["flags"]))
    writer = dict(where="x.py", selftest=True, writes=bool(WRITES.search('open(path, "w").write(text)')))
    reader = dict(where="y.py", selftest=False, writes=bool(WRITES.search("print(open(path).read())")))
    ran = run_probes([writer, reader], 1)
    checks.append(("a probe never runs a script that can write files",
                   ran == 0 and writer["writes"] and not reader["writes"] and writer["probe"]["self-test"].startswith("skipped")))
    bad = [name for name, ok in checks if not ok]
    for name, ok in checks:
        print(("ok    " if ok else "FAIL  ") + name)
    print("self-test: %d of %d passed" % (len(checks) - len(bad), len(checks)))
    return 1 if bad else 0


# ----------------------------------------------------------------------------------------------- main

def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Every tool in the repo, weakest first. Reads only.")
    ap.add_argument("--top", type=int, default=40, help="how many rows to print (default 40)")
    ap.add_argument("--all", action="store_true", help="print every row")
    ap.add_argument("--kind", help="only this kind")
    ap.add_argument("--band", choices=BANDS, help="only this band")
    ap.add_argument("--match", help="only tools whose name or path contains this text")
    ap.add_argument("--tool", help="everything about one tool")
    ap.add_argument("--json", metavar="PATH", help="write every record ('-' for stdout)")
    ap.add_argument("--md", metavar="PATH", help="write the candidates and the look list as markdown")
    ap.add_argument("--probe", action="store_true",
                    help="run each selected script's own --self-test, skipping scripts that can write files")
    ap.add_argument("--probe-writers", action="store_true",
                    help="with --probe: also run the self-tests of scripts that can write files. Some break and "
                         "restore real assets, so use it only when nothing else (Unity, another session) has the checkout open")
    ap.add_argument("--jobs", type=int, default=2, help="how many self-tests at once (default 2)")
    ap.add_argument("--ci", action="store_true", help="read each workflow's last runs with gh")
    ap.add_argument("--who", type=int, default=0, metavar="N", help="name the PR author who added the N weakest")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if a.self_test:
        return self_test()

    t0 = time.time()
    paths, texts, cs_files = load_tree()
    tools = discover(paths, texts)
    if not tools:
        print("no tools found under %s" % ROOT, file=sys.stderr)
        return 2
    find_references(tools, texts)
    find_twins(tools)
    history = load_history(tools)

    def selected(rows):
        if a.kind:
            rows = [t for t in rows if t["kind"] == a.kind]
        if a.match:
            rows = [t for t in rows if a.match.lower() in (t["name"] + " " + t["where"]).lower()]
        return rows

    probed = run_probes(selected(list(tools.values())), a.jobs, a.probe_writers) if a.probe else 0
    if a.ci:
        read_ci(selected(list(tools.values())))
    score(tools, history, time.time())
    rows = ranked(tools)
    if a.who:
        read_creators(selected(rows)[:a.who])

    if a.tool:
        want = a.tool.lower()
        found = [t for t in rows if want in (t["name"] + " " + t["where"]).lower()]
        exact = [t for t in found if t["name"].rstrip("/").rsplit(".", 1)[0].lower().lstrip("/") == want.lstrip("/")]
        for t in (exact or found)[:5]:
            print_one(t)
            print()
        if not found:
            print("no tool matches %r" % a.tool)
        return 0

    counts, by_kind = {}, {}
    for t in rows:
        counts[t["band"]] = counts.get(t["band"], 0) + 1
        by_kind.setdefault(t["kind"], {}).setdefault(t["band"], 0)
        by_kind[t["kind"]][t["band"]] += 1
    if a.json:
        doc = dict(generated=time.strftime("%Y-%m-%d"), counts=counts, tools=[public(t) for t in rows])
        if a.json == "-":
            json.dump(doc, sys.stdout, indent=1)
            return 0
        with open(a.json, "w", encoding="utf-8") as f:
            json.dump(doc, f, indent=1)
    if a.md:
        write_md(a.md, selected(rows), counts)

    print("%d tools, read in %.0f s%s" % (len(rows), time.time() - t0, ", %d self-tests run" % probed if a.probe else ""))
    print("%-10s %s" % ("", "  ".join("%9s" % b for b in BANDS)))
    for kind in sorted(by_kind):
        print("%-10s %s" % (kind, "  ".join("%9d" % by_kind[kind].get(b, 0) for b in BANDS)))
    print("%-10s %s\n" % ("all", "  ".join("%9d" % counts.get(b, 0) for b in BANDS)))
    shown = selected(rows)
    if a.band:
        shown = [t for t in shown if t["band"] == a.band]
    print_table(shown if a.all else shown[:a.top])
    if not a.all and len(shown) > a.top:
        print("... %d more (--top N or --all)" % (len(shown) - a.top))
    print("\nA low score is a question, not a verdict: nothing records who opens a window or types a console word.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
