# entolaw-size-ok: project-specific manuscript-variable generator over the declared registries.
"""Manuscript variable generation for the EntoLaw project.

Generates a flat ``dict[str, str]`` of ``UPPERCASE_KEY → value`` for
``{{TOKEN}}`` substitution in manuscript markdown. Every prose number in the
manuscript that references the field (counts of roles, cases, statutes,
species, institutions, milestones, interconnections) is generated here so the
manuscript and the registries cannot drift. The closure test
``tests/test_manuscript_variables.py::test_all_manuscript_tokens_are_generated``
fails CI if any prose token is unbacked.
"""

from __future__ import annotations
import hashlib
import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path

import yaml

from legal_informatics.figure_captions import caption_tokens as _caption_tokens
from legal_informatics.manuscript_variables import receipt_python_version
from legal_informatics.coding_review import analyze_coding_review
from legal_informatics.coding_review_outputs import coding_review_variables
from legal_informatics.coding_review_figures import coding_review_figures_block
from legal_informatics.graphical_abstract import analyze_graphical_abstract
from legal_informatics.graphical_abstract_outputs import graphical_abstract_block, graphical_abstract_markdown

from . import (
    case_candidate_metrics,
    cases,
    institutions,
    interconnections,
    metrics,
    roles,
    species,
    statutes,
    viz,
)
from .figure_caption_records import FIGURE_CAPTIONS


def _project_declaration_requested(project_root: Path, name: str) -> bool:
    """Require the project declaration; let generic roots opt in explicitly."""
    declaration = project_root / "config" / name
    return (
        project_root.resolve() == Path(__file__).resolve().parents[1]
        or declaration.exists()
        or declaration.is_symlink()
    )


def generate_variables(project_root: Path) -> dict[str, str]:
    """Generate the full manuscript variable set."""
    from . import claim_ledger

    m = metrics.compute()
    variables: dict[str, str] = {}

    # ── Headline registry counts (single source of truth) ──────────────────
    variables["ROLE_COUNT"] = str(m.role_count)
    variables["CASE_COUNT"] = str(m.case_count)
    variables["ROLES_WITH_CASE_LAW"] = str(m.roles_with_case_law)
    variables["STATUTE_COUNT"] = str(m.statute_count)
    variables["CATEGORY_COUNT"] = str(m.category_count)
    variables["SPECIES_COUNT"] = str(m.species_count)
    variables["INSTITUTION_COUNT"] = str(m.institution_count)
    variables["MILESTONE_COUNT"] = str(m.milestone_count)
    variables["TIMELINE_SPAN_YEARS"] = str(m.timeline_span_years)
    variables["INTERCONNECTION_COUNT"] = str(m.interconnection_count)
    variables["REGISTRY_COUNT"] = str(len(viz.REGISTRIES))
    variables["CLAIM_LEDGER_COUNT"] = str(claim_ledger.claim_count(project_root))
    variables["JURISDICTION_COUNT"] = str(
        sum(1 for v in m.statutes_by_jurisdiction.values() if v > 0)
    )
    variables["FIGURE_COUNT"] = str(viz.figure_count())

    # ── Case-candidate leads: unreviewed CourtListener search hits ─────────
    # Every token here comes from `src.case_candidate_metrics`, never from
    # `src.case_candidates` directly (see `docs/CASE_CANDIDATES.md`'s
    # "Surfaced, never promoted" section): the manuscript may report how many
    # unreviewed leads exist and where, but never treats one as a finding.
    variables["CANDIDATE_TOTAL_COUNT"] = str(
        case_candidate_metrics.total_candidate_count(project_root)
    )
    variables["CANDIDATE_ISSUE_COUNT"] = str(
        case_candidate_metrics.issue_count_with_candidates(project_root)
    )
    variables["LEGAL_ISSUE_COUNT"] = str(
        case_candidate_metrics.declared_legal_issue_count(project_root)
    )
    variables["CANDIDATE_QUERY_COUNT"] = str(
        case_candidate_metrics.declared_query_count(project_root)
    )

    coverage = metrics.role_coverage_matrix()
    for role in roles.all_roles():
        prefix = role.slug.upper()
        cov = coverage[role.slug]
        variables[f"{prefix}_CASE_COUNT"] = str(cov["cases"])
        variables[f"{prefix}_STATUTE_COUNT"] = str(cov["statutes"])
        variables[f"{prefix}_SPECIES_COUNT"] = str(cov["species"])
        variables[f"{prefix}_MILESTONE_COUNT"] = str(cov["milestones"])

    # ── Key citation anchors (string-typed; never re-typed in prose) ───────
    variables["DAUBERT_CITATION"] = cases.find("daubert").citation
    variables["FRYE_CITATION"] = cases.find("frye").citation
    variables["ALMOND_CITATION"] = cases.find("almond_alliance").citation
    variables["HOMEBUILDERS_CITATION"] = cases.find("home_builders_babbitt").citation
    variables["CHAKRABARTY_CITATION"] = cases.find("chakrabarty").citation
    variables["KEARRY_CITATION"] = cases.find("kearry_pattinson").citation
    variables["GOFF_CITATION"] = cases.find("goff_kilts").citation
    variables["ESA_CITATION"] = statutes.find("esa").citation
    variables["PPA_CITATION"] = statutes.find("plant_protection_act").citation
    variables["LACEY_CITATION"] = statutes.find("lacey_act_injurious").citation
    variables["NOVEL_FOOD_CITATION"] = statutes.find("eu_novel_food").citation
    variables["SENTIENCE_ACT_CITATION"] = statutes.find("uk_sentience_act").citation
    variables["BWC_CITATION"] = statutes.find("bwc").citation
    variables["CESA_FISH_CITATION"] = statutes.find("cesa_fish_definition").citation

    # ── Tables (markdown blocks for {{TOKEN}} substitution) ────────────────
    variables["ROLE_TABLE"] = roles.role_table_markdown()
    variables["CASE_TABLE"] = cases.case_table_markdown()
    variables["STATUTE_TABLE"] = statutes.statute_table_markdown()
    variables["SPECIES_TABLE"] = species.species_table_markdown()
    variables["INTERCONNECTION_TABLE"] = (
        interconnections.interconnection_table_markdown()
    )

    # ── Institution counts by role (used in prose) ─────────────────────────
    variables["FORENSIC_INSTITUTION_COUNT"] = str(len(institutions.by_role("witness")))

    # ── Figure captions (resolve {TOKEN} against the above) ────────────────
    variables.update(_caption_tokens(FIGURE_CAPTIONS, variables))

    # ── Provenance ─────────────────────────────────────────────────────────
    variables["CONFIG_HASH"] = _config_hash(project_root)
    epoch = build_epoch(project_root)
    stamp = "N/A" if epoch is None else datetime.fromtimestamp(epoch, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    variables["GENERATION_TIMESTAMP"] = stamp
    variables["PYTHON_VERSION"] = _declared_python_version(project_root)

    # ── Publication metadata (for colophon / back-matter tokens) ───────────
    pub = _load_publication_config(project_root)
    variables["PUBLICATION_DOI"] = pub.get("doi") or "not yet minted"
    variables["PUBLICATION_REPO"] = pub.get("github_repository", "")
    variables["PUBLICATION_VERSION"] = pub.get("version", "")
    variables["PUBLICATION_LICENSE"] = pub.get("license", "")

    if _project_declaration_requested(project_root, "coding_review.yaml"):
        variables.update(coding_review_variables(analyze_coding_review(project_root)))
    if _project_declaration_requested(project_root, "graphical_abstract.yaml"):
        variables["GRAPHICAL_ABSTRACT"] = graphical_abstract_markdown(analyze_graphical_abstract(project_root))
    return variables


def save_variables(variables: dict[str, str], output_path: Path) -> Path:
    """Persist ``variables`` as sorted JSON at ``output_path``."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(variables, indent=2, sort_keys=True, ensure_ascii=False),
        encoding="utf-8",
    )
    return output_path


def compute_and_save(project_root: Path) -> tuple[dict[str, str], Path]:
    """Compute registry-derived manuscript variables and persist them as JSON.

    Single source of truth for the compute-and-save step: the JSON-only
    ``generate_manuscript_variables`` entry point and the render-time
    ``z_generate_manuscript_variables`` hydrator both delegate here so the
    two outputs cannot silently drift apart.
    """
    variables = generate_variables(project_root)
    if _project_declaration_requested(project_root, "coding_review.yaml"):
        variables["CODING_REVIEW_FIGURES"] = coding_review_figures_block(project_root)
    if _project_declaration_requested(project_root, "graphical_abstract.yaml"):
        variables["GRAPHICAL_ABSTRACT"] = graphical_abstract_block(project_root)
    out_path = project_root / "output" / "data" / "manuscript_variables.json"
    save_variables(variables, out_path)
    return variables, out_path


def synchronize_hydrated_manuscript_files(project_root: Path) -> Path:
    """Point the hydrated output config at the declared full ``source_files``.

    The tracked ``docs/manuscript/config.yaml`` keeps
    ``files: [standard_overview.md]`` for the public repository-standard check,
    while local rendering renders the complete ordered section list in
    ``source_files``. Hydration copies the source config verbatim into
    ``output/manuscript/``, so rewrite only that generated copy's ``files``
    list and require every declared section to exist there.
    """
    root = Path(project_root)
    source_config_path = root / "docs" / "manuscript" / "config.yaml"
    hydrated_dir = root / "output" / "manuscript"
    hydrated_config_path = hydrated_dir / "config.yaml"
    source_config = yaml.safe_load(source_config_path.read_text(encoding="utf-8")) or {}
    source_files = [str(name) for name in (source_config.get("source_files") or [])]
    if not source_files:
        raise ValueError(f"{source_config_path} must declare a non-empty source_files list for local rendering")
    missing = [name for name in source_files if not (hydrated_dir / name).is_file()]
    if missing:
        raise ValueError(
            "hydrated manuscript is missing declared source_files: "
            f"{missing} (run manuscript hydration before rendering)"
        )
    hydrated_config = yaml.safe_load(hydrated_config_path.read_text(encoding="utf-8")) or {}
    hydrated_config["files"] = source_files
    hydrated_config_path.write_text(
        yaml.safe_dump(hydrated_config, sort_keys=False, allow_unicode=True),
        encoding="utf-8",
    )
    return hydrated_config_path


def _declared_python_version(project_root: Path) -> str:
    """Return the declared runtime Python version, never the host interpreter.

    ``.python-version`` is the tracked declaration of the supported runtime, so
    reading it keeps ``{{PYTHON_VERSION}}`` byte-stable across hosts. When the
    declaration is absent, fall back to the quality-gate receipt and then the
    running interpreter.
    """
    declaration = project_root / ".python-version"
    if declaration.is_file():
        lines = declaration.read_text(encoding="utf-8").strip().splitlines()
        if lines and lines[0].strip():
            return lines[0].strip()
    return receipt_python_version(project_root)


def build_epoch(project_root: Path, environ: dict[str, str] | None = None) -> int | None:
    """Reproducible build epoch (UTC seconds): numeric ``SOURCE_DATE_EPOCH`` first, else the
    declared ``paper.date`` in ``docs/manuscript/config.yaml``; ``None`` without that config.
    Never the wall clock, so clean builds of one commit are byte-identical."""
    raw = (os.environ if environ is None else environ).get("SOURCE_DATE_EPOCH", "").strip()
    if raw:
        if not raw.isdigit():
            raise ValueError(f"SOURCE_DATE_EPOCH must be non-negative integer seconds, got {raw!r}")
        return int(raw)
    config_path = project_root / "docs" / "manuscript" / "config.yaml"
    if not config_path.is_file():
        return None
    paper = (yaml.safe_load(config_path.read_text(encoding="utf-8")) or {}).get("paper") or {}
    declared = str(paper.get("date") or "").strip()
    try:
        return int(datetime.strptime(declared, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp())
    except ValueError as exc:
        raise ValueError(f"paper.date must be YYYY-MM-DD in {config_path}, got {declared!r}") from exc


def _config_hash(project_root: Path) -> str:
    """Return the short sha256 of ``docs/manuscript/config.yaml`` or ``"N/A"``."""
    config = project_root / "docs" / "manuscript" / "config.yaml"
    if not config.exists():
        return "N/A"
    return hashlib.sha256(config.read_bytes()).hexdigest()[:16]


def _load_publication_config(project_root: Path) -> dict[str, str]:
    """Flatten the ``publication``/``paper``/``metadata`` blocks of
    ``docs/manuscript/config.yaml`` into the fields the colophon needs."""
    config_path = project_root / "docs" / "manuscript" / "config.yaml"
    if not config_path.exists():
        return {}
    raw = yaml.safe_load(config_path.read_text(encoding="utf-8")) or {}
    publication = raw.get("publication") or {}
    paper = raw.get("paper") or {}
    metadata = raw.get("metadata") or {}
    return {
        "doi": publication.get("doi", ""),
        "github_repository": publication.get("github_repository", ""),
        "version": paper.get("version", ""),
        "license": metadata.get("license", ""),
    }


# ── Manuscript inventories (token / anchor / citation closure) ─────────────

_SKIP_FILES = {"AGENTS.md", "README.md", "SYNTAX.md"}
_PANDOC_CROSSREF_PREFIXES: frozenset[str] = frozenset(
    {"sec", "fig", "tbl", "eq", "lst", "thm", "lem", "def", "exm"}
)
_CODE_SPAN_PATTERN = re.compile(r"`[^`]*`")


def manuscript_token_inventory(manuscript_dir: Path) -> set[str]:
    """Return every ``{{TOKEN}}`` reference found in the manuscript markdown."""
    tokens: set[str] = set()
    pattern = re.compile(r"\{\{([A-Z][A-Z0-9_]*)\}\}")
    for path in sorted(manuscript_dir.glob("*.md")):
        if path.name in _SKIP_FILES:
            continue
        for match in pattern.finditer(path.read_text(encoding="utf-8")):
            tokens.add(match.group(1))
    return tokens


def manuscript_anchor_inventory(manuscript_dir: Path) -> set[str]:
    """Return local Pandoc anchors (``{#sec:...}``, ``{#fig:...}``) declared."""
    anchors: set[str] = set()
    prefixes = "|".join(sorted(_PANDOC_CROSSREF_PREFIXES))
    anchor_pattern = re.compile(
        rf"\{{#((?:{prefixes}):[A-Za-z0-9_:-]+)(?:\s+[^}}]*)?\}}"
    )
    for path in sorted(manuscript_dir.glob("*.md")):
        if path.name in _SKIP_FILES:
            continue
        text = _CODE_SPAN_PATTERN.sub("", path.read_text(encoding="utf-8"))
        anchors.update(anchor_pattern.findall(text))
    return anchors


def manuscript_crossref_inventory(manuscript_dir: Path) -> set[str]:
    """Return local Pandoc cross-reference keys (``@sec:...``, ``@fig:...``)."""
    refs: set[str] = set()
    prefixes = "|".join(sorted(_PANDOC_CROSSREF_PREFIXES))
    key_pattern = re.compile(rf"(?<![A-Za-z0-9_])@((?:{prefixes}):[A-Za-z0-9_:-]+)")
    for path in sorted(manuscript_dir.glob("*.md")):
        if path.name in _SKIP_FILES:
            continue
        text = _CODE_SPAN_PATTERN.sub("", path.read_text(encoding="utf-8"))
        refs.update(key_pattern.findall(text))
    return refs


def manuscript_citation_inventory(manuscript_dir: Path) -> set[str]:
    """Return every BibTeX ``[@key]`` reference in the manuscript markdown."""
    keys: set[str] = set()
    citation_pattern = re.compile(r"\[@[^\]]+\]")
    key_pattern = re.compile(r"@([A-Za-z][A-Za-z0-9_:-]*)")
    for path in sorted(manuscript_dir.glob("*.md")):
        if path.name in _SKIP_FILES:
            continue
        text = _CODE_SPAN_PATTERN.sub("", path.read_text(encoding="utf-8"))
        for bracket in citation_pattern.finditer(text):
            for cite in key_pattern.findall(bracket.group(0)):
                prefix = cite.split(":", 1)[0] if ":" in cite else ""
                if prefix in _PANDOC_CROSSREF_PREFIXES:
                    continue
                keys.add(cite)
    return keys


def bibtex_key_inventory(bib_path: Path) -> set[str]:
    """Return every ``@type{key,...`` BibTeX entry key in ``bib_path``."""
    if not bib_path.exists():
        return set()
    pattern = re.compile(r"@\w+\{\s*([A-Za-z][A-Za-z0-9_:-]*)\s*,")
    return set(pattern.findall(bib_path.read_text(encoding="utf-8")))
