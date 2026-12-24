"""Keep tracked exports self-contained.

The renderer emits the transmission bookends into the HTML/LaTeX exports, the
integrity strip those bookends reference is a run-local artifact (gitignored in
``output/figures/``; see ``output/AGENTS.md``), and the web export loads a
run-local font bundle from the gitignored ``output/web/assets/``. A clone
without a render therefore has dead links in ``output/web/index.html`` and an
unbuildable ``output/pdf/_combined_manuscript.tex``. After rendering, drop
references to those run-local assets so every tracked artifact only links to
files it actually ships.
"""

from __future__ import annotations

import re
from pathlib import Path

#: Figures produced by the local render but intentionally not tracked.
RUN_LOCAL_FIGURES: tuple[str, ...] = ("transmission_integrity_strip.png",)

#: Web assets produced by the local render but intentionally not tracked.
RUN_LOCAL_ASSETS: tuple[str, ...] = ("source-web-fonts.js",)

_FIGURE_BLOCK_RE = re.compile(r"<figure\b[^>]*>[\s\S]*?</figure>\s*", re.IGNORECASE)
_LATEX_FIGURE_RE = re.compile(
    r"\\begin\{figure\*?\}[\s\S]*?\\end\{figure\*?\}\s*"
)


def _run_local_match(text: str, names: tuple[str, ...]) -> bool:
    return any(name in text for name in names)


def _strip_html(text: str, names: tuple[str, ...]) -> str:
    updated = _FIGURE_BLOCK_RE.sub(
        lambda match: "" if _run_local_match(match.group(0), names) else match.group(0),
        text,
    )
    for name in names:
        escaped = re.escape(name)
        updated = re.sub(
            rf"<script\b[^>]*{escaped}[^>]*>[\s\S]*?</script>\s*",
            "",
            updated,
            flags=re.IGNORECASE,
        )
        updated = re.sub(
            rf"<link\b[^>]*{escaped}[^>]*/?>\s*", "", updated, flags=re.IGNORECASE
        )
        updated = re.sub(
            rf"<a\b[^>]*{escaped}[^>]*>[\s\S]*?</a>", "", updated, flags=re.IGNORECASE
        )
        updated = re.sub(
            rf"<img\b[^>]*{escaped}[^>]*/?>", "", updated, flags=re.IGNORECASE
        )
    return updated


def _strip_latex(text: str, names: tuple[str, ...]) -> str:
    updated = _LATEX_FIGURE_RE.sub(
        lambda match: "" if _run_local_match(match.group(0), names) else match.group(0),
        text,
    )
    kept = [line for line in updated.splitlines(keepends=True) if not _run_local_match(line, names)]
    return "".join(kept)


def strip_run_local_references(
    directory: Path, names: tuple[str, ...] = RUN_LOCAL_FIGURES
) -> list[Path]:
    """Remove references to run-local assets from a build output tree.

    HTML drops a ``<figure>`` block or standalone ``<script>``/``<link>``/
    ``<a>``/``<img>`` whose content references one of ``names``. LaTeX drops
    the enclosing ``figure`` environment, and Markdown/LaTeX drop any residual
    line that still names one. Returns the files that changed.
    """
    if not names:
        return []
    changed: list[Path] = []
    for page in sorted(directory.rglob("*.html")):
        body = page.read_text(encoding="utf-8")
        updated = _strip_html(body, names)
        if updated != body:
            page.write_text(updated, encoding="utf-8")
            changed.append(page)
    for document in sorted(directory.rglob("*.md")):
        body = document.read_text(encoding="utf-8")
        kept = [line for line in body.splitlines(keepends=True) if not _run_local_match(line, names)]
        updated = "".join(kept)
        if updated != body:
            document.write_text(updated, encoding="utf-8")
            changed.append(document)
    for document in sorted(directory.rglob("*.tex")):
        body = document.read_text(encoding="utf-8")
        updated = _strip_latex(body, names)
        if updated != body:
            document.write_text(updated, encoding="utf-8")
            changed.append(document)
    return changed


def strip_run_local_figures(
    directory: Path, names: tuple[str, ...] = RUN_LOCAL_FIGURES
) -> list[Path]:
    """Backward-compatible name for stripping run-local figure references."""
    return strip_run_local_references(directory, names)


def strip_run_local_web_assets(
    directory: Path, names: tuple[str, ...] = RUN_LOCAL_ASSETS
) -> list[Path]:
    """Strip references to run-local web assets (the font bundle)."""
    return strip_run_local_references(directory, names)
