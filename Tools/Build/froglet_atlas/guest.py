"""The guest-safe build (`froglet_atlas build --html DIR --guest`): the map invited outside guests can open.

The claude.ai map can be opened by guests from outside the studio, so its build leaves out what lists a named person's
pending obligations (what each teammate owes today), and the roster with Claude user ids:

  - the For you view (foryou.py): never built, so no `fy:` record, shelf entry, cross-reference or Find row
  - views/access.json (model/access.yaml): not written; the page falls back to its default role (View)
  - the Team view's approval queues (Docs/Approvals/: changes waiting for a person's /approve) and hand-offs
    (Docs/Handoffs/: lanes handed to a person), with every link to them, the `approval-queue` lens and each person's
    `queue` count
  - the tour's steps that need a left-out view (`needs:` in model/tour.yaml); a step with `unless:` stands in

Everything else (who worked on what, owners, lanes, tasks, history) is unchanged: it was on the guest map before.
The froglet.games site (`--web`, web/PORT.md) is the full build for Tadpoles and up; its Guests read _guest/, which
holds only WEB_GUEST_VIEWS (Onboarding for now; write_web_guest in __main__.py, web_guest_leaks below).
"""
from __future__ import annotations

from froglet_atlas import View

LEFT_OUT_VIEWS = {"foryou"}
# subtrees of a view a guest build drops: (view, root record of the subtree)
LEFT_OUT_TREES = (("team", "team/approvals"), ("team", "team/handoffs"))
LEFT_OUT_LENSES = {"approval-queue"}
LEFT_OUT_RELS = {"queue", "handoffs"}
LEFT_OUT_METRICS = {"queue"}
LEFT_OUT_FILES = ("access.json",)

# What a Guest may inspect on the froglet.games site (`--web` writes it to _guest/, the Worker serves it below
# Tadpole). Garrett 2026-12-12: "the guests are only going to see onboarding for now and we will increase what they
# can inspect over time. right now tadpoles or higher permission level should get access." Add a view here to open it.
WEB_GUEST_VIEWS = {"onboarding"}


def only(views: list[View], xref: dict, keep: set[str]) -> None:
    """Keep only the views in `keep`, in place, with the cross-references among them."""
    views[:] = [v for v in views if v.id in keep]
    for id in list(xref):
        xref[id] = [w for w in xref[id] if w in keep]
        if not xref[id]:
            del xref[id]


def only_shelves(data: list, keep: set[str]) -> list:
    """The view picker's shelves holding only the views in `keep`, with no page links; empty shelves dropped."""
    out = [dict(sh, views=[v for v in sh.get("views") or [] if v in keep], pages=[]) for sh in data]
    return [sh for sh in out if sh["views"]]


def web_guest_leaks(guest_dir, keep: set[str] = WEB_GUEST_VIEWS) -> list[str]:
    """What the site's _guest/ must not hold beyond guest.leaks: any view, lens or file outside `keep`."""
    import json  # noqa: PLC0415
    from pathlib import Path  # noqa: PLC0415
    views = Path(guest_dir) / "views"
    out = leaks(guest_dir)
    for d in views.iterdir() if views.is_dir() else []:
        if d.is_dir() and d.name not in keep and d.name != "lenses":
            out.append(f"_guest/views/{d.name}/ is not a guest view")
    aj = views / "atlas.json"
    if aj.exists():
        idx = json.loads(aj.read_text(encoding="utf-8"))
        out += [f"_guest atlas.json lists {v['id']}" for v in idx.get("views", []) if v["id"] not in keep]
        out += [f"_guest atlas.json has lens {l['id']}" for l in idx.get("lenses", []) if l.get("view") not in keep]
        if any(sh.get("pages") for sh in idx.get("shelves", [])):
            out.append("_guest atlas.json shelves link pages")
    return out


def _subtree(v: View, root: str) -> set[str]:
    out, todo = set(), [root]
    while todo:
        id = todo.pop()
        if id in out or id not in v.records:
            continue
        out.add(id)
        todo.extend(v.records[id].get("c", []))
    return out


def strip(views: list[View], xref: dict) -> dict:
    """Remove the per-person obligations from `views` and `xref` in place. Returns counts."""
    gone_views = {v.id for v in views if v.id in LEFT_OUT_VIEWS}
    views[:] = [v for v in views if v.id not in LEFT_OUT_VIEWS]
    gone: set[str] = set()
    for v in views:
        for vid, root in LEFT_OUT_TREES:
            if v.id != vid:
                continue
            ids = _subtree(v, root)
            par = (v.records.get(root) or {}).get("p")
            if par in v.records and root in v.records[par].get("c", []):
                v.records[par]["c"].remove(root)
            for id in ids:
                v.records.pop(id, None)
            gone |= ids
        v.lenses = [l for l in v.lenses if l["id"] not in LEFT_OUT_LENSES]
        if v.lens in LEFT_OUT_LENSES:
            v.lens = None
        for name in LEFT_OUT_RELS:
            v.rels.pop(name, None)
    gone |= {id for id in xref if id.startswith("fy:")}
    links = 0
    for v in views:
        for rec in v.records.values():
            for name in LEFT_OUT_METRICS:
                (rec.get("m") or {}).pop(name, None)
            if rec.get("m") == {}:
                del rec["m"]
            r = rec.get("r")
            if not r:
                continue
            for name in list(r):
                keep = [t for t in r[name] if t not in gone] if name not in LEFT_OUT_RELS else []
                links += len(r[name]) - len(keep)
                if keep:
                    r[name] = keep
                else:
                    del r[name]
            if not r:
                del rec["r"]
        for l in v.lenses:  # values, and `by` (each id's split by person)
            for key in ("values", "by"):
                for id in [i for i in l.get(key) or {} if i in gone]:
                    del l[key][id]
    for id in [i for i in xref if i in gone]:
        del xref[id]
    for id, where in xref.items():
        if any(w in gone_views for w in where):
            xref[id] = [w for w in where if w not in gone_views]
    return {"views": len(gone_views), "records": len(gone), "links": links}


def shelves(data: list) -> list:
    """The view picker's shelves without the left-out views."""
    return [dict(sh, views=[v for v in sh.get("views") or [] if v not in LEFT_OUT_VIEWS]) for sh in data]


def tour(doc: dict, view_ids: set[str]) -> dict:
    """The tour for the views this build has: a step whose `needs` view is missing is dropped, and a step whose
    `unless` view is present is dropped (it stands in for the first)."""
    steps = [s for s in doc.get("steps") or []
             if (not s.get("needs") or s["needs"] in view_ids) and not (s.get("unless") and s["unless"] in view_ids)]
    return dict(doc, steps=steps)


def leaks(html_dir) -> list[str]:
    """What a guest build must not hold, as problems (empty when it is guest-safe)."""
    from pathlib import Path  # noqa: PLC0415
    import base64, gzip, json  # noqa: E401, PLC0415
    d = Path(html_dir)
    views = d / "views" if (d / "views").is_dir() else d
    out = [f"{f} is in a guest build" for f in LEFT_OUT_FILES if (views / f).exists()]
    if (views / "foryou").exists():
        out.append("views/foryou/ is in a guest build")
    aj = views / "atlas.json"
    if aj.exists():
        idx = json.loads(aj.read_text(encoding="utf-8"))
        if any(v["id"] in LEFT_OUT_VIEWS for v in idx.get("views", [])):
            out.append("atlas.json lists the For you view")
        if any(k.startswith("fy:") for k in idx.get("xref", {})) or any(
                w in LEFT_OUT_VIEWS for ws in idx.get("xref", {}).values() for w in ws):
            out.append("atlas.json xref names For you")
        if any(v in LEFT_OUT_VIEWS for sh in idx.get("shelves", []) for v in sh.get("views") or []):
            out.append("atlas.json shelves offer For you")
        if any(s.get("needs") in LEFT_OUT_VIEWS for s in (idx.get("tour") or {}).get("steps", [])):
            out.append("the tour has a For you step")
    fx = views / "find.json.txt"
    if fx.exists():
        raw = gzip.decompress(base64.b64decode(fx.read_text())).decode()
        if '"foryou"' in raw or '"fy:' in raw:
            out.append("find.json.txt names For you")
    for f in views.rglob("*.json"):
        txt = f.read_text(encoding="utf-8", errors="ignore")
        if '"fy:' in txt or '"approval:' in txt or '"handoff:' in txt:
            out.append(f"{f.relative_to(d)} holds an fy:, approval: or handoff: id")
    return out
