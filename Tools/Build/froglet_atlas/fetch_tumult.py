"""Snapshot Tumult (froglet-studio/TumultTTG) into Docs/LoopAtlas/views-in/tumult/ for the atlas's `tumult` view.

Tumult is the web tabletop game set in the same world as Cosmic Shore. It shares Cosmic Shore's accounts (a player
signs in to Tumult with their Cosmic Shore username and password) and the pilots a player makes there join their
Cosmic Shore crew (Docs/Pilots/TUMULT_PILOTS.md). Its source is another repository, so the atlas build cannot read
it; this script reads a checkout of it once and writes what the view needs:

    python3 Tools/Build/froglet_atlas/fetch_tumult.py --tumult ../TumultTTG     # a checkout you already have
    python3 Tools/Build/froglet_atlas/fetch_tumult.py --clone                   # shallow-clones it into a temp folder

Needs Node 22 (Tumult's engine is plain JavaScript, loaded through its own tools/load.js). Writes tumult.json: the
version and commit read, Tumult's own Loop Atlas (docs/loopatlas/model.json), its bloodlines and trait cards, foes,
missions, places, vehicles, gear, the pilot paintings it shares with Cosmic Shore, its server's modules and tables,
and its docs. No secrets and no player data: only what is in the repository.
"""
from __future__ import annotations

import argparse
import datetime as _dt
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
OUT = REPO / "Docs" / "LoopAtlas" / "views-in" / "tumult"
GITHUB = "https://github.com/froglet-studio/TumultTTG"

# Run inside the Tumult checkout: load the engine and print the tables the view uses.
DUMP_JS = r"""
const T = require('./tools/load')();
const face = (f) => f ? {n: f.n, ap: f.ap, el: f.el, cd: f.cd} : null;
const out = {
  species: Object.fromEntries(T.SPECIES_ORDER.map((id) => { const s = T.SPECIES[id];
    return [id, {name: s.name, lean: s.lean, tagline: s.tagline, taxon: s.taxon, branch: s.branch}]; })),
  cards: T.CARDS.map((c) => ({id: c.id, sp: c.sp, name: c.name, el: c.el, P: face(c.P), E: face(c.E),
    flavor: c.flavor || '', clades: c.clades || []})),
  enemies: Object.fromEntries(Object.entries(T.ENEMIES).map(([id, e]) => [id, {name: e.name, role: e.role,
    hp: e.hp, speed: e.speed, clades: e.clades || [], flavor: e.flavor || '',
    abilities: Object.values(e.abilities || {}).map((a) => a.n)}])),
  missions: Object.fromEntries(Object.entries(T.MISSIONS).map(([id, m]) => [id, {title: m.title, blurb: m.blurb}])),
  places: [...T.ATLAS, ...T.BIG_ATLAS].map((p) => ({id: p.id, name: p.name, ground: p.ground, from: p.from || '',
    weather: p.weather || '', blurb: p.blurb || ''})),
  vehicles: T.VEHICLES.map((v) => ({id: v.id, name: v.name, seats: v.seats, speed: v.speed, hull: v.hull,
    blurb: v.blurb, cards: (v.cards || []).map((c) => c.n)})),
  gear: T.GEAR.map((g) => ({id: g.id, name: g.name, desc: g.desc, passive: (g.passive || {}).txt || ''})),
  patrons: T.PATRONS.map((p) => ({id: p.id, domain: p.domain, title: p.title, brief: p.brief})),
  threats: T.THREATS.map((t) => ({id: t.id, name: t.name, ground: t.ground, foe: t.foe, look: t.look})),
  pilotArt: T.PILOT_ART.map((a) => ({key: a.key, name: a.name, clades: a.clades})),
  csCallsigns: T.CS_CALLSIGNS || {},
  madeCap: T.MADE_CAP,
};
process.stdout.write(JSON.stringify(out));
"""


def run(cmd, cwd):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, check=True).stdout


def header_comment(text: str) -> str:
    """The opening block comment of a JS file, as plain lines."""
    m = re.match(r"\s*/\*+(.*?)\*/", text, re.S)
    if not m:
        return ""
    lines = [re.sub(r"^\s*\*?\s?", "", ln).rstrip() for ln in m.group(1).split("\n")]
    lines = [ln for ln in lines if ln and not re.fullmatch(r"=+", ln.strip())]
    return "\n".join(lines).strip()


def md_title_intro(text: str) -> tuple[str, str]:
    title = re.search(r"^# (.+)$", text, re.M)
    body = re.sub(r"^#.*$", "", text, flags=re.M)
    para = next((p.strip() for p in re.split(r"\n\s*\n", body) if p.strip() and not p.strip().startswith(("|", "```",
                                                                                                            "-", "<"))), "")
    return (title.group(1).strip() if title else ""), re.sub(r"\s+", " ", para)[:600]


def snapshot(tumult: Path) -> dict:
    pkg = json.loads((tumult / "package.json").read_text())
    commit = run(["git", "log", "-1", "--format=%H %cI"], tumult).split()
    tables = json.loads(run(["node", "-e", DUMP_JS], tumult))
    model = json.loads((tumult / "docs/loopatlas/model.json").read_text())
    keep = ("id", "parent", "name", "tier", "kind", "is", "in", "src", "t")
    loops = []
    for n in model.get("nodes", []):
        rec = {k: n[k] for k in keep if k in n}
        rec["phases"] = [p.get("n", "") for p in n.get("phases", [])]
        rec["holes"] = [h.get("q", "") for h in n.get("holes", []) or [] if isinstance(h, dict)]
        rec["layer"] = "now" if "now" in n else "plan" if "plan" in n else "prop"
        loops.append(rec)
    server = []
    for p in sorted((tumult / "server/src").rglob("*.js")):
        if p.name.endswith(".gen.js"):
            continue
        server.append({"path": str(p.relative_to(tumult)), "about": header_comment(p.read_text(errors="replace"))[:900],
                       "lines": p.read_text(errors="replace").count("\n")})
    tables_sql = []
    for p in sorted((tumult / "server/migrations").glob("*.sql")):
        for m in re.finditer(r"CREATE TABLE IF NOT EXISTS (\w+)", p.read_text()):
            tables_sql.append({"name": m.group(1), "migration": str(p.relative_to(tumult))})
    docs = []
    for p in sorted(list(tumult.glob("*.md")) + list((tumult / "docs").rglob("*.md"))):
        rel = str(p.relative_to(tumult))
        if rel.startswith("docs/archive/"):
            continue
        title, intro = md_title_intro(p.read_text(errors="replace"))
        docs.append({"path": rel, "title": title or p.stem, "intro": intro})
    return {
        "schema": 1,
        "fetched": _dt.datetime.now(_dt.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "repo": GITHUB, "version": pkg.get("version", ""), "description": pkg.get("description", ""),
        "commit": commit[0] if commit else "", "committed": commit[1] if len(commit) > 1 else "",
        "loops": loops, "loopEdges": model.get("edges", []),
        "proposals": [{"id": p["id"], "title": p.get("title", ""), "what": p.get("what", ""),
                       "touches": p.get("touches", [])} for p in model.get("proposals", [])],
        "tiers": [{"id": t["id"], "term": t.get("term", "")} for t in model.get("tiers", [])],
        "server": server, "tables": tables_sql, "docs": docs, **tables,
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--tumult", type=Path, help="a checkout of froglet-studio/TumultTTG")
    g.add_argument("--clone", action="store_true", help="shallow-clone TumultTTG into a temporary folder")
    a = ap.parse_args(argv)
    if a.clone:
        tmp = Path(tempfile.mkdtemp(prefix="tumult-"))
        subprocess.run(["git", "clone", "--depth", "1", GITHUB, str(tmp / "t")], check=True,
                       env={**__import__("os").environ, "GIT_LFS_SKIP_SMUDGE": "1"})
        src = tmp / "t"
    else:
        src = a.tumult.resolve()
    if not (src / "tools/load.js").exists():
        print(f"{src} is not a TumultTTG checkout (no tools/load.js)", file=sys.stderr)
        return 2
    snap = snapshot(src)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "tumult.json").write_text(json.dumps(snap, indent=1, ensure_ascii=True) + "\n")
    print(f"tumult.json: v{snap['version']} @ {snap['commit'][:8]}: {len(snap['loops'])} loops, "
          f"{len(snap['species'])} bloodlines, {len(snap['cards'])} cards, {len(snap['enemies'])} foes, "
          f"{len(snap['pilotArt'])} paintings, {len(snap['docs'])} docs")
    return 0


if __name__ == "__main__":
    sys.exit(main())
