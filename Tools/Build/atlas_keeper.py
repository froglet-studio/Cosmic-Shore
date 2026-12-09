#!/usr/bin/env python3
"""The Froglet Atlas's keepers: one per view (container), each saying whether its view is current and how to make it so
(roadmap station 9, Docs/LoopAtlas/VIEWS.md section 5.9).

    python3 Tools/Build/atlas_keeper.py report [--atlas DIR] [--ref origin/bleeding-edge]
    python3 Tools/Build/atlas_keeper.py prompt <view> [--atlas DIR]
    python3 Tools/Build/atlas_keeper.py self-test

Every view's manifest records what it was built from (`kept`: the last commit that touched its sources, and when),
written by `froglet_atlas build`. `report` compares that with the branch: a view is stale when commits on the branch
changed its sources since, or when its snapshot (studio PRs, CI runs, history) is older than SNAPSHOT_DAYS. `prompt`
prints the keeper's prompt for one view: what a Claude session runs to bring it current and republish it safely.
The atlas page shows the same facts on each view's root card, with Copy keeper prompt. Nothing runs on a timer: the
daily steward, or a person, runs the keepers that report stale.
"""
import argparse
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
ATLAS_URL = "https://claude.ai/artifact/8XkvFKuTFeEpRoLfp8QQpw"
SNAPSHOT_DAYS = 3
# a view whose input is a snapshot names the command that refreshes it (else a rebuild is enough)
REFRESH = {
    "studio": "python3 Tools/Build/fetch_studio.py",
    "tests": "python3 Tools/Build/fetch_ci.py",
    "tools": "python3 Tools/Build/fetch_ci.py",
    "people": "python3 Tools/Build/history_atlas.py build",
    "time": "python3 Tools/Build/history_atlas.py build",
    "code": "python3 Tools/Build/code_atlas.py build",
    "assets": "python3 Tools/Build/asset_previews.py build",
    "lore": "python3 Tools/Build/lore.py pictures",
}
SNAPSHOTS = {
    "studio": "Docs/LoopAtlas/views-in/studio/studio.json",
    "tests": "Docs/LoopAtlas/views-in/ci/runs.json",
    "tools": "Docs/LoopAtlas/views-in/ci/runs.json",
}


def pathspecs(src: list) -> list:
    """A view's `src` entries as git pathspecs: notes in brackets dropped, globs marked as globs."""
    out = []
    for s in src or []:
        s = s.split(" (")[0].strip().rstrip("/")
        if not s:
            continue
        out.append(f":(glob){s}" if any(c in s for c in "*?[") else s)
    return out


def git(*args: str) -> str:
    r = subprocess.run(["git", "-C", str(REPO), *args], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else ""


def src_state(src: list, ref: str = "HEAD") -> dict:
    """The last commit on `ref` that touched these sources: {commit, at}, or {} when none (or no git)."""
    specs = pathspecs(src)
    if not specs:
        return {}
    line = git("log", "-1", "--format=%H %cI", ref, "--", *specs)
    if not line:
        return {}
    sha, at = line.split(" ", 1)
    return {"commit": sha[:12], "at": at}


def keeper_facts(view_id: str, src: list) -> dict:
    """What `froglet_atlas build` writes into a view's manifest as `kept`."""
    out = src_state(src)
    if view_id in REFRESH:
        out["refresh"] = REFRESH[view_id]
    snap = SNAPSHOTS.get(view_id)
    if snap and (REPO / snap).is_file():
        try:
            out["snapshot"] = (json.loads((REPO / snap).read_text(encoding="utf-8")).get("fetched") or "")[:19]
        except ValueError:
            pass
    return out


def age_days(iso: str) -> float:
    if not iso:
        return float("inf")
    t = datetime.fromisoformat(iso.replace("Z", "+00:00"))
    if t.tzinfo is None:
        t = t.replace(tzinfo=timezone.utc)
    return (datetime.now(timezone.utc) - t).total_seconds() / 86400


def status(man: dict, ref: str) -> dict:
    """{view, stale, why: [...], since: commits changing its sources since it was built}."""
    kept, why = man.get("kept") or {}, []
    since = 0
    specs = pathspecs(man.get("src"))
    if kept.get("commit") and specs:
        n = git("rev-list", "--count", f"{kept['commit']}..{ref}", "--", *specs)
        since = int(n) if n.isdigit() else 0
        if since:
            why.append(f"{since} commit(s) on {ref} changed its sources since it was built")
    elif specs:
        why.append("its manifest does not say what it was built from (built before keepers)")
    if "snapshot" in kept and age_days(kept["snapshot"]) > SNAPSHOT_DAYS:
        why.append(f"its snapshot is from {kept['snapshot'][:10]}, older than {SNAPSHOT_DAYS} days")
    return {"view": man["id"], "name": man.get("name", man["id"]), "stale": bool(why), "why": why, "since": since,
            "built": man.get("built", "")}


def manifests(atlas: Path) -> list:
    out = []
    for f in sorted(atlas.glob("*/view.json")):
        try:
            out.append(json.loads(f.read_text(encoding="utf-8")))
        except ValueError:
            continue
    return out


def prompt(man: dict) -> str:
    kept = man.get("kept") or {}
    steps = []
    if kept.get("refresh"):
        steps.append(f"refresh its input with `{kept['refresh']}` and commit the snapshot if it is committed")
    steps += ["rebuild the atlas (`cd Tools/Build && python3 -m froglet_atlas --html <site dir> build`)",
              "read the live views/atlas.json from the atlas artifact and keep every view, xref entry and lens your "
              "build lacks (other sessions publish views that are not in the repo)",
              f"republish only views/atlas.json and views/{man['id']}/** (plus index.html if the page changed)"]
    return (f"Keep the Froglet Atlas's {man.get('name', man['id'])} view current ({ATLAS_URL}). In "
            f"froglet-studio/Cosmic-Shore on bleeding-edge: run `python3 Tools/Build/atlas_keeper.py report` to see "
            f"why it is stale; then " + "; ".join(steps) + ". Read Docs/LoopAtlas/VIEWS.md sections 5.9 and 8 first. "
            "Say plainly what you republished.")


def self_test() -> int:
    problems = []
    if pathspecs(["Assets/**/*.mat", "Docs/LoopAtlas/code-out/ (Tools/Build/code_atlas.py)", ""]) != [
            ":(glob)Assets/**/*.mat", "Docs/LoopAtlas/code-out"]:
        problems.append(f"pathspecs: {pathspecs(['Assets/**/*.mat', 'Docs/LoopAtlas/code-out/ (x)'])}")
    st = src_state(["Tools/Build/atlas_keeper.py"])
    if git("rev-parse", "HEAD") and not st.get("commit") and git("ls-files", "Tools/Build/atlas_keeper.py"):
        problems.append("src_state found no commit for a tracked file")
    man = {"id": "studio", "name": "Studio", "src": ["Tools/Build/atlas_keeper.py"],
           "kept": {"commit": st.get("commit", ""), "snapshot": "2000-01-01T00:00:00"}}
    s = status(man, "HEAD")
    if not s["stale"] or not any("snapshot" in w for w in s["why"]):
        problems.append(f"an old snapshot did not make the view stale: {s}")
    man["kept"]["snapshot"] = datetime.now(timezone.utc).isoformat()[:19]
    if st.get("commit") and status(man, "HEAD")["stale"]:
        problems.append(f"a view built from HEAD with a fresh snapshot reads stale: {status(man, 'HEAD')}")
    if "views/studio/**" not in prompt(man):
        problems.append("the keeper prompt does not limit the republish to the view's files")
    for p in problems:
        print("FAIL", p)
    print("atlas_keeper self-test:", "ok" if not problems else f"{len(problems)} problem(s)")
    return 1 if problems else 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("report")
    r.add_argument("--atlas", default=str(REPO / "Docs/LoopAtlas/views-out"), help="a built or downloaded views folder")
    r.add_argument("--ref", default="origin/bleeding-edge")
    p = sub.add_parser("prompt")
    p.add_argument("view")
    p.add_argument("--atlas", default=str(REPO / "Docs/LoopAtlas/views-out"))
    sub.add_parser("self-test")
    a = ap.parse_args(argv)
    if a.cmd == "self-test":
        return self_test()
    mans = manifests(Path(a.atlas))
    if not mans:
        print(f"atlas_keeper: no view.json under {a.atlas}; build the atlas first", file=sys.stderr)
        return 2
    if a.cmd == "prompt":
        man = next((m for m in mans if m["id"] == a.view), None)
        if not man:
            print(f"atlas_keeper: no view '{a.view}'; views: {', '.join(m['id'] for m in mans)}", file=sys.stderr)
            return 2
        print(prompt(man))
        return 0
    rows = [status(m, a.ref) for m in mans]
    stale = [s for s in rows if s["stale"]]
    for s in rows:
        print(f"{'STALE' if s['stale'] else 'ok   '}  {s['view']:<10} built {s['built'][:16]}  " + "; ".join(s["why"]))
    print(f"atlas_keeper: {len(stale)} of {len(rows)} views stale" + (
        f"; run `python3 Tools/Build/atlas_keeper.py prompt <view>` for each" if stale else ""))
    return 1 if stale else 0


if __name__ == "__main__":
    sys.exit(main())
