"""Claim-ledger source oracle: the ``-m live`` network check plus offline drift tests.

The live oracle fetches each claim's ``source_url``, normalizes the page text
with the same :func:`html_to_normalized_text` that defines
``source_text_sha256``, checks the pinned digest when present, and asserts
every recorded quote appears in the normalized text so "verified" is a
re-runnable fact rather than a stored assertion. Skipped by default (the
offline suite must stay network-free); enable with ``uv run pytest -m live``.
Honors ``ENTOLAW_OFFLINE=1`` as an explicit skip.
"""

from __future__ import annotations

import os
import re
import urllib.request
from pathlib import Path
from urllib.error import HTTPError

import pytest

from src.claim_ledger import (
    Claim,
    ClaimVerification,
    html_to_normalized_text,
    load_claims,
    text_sha256,
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]
_CLAIMS = load_claims(PROJECT_ROOT / "data" / "claim_ledger.yaml")


def _normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text).lower()


def source_page_findings(claim: Claim, raw_body: str) -> list[str]:
    """Return every reason ``raw_body`` no longer supports ``claim``."""
    v = claim.verification
    assert v is not None and v.source_url
    findings: list[str] = []
    normalized = html_to_normalized_text(raw_body)
    if v.source_text_sha256:
        actual = text_sha256(normalized)
        if actual != v.source_text_sha256:
            archive = f" (archive: {v.archive_url})" if v.archive_url else ""
            findings.append(
                f"{claim.claim_id}: page-version digest drifted: expected "
                f"{v.source_text_sha256}, fetched {actual}{archive}"
            )
    haystack = _normalize(normalized)
    for quote in v.source_quotes:
        if _normalize(quote) not in haystack:
            findings.append(f"{claim.claim_id}: missing quote {quote!r}")
    return findings


def _fetch_live_source(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "EntoLaw/0.1"})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:  # noqa: S310
            return resp.read().decode("utf-8", errors="replace")
    except HTTPError as error:
        body = error.read().decode("utf-8", errors="replace")
        if error.code == 503 and "scheduled maintenance" in body.lower():
            pytest.skip(f"source temporarily unavailable (HTTP 503 scheduled maintenance): {url}")
        raise


@pytest.mark.live
@pytest.mark.skipif(
    os.environ.get("ENTOLAW_OFFLINE") == "1", reason="offline mode requested"
)
@pytest.mark.parametrize("claim", _CLAIMS, ids=[c.claim_id for c in _CLAIMS])
def test_claim_source_quote_is_live(claim):
    v = claim.verification
    assert v is not None and v.source_url
    raw_body = _fetch_live_source(v.source_url)
    findings = source_page_findings(claim, raw_body)
    assert not findings, "; ".join(findings)


def _fixture_claim(pin: str, quotes: tuple[str, ...]) -> Claim:
    return Claim(
        claim_id="fixture-claim",
        claim="fixture",
        source="fixture",
        anchor="sec:methods",
        verification=ClaimVerification(
            status="verified",
            verified_value="fixture",
            source_url="https://example.org/source",
            source_quote=quotes[0],
            as_of="2026-01-01",
            confidence="high",
            checked="2026-01-01",
            source_quotes=quotes,
            archive_url="https://web.archive.org/web/fixture/https://example.org/source",
            source_text_sha256=pin,
        ),
    )


def test_normalized_page_digest_mismatch_is_reported(tmp_path):
    page = tmp_path / "source.html"
    page.write_text("<html><body><p>Changed wording</p></body></html>", encoding="utf-8")
    claim = _fixture_claim("0" * 64, ("Changed wording",))
    findings = source_page_findings(claim, page.read_text(encoding="utf-8"))
    assert len(findings) == 1
    assert claim.claim_id in findings[0]
    assert "page-version digest drifted" in findings[0]
    assert claim.verification.archive_url in findings[0]


def test_normalized_page_digest_match_quotes_across_markup():
    raw = "<html><body><p>The <em>new</em> wording</p></body></html>"
    digest = text_sha256(html_to_normalized_text(raw))
    claim = _fixture_claim(digest, ("The new wording",))
    assert source_page_findings(claim, raw) == []


def test_normalized_quote_match_reports_missing_quote():
    raw = "<html><body><p>An unrelated page</p></body></html>"
    digest = text_sha256(html_to_normalized_text(raw))
    claim = _fixture_claim(digest, ("A vanished quote",))
    findings = source_page_findings(claim, raw)
    assert findings == [f"{claim.claim_id}: missing quote 'A vanished quote'"]
