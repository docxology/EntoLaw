#!/usr/bin/env python3
from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
for _p in (PROJECT_ROOT, PROJECT_ROOT / "src"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from src.web_export import (  # noqa: E402
    ensure_web_figure_link as _ensure_web_figure_link,
    finalize_web_export,
    strip_run_local_figures as strip_run_local_figures,
    strip_run_local_web_assets as strip_run_local_web_assets,
)


def ensure_web_figure_link(project_root: Path = PROJECT_ROOT) -> Path:
    return _ensure_web_figure_link(project_root)


def main() -> int:
    for path in finalize_web_export(PROJECT_ROOT):
        print(path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
