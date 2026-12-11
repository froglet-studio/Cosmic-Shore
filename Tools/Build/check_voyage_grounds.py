#!/usr/bin/env python3
"""Gate: a Voyages page never paints its own solid ground (Shombith, 2026-11-29).

Every code-built Voyages page (Assets/_Scripts/UI/Views/Voyage*.cs) stands on the menu window's own ground, as Your Ark
and the quay do. A page that lays an opaque plate over its whole slot reads as a boxed-in, different background, and
that bug came back with every new voyage screen. This fails on:
  * a Block on a page root (_root / Root / root) in any colour but VoyageKit.Clear (allowed: the crew popup's scrim);
  * an opaque rebuild of a kit colour, new Color(x.r, x.g, x.b, 1f), outside the allow-list below.
--self-test proves both rules fire.
"""
import re, sys, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]
VIEWS = ROOT / "Assets/_Scripts/UI/Views"
ROOT_BLOCK = re.compile(r"VoyageKit\.Block\(\s*(_root|Root|root)\s*,\s*(.+?)\s*(?:,\s*hit:.*)?\);")
OPAQUE = re.compile(r"new Color\(\s*(\w+)\.r\s*,\s*\1\.g\s*,\s*\1\.b\s*,\s*1f\s*\)")
# A popup's scrim over the whole window is a modal, not a page ground.
ALLOWED_ROOT = {("VoyageCrewPopup.cs", "VoyageKit.Fade(_kit.Popup, 0.72f)")}
# The seat picker's side panel is a drawn panel of its own, not the page's ground.
ALLOWED_OPAQUE = {"VoyageSeatPicker.cs"}


def scan(name, text):
    bad = []
    for n, line in enumerate(text.splitlines(), 1):
        m = ROOT_BLOCK.search(line)
        if m:
            colour = m.group(2).strip()
            if colour != "VoyageKit.Clear" and (name, colour) not in ALLOWED_ROOT:
                bad.append(f"{name}:{n}: page root painted {colour}; use VoyageKit.Clear (the window's ground shows)")
        if OPAQUE.search(line) and name not in ALLOWED_OPAQUE:
            bad.append(f"{name}:{n}: opaque rebuild of a kit colour; a page never paints its own solid ground")
    return bad


def self_test():
    assert scan("X.cs", "VoyageKit.Block(Root, new Color(p.r, p.g, p.b, 1f), hit: true);")
    assert scan("X.cs", "VoyageKit.Block(_root, _kit.RowPicked, hit: true);")
    assert not scan("X.cs", "VoyageKit.Block(Root, VoyageKit.Clear, hit: true);")
    print("self-test ok")


def main():
    if "--self-test" in sys.argv:
        return self_test()
    bad = []
    for path in sorted(VIEWS.glob("Voyage*.cs")):
        bad += scan(path.name, path.read_text(encoding="utf-8"))
    for b in bad:
        print(b)
    print(f"check_voyage_grounds: {'FAIL' if bad else 'ok'} ({len(bad)} finding(s))")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
