"""Labs view: every lab, what it decides, what it belongs to, and the ones with a page run beside the atlas.

labs > groups by what the labs decide (shipped vessels' feel and controls > one box per vessel, new vessel concepts,
crystals and screen effects, colour, creatures and ecology research, the lab kit) > each lab. Read from
Docs/LoopAtlas/labs/labs.yaml (the manifest) and the long "what it decided" text of .claude/skills/labmaker/CATALOG.md.

A lab relates (`labFor`) to the vessels, elements, games, systems, lore and skills it decides something about, so
their cards list it under "Labs"; to the rigs in Tools/Build it runs on (`uses`, the Ideas view's `exp:` records:
their cards say "Used by"); and to its write-ups (`docs`). A lab with a page has `run` = labs/<id>.html, which the
build writes beside the atlas (froglet_atlas/labs.py `publish`). Lens `lab-mb`: each lab page's size.
"""
import re

import froglet_atlas as fa
from froglet_atlas import labs as manifest

HOME = {"repo": "In the repo", "committed": "Kept with the atlas (Docs/LoopAtlas/labs/)",
        "artifact": "Only on the live atlas artifact: needs a home", "elsewhere": "No page beside the atlas"}
STATUS = {"decided": "decided", "open": "deciding", "behind": "behind"}


def catalog_text(ctx) -> dict[str, str]:
    """CATALOG.md's 'what it decided' cell, keyed by every repo path its Path cell names."""
    text = ctx.read(".claude/skills/labmaker/CATALOG.md", "") or ""
    out = {}
    for table in fa.md_tables(text):
        for row in table:
            cells = list(row.values())
            if len(cells) < 3:
                continue
            path_cell = row.get("Path", "")
            for p in re.findall(r"`([^`]+)`", path_cell):
                out.setdefault(p.rstrip("/"), fa.plain(cells[-1]))
    return out


def build(ctx):
    data = manifest.load(ctx.repo)
    v = fa.View("labs", "Labs", "labs", order=95, root_name="Labs",
                blurb="Every lab: a prototype you look at or fly to decide a mechanic before it is built in Unity. "
                      "What each decided, what it belongs to, and the ones with a page run here.",
                kinds={"lab": {"label": "Lab that runs here", "color": "#f39a4f"},
                       "linked": {"label": "Lab at its own link", "color": "#58b4f0"},
                       "rig": {"label": "Editor or headless lab", "color": "#a978f2"},
                       "group": {"label": "Group"}},
                status={"decided": "#5bd38a", "deciding": "#f7c948", "behind": "#7a8592"},
                rels={"labFor": "Decides for", "uses": "Runs on", "docs": "Write-ups"},
                lens="lab-mb", src=[manifest.MANIFEST, ".claude/skills/labmaker/CATALOG.md"], color="#f39a4f")
    v.records["labs"]["d"] = ("Labs grouped by what they decide. **Run it here** opens a lab beside the atlas; a lab "
                              "card lists the vessel, element or system it decides for, and that card lists the lab "
                              "under Labs. Status: decided (green), still deciding (yellow), behind the game (grey).")
    body_by_path = catalog_text(ctx)
    groups = {}
    for g in data["groups"]:
        groups[g["id"]] = v.bucket("labs", g["id"], g["name"], d=g.get("d"))
    vessel_box = {}
    sizes = {}
    for lab in data["labs"]:
        lid = f"lab:{lab['id']}"
        home = lab.get("home", "elsewhere")
        has_page = bool(lab.get("page"))
        kind = "lab" if has_page else ("linked" if lab.get("url") else "rig")
        parent = groups.get(lab.get("group")) or v.bucket("labs", "other", "Other labs")
        targets = [t for t in lab.get("for") or [] if t]
        if lab.get("group") == "vessels":
            vs = [t for t in targets if t.startswith("V:")]
            if vs:
                name = vs[0][2:]
                if name not in vessel_box:
                    vessel_box[name] = v.bucket(parent, "vessel/" + fa.slug(name), name,
                                                d=f"Labs that decided something about the {name}.")
                parent = vessel_box[name]
        facts = [["Where its page lives", HOME.get(home, home)]]
        if lab.get("source"):
            facts.append(["Source", lab["source"]])
        if lab.get("generator"):
            facts.append(["Made by", lab["generator"]])
        if lab.get("mb"):
            facts.append(["Page size", f"{lab['mb']} MB"])
        if has_page:
            facts.append(["Page beside the atlas", f"labs/{lab['id']}.html"])
        src = lab.get("source") or ""
        body = body_by_path.get(src.rstrip("/"))
        path = src if src and ctx.exists(src) else None
        v.add(lid, kind, lab["title"], parent, d=lab.get("decides"), f=facts, body=body, path=path,
              url=lab.get("url"), run=f"labs/{lab['id']}.html" if has_page else None,
              st=STATUS.get(lab.get("status")), m={"MB": lab["mb"]} if lab.get("mb") else None,
              tg=[lab["id"], lab.get("status") or "", "needs a home" if home == "artifact" else ""],
              src=manifest.MANIFEST)
        rec = v.records[lid]
        rec["tg"] = [t for t in rec["tg"] if t]
        if lab.get("mb"):
            sizes[lid] = lab["mb"]
        if targets:
            v.rel(lid, "labFor", targets)
        if lab.get("uses"):
            v.rel(lid, "uses", lab["uses"])
        docs = [f"f:{d}" for d in lab.get("docs") or [] if ctx.exists(d)]
        if docs:
            v.rel(lid, "docs", docs)
    for vid, box in vessel_box.items():  # a vessel's box names how many labs it holds
        n = len(v.records[box].get("c", []))
        v.records[box]["n"] = f"{vid} ({n} lab{'s' if n != 1 else ''})"
    if sizes:
        v.lens_add("lab-mb", "Lab page size", sizes, unit="MB", scale="sqrt")
    return v
