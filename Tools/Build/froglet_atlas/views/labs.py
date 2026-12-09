"""Labs view: every lab, research rig and explorable page the studio built, in one place, and the ones that run in
a browser run from the atlas itself.

labs > Research (Tools/NCA + Tools/Ecology: the Living Ecology Lab's viewers, the NCA pages, the headless rigs by
direction, the write-ups) ; labs > Studios, Look and colour, Models and editor labs (every row of
.claude/skills/labmaker/CATALOG.md) ; labs > Not in the catalog (pages under Docs/Studios no row names).

A lab is `lab:<slug>`. Its card carries `url` (its published artifact), `path` (its source) and, when the page is one
self-contained file, `run`: the page's place beside the atlas (`labs/<slug>.html`), which the page opens in place or
as a full page. `run_files()` is the copy list `__main__.write_html` publishes. Contract: Docs/LoopAtlas/VIEWS.md.
"""
import re

import froglet_atlas as fa

ART = re.compile(r"https://claude\.ai/artifact/([A-Za-z0-9]+)")
TICK = re.compile(r"`([^`]+)`")
MAX_RUN = 16_000_000  # bytes: one published file's limit
# The Living Ecology Lab (Tools/Ecology/common/build_lab.py VIEWERS) and the NCA pages: (slug, source, name, what)
RESEARCH_PAGES = [
    ("eco-flight", "Tools/Ecology/flight/index.html", "Flight: the flyable ecology",
     "Fly a vessel through the whole ecology: NCA creatures, swarms, threats and flora in one sim (`flight/build.py`)."),
    ("eco-living-cell", "Tools/Ecology/living_cell/viewer.html", "Living cell (Direction G)",
     "The whole cell as one ecosystem: physarum, builders, thieves, lurkers and grazers, with quiet time and "
     "extinctions measured. The viewer shows FINAL2; round 3's numbers are in DISCOVERIES."),
    ("eco-substrate", "Tools/Ecology/substrate/viewer_sample.html", "Substrate: one sim, many species",
     "One shared field that many species read and write."),
    ("eco-bestiary", "Tools/Ecology/bestiary/bestiary.html", "Bestiary: threat fauna",
     "Threats scored on telegraph, counterplay and variety against input-only pilots."),
    ("eco-emotion", "Tools/Ecology/emotion/results/emotion_viewer.html", "Emotion: feeling read from motion",
     "Whether a player reads a creature's feeling from how it moves alone (with a neutral class)."),
    ("eco-builders", "Tools/Ecology/builders/viewer.html", "Builders and thieves",
     "Creatures that build structures and creatures that raid them (`builders/PORT.md` is the port pick)."),
    ("eco-hierarchy", "Tools/Ecology/hierarchy/results/hierarchy_viewer.html", "Hierarchy: macro to individual",
     "Level of detail from a population field down to individuals and back."),
    ("eco-flora", "Tools/Ecology/flora/sandbox.html", "Flora: plants that hunt", "Threat flora sandbox (Direction F)."),
    ("nca-gallery", "Tools/Ecology/flight/creatures/nca_gallery.html", "NCA creature gallery",
     "Neural cellular automata creatures that grow from one cell, swim with no animation and heal."),
    ("nca-species", "Tools/NCA/results/four_species.html", "Four species", "Four NCA species side by side."),
    ("nca-arms", "Tools/NCA/results/arms/arms_viewer.html", "Arms", "The substrate arms results (`SubstrateArms*` in C#)."),
    ("nca-viewer", "Tools/NCA/viewer.html", "NCA swarm lab viewer",
     "Every swarm and NCA approach the fleet of sessions tried. Its per-swarm tab needs `build_viewer.py` re-run "
     "(the `swarm_runs/` files are derived and not kept)."),
    ("nca-play", "Tools/NCA/results/creature/play.html", "Play the creature",
     "The playable NCA creature (published: https://claude.ai/artifact/1mJBh5VPkH8MEAZUfXWc11)."),
    ("nca-swarm-designer", "Tools/NCA/swarm_designer.html", "Swarm designer", "Design a swarm body plan by hand."),
    ("nca-tadpole-designer", "Tools/NCA/tadpole_designer.html", "Tadpole designer", "Design a tadpole creature."),
    ("nca-whale-designer", "Tools/NCA/whale_designer.html", "Whale designer", "Design a whale creature."),
]
RESEARCH_DOCS = [
    ("Tools/Ecology/PROGRAM.md", "Ecology program", "Garrett's overnight brief, the locked rules and Directions A-G."),
    ("Tools/Ecology/DISCOVERIES.md", "Ecology discoveries", "The durable record of every ecology direction's findings."),
    ("Tools/NCA/README.md", "NCA lab README", "How the NCA rigs run, the shared yardstick and every family."),
    ("Tools/NCA/DISCOVERIES.md", "NCA discoveries", "The durable record of the swarm and NCA research."),
    ("Tools/NCA/briefs/README.md", "NCA briefs", "One brief per research session: problem, yardstick, direction."),
    ("Tools/NCA/desert_flora/README.md", "Desert flora NCA", "Garrett's 14 desert flora grown as 3D NCAs."),
]


def standalone(text: str) -> bool:
    """One file that runs alone: no relative <script src>, <link href> or fetch of a sibling."""
    if re.search(r"<script[^>]+src=[\"'](?!https?:|data:)", text, re.I):
        return False
    if re.search(r"<link[^>]+href=[\"'](?!https?:|data:|#)[^\"']+\.css", text, re.I):
        return False
    return True


def _runnable(ctx, path):
    p = ctx.repo / path
    if not p.is_file() or p.suffix != ".html" or p.stat().st_size > MAX_RUN:
        return False
    return standalone(p.read_text(errors="replace"))


def first_path(ctx, cell):
    """The row's page if it names one (`*.html`), else its first path that exists."""
    found = [m.strip().rstrip("/") for m in TICK.findall(cell or "")]
    for m in found:
        if m.endswith(".html") and ctx.exists(m):
            return m
    for m in found:
        if "/" in m and ctx.exists(m):
            return m
    return None


def catalog_rows(ctx):
    text = (ctx.repo / ".claude/skills/labmaker/CATALOG.md").read_text(errors="replace")
    text = re.sub(r"(\|[ \t]*)\n[ \t]*\n(?=[ \t]*\|)", r"\1\n", text)  # a blank line inside the table splits it
    for table in fa.md_tables(text):
        for row in table:
            if "Lab" in row and "Kind" in row and row.get("Lab"):
                yield row


def group_of(kind):
    k = kind.lower()
    if "research" in k:
        return "research"
    if "calibrated" in k or "in-editor" in k:
        return "models"
    if "definition" in k or "comparison" in k or "look" in k:
        return "look"
    if "skeleton" in k:
        return "models"
    return "studios"


def entries(ctx):
    """Every lab as (slug, group, fields); deterministic, so run_files() and build() agree."""
    out, seen_paths = [], set()
    for slug, src, name, what in RESEARCH_PAGES:
        if ctx.exists(src):
            out.append((slug, "research/pages", dict(n=name, d=what, path=src, kind="Research viewer")))
            seen_paths.add(src)
    for row in catalog_rows(ctx):
        name = fa.plain(row["Lab"]).strip("_ ")
        if not name or "Research" in row.get("Kind", ""):
            continue  # the research labs are the Research group, page by page
        path = first_path(ctx, row.get("Path", ""))
        urls = ART.findall(row.get("Live page", ""))
        slug = fa.slug(re.sub(r"\(.*?\)", "", name))[:48]
        out.append((slug, group_of(row.get("Kind", "")), dict(
            n=name, d=fa.first_sentences(fa.plain(row.get("What it decided / is deciding", "")), 2, 360),
            body=fa.plain(row.get("What it decided / is deciding", "")) or None, path=path,
            urls=urls, kind=fa.plain(row.get("Kind", "")), status=fa.plain(row.get("Status", "")),
            branch=fa.plain(row.get("Branch", "")))))
        if path:
            seen_paths.add(path)
    studios = ctx.repo / "Docs/Studios"
    for p in sorted(list(studios.glob("*.html")) + list(studios.glob("ABTests/*/index.html"))):
        rel = ctx.rel(p)
        if rel in seen_paths or re.search(r"\.round\d+\.html$", rel) or any(rel.startswith(sp + "/") for sp in seen_paths):
            continue
        stem = p.parent.name if p.name == "index.html" else p.stem
        t = re.search(r"<title>([^<]{3,80})</title>", p.read_text(errors="replace")[:20000], re.I)
        name = t.group(1).strip() if t else re.sub(r"(?<=[a-z])(?=[A-Z])", " ", stem)
        out.append((fa.slug(("ab-" if "ABTests" in rel else "") + stem)[:48], "other", dict(n=name, path=rel,
                                                                                             kind="Page")))
    return out


PREFIX = '<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'


def page_text(path) -> str:
    """A lab page as published beside the atlas: a doctype first, as Tools/Ecology/common/build_lab.py adds, so an
    older viewer does not render in quirks mode."""
    s = path.read_text(encoding="utf-8", errors="replace")
    return s if s[:200].lower().lstrip().startswith("<!doctype") else PREFIX + s


def run_files(ctx=None):
    """{published path beside the atlas: repo source} for every lab that runs as one file."""
    ctx = ctx or fa.Ctx()
    files = {}
    for slug, _, e in entries(ctx):
        if e.get("path") and _runnable(ctx, e["path"]):
            files[f"labs/{slug}.html"] = e["path"]
    return files


def build(ctx):
    v = fa.View("labs", "Labs", "labs", order=95, root_name="Labs and research",
                blurb="Every lab, studio and research rig, what each decided, and the ones that run in a browser run "
                      "here.",
                kinds={"lab": {"label": "Lab", "color": "#f39a4f"}, "doc": {"label": "Write-up", "color": "#58b4f0"},
                       "rig": {"label": "Research rig", "color": "#a978f2"}, "group": {"label": "Group"}},
                rels={"docs": "Docs", "code": "Files", "same": "Same as"},
                src=[".claude/skills/labmaker/CATALOG.md", "Tools/NCA/", "Tools/Ecology/", "Docs/Studios/"],
                color="#f39a4f")
    groups = {
        "research": ("Research: NCA and ecology", "Garrett's neural cellular automata and living ecology research "
                     "(restored 2026-12-09 from the lab branch): the pages, the rigs, the write-ups."),
        "studios": ("Studios", "Browser studios where a mechanic is decided by flying it."),
        "look": ("Look and colour", "Definition and comparison pages: colour domains, sets, shades, looks."),
        "models": ("Models and editor labs", "Calibrated headless models, in-editor lab windows and the template."),
        "other": ("Not in the catalog", "Pages under Docs/Studios that no catalog row names yet."),
    }
    for g, (name, d) in groups.items():
        v.add(f"labs/{g}", "group", name, "labs", d=d)
    v.add("labs/research/pages", "group", "Explore", "labs/research",
          d="The Living Ecology Lab's viewers and the NCA pages; each runs here.")
    runs = run_files(ctx)
    run_of = {src: dst for dst, src in runs.items()}
    for slug, g, e in entries(ctx):
        lid = f"lab:{slug}"
        if lid in v.records:
            continue
        parent = g if g.startswith("research/") else f"labs/{g}"
        parent = "labs/research/pages" if g == "research/pages" else parent
        urls = e.get("urls") or []
        facts = [[k, e[x]] for k, x in (("Kind", "kind"), ("Status", "status"), ("Branch", "branch")) if e.get(x)]
        if len(urls) > 1:
            facts.append(["Other pages", ", ".join(f"https://claude.ai/artifact/{u}" for u in urls[1:4])])
        size = (ctx.repo / e["path"]).stat().st_size if e.get("path") and (ctx.repo / e["path"]).is_file() else 0
        if size:
            facts.append(["Page size", f"{size / 1e6:.1f} MB"])
        rec = v.add(lid, "lab", e["n"], parent, d=e.get("d") or None, body=e.get("body"), path=e.get("path"),
                    url=f"https://claude.ai/artifact/{urls[0]}" if urls else None, f=facts or None,
                    tg=[slug] + ([e["kind"]] if e.get("kind") else []), m={"MB": round(size / 1e6, 2)} if size else None)
        if e.get("path") in run_of:
            rec["run"] = run_of[e["path"]]
        if urls:
            rec["x"] = [f"artifact:{u}" for u in urls]
        if e.get("status"):
            rec["st"] = "done" if re.search(r"Graduated|Decided", e["status"]) else (
                "dark" if re.search(r"Parked|retired", e["status"], re.I) else "open")
    # the research rigs, one per direction, and the write-ups
    v.add("labs/research/rigs", "group", "Rigs", "labs/research",
          d="The headless research code by direction. NCA needs torch, numpy and pillow; Ecology needs numpy "
            "(numba for hierarchy and living_cell).")
    for base in ("Tools/Ecology", "Tools/NCA"):
        root = ctx.repo / base
        if not root.is_dir():
            continue
        for d in sorted(x for x in root.iterdir() if x.is_dir() and not x.name.startswith(("_", ".")) and x.name not in
                        ("results", "briefs", "__pycache__")):
            readme = next((d / n for n in ("README.md", "NOTE.md", "PORT.md") if (d / n).exists()), None)
            text = readme.read_text(errors="replace") if readme else ""
            pys = len(list(d.rglob("*.py")))
            rg = v.bucket("labs/research/rigs", f"rigs/{fa.slug(base)}", f"{base.split('/')[-1]} rigs")
            v.add(f"lab:rig/{fa.slug(base.split('/')[-1])}/{fa.slug(d.name)}", "rig", d.name, rg,
                  path=ctx.rel(d), m={"py": pys},
                  d=fa.first_sentences(re.sub(r"^#.*$", "", text, flags=re.M), 2, 320) or None)
        results = root / "results"
        if results.is_dir():
            notes = sorted(results.glob("*/NOTE.md"))
            gid = v.bucket("labs/research/rigs", f"results/{fa.slug(base)}", f"{base.split('/')[-1]} results")
            for n in notes:
                text = n.read_text(errors="replace")
                v.add(f"lab:result/{fa.slug(base.split('/')[-1])}/{fa.slug(n.parent.name)}", "doc",
                      f"{n.parent.name}", gid, path=ctx.rel(n.parent),
                      d=fa.first_sentences(re.sub(r"^#.*$", "", text, flags=re.M), 2, 320) or None,
                      body=text[:4000] or None)
    v.add("labs/research/docs", "group", "Write-ups", "labs/research", d="The program, the discoveries, the briefs.")
    for path, name, d in RESEARCH_DOCS:
        if ctx.exists(path):
            v.add(f"lab:doc/{fa.slug(path)}", "doc", name, "labs/research/docs", path=path, d=d)
    v.lens_add("lab-mb", "Page size", {k: r["m"]["MB"] for k, r in v.records.items() if r.get("m", {}).get("MB")},
               unit="MB", scale="sqrt")
    return v
