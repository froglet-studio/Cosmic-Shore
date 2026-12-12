#!/usr/bin/env python3
"""Keep CLAUDE.md short: every Claude session reads it on every turn.

    python3 .froglet/tools/check_claude_md_size.py               # exit 1 when CLAUDE.md is over its budget
    python3 .froglet/tools/check_claude_md_size.py --self-test   # proves the gate fires

WHY. CLAUDE.md is loaded into every session's context and re-read on every turn, so each byte is paid for by every
collaborator, every turn, and long instruction files are followed less reliably. It had grown to 74 KB by 2026-12-03,
when its long sections moved word for word into topic files under Docs/claude/ and it came down to about 15.6 KB (budget 17 KB).

THE RULE. A new rule goes in its topic file under Docs/claude/ (or its skill), with at most one line in CLAUDE.md.
When this gate fails, move the longest passage out rather than raising the budget. Raise BUDGET_BYTES only with the
team's yes, in the same commit, saying why.

A READER: it writes nothing.
"""
import os
import sys
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
BUDGET_BYTES = 17_000


def check(path: str, budget: int = BUDGET_BYTES) -> list[str]:
    size = os.path.getsize(path)
    if size <= budget:
        return []
    return [f"{os.path.basename(path)} is {size:,} bytes, over its {budget:,}-byte budget by {size - budget:,}. "
            "Move the longest passage into its topic file under Docs/claude/ and leave one line pointing at it."]


def self_test() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        p = os.path.join(tmp, 'CLAUDE.md')
        with open(p, 'w', encoding='utf-8') as fh:
            fh.write('x' * 100)
        ok = check(p, budget=100) == []
        with open(p, 'w', encoding='utf-8') as fh:
            fh.write('x' * 101)
        fires = len(check(p, budget=100)) == 1
    if ok and fires:
        print('check_claude_md_size self-test: OK (passes at the budget, fires one byte over)')
        return 0
    print(f'check_claude_md_size self-test: FAIL (at budget passes={ok}, over budget fires={fires})')
    return 1


def main() -> int:
    if '--self-test' in sys.argv[1:]:
        return self_test()
    path = os.path.join(ROOT, 'CLAUDE.md')
    failures = check(path)
    for f in failures:
        print(f'FAIL  {f}')
    if not failures:
        print(f'CLAUDE.md size: OK ({os.path.getsize(path):,} of {BUDGET_BYTES:,} bytes)')
    return 1 if failures else 0


if __name__ == '__main__':
    sys.exit(main())
