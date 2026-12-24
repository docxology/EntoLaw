"""Keep the tracked web export self-contained.

The renderer emits the transmission bookends into the HTML export, and the
integrity strip those bookends reference is a run-local artifact (gitignored
in ``output/figures/``; see ``output/AGENTS.md``). A clone without a render
therefore has a dead link in ``output/web/index.html``. After the web export is
rendered, drop references to those run-local figures so the tracked export only
links to files it actually ships.
"""

from __future__ import annotations

import re
from pathlib import Path

#: Figures produced by the local render but intentionally not tracked.
RUN_LOCAL_FIGURES: tuple[str, ...] = ("transmission_integrity_strip.png",)

_FIGURE_BLOCK_RE = re.compile(r"<figure\b[^>]*>[\s\S]*?</figure>\s*", re.IGNORECASE)


def _run_local_match(text: str, names: tuple[str, ...]) -> bool:
    return any(name in text for name in names)


def strip_run_local_figures(
    web_dir: Path, names: tuple[str, ...] = RUN_LOCAL_FIGURES
) -> list[Path]:
    """Remove references to run-local figures from the web export tree.

    A ``<figure>`` block whose content references a run-local figure is dropped
    whole, and any residual inline link or image element is removed. Markdown
    lines that reference one are removed from the combined manuscript copy.
    Returns the files that changed.
    """
    if not names:
        return []
    changed: list[Path] = []
    for page in sorted(web_dir.rglob("*.html")):
        body = page.read_text(encoding="utf-8")
        updated = _FIGURE_BLOCK_RE.sub(
            lambda match: "" if _run_local_match(match.group(0), names) else match.group(0),
            body,
        )
        for name in names:
            escaped = re.escape(name)
            updated = re.sub(
                rf"<a\b[^>]*{escaped}[^>]*>[\s\S]*?</a>", "", updated, flags=re.IGNORECASE
            )
            updated = re.sub(rf"<img\b[^>]*{escaped}[^>]*/?>", "", updated, flags=re.IGNORECASE)
        if updated != body:
            page.write_text(updated, encoding="utf-8")
            changed.append(page)
    for document in sorted(web_dir.rglob("*.md")):
        body = document.read_text(encoding="utf-8")
        kept = [line for line in body.splitlines(keepends=True) if not _run_local_match(line, names)]
        updated = "".join(kept)
        if updated != body:
            document.write_text(updated, encoding="utf-8")
            changed.append(document)
    return changed
