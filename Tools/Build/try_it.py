#!/usr/bin/env python3
"""The "Try it" line: one sentence telling a tester where to go and what to do to see a change.

Source Control's What's New tab (Unity: FrogletTools > Build > Source Control, Docs/SOURCE_CONTROL.md section 5) shows
it on the change's card. The tab reads git, not GitHub, so the line has to be in the MERGE COMMIT'S message: the pull
request template asks for it (`## Try it`), and /ship (section 5 and 5.7) fills it for gameplay changes and merges
with the message this script writes. GitHub's own merge button puts only the PR title in the message.

  python3 Tools/Build/try_it.py needs FILE...            exit 0 when the change is gameplay (a Try it line is wanted)
  python3 Tools/Build/try_it.py line --body-file BODY    print the Try it text from a PR body (exit 1 if none)
  python3 Tools/Build/try_it.py merge-message --title T --body-file BODY
                                                          print the merge commit message: the title, then the line
  python3 Tools/Build/try_it.py --self-test

`needs` reads paths from the arguments, or from stdin when there are none (`git diff --name-only ... | try_it.py needs`).
"""
from __future__ import annotations

import argparse
import re
import sys

# The parser in the editor (TesterWhatsNewFeed.TryLine) matches this, case-insensitively, on one line.
TRY_LINE = re.compile(r"^\s*try it\s*:\s*(.*?)\s*$", re.IGNORECASE)
HEADING = re.compile(r"^\s*#{1,6}\s*try it\s*$", re.IGNORECASE)
GAME_ROOTS = ("Assets/", "Packages/", "ProjectSettings/")


def is_gameplay(path: str) -> bool:
    """A path a tester can play: under Assets/, Packages/ or ProjectSettings/, and not editor tooling or tests."""
    path = path.strip().replace("\\", "/")
    if not path.startswith(GAME_ROOTS):
        return False
    parts = path.split("/")
    return "Editor" not in parts and "Tests" not in parts


def needs(paths: list[str]) -> bool:
    return any(is_gameplay(p) for p in paths if p.strip())


def strip_comments(text: str) -> str:
    return re.sub(r"<!--.*?-->", "", text or "", flags=re.DOTALL)


def line(body: str) -> str:
    """The Try it text from a PR body: a `Try it:` line anywhere, else the first text line under `## Try it`."""
    lines = strip_comments(body).replace("\r", "").split("\n")
    for raw in lines:
        m = TRY_LINE.match(raw)
        if m and m.group(1):
            return m.group(1)
    under = False
    for raw in lines:
        if HEADING.match(raw):
            under = True
            continue
        if not under:
            continue
        if raw.lstrip().startswith("#"):
            break
        if TRY_LINE.match(raw):
            continue  # an empty "Try it:" left from the template
        text = raw.strip().lstrip("-* ").strip()
        if text:
            return text
    return ""


def merge_message(title: str, body: str) -> str:
    """GitHub's merge commit body: the PR title (what What's New shows), then the Try it line when there is one."""
    title = (title or "").strip()
    t = line(body)
    return f"{title}\n\nTry it: {t}" if t else title


def self_test() -> int:
    fails = []

    def check(name, got, want):
        if got != want:
            fails.append(f"{name}: got {got!r}, want {want!r}")

    check("gameplay script", needs(["Assets/_Scripts/Controller/Vessel/Sparrow.cs"]), True)
    check("editor tool", needs(["Assets/_Scripts/Editor/QA/X.cs", "Docs/a.md"]), False)
    check("tests", needs(["Assets/_Scripts/Tests/Editor/A.cs"]), False)
    check("docs only", needs(["Docs/a.md", ".claude/skills/ship/SKILL.md"]), False)
    check("package", needs(["Packages/manifest.json"]), True)

    template_body = (
        "## What and why\n\nx\n\n## Try it\n\n<!-- For a change a tester can play... e.g. Try it: Toybox -->\n"
        "Toybox > Sparrow, hold the right stick\n\n## Verification\n"
    )
    check("under heading", line(template_body), "Toybox > Sparrow, hold the right stick")
    check("prefixed", line("## Try it\nTry it: Arcade > Skein, I2\n"), "Arcade > Skein, I2")
    check("inline anywhere", line("blah\nTry it: Freestyle, boost into a wall\n"), "Freestyle, boost into a wall")
    check("empty template", line("## Try it\n\n<!-- Try it: example -->\nTry it:\n\n## Verification\nran gates\n"), "")
    check("comment example ignored", line("<!-- Try it: example -->"), "")
    check("message with", merge_message("feat(sparrow): roll", "## Try it\nToybox > Sparrow\n"),
          "feat(sparrow): roll\n\nTry it: Toybox > Sparrow")
    check("message without", merge_message("docs: x", "## What and why\nx\n"), "docs: x")

    # The editor's parser takes the first line of the merge body as the title and a `Try it:` line as the steps.
    msg = merge_message("feat(sparrow): roll", "Try it: Toybox > Sparrow")
    body_lines = msg.split("\n")
    check("title first", body_lines[0], "feat(sparrow): roll")
    check("editor reads it", next((TRY_LINE.match(l).group(1) for l in body_lines if TRY_LINE.match(l)), ""), "Toybox > Sparrow")

    for f in fails:
        print("FAIL", f)
    print("try_it self-test:", "FAIL" if fails else "ok", f"({len(fails)} failed)" if fails else "")
    return 1 if fails else 0


def main(argv: list[str]) -> int:
    if argv and argv[0] == "--self-test":
        return self_test()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    n = sub.add_parser("needs")
    n.add_argument("paths", nargs="*")
    l = sub.add_parser("line")
    l.add_argument("--body-file", required=True)
    m = sub.add_parser("merge-message")
    m.add_argument("--title", required=True)
    m.add_argument("--body-file", required=True)
    a = ap.parse_args(argv)

    if a.cmd == "needs":
        paths = a.paths or sys.stdin.read().split("\n")
        wanted = needs(paths)
        print("yes: gameplay change, the PR gets a Try it line" if wanted else "no: tools, docs or tests only")
        return 0 if wanted else 1
    body = open(a.body_file, encoding="utf-8").read()
    if a.cmd == "line":
        t = line(body)
        if t:
            print(t)
        return 0 if t else 1
    print(merge_message(a.title, body))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
