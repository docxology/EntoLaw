"""Real filesystem regressions for local rendering and stable public links."""

from __future__ import annotations

import json

import pytest

from src.web_bookends import restore_bookends
from src.web_export import ensure_web_figure_link, finalize_web_export


def _name(stem, digit):
    return f"manuscript__{stem}~{digit * 64}.html"


STEMS = ("00_abstract", "01_intro")
PUBLIC = {stem: _name(stem, "a") for stem in STEMS}


BOOKENDS = (
    '<h1 class="unnumbered unlisted" id="beginning-of-transmission">BEGINNING OF TRANSMISSION</h1>',
    '<h3 class="unnumbered unlisted" id="release-metadata">Release metadata</h3>',
    '<h3 class="unnumbered unlisted" id="how-to-verify">How to verify</h3>',
    '<h1 class="unnumbered unlisted" id="end-of-transmission">END OF TRANSMISSION</h1>',
)
BLOCKS = (
    "<p><strong>State:</strong> pending</p>",
    '<div class="table-scroll"><table><thead><tr><th>Field</th><th>Value</th>'
    "</tr></thead></table></div>",
    "<ul><li>Scan <strong>Integrity</strong> QR</li></ul>",
    "<p><strong>Release:</strong> pending</p>",
)
COMMANDS = (
    r"\section*{BEGINNING OF TRANSMISSION}\label{beginning-of-transmission}",
    r"\subsubsection*{Release metadata}",
    r"\subsubsection*{How to verify}",
    r"\section*{END OF TRANSMISSION}\label{end-of-transmission}",
)
TEX = "".join("```{=latex}\n" + cmd + "\n```\n\n" for cmd in COMMANDS)
LEGACY = (
    "# BEGINNING OF TRANSMISSION {#beginning-of-transmission .unnumbered .unlisted}\n"
    "### Release metadata {.unnumbered .unlisted}\n"
    "### How to verify {.unnumbered .unlisted}\n"
    "# END OF TRANSMISSION {#end-of-transmission .unnumbered .unlisted}\n"
)


def _blocks(with_headings=False, eol="\n"):
    body = [f"<!-- {BLOCKS[0]} -->", "<main>"]
    for title, block in zip(BOOKENDS, BLOCKS, strict=True):
        if with_headings:
            body.append(title)
        body.append(block)
    return eol.join([*body, "</main>"])


def _render(root, digit="b"):
    web = root / "output/web"
    web.mkdir(parents=True)
    (root / "config").mkdir()
    (root / "config/web_section_urls.json").write_text(json.dumps(PUBLIC))
    figures = root / "output/figures"
    figures.mkdir()
    (figures / "one.svg").write_text("<svg/>")
    (web / "figures").mkdir()
    (web / "figures/one.svg").write_text("<svg/>")
    first, second = (_name(stem, digit) for stem in STEMS)
    (web / "index.html").write_text(
        f"π\r\n<a href='./{first}?v=1#start'>start</a>"
        f'<a href="https://example.org/{second}">elsewhere</a>'
        f'<code>{first}</code><script>const value="{second}"</script>'
        '<script src="assets/source-web-fonts.js"></script>'
        + _blocks(eol="\r\n")
    )
    (web / first).write_text(
        f'<a id="start" HREF="{second}#end">next</a><img src="figures/one.svg">'
    )
    (web / second).write_text(f'<a id="end" href="{first}#start">previous</a>')
    (web / "_combined_manuscript.md").write_text(
        "keep\n![stamp](figures/transmission_integrity_strip.png)\n" + TEX
    )
    (web / "unrelated.dat").write_text("untouched")
    return web


def _snapshot(web):
    return {
        p.relative_to(web): p.readlink() if p.is_symlink() else p.read_bytes()
        for p in web.rglob("*")
        if p.is_file() or p.is_symlink()
    }


def test_manifest_matches_the_public_pages(project_root):
    urls = json.loads((project_root / "config/web_section_urls.json").read_bytes())
    web = project_root / "output/web"
    assert set(urls.values()) == {page.name for page in web.glob("manuscript__*.html")}
    for stem, name in urls.items():
        assert (project_root / f"docs/manuscript/{stem}.md").is_file()
        assert name.startswith(f"manuscript__{stem}~")


@pytest.mark.parametrize("digit", ["b", "c"])
def test_finalizer_preserves_section_urls_and_original_text(tmp_path, digit):
    web = _render(tmp_path, digit)
    first, second = PUBLIC.values()
    finalize_web_export(tmp_path)
    assert {p.name for p in web.glob("*.html")} == {"index.html", first, second}
    assert (web / "index.html").read_bytes().decode() == (
        f"π\r\n<a href='./{first}?v=1#start'>start</a>"
        f'<a href="https://example.org/{_name(STEMS[1], digit)}">elsewhere</a>'
        f"<code>{_name(STEMS[0], digit)}</code>"
        f'<script>const value="{_name(STEMS[1], digit)}"</script>'
        + _blocks(with_headings=True, eol="\r\n")
    )
    assert f'HREF="{second}#end"' in (web / first).read_text()
    assert f'href="{first}#start"' in (web / second).read_text()
    assert (web / "figures/one.svg").read_text() == "<svg/>"
    assert (web / "unrelated.dat").read_text() == "untouched"
    assert (web / "_combined_manuscript.md").read_text() == "keep\n" + TEX
    before = _snapshot(web)
    finalize_web_export(tmp_path)
    assert before == _snapshot(web)


@pytest.mark.parametrize(
    "case",
    [
        "duplicate",
        "unknown",
        "missing",
        "collision",
        "symlink",
        "hardlink",
        "link",
        "path",
        "empty",
        "asset",
        "manifest",
        "stem",
        "wrong-figure-link",
        "manifest-symlink",
        "combined-link",
        "extra",
        "escape",
        "duplicate-key",
        "encoded",
        "two-hrefs",
        "linked-asset",
        "occupied-figures",
        "linked-figures",
    ],
)
def test_preflight_rejects_inconsistent_exports_without_changes(tmp_path, case):
    web = _render(tmp_path)
    manifest = tmp_path / "config/web_section_urls.json"
    first = web / _name(STEMS[0], "b")
    target = tmp_path / "canary"
    target.write_text("preserved")
    if case == "duplicate":
        (web / _name(STEMS[0], "c")).write_text("duplicate")
    elif case == "unknown":
        (web / _name("02_unknown", "c")).write_text("unknown")
    elif case == "missing":
        first.unlink()
    elif case == "collision":
        (web / PUBLIC[STEMS[0]]).write_text("existing")
    elif case == "symlink":
        first.unlink()
        first.symlink_to(target)
    elif case == "hardlink":
        first.unlink()
        first.hardlink_to(target)
    elif case == "link":
        first.write_text(f'<a href="{_name("02_unknown", "c")}">unknown</a>')
    elif case == "encoded":
        encoded = first.name.replace("__", "%5F%5F")
        first.write_text(f'<a title="{first.name}" href="{encoded}">encoded</a>')
    elif case == "two-hrefs":
        first.write_text(f'<a href="{first.name}" href="#dup">ambiguous</a>')
    elif case == "linked-asset":
        (web / "figures/linked").symlink_to(target)
    elif case == "occupied-figures":
        (web / "figures/one.svg").unlink()
        (web / "figures").rmdir()
        (web / "figures").write_text("preserved")
    elif case == "linked-figures":
        (web.parent / "figures/foreign").symlink_to(target)
    elif case == "path":
        first.write_text(f'<a href="../{first.name}">outside</a>')
    elif case == "empty":
        first.write_text("")
    elif case == "asset":
        (web / "figures/unrelated").write_text("preserved")
    elif case == "manifest":
        manifest.write_text("[]")
    elif case == "stem":
        manifest.write_text(json.dumps({STEMS[0]: PUBLIC[STEMS[1]]}))
    elif case == "wrong-figure-link":
        (web / "figures/one.svg").unlink()
        (web / "figures").rmdir()
        (web / "figures").symlink_to(tmp_path)
    elif case == "manifest-symlink":
        manifest.unlink()
        manifest.symlink_to(target)
    elif case == "combined-link":
        (web / "_combined_manuscript.md").unlink()
        (web / "_combined_manuscript.md").symlink_to(target)
    elif case == "extra":
        (web / "unrelated.html").write_text("preserved")
    elif case == "escape":
        manifest.write_text(json.dumps({STEMS[0]: "../canary"}))
    else:
        entry = json.dumps(PUBLIC)[1:-1]
        manifest.write_text("{" + entry + "," + entry + "}")
    before = _snapshot(web)
    with pytest.raises(ValueError):
        finalize_web_export(tmp_path)
    assert before == _snapshot(web)
    assert target.read_text() == "preserved"


def test_linked_web_directory_is_not_a_target(tmp_path):
    web = _render(tmp_path)
    outside = web.rename(tmp_path / "outside")
    web.symlink_to(outside)
    before = _snapshot(outside)
    with pytest.raises(ValueError):
        finalize_web_export(tmp_path)
    with pytest.raises(ValueError):
        ensure_web_figure_link(tmp_path)
    assert before == _snapshot(outside)


@pytest.mark.parametrize("markdown", [LEGACY, TEX])
def test_bookends_preserve_source_and_other_pages(tmp_path, markdown):
    web = _render(tmp_path, digit="a")
    md = web / "_combined_manuscript.md"
    md.write_text(markdown)
    index = web / "index.html"
    index.write_text(_blocks())
    before = _snapshot(web)
    finalize_web_export(tmp_path)
    assert index.read_text() == _blocks(with_headings=True)
    for path in [md, *web.glob("manuscript__*.html")]:
        assert before[path.relative_to(web)] == path.read_bytes()
    before = _snapshot(web)
    finalize_web_export(tmp_path)
    assert before == _snapshot(web)


def test_public_index_has_each_heading_exactly_once(project_root):
    web = project_root / "output/web"
    page = (web / "index.html").read_bytes()
    for heading in BOOKENDS:
        assert page.count(heading.encode()) == 1
    assert restore_bookends(page, (web / "_combined_manuscript.md").read_text()) == page


@pytest.mark.parametrize(
    ("html", "markdown"),
    [
        (_blocks(), None),
        (_blocks(), ""),
        (_blocks(), "missing headings\n"),
        (_blocks(), TEX + TEX),
        (_blocks(), TEX + LEGACY),
        (_blocks(), TEX.replace(COMMANDS[1], "")),
        (_blocks(), TEX.replace("beginning-of-transmission", "renamed")),
        (_blocks(), TEX.replace("How to verify", "How To Verify")),
        (_blocks(), TEX.replace("subsubsection", "section")),
        (_blocks(), TEX.replace(COMMANDS[1], COMMANDS[2])),
        (_blocks().replace(BLOCKS[1], ""), TEX),
        (_blocks().replace(BLOCKS[1], BLOCKS[1] * 2), TEX),
        (_blocks().replace(BLOCKS[2], "").replace("</main>", BLOCKS[2] + "</main>"), TEX),
        (_blocks().replace("<main>", "<aside>"), TEX),
        ('<span id="release-metadata"></span>' + _blocks(), TEX),
        ('<a name="how-to-verify"></a>' + _blocks(), TEX),
        (BOOKENDS[1] + _blocks(with_headings=True), TEX),
        (_blocks(with_headings=True).replace("How to verify", "wrong"), TEX),
    ],
)
def test_reject_damaged_bookends_before_any_writes(tmp_path, html, markdown):
    web = _render(tmp_path)
    (web / "index.html").write_text(html)
    md = web / "_combined_manuscript.md"
    if markdown is None:
        md.unlink()
    else:
        md.write_text(markdown)
    before = _snapshot(web)
    with pytest.raises(ValueError, match="bookend|fragment|combined manuscript"):
        finalize_web_export(tmp_path)
    assert before == _snapshot(web)
    assert not (web / "figures").is_symlink()
