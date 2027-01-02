# Changelog

## [Unreleased]

All notable changes to EntoLaw are documented here.

## [2027.01.02] (planned)

- Use calendar versions for development. Keep the GitHub release and
  archived manuscript identifiers attached to their historical records.
- Check that the draft cites the preceding release consistently and
  carries neither a release date nor a new DOI.

### Fixed

- Preserve public section URLs across checkout paths when finalizing the
  local web export. Reject missing, ambiguous or conflicting section files.
- Restore transmission headings and their public fragment links when the
  renderer emits LaTeX headings that the HTML writer skips.

### Changed

- Refresh the locked transitive PDF reader from `pypdf` 6.21.4 to 7.4.2.
- Declare the Markdown parser used by Template when preparing the
  local manuscript and use the renderer with readable checklist items.

## [1.1.0] — 2026-11-29

Versioned release incorporating the `legal_informatics` thin-orchestrator
architecture, local validation gates, and the November 2026 claim-ledger
page-version pinning update.

### Changed

- Updated `data/claim_ledger.yaml` (`new-world-screwworm-spread-2026` and
  `new-world-screwworm-texas-2026`) and `docs/manuscript/06_invention.md` after
  live re-verification of the Texas Animal Health Commission screwworm page
  (`tahc_nws2026`), reflecting its shift from June 2026 quarantine phrasing to
  movement-restriction wording in an established Infested Zone.
- Bumped package and manuscript metadata across `CITATION.cff`, `pyproject.toml`,
  `codemeta.json`, `.zenodo.json`, and `docs/manuscript/config.yaml` from
  `1.0.0` to `1.1.0` (`2026-11-29`).
- Became a thin orchestrator of the `legal_informatics` engine: shared
  module-map, docs-inventory, and gate-state machinery is now consumed from
  the engine as an editable dependency rather than carried locally.
- Completed the `docs/` and manuscript compliance audit (docs-audit
  2026-08-29).
- Stood up this project's declared gates (`config/gate_state.yaml`) and made
  them pass.
- Fixed a version-metadata drift: `pyproject.toml` declared `0.1.0` while
  `CITATION.cff`, `codemeta.json`, and `.zenodo.json` already declared
  `1.0.0`. All five metadata files (adding `docs/manuscript/config.yaml`) now
  agree, enforced going forward by `scripts/check_metadata_consistency.py`.
- Removed leaked machine-specific absolute filesystem paths (home-directory
  and external-volume paths naming a specific development machine) from
  tracked documentation (`README.md`, `docs/REVIEW_PROTOCOL.md`, and nine
  fleet-generated `AGENTS.md` files), found and enforced going forward by
  `scripts/check_release_boundary.py`.
- `{{PYTHON_VERSION}}` now resolves through the engine's
  `legal_informatics.manuscript_variables.receipt_python_version`, which
  prefers the interpreter recorded in `output/data/quality_receipt.json`
  (the environment the quality gate actually ran under) and falls back to
  the running interpreter only when no receipt exists, instead of a bare
  `platform.python_version()` call that named whichever interpreter happened
  to hydrate the variables. Adopting the helper required declaring this
  project's (empty) extensions to the engine in the new
  `config/manuscript_variables.yaml` — the engine refuses to import without
  one.
- Maintenance pass: corrected stale references — `docs/README.md` still said
  `v0.1.0`, `docs/manuscript/MANUSCRIPT_STATUS.md` named a nonexistent
  `resolve_manuscript_dir` resolver and a "legacy" location identical to the
  current one, and `TODO.md`/`PROOFREADING.md` both still claimed the
  committed gate-state block predated the last two declared gates — and
  documented the committed CI workflow accurately: `.github/workflows/ci.yml`
  runs a single engine-independent `test` job on `ubuntu-latest`, pinning
  `actions/checkout@v4` and `actions/setup-python@v5` (Python 3.15.2), with
  no `astral-sh/setup-uv` step.

### Added

- Optional `archive_url` and `source_text_sha256` page-version pinning fields
  in `src/claim_ledger_models.py`, `src/claim_ledger_loading.py`, and
  `src/claim_ledger_validation.py`, along with `html_to_normalized_text()`,
  `text_sha256()`, `claims_for_source_url()`, and `claim_ids_for_source_url()`
  so a page-text digest mismatch immediately identifies every ledger entry that
  rested on the superseded version.
- `scripts/check_metadata_consistency.py` — new declared gate; fails when
  version, title, license, keywords, authors, ORCID, or DOI disagree across
  `pyproject.toml`, `CITATION.cff`, `codemeta.json`, `.zenodo.json`, and
  `docs/manuscript/config.yaml`, reading `CITATION.cff` as the one declared
  source rather than a value hardcoded in the check.
- `scripts/check_release_boundary.py` — new declared gate; scans every
  git-tracked file for credentials, non-public emails, absolute local paths,
  internal hostnames, private-repo references, leaked local-tool symlinks,
  and oversized binaries.
- `PROOFREADING.md` — the checklist the owner reads before release.

### Fixed

- Untracked the machine-local `.codegraph` symlink and added it to
  `.gitignore` (`65f9a55`), then dropped the boundary check's exemption for it
  now that the live tree scans clean (`1e8c4f3`). This clears the one finding
  `scripts/check_release_boundary.py` used to report; the boundary is covered
  by `tests/test_release_boundary.py`.

### Acknowledgments

- **Aset Uisin** ([OrganeticSphere/yuce](https://github.com/OrganeticSphere/yuce),
  `yuce` v0.3.1) for the independent deterministic evidence-kernel audit
  (`entolaw-tahc-nws-page-versions`) comparing the 2026-06-25 and 2026-07-06
  Web Archive captures against the live TAHC screwworm page, which surfaced the
  `new-world-screwworm-spread-2026` wording change and motivated page-digest and
  archive-URL pinning in `claim_ledger.yaml`.

## [0.1.0] — 2026-06-25

Initial release: a source-anchored, reproducible field map of entomological law.

### Added

- Eight-role spine (`src/roles.py`) and registries for cases, statutes,
  species, institutions, timeline, and interconnections.
- `manuscript_variables` token generation, `claim_ledger` with offline + live
  oracles, cross-registry `validation`, and `package_map` self-description.
- Deterministic matplotlib figure layer (`viz`, `figure_bundle`) — ten captioned
  figures plus a cover.
- Modular claim-sourced manuscript (abstract → conclusion + methods), with token,
  citation, and cross-reference closure.
- Claim ledger with 20 live-verified external statistics (ESA invertebrate
  definition; Hallmann 2017 biomass decline; 2026 PNAS protection gap; UK
  Sentience Act scope; invasive-species, novel-food, and welfare sources; and
  others), with source checks last run through 2026-06-30.
- Test suite (no mocks): registry invariants, citation parsing, injectable
  validators, closure gates, no-hard-coded-statistic gate with negative control,
  figure totality, determinism, and a `-m live` claim oracle. `src/` coverage ≈ 97%.
- End-to-end render verified through the template (combined PDF + HTML).
