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

import json
import re
import shutil
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

from src.web_bookends import restore_bookends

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


_SECTION = re.compile(r"manuscript__([0-9]{2}_[a-z0-9_]+)~[0-9a-f]{64}\.html")


def _unique_urls(pairs: list[tuple[str, str]]) -> dict[str, str]:
    urls = dict(pairs)
    if not urls or len(urls) != len(pairs):
        raise ValueError("missing or duplicate section stem")
    for stem, name in pairs:
        match = _SECTION.fullmatch(name) if isinstance(name, str) else None
        if not match or match[1] != stem:
            raise ValueError(f"invalid section filename for {stem}")
    return urls


def _section_names(web: Path, manifest: Path) -> dict[str, str]:
    urls = json.loads(manifest.read_bytes(), object_pairs_hook=_unique_urls)
    if not isinstance(urls, dict):
        raise ValueError("section URLs must be a JSON object")
    names = {}
    for page in sorted(web.iterdir()):
        if not page.name.lower().endswith(".html"):
            continue
        if page.is_symlink() or not page.is_file() or page.stat().st_nlink != 1:
            raise ValueError(f"expected an independent regular page: {page.name}")
        if page.name == "index.html":
            names[page.name] = page.name
            continue
        match = _SECTION.fullmatch(page.name)
        if not match or match[1] not in urls:
            raise ValueError(f"unknown section page: {page.name}")
        public = urls[match[1]]
        if public in names.values() or (page.name != public and (web / public).exists()):
            raise ValueError(f"ambiguous section or public filename collision: {public}")
        names[page.name] = public
    if set(names.values()) != {"index.html", *urls.values()}:
        raise ValueError("incomplete web export")
    return names


class _SectionLinks(HTMLParser):
    """Edit only local section URLs in actual start tags, preserving the other bytes."""

    def __init__(self, body: str, names: dict[str, str]) -> None:
        super().__init__(convert_charrefs=False)
        self.names = names
        self.offsets = [0, *(m.end() for m in re.finditer("\n", body))]
        self.edits: list[tuple[int, int, str]] = []
        self.feed(body)
        self.close()

    def handle_starttag(self, tag, attrs):
        raw = self.get_starttag_text()
        line, column = self.getpos()
        keys = [key for key, _ in attrs]
        for key, value in attrs:
            if key not in ("href", "src") or not value:
                continue
            ref = urlsplit(value)
            name = unquote(ref.path).removeprefix("./")
            if ref.scheme or ref.netloc or not Path(name).name.lower().startswith("manuscript__"):
                continue
            if keys.count(key) != 1 or name not in self.names or raw.count(name) != 1:
                raise ValueError(f"unknown or ambiguous section link in {tag}")
            position = raw.index(name)
            if not re.search(rf"\s{key}\s*=\s*[\"']?(?:\./)?\Z", raw[:position], re.I):
                raise ValueError("section URL is encoded or embedded in a different attribute")
            start = self.offsets[line - 1] + column + position
            self.edits.append((start, start + len(name), self.names[name]))


def _public_page(page: Path, names: dict[str, str]) -> bytes:
    body = page.read_bytes().decode("utf-8")
    if not body.strip():
        raise ValueError(f"empty HTML page: {page.name}")
    body = _strip_html(body, RUN_LOCAL_FIGURES + RUN_LOCAL_ASSETS)
    parser = _SectionLinks(body, names)
    for start, end, replacement in reversed(parser.edits):
        body = body[:start] + replacement + body[end:]
    return body.encode("utf-8")


def ensure_web_figure_link(project_root: Path) -> Path:
    """Replace only a disposable renderer copy of the project figures."""
    output = project_root.resolve(strict=True) / "output"
    source, web = output / "figures", output / "web"
    if output.is_symlink() or web.is_symlink() or source.is_symlink() or not source.is_dir():
        raise ValueError("expected local output, web and figure directories")
    web.mkdir(exist_ok=True)
    link = web / "figures"
    if any(p.is_symlink() or not p.is_file() for p in source.iterdir()):
        raise ValueError("unexpected item in project figures")
    if link.is_symlink():
        if link.readlink() != Path("../figures"):
            raise ValueError("unexpected web figure link")
        return link
    if link.exists():
        if not link.is_dir():
            raise ValueError("web figure path is occupied")
        copies = list(link.iterdir())
        for child in copies:
            original = source / child.name
            if (
                child.is_symlink()
                or original.is_symlink()
                or not child.is_file()
                or not original.is_file()
                or child.read_bytes() != original.read_bytes()
            ):
                raise ValueError(f"unexpected asset in web figures: {child.name}")
        for child in copies:
            child.unlink()
        link.rmdir()
    try:
        link.symlink_to(Path("../figures"), target_is_directory=True)
    except OSError:
        shutil.copytree(source, link)
    return link


def finalize_web_export(project_root: Path) -> list[Path]:
    """Validate all input pages before writing their stable local names."""
    root = project_root.resolve(strict=True)
    web = root / "output/web"
    manifest = root / "config/web_section_urls.json"
    if web.resolve(strict=True) != web or manifest.resolve(strict=True) != manifest:
        raise ValueError("linked web export or manifest")
    names = _section_names(web, manifest)
    pages = [(web / old, web / new, _public_page(web / old, names)) for old, new in names.items()]
    markdown = web / "_combined_manuscript.md"
    if markdown.is_symlink() or not markdown.is_file() or markdown.stat().st_nlink != 1:
        raise ValueError("expected an independent combined manuscript")
    lines = markdown.read_bytes().decode("utf-8").splitlines(keepends=True)
    combined = "".join(
        line for line in lines if not _run_local_match(line, RUN_LOCAL_FIGURES + RUN_LOCAL_ASSETS)
    )
    pages = [
        (old, new, restore_bookends(data, combined) if new.name == "index.html" else data)
        for old, new, data in pages
    ]
    pages.append((markdown, markdown, combined.encode("utf-8")))
    link = ensure_web_figure_link(root)
    changed = []
    for old, public, data in pages:
        if old != public:
            with public.open("xb") as out:
                out.write(data)
            changed.append(public)
        elif old.read_bytes() != data:
            old.write_bytes(data)
            changed.append(public)
    for old, public, _ in pages:
        if old != public:
            old.unlink()
    return [*changed, link]
