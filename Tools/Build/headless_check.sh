#!/usr/bin/env bash
# The one headless entry point (Docs/Testing/HEADLESS.md). The list of layers lives in headless_check.py.
cd "$(git -C "$(dirname "$0")" rev-parse --show-toplevel)" && exec python3 Tools/Build/headless_check.py "$@"
