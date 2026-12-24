#!/usr/bin/env python3
from __future__ import annotations

import shutil
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
for _p in (PROJECT_ROOT, PROJECT_ROOT / "src"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from src.web_export import (  # noqa: E402
    strip_run_local_figures,
    strip_run_local_web_assets,
)


def ensure_web_figure_link(project_root: Path = PROJECT_ROOT) -> Path:
    figures_dir = project_root / "output" / "figures"
    web_dir = project_root / "output" / "web"
    web_figures = web_dir / "figures"

    if not figures_dir.exists():
        raise FileNotFoundError(f"missing figure output directory: {figures_dir}")
    web_dir.mkdir(parents=True, exist_ok=True)

    if web_figures.is_symlink():
        if web_figures.resolve() == figures_dir.resolve():
            return web_figures
        web_figures.unlink()
    elif web_figures.exists():
        if web_figures.is_dir():
            shutil.rmtree(web_figures)
        else:
            web_figures.unlink()

    try:
        web_figures.symlink_to(Path("..") / "figures", target_is_directory=True)
    except OSError:
        shutil.copytree(figures_dir, web_figures)
    return web_figures


def main() -> int:
    link = ensure_web_figure_link()
    for path in strip_run_local_figures(link.parent):
        print(path)
    for path in strip_run_local_web_assets(link.parent):
        print(path)
    print(link)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
