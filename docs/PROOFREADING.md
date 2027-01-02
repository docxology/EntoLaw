# PROOFREADING — before publishing this release

Review the planned edition before publishing. Check the [changelog](../CHANGELOG.md)
and [gate backlog](../TODO.md). Proofreading does not authorize a tag,
a GitHub release or a Zenodo upload.

## 1. Read the manuscript prose

Every section under `docs/manuscript/`, in order:
`00_abstract.md` → `01_introduction.md` → `02_witness.md` → `03_threat.md` →
`04_protected.md` → `05_property.md` → `06_invention.md` →
`07_defendant.md` → `08_welfare.md` → `09_weapon.md` →
`10_interconnections.md` → `11_methods.md` → `12_conclusion.md`. Read the
source Markdown (with unresolved `{{TOKEN}}` placeholders), not the rendered
PDF, so edits land in the file that generates the output.

## 2. Confirm the version state

Check the planned heading in `CHANGELOG.md` against `CITATION.cff`,
`codemeta.json`, `.zenodo.json`, `docs/manuscript/config.yaml`,
`src/__init__.py` and `pyproject.toml`. Keep `paper.date` and
`dateModified` aligned with the draft. Run
`python scripts/check_metadata_consistency.py` from the project root.

Keep `date-released` in the reference to the previous release. Leave
the top-level release date and DOI unset until publication. See the
[versioning guide](guides/versioning-and-releases.md) for the separate
GitHub and Zenodo records.

## 3. ~~Untrack the `.codegraph` symlink~~ (done 2026-09-24)

The machine-local `.codegraph` symlink was untracked and added to `.gitignore`;
`uv run python scripts/check_release_boundary.py` reports `0 findings`, and the
boundary tests now allow no exemptions.

## 4. Verify the candidate's local receipt

Run the [declared offline gate](local_validation.md) and verify its
receipt against the exact candidate. Review the rendered PDF and HTML and
record the results for the owner.

## 5. Re-run the live claim quote check

With separate network authorization, run
`.venv/bin/python -m pytest -m live` to fetch the current claim-ledger
source URLs and check for the recorded quotes. Record failures and review
the source evidence before updating a verification date.

## 6. Re-check the known Zenodo description residual

The [project design record](ISA.md)'s Decisions log records that the live Zenodo record's description
still carried redundant restated-title text after the last publish, fixed in
code (`markdown.py`'s `strip_leading_abstract_heading()`) but never patched
on the already-published record (Zenodo metadata isn't editable over the
API after the fact). If this release mints a new Zenodo version, confirm the
new deposit's description renders cleanly; if it doesn't, a manual web-UI
edit is still the only way to fix the existing `v1.0.0` record's text.

## 7. Confirm the `1.1.0` changelog entry before the next release

[changelog](../CHANGELOG.md)'s `1.1.0` section was drafted from `git log` and the
changes it shipped. Read it against the actual diff being published and correct
anything that drifted; any further pending changes belong in a new unreleased
section (or a new version section once a version is chosen).

## 8. Review the distribution decision

[The current distribution declaration](../config/manuscript_metadata.yaml)
forbids formal publication. Any future tag, GitHub release or Zenodo deposit
requires a separate owner decision and publication workflow.
