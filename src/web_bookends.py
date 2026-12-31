"""Recover EntoLaw's public heading links from the renderer's combined manuscript."""

import re
from html.parser import HTMLParser

# The web writer skips raw LaTeX. Match each omitted heading to the start of
# its following block, without serializing or rewriting the rest of the page.
_BLOCKS = (
    ("h1", "beginning-of-transmission", r"<p><strong>State:</strong>"),
    (
        "h3",
        "release-metadata",
        r'<div class="table-scroll"[^>]*><table[^>]*>\s*'
        r"(?:<colgroup>\s*(?:<col [^>]*>\s*)+</colgroup>\s*)?"
        r"<thead>\s*<tr>\s*<th>Field</th>\s*<th>Value</th>",
    ),
    ("h3", "how-to-verify", r"<ul>\s*<li>Scan <strong>Integrity</strong> QR"),
    ("h1", "end-of-transmission", r"<p><strong>Release:</strong>"),
)
_LATEX = re.compile(
    r"^```\{=latex\}\n\\(section|subsubsection)\*\{([A-Za-z ]+)\}"
    r"(?:\\label\{([a-z-]+)\})?\n```$",
    re.MULTILINE,
)
_MARKDOWN = re.compile(
    r"^(#|###) ([A-Za-z ]+) \{(?:#([a-z-]+) )?\.unnumbered \.unlisted\}$",
    re.MULTILINE,
)


def _headings(combined: str) -> list[tuple[str, str, str]]:
    """Require one complete, ordered set from a current or archived render."""
    combined = combined.replace("\r\n", "\n")
    latex = _LATEX.findall(combined)
    markdown = _MARKDOWN.findall(combined)
    if (latex and markdown) or len(latex or markdown) != len(_BLOCKS):
        raise ValueError("missing or ambiguous bookend headings")
    result = []
    for (tag, anchor, pattern), (level, title, label) in zip(
        _BLOCKS, latex or markdown, strict=True
    ):
        words = anchor.replace("-", " ")
        expected = words.upper() if tag == "h1" else words.capitalize()
        if (
            tag != ("h1" if level in ("section", "#") else "h3")
            or title != expected
            or label != (anchor if tag == "h1" else "")
        ):
            raise ValueError("bookend heading differs from its public fragment")
        node = f'<{tag} class="unnumbered unlisted" id="{anchor}">{title}</{tag}>'
        result.append((anchor, pattern, node))
    return result


class _Positions(HTMLParser):
    """Restrict insertion points to actual start tags in the main content."""

    def __init__(self, html: str) -> None:
        super().__init__()
        self.offsets = [0, *(m.end() for m in re.finditer("\n", html))]
        self.starts: set[int] = set()
        self.identifiers: list[str] = []
        self.in_main = False
        self.feed(html)
        self.close()

    def handle_starttag(self, tag, attrs):
        if tag == "main":
            self.in_main = True
        if self.in_main:
            row, col = self.getpos()
            self.starts.add(self.offsets[row - 1] + col)
        for key, value in attrs:
            if key == "id" or (tag == "a" and key == "name"):
                self.identifiers.append(value)

    def handle_endtag(self, tag):
        if tag == "main":
            self.in_main = False


def restore_bookends(index: bytes, combined: str) -> bytes:
    """Validate the public index and restore only missing bookend headings."""
    html = index.decode("utf-8")
    headings = _headings(combined)
    parsed = _Positions(html)
    insertions = []
    previous = -1
    eol = "\r\n" if "\r\n" in html else "\n"
    for anchor, pattern, node in headings:
        starts = [m.start() for m in re.finditer(pattern, html) if m.start() in parsed.starts]
        if len(starts) != 1 or starts[0] <= previous:
            raise ValueError("missing, ambiguous or misplaced bookend block")
        previous = starts[0]
        if anchor in parsed.identifiers:
            if parsed.identifiers.count(anchor) != 1 or not html.endswith(
                node + eol, 0, previous
            ):
                raise ValueError("conflicting public fragment")
        else:
            insertions.append((previous, node + eol))
    for offset, node in reversed(insertions):
        html = html[:offset] + node + html[offset:]
    return html.encode("utf-8")
