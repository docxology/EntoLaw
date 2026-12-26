#!/usr/bin/env python3
"""Thin orchestrator: generate and inject manuscript variables for rendering.

Run automatically by the render pipeline *before* PDF/HTML rendering — the
``z_`` prefix is the name the renderer's hydration step looks for. It writes
``output/data/manuscript_variables.json`` and substitutes every ``{{TOKEN}}``
marker in ``docs/manuscript/*.md`` into ``output/manuscript/`` via the shared
injection helper.

All computation lives in :mod:`src.manuscript_variables`; all injection lives
in :mod:`infrastructure.rendering.manuscript_injection`.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

_PROJECT_ROOT = Path(__file__).resolve().parent.parent
# The renderer passes TEMPLATE_REPO_ROOT so ``import infrastructure`` resolves
# even when this project is a symlink (projects/working/*) whose resolved path
# lies outside the template tree.
_SEARCH_ROOTS = [_PROJECT_ROOT, _PROJECT_ROOT / "src", _PROJECT_ROOT.parent.parent]
_template_root = os.environ.get("TEMPLATE_REPO_ROOT")
if _template_root:
    _SEARCH_ROOTS.append(Path(_template_root))
for _p in _SEARCH_ROOTS:
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from legal_informatics.pipeline_plan import find_template_root  # noqa: E402

_declared_template = find_template_root([_PROJECT_ROOT])
if _declared_template is not None and str(_declared_template) not in sys.path:
    sys.path.insert(0, str(_declared_template))

from src.manuscript_variables import (  # noqa: E402
    compute_and_save,
    synchronize_hydrated_manuscript_files,
)


def main() -> int:
    from infrastructure.rendering.manuscript_injection import (
        write_resolved_manuscript_tree,
    )
    from src.web_export import strip_run_local_figures

    variables, out_path = compute_and_save(_PROJECT_ROOT)
    write_resolved_manuscript_tree(_PROJECT_ROOT, variables)
    synchronize_hydrated_manuscript_files(_PROJECT_ROOT)
    for path in strip_run_local_figures(_PROJECT_ROOT / "output" / "manuscript"):
        print(f"stripped run-local figure reference: {path}")
    print(str(out_path))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
