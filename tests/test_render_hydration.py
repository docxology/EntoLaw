from __future__ import annotations

import shutil
import sys
from pathlib import Path

import pytest
import yaml

from legal_informatics.pipeline_plan import find_template_root
from src import manuscript_variables as mv

PROJECT_ROOT = Path(__file__).resolve().parents[1]
# Discover the actual declared template instead of an obsolete ancestor layout.

TEMPLATE_ROOT = find_template_root([PROJECT_ROOT])


@pytest.mark.skipif(
    TEMPLATE_ROOT is None,
    reason="declared template checkout is unavailable in this standalone environment",
)

def test_template_hydration_writes_resolved_manuscript_tree(tmp_path):
    assert TEMPLATE_ROOT is not None
    if str(TEMPLATE_ROOT) not in sys.path:
        sys.path.insert(0, str(TEMPLATE_ROOT))
    from infrastructure.rendering.manuscript_injection import (
        write_resolved_manuscript_tree,
    )

    project = tmp_path / "project"
    shutil.copytree(
        PROJECT_ROOT / "docs" / "manuscript", project / "docs" / "manuscript"
    )
    variables = mv.generate_variables(PROJECT_ROOT)
    assert "CLAIM_LEDGER_COUNT" in variables

    write_resolved_manuscript_tree(project, variables)

    opening = project / "output" / "manuscript" / "00_abstract.md"
    assert opening.read_text().count("graphical_abstract_v1.png") == 1

    rendered = project / "output" / "manuscript" / "11_methods.md"
    text = rendered.read_text(encoding="utf-8")
    assert "{{" not in text
    assert "FIGURE_CAPTION" not in text
    assert "claim-ledger" in text.lower()
    assert (project / "output" / "manuscript" / "references.bib").exists()


def test_hydrated_config_uses_full_source_file_set_and_keeps_overview_config(tmp_path):
    manuscript = tmp_path / "docs" / "manuscript"
    manuscript.mkdir(parents=True)
    tracked_config_path = PROJECT_ROOT / "docs" / "manuscript" / "config.yaml"
    source_config = yaml.safe_load(tracked_config_path.read_text(encoding="utf-8"))
    assert source_config["files"] == ["standard_overview.md"]
    assert len(source_config["source_files"]) == 16
    (manuscript / "config.yaml").write_bytes(tracked_config_path.read_bytes())
    hydrated = tmp_path / "output" / "manuscript"
    hydrated.mkdir(parents=True)
    (hydrated / "config.yaml").write_bytes(tracked_config_path.read_bytes())
    for name in ("standard_overview.md", *source_config["source_files"]):
        (hydrated / name).write_text("# hydrated section\n", encoding="utf-8")

    config_path = mv.synchronize_hydrated_manuscript_files(tmp_path)

    assert config_path == hydrated / "config.yaml"
    hydrated_config = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    assert hydrated_config["files"] == source_config["source_files"]
    assert len(hydrated_config["files"]) == 16
    assert hydrated_config["files"][0] == "00_00_transmission_begin.md"
    assert hydrated_config["files"][-1] == "99_zz_transmission_end.md"
    assert all((hydrated / name).is_file() for name in hydrated_config["files"])
    tracked_config = yaml.safe_load((manuscript / "config.yaml").read_text(encoding="utf-8"))
    assert tracked_config["files"] == ["standard_overview.md"]


def test_hydrated_config_rejects_missing_declared_source_file(tmp_path):
    manuscript = tmp_path / "docs" / "manuscript"
    manuscript.mkdir(parents=True)
    (manuscript / "config.yaml").write_text(
        yaml.safe_dump(
            {"source_files": ["00_abstract.md", "01_introduction.md"], "files": ["standard_overview.md"]},
            sort_keys=False,
        ),
        encoding="utf-8",
    )
    hydrated = tmp_path / "output" / "manuscript"
    hydrated.mkdir(parents=True)
    (hydrated / "config.yaml").write_text(
        yaml.safe_dump(
            {"source_files": ["00_abstract.md", "01_introduction.md"], "files": ["standard_overview.md"]},
            sort_keys=False,
        ),
        encoding="utf-8",
    )
    (hydrated / "00_abstract.md").write_text("# abstract\n", encoding="utf-8")

    with pytest.raises(ValueError, match="missing declared source_files"):
        mv.synchronize_hydrated_manuscript_files(tmp_path)
