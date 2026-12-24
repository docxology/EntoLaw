"""Token / citation / cross-reference closure between manuscript and code."""

from __future__ import annotations

import json
import platform
from pathlib import Path

from src import manuscript_variables as mv

PROJECT_ROOT = Path(__file__).resolve().parents[1]
MANUSCRIPT = PROJECT_ROOT / "docs" / "manuscript"


def test_all_manuscript_tokens_are_generated():
    generated = set(mv.generate_variables(PROJECT_ROOT))
    used = mv.manuscript_token_inventory(MANUSCRIPT)
    missing = sorted(used - generated)
    assert not missing, f"manuscript references undefined tokens: {missing}"


def test_all_manuscript_citations_are_in_bibliography():
    bib = mv.bibtex_key_inventory(MANUSCRIPT / "references.bib")
    cited = mv.manuscript_citation_inventory(MANUSCRIPT)
    missing = sorted(cited - bib)
    assert not missing, f"manuscript cites keys absent from references.bib: {missing}"


def test_all_crossrefs_resolve_to_declared_anchors():
    anchors = mv.manuscript_anchor_inventory(MANUSCRIPT)
    refs = mv.manuscript_crossref_inventory(MANUSCRIPT)
    missing = sorted(refs - anchors)
    assert not missing, f"unresolved cross-references: {missing}"


def test_role_anchors_match_role_registry():
    from src import roles

    anchors = mv.manuscript_anchor_inventory(MANUSCRIPT)
    for role in roles.all_roles():
        assert role.anchor in anchors, role.anchor


def test_variables_are_strings_and_nonempty():
    variables = mv.generate_variables(PROJECT_ROOT)
    assert variables["ROLE_COUNT"] == "8"
    for key, value in variables.items():
        assert isinstance(key, str) and isinstance(value, str)


def test_python_version_comes_from_the_declared_runtime():
    """PYTHON_VERSION is the tracked runtime declaration, not the host interpreter."""
    declared = (PROJECT_ROOT / ".python-version").read_text(encoding="utf-8").strip()
    variables = mv.generate_variables(PROJECT_ROOT)
    assert variables["PYTHON_VERSION"] == declared


def test_python_version_falls_back_to_quality_receipt_without_declaration(tmp_path):
    receipt = tmp_path / "output" / "data" / "quality_receipt.json"
    receipt.parent.mkdir(parents=True)
    receipt.write_text(
        json.dumps({"python_version": "9.9.9-test-receipt"}), encoding="utf-8"
    )
    assert mv._declared_python_version(tmp_path) == "9.9.9-test-receipt"


def test_python_version_falls_back_to_running_interpreter(tmp_path):
    assert mv._declared_python_version(tmp_path) == platform.python_version()


def test_committed_manuscript_variables_match_the_generator():
    """The tracked JSON must regenerate byte-for-byte from this tree."""
    committed = json.loads(
        (PROJECT_ROOT / "output" / "data" / "manuscript_variables.json").read_text(
            encoding="utf-8"
        )
    )
    fresh = mv.generate_variables(PROJECT_ROOT)
    drift = {
        key: (committed.get(key), fresh.get(key))
        for key in set(committed) | set(fresh)
        if committed.get(key) != fresh.get(key)
    }
    assert not drift, (
        "output/data/manuscript_variables.json has drifted from "
        f"generate_variables(): {sorted(drift)}"
    )


def test_save_variables_roundtrip(tmp_path):
    variables = mv.generate_variables(PROJECT_ROOT)
    out = mv.save_variables(variables, tmp_path / "vars.json")
    loaded = json.loads(out.read_text(encoding="utf-8"))
    assert loaded["STATUTE_COUNT"] == variables["STATUTE_COUNT"]


def test_config_hash_changes_with_config(tmp_path):
    assert mv._config_hash(tmp_path) == "N/A"
    (tmp_path / "docs" / "manuscript").mkdir(parents=True)
    (tmp_path / "docs" / "manuscript" / "config.yaml").write_text(
        "a: 1\n", encoding="utf-8"
    )
    assert mv._config_hash(tmp_path) != "N/A"


def test_core_acronyms_are_defined_in_manuscript():
    text = "\n".join(
        p.read_text(encoding="utf-8") for p in sorted(MANUSCRIPT.glob("*.md"))
    )
    required_definitions = (
        "American Board of Forensic Entomology (ABFE)",
        "European Association for Forensic Entomology (EAFE)",
        "North American Forensic Entomology Association (NAFEA)",
        "National Institute of Standards and Technology (NIST)",
        "Organization of Scientific Area Committees (OSAC)",
        "Animal and Plant Health Inspection Service (APHIS)",
        "International Standards for Phytosanitary Measures (ISPMs)",
        "World Trade Organization (WTO)",
        "Agreement on the Application of Sanitary and Phytosanitary Measures (SPS Agreement)",
        "Convention on International Trade in Endangered Species of Wild Fauna and Flora (CITES)",
        "Endangered Species Act (ESA)",
        "U.S. Fish and Wildlife Service (FWS)",
        "Environmental Protection Agency (EPA)",
        "Food and Drug Administration (FDA)",
        "European Food Safety Authority (EFSA)",
        "Generally Recognized as Safe (GRAS)",
        "bovine spongiform encephalopathy (BSE)",
        "London School of Economics (LSE)",
        "Treaty on the Functioning of the European Union (TFEU)",
        "international humanitarian law (IHL)",
        "Biological Weapons Convention (BWC)",
        "Defense Advanced Research Projects Agency (DARPA)",
    )
    missing = [definition for definition in required_definitions if definition not in text]
    assert not missing, missing


def test_pdf_preamble_uses_narrower_side_margins():
    preamble = (MANUSCRIPT / "preamble.md").read_text(encoding="utf-8")
    assert "\\geometry{left=0.55in,right=0.55in,top=0.65in,bottom=0.65in}" in preamble


def test_located_coding_units_reject_actual_registry_source_drift(tmp_path):
    # Given the actual closed declaration, source summaries and local passage copies.
    import shutil
    import pytest
    from legal_informatics.coding_review import analyze_coding_review
    for relative in ("config/coding_review.yaml", "src/case_records.py",
                     "docs/research/instrument_readings.json"):
        path = tmp_path / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(PROJECT_ROOT / relative, path)
    actual = analyze_coding_review(tmp_path)
    assert not actual.declaration.reviewers
    assert not actual.declaration.judgments
    assert not actual.agreement
    assert {row.anchor.kind for row in actual.units} == {"declared_summary", "primary_passage_copy"}
    path = tmp_path / "src/case_records.py"
    path.write_text(path.read_text() + "\n")
    # When copied source bytes drift, then the real configured selectors refuse.
    with pytest.raises(ValueError):
        analyze_coding_review(tmp_path)


def test_explicit_coding_opt_in_rejects_changed_real_source_before_save(tmp_path):
    import shutil
    import pytest
    from legal_informatics.coding_review import build_coding_review

    for relative in ("config/coding_review.yaml", "src/case_records.py",
                     "docs/research/instrument_readings.json"):
        target = tmp_path / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(PROJECT_ROOT / relative, target)
    build_coding_review(tmp_path)
    variables, output = mv.compute_and_save(tmp_path)
    assert "CODING_REVIEW_METHODS" in variables
    previous = output.read_bytes()
    source = tmp_path / "src/case_records.py"
    source.write_bytes(source.read_bytes() + b"\n")
    with pytest.raises(ValueError):
        mv.compute_and_save(tmp_path)
    assert output.read_bytes() == previous


def test_actual_copied_project_requires_its_coding_declaration(tmp_path):
    import os
    import shutil
    import subprocess
    import sys

    source_root = tmp_path / "src"
    source_root.mkdir()
    for source in (PROJECT_ROOT / "src").glob("*.py"):
        shutil.copy2(source, source_root / source.name)
    config_root = tmp_path / "config"
    config_root.mkdir()
    # These real declarations are required while importing the copied modules.
    for name in ("alias_registry.yaml", "manuscript_variables.yaml"):
        shutil.copy2(PROJECT_ROOT / "config" / name, config_root / name)
    env = dict(os.environ)
    env["PYTHONPATH"] = str(tmp_path) + os.pathsep + env.get("PYTHONPATH", "")
    completed = subprocess.run(
        [sys.executable, "-B", "-c",
         "from pathlib import Path; from src.manuscript_variables import compute_and_save; "
         "compute_and_save(Path.cwd())"],
        cwd=tmp_path, env=env, stdin=subprocess.DEVNULL,
        capture_output=True, text=True, timeout=30, check=False,
    )
    assert completed.returncode != 0
    assert "AnalysisError" in completed.stderr
    assert not (tmp_path / "output/data/manuscript_variables.json").exists()
