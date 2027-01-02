"""Verify archive identity against published records and the draft edition date."""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path
from typing import Any


def doi_from_zenodo(data: dict[str, Any]) -> str | None:
    """Identify a single explicit link to the concept record."""
    items = data.get("related_identifiers")
    if not isinstance(items, list):
        return None
    parents = [
        item.get("identifier") for item in items if isinstance(item, dict)
        and item.get("scheme") == "doi" and item.get("relation") == "isVersionOf"
    ]
    return parents[0] if len(parents) == 1 and isinstance(parents[0], str) else None


def check_archive(root: Path, archive: dict[str, Any], repository: str) -> list[str]:
    """Bind the manuscript archive to one published entry in the local ledger."""
    path = root / "output/data/publication_ledger.json"
    ledger = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
    entries = ledger.get("releases") if isinstance(ledger, dict) else None
    if not isinstance(entries, list) or ledger.get("schema") != "template-publication-ledger-v1":
        return ["missing or invalid publication ledger"]
    tag = f"v{archive.get('zenodo_version')}"
    records = [
        e for e in entries if isinstance(e, dict) and e.get("tag") == tag
        and e.get("github_repo") == repository and e.get("pairing_valid") is True
        and e.get("dry_run") is False and e.get("sandbox") is False
    ]
    if len(records) != 1:
        return ["archived edition requires one matching production record in the publication ledger"]
    doi = records[0].get("doi")
    prefix = "10.5281/zenodo."
    if not isinstance(doi, str) or not doi.startswith(prefix) or not doi[len(prefix):].isdecimal():
        return ["invalid Zenodo DOI in the publication ledger"]
    url = f"https://zenodo.org/records/{doi[len(prefix):]}"
    if archive.get("version_doi") != doi or archive.get("version_record") != url:
        return ["archived DOI or record URL disagrees with the publication ledger"]
    return []


def check_draft_date(paper: dict[str, Any], codemeta: dict[str, Any], version: str) -> list[str]:
    """Require a real edition date consistent with calendar versioning."""
    try:
        day = date.fromisoformat(str(paper.get("date")))
    except ValueError:
        return ["invalid draft date"]
    if str(codemeta.get("dateModified")) != day.isoformat() or version.split(".")[:3] != day.isoformat().split("-"):
        return ["draft date disagrees with CodeMeta or the calendar version"]
    return []
