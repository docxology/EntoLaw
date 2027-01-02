from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from scripts import check_metadata_consistency as cmc

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def test_live_tree_metadata_is_consistent():
    """The real checkout's version/title/license/keywords/authors/DOI agree."""
    violations = cmc.check_metadata_consistency(PROJECT_ROOT)
    assert violations == []
    import src

    assert cmc.collect_metadata(PROJECT_ROOT)["CITATION.cff"]["version"] == src.__version__


def _write_consistent_tree(root: Path) -> None:
    (root / "docs" / "manuscript").mkdir(parents=True, exist_ok=True)
    (root / "pyproject.toml").write_text(
        "[project]\n"
        'name = "widget"\n'
        'version = "1.0.0"\n'
        'license = "CC-BY-4.0"\n'
        "authors = [\n"
        '    {name = "Ada Lovelace", email = "ada@example.org"},\n'
        "]\n",
        encoding="utf-8",
    )
    (root / "CITATION.cff").write_text(
        "cff-version: 1.2.0\n"
        "title: Widget\n"
        "version: 1.0.0\n"
        "doi: 10.5281/zenodo.1234567\n"
        "license: CC-BY-4.0\n"
        "keywords:\n"
        "  - widgets\n"
        "  - gears\n"
        "authors:\n"
        "  - given-names: Ada\n"
        "    family-names: Lovelace\n"
        "    orcid: 0000-0000-0000-0001\n",
        encoding="utf-8",
    )
    (root / "codemeta.json").write_text(
        json.dumps(
            {
                "name": "Widget",
                "version": "1.0.0",
                "identifier": "10.5281/zenodo.1234567",
                "license": "https://spdx.org/licenses/CC-BY-4.0",
                "keywords": ["gears", "widgets"],
                "author": [
                    {
                        "@id": "https://orcid.org/0000-0000-0000-0001",
                        "givenName": "Ada",
                        "familyName": "Lovelace",
                    }
                ],
            }
        ),
        encoding="utf-8",
    )
    (root / ".zenodo.json").write_text(
        json.dumps(
            {
                "title": "Widget",
                "version": "1.0.0",
                "license": "CC-BY-4.0",
                "keywords": ["widgets", "gears"],
                "creators": [{"name": "Lovelace, Ada", "orcid": "0000-0000-0000-0001"}],
                "related_identifiers": [
                    {"identifier": "10.5281/zenodo.1234567", "relation": "isVersionOf", "scheme": "doi"}
                ],
            }
        ),
        encoding="utf-8",
    )
    (root / "docs" / "manuscript" / "config.yaml").write_text(
        "paper:\n"
        "  title: Widget\n"
        "  version: 1.0.0\n"
        "authors:\n"
        "  - name: Ada Lovelace\n"
        "    orcid: 0000-0000-0000-0001\n"
        "publication:\n"
        "  doi: 10.5281/zenodo.1234567\n"
        "keywords:\n"
        "  - widgets\n"
        "  - gears\n"
        "metadata:\n"
        "  license: CC-BY-4.0\n",
        encoding="utf-8",
    )


def test_consistent_fixture_tree_has_no_violations(tmp_path):
    """Negative control's control arm: a tree built to agree reports nothing."""
    _write_consistent_tree(tmp_path)
    assert cmc.check_metadata_consistency(tmp_path) == []


def test_version_disagreement_is_caught(tmp_path):
    """Negative control: a bumped CITATION.cff version with a stale pyproject.toml is flagged."""
    _write_consistent_tree(tmp_path)
    (tmp_path / "CITATION.cff").write_text(
        (tmp_path / "CITATION.cff").read_text(encoding="utf-8").replace("version: 1.0.0", "version: 2.0.0"),
        encoding="utf-8",
    )
    violations = cmc.check_metadata_consistency(tmp_path)
    assert any("version disagrees" in v and "pyproject.toml" in v for v in violations)


def test_doi_disagreement_is_caught(tmp_path):
    """Negative control: a codemeta.json identifier that drifts from CITATION.cff's DOI is flagged."""
    _write_consistent_tree(tmp_path)
    codemeta_path = tmp_path / "codemeta.json"
    payload = json.loads(codemeta_path.read_text(encoding="utf-8"))
    payload["identifier"] = "10.5281/zenodo.9999999"
    codemeta_path.write_text(json.dumps(payload), encoding="utf-8")

    violations = cmc.check_metadata_consistency(tmp_path)
    assert any("doi disagrees" in v and "codemeta.json" in v for v in violations)


def test_license_disagreement_is_caught_across_url_and_bare_forms(tmp_path):
    """Negative control: license mismatch is caught even though codemeta.json writes a URL form."""
    _write_consistent_tree(tmp_path)
    zenodo_path = tmp_path / ".zenodo.json"
    payload = json.loads(zenodo_path.read_text(encoding="utf-8"))
    payload["license"] = "MIT"
    zenodo_path.write_text(json.dumps(payload), encoding="utf-8")

    violations = cmc.check_metadata_consistency(tmp_path)
    assert any("license disagrees" in v and ".zenodo.json" in v for v in violations)


def test_pyproject_license_disagreement_is_caught(tmp_path):
    """Negative control: pyproject.toml's license is compared against CITATION.cff too."""
    _write_consistent_tree(tmp_path)
    pyproject_path = tmp_path / "pyproject.toml"
    pyproject_path.write_text(
        pyproject_path.read_text(encoding="utf-8").replace(
            'license = "CC-BY-4.0"', 'license = "MIT"'
        ),
        encoding="utf-8",
    )

    violations = cmc.check_metadata_consistency(tmp_path)
    assert any("license disagrees" in v and "pyproject.toml" in v for v in violations)


def test_keyword_set_disagreement_is_caught(tmp_path):
    """Negative control: a dropped keyword is flagged even though order differs harmlessly elsewhere."""
    _write_consistent_tree(tmp_path)
    zenodo_path = tmp_path / ".zenodo.json"
    payload = json.loads(zenodo_path.read_text(encoding="utf-8"))
    payload["keywords"] = ["widgets"]
    zenodo_path.write_text(json.dumps(payload), encoding="utf-8")

    violations = cmc.check_metadata_consistency(tmp_path)
    assert any("keywords disagree" in v and ".zenodo.json" in v for v in violations)


def test_author_orcid_disagreement_is_caught(tmp_path):
    """Negative control: a mistyped ORCID on one file is flagged without pyproject.toml (no ORCID field) flagging."""
    _write_consistent_tree(tmp_path)
    codemeta_path = tmp_path / "codemeta.json"
    payload = json.loads(codemeta_path.read_text(encoding="utf-8"))
    payload["author"][0]["@id"] = "https://orcid.org/0000-0000-0000-9999"
    codemeta_path.write_text(json.dumps(payload), encoding="utf-8")

    violations = cmc.check_metadata_consistency(tmp_path)
    assert any("author ORCIDs disagree" in v and "codemeta.json" in v for v in violations)
    assert not any("pyproject.toml" in v and "author" in v for v in violations)


def test_manuscript_config_version_disagreement_is_caught(tmp_path):
    """Negative control: the rendered manuscript's own title page drifting from CITATION.cff is flagged."""
    _write_consistent_tree(tmp_path)
    manuscript_path = tmp_path / "docs" / "manuscript" / "config.yaml"
    manuscript_path.write_text(
        manuscript_path.read_text(encoding="utf-8").replace("version: 1.0.0", "version: 0.9.0"),
        encoding="utf-8",
    )
    violations = cmc.check_metadata_consistency(tmp_path)
    assert any("version disagrees" in v and "docs/manuscript/config.yaml" in v for v in violations)


def test_missing_declared_source_raises(tmp_path):
    (tmp_path / "pyproject.toml").write_text('[project]\nname = "widget"\nversion = "1.0.0"\n', encoding="utf-8")
    try:
        cmc.check_metadata_consistency(tmp_path)
        raise AssertionError("expected FileNotFoundError")
    except FileNotFoundError as exc:
        assert "CITATION.cff" in str(exc)


def test_main_returns_zero_on_the_live_tree():
    """Run the real CLI over the live indexed checkout and inspect its exit/output."""
    result = subprocess.run(
        [sys.executable, str(PROJECT_ROOT / "scripts" / "check_metadata_consistency.py")],
        cwd=PROJECT_ROOT, stdin=subprocess.DEVNULL, capture_output=True,
        text=True, timeout=60, check=False,
    )
    assert result.returncode == 0, result.stderr
    assert "metadata consistency: 0 violations" in result.stdout


def test_draft_retains_historical_identity_and_rejects_drift(tmp_path: Path):
    """The draft cites the previous software edition independently of the archive."""
    import shutil

    import yaml

    ledger = "output/data/publication_ledger.json"
    config = "docs/manuscript/config.yaml"
    archive = ["project_config", "paper_archive"]
    for name in ("CITATION.cff", "codemeta.json", ".zenodo.json", "pyproject.toml", config, ledger):
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(PROJECT_ROOT / name, path)
    assert cmc.check_metadata_consistency(tmp_path) == []
    for filename, keys, value, diagnostic in (
        ("CITATION.cff", ["date-released"], "2027-01-02", "draft declares"),
        ("CITATION.cff", ["doi"], "10.5281/zenodo.21137276", "draft declares"),
        ("CITATION.cff", ["references"], [], "distinct previous"),
        ("CITATION.cff", ["references"], None, "list of software references"),
        ("docs/manuscript/config.yaml", ["project_config"], None, "requires an archive"),
        ("CITATION.cff", ["references", 0, "date-released"], "2026-11-28", "previous release date"),
        ("CITATION.cff", ["references", 0, "doi"], "10.5281/zenodo.21137277", "doi disagrees"),
        ("docs/manuscript/config.yaml", ["publication", "doi"], "10.5281/zenodo.21137277", "draft manuscript"),
        ("docs/manuscript/config.yaml", ["publication", "intended_version"], "1.1.0", "intended version"),
        ("docs/manuscript/config.yaml", ["project_config", "paper_archive", "concept_doi"], "", "doi disagrees"),
        ("codemeta.json", ["isBasedOn"], "https://doi.org/10.5281/zenodo.21137277", "doi disagrees"),
        (".zenodo.json", ["related_identifiers"], [], "related Zenodo"),
        (".zenodo.json", ["related_identifiers", 0, "relation"], "cites", "related Zenodo"),
        (".zenodo.json", ["doi"], "10.5281/zenodo.21137277", "draft declares"),
        (".zenodo.json", ["publication_date"], "2027-01-02", "draft declares"),
        ("codemeta.json", ["datePublished"], "2027-01-02", "draft declares"),
        ("codemeta.json", ["dateModified"], "2026-11-29", "draft date"),
        (config, ["paper", "date"], "2027-02-29", "draft date"),
        (config, [*archive, "zenodo_version"], "1.1.0", "publication ledger"),
        (config, [*archive, "version_doi"], "10.5281/zenodo.21137276", "publication ledger"),
        (config, [*archive, "version_record"], "https://zenodo.org/records/21137276", "publication ledger"),
        (ledger, ["releases", 0, "dry_run"], True, "publication ledger"),
        (ledger, ["releases", 0, "sandbox"], True, "publication ledger"),
        (ledger, ["releases", 0, "pairing_valid"], False, "publication ledger"),
        (ledger, ["releases", 0, "doi"], "", "publication ledger"),
        (ledger, ["releases"], None, "publication ledger"),
    ):
        path = tmp_path / filename
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        target = data
        for key in keys[:-1]:
            target = target[key]
        target[keys[-1]] = value
        path.write_text(json.dumps(data) if path.suffix == ".json" else yaml.safe_dump(data), encoding="utf-8")
        problems = cmc.check_metadata_consistency(tmp_path)
        assert any(diagnostic in problem for problem in problems), (filename, keys, problems)
        shutil.copyfile(PROJECT_ROOT / filename, path)
