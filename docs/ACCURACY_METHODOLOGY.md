# Accuracy Methodology

This project makes two distinct kinds of promise about its numbers, and it is
important not to confuse them.

## 1. Registry-derived counts (proved by the offline gates)

Every magnitude in the manuscript that describes *this project's own encoded
material* — the number of legal roles, cases, statutes, categories, species,
institutions, milestones, and interconnections — is generated from the
registries under `src/` by `src.manuscript_variables.generate_variables` and
injected as a `{{TOKEN}}`. These numbers are **true by construction**: the
`tests/test_manuscript_variables.py` closure test fails if any token in the
prose is not generated, and `tests/test_manuscript_no_hardcoded_stats.py` fails
if any **numeral-form** magnitude in the prose is neither a token nor a
ledger-backed value. A count cannot drift from its registry without turning the
build red.

The no-hard-coded-statistic gate operates on numeral-form magnitudes
(`$1,000`, `76%`, `9,999`, `777 trillion`, `25+`, `93 species`) and ships a negative control
proving the detector fires on a planted numeral. Deliberately vague figures are
not numerically gated by that detector, but large external magnitudes and
volatile current-status claims still belong in the claim ledger when the
manuscript depends on them.

The scope of these numbers is exactly the encoded registries — a curated set of
leading authorities chosen to anchor each role, **not** a census of the entire
field. Every figure caption states this scope explicitly.

## 2. Externally-sourced statistics (offline-shaped, live-verified)

Statistics and current-status claims that come from outside the project — e.g.
the magnitude of the flying-insect-biomass decline or whether a proposed listing
has become final — are registered in `data/claim_ledger.yaml`. Each entry pins
the claim, a `references.bib` source key, the manuscript anchor, and a
verification record: the source URL, a verbatim supporting quote, the as-of
date, a confidence label, the date the check was run, and optionally an
`archive_url` and normalized page-text digest (`source_text_sha256`, via
`src.claim_ledger.html_to_normalized_text` and `text_sha256`) so any later
page change lets `claims_for_source_url` / `claim_ids_for_source_url` list
every entry that rested on the superseded version.

Two oracles bind these claims:

* **Offline** (`src.claim_ledger.validate_claim_ledger`, in the default test
  run) proves each claim is *attributed* (real bib key), *anchored* (declared
  section), and carries a *complete, well-formed verification block*. It does
  **no network I/O** and therefore cannot prove a number is true.
* **Live** (`tests/test_live_claim_sources.py`, run with `uv run pytest -m
  live`) fetches each `source_url` and asserts every recorded quote appears.
  This is the binding correspondence check.

The ledger entries shipped in this version were live-fetched and confirmed on
the `checked` date stored in each verification block. The live oracle
re-confirms them on demand; if a source page changes wording, the live oracle is
expected to fail and the entry must be re-verified and corrected. **A green
offline run guarantees shape and attribution; only `-m live` guarantees
correspondence to the source.**

### Drift log

#### 2026-12-31 — re-verification of drifted claim sources (issue #37)

Re-fetched every claim source against the live web and compared the drifted
pages with Web Archive snapshots. No manuscript wording changed; the ledger
quotes, source endpoints, digests, and check dates were updated as follows.

* **Texas Animal Health Commission — `new-world-screwworm-texas-2026`,
  `new-world-screwworm-spread-2026`.** The live page digest drifted again from
  `9dfe8170e31f…` (the 2026-11-29 pin) to
  `a630092ab4c13e64533c04ae037702e34eb3968405498a1a4ab08949f3d672f8`
  because of rotating closure/maintenance notices and updated outbreak counts
  (the June 3, 2026 Zavala County index case and the Infested Zone movement
  restriction language are unchanged). Every recorded quote still appears on
  the live page and in the archived 2026-07-06 snapshot
  (<https://web.archive.org/web/20260706083248/https://www.tahc.texas.gov/emergency/nws.html>).
  Updated both entries' `source_text_sha256`, `as_of`, and `checked` dates to
  2026-12-31.
* **EU Pollinators page — `eu-pollinator-reversal-2030`.** Two recorded quotes
  embedded raw HTML (`<div class="ecl-list-illustration__title">1 in 3</div>`
  and `…1 in 10…`). The live oracle compares quotes with normalized page text,
  from which tags have been stripped, so those markup-bearing quotes could
  never match; the page's number/description pairings are unchanged on the
  live page and in the archived 2026-12-19 snapshot
  (<https://web.archive.org/web/20261219120723/https://environment.ec.europa.eu/topics/nature-and-biodiversity/pollinators_en>).
  Replaced them with the normalized-text quotes "1 in 3 bee, butterfly and
  hoverfly species is proven to be in decline" and "1 in 10 bee and butterfly
  species is threatened with extinction"; added the archive URL and updated
  `as_of`/`checked` to 2026-12-31.
* **Brooks Institute digest — `utah-insect-meat-substitute-labeling-2025`.**
  The recorded quote `signed</a> into law` was markup-dependent; the live page
  still says "signed into law" (with `signed` hyperlinked). Recorded the
  normalized-text quote "signed into law" and updated `checked` to 2026-12-31.
* **NCBI pages — `north-american-insect-protection-gap-2026` and
  `eu-live-insects-feed-2024`.** The PubMed record page now answers the live
  oracle's plain HTTP client with an HTTP 203 cookie challenge ("Cookies must be
  enabled"), and the PMC page answers it with a captcha shell; neither contains
  the article text to `urllib`. Switched those two `source_url` values to the
  official NCBI E-utilities record endpoints for the same records
  (`efetch.fcgi?db=pubmed&id=41770926&retmode=xml` and
  `efetch.fcgi?db=pmc&id=PMC13026134&retmode=xml`), which return the same
  abstracts/article text verbatim and pass the live oracle. The archived
  2026-05-10 PubMed snapshot
  (<https://web.archive.org/web/20260510060328/https://pubmed.ncbi.nlm.nih.gov/41770926/>)
  confirms the three PNAS quotes; recorded it as `archive_url` on the PNAS
  claim. Updated `checked` to 2026-12-31.
* **Cornell LII — `esa-invertebrate-definition`.** The earlier failure was a
  local CA-bundle certificate-verification error, not page drift; with a
  working CA bundle (`certifi`) the live page still contains "arthropod or
  other invertebrate" and passes unchanged.
* **UK legislation.gov.uk — `uk-sentience-decapods-cephalopods`.** On
  2026-12-31 the live site returned HTTP 503 ("Site is currently undergoing
  scheduled maintenance"), verified separately with `curl` and a browser user
  agent. The live oracle now reports an explicit skip for HTTP 503 scheduled
  maintenance rather than treating the outage as a missing quote or a ledger
  drift; no ledger change was made for this claim.

## What this project does *not* claim

* It does not claim its registries are exhaustive. They are curated.
* It does not opine on unsettled law; holdings are summarized and cited, not
  adjudicated.
* It does not assert that every colourful figure from the source literature is
  in the manuscript — only those bound either to a registry token or to a
  live-verifiable ledger entry are stated as numbers; others are described
  qualitatively with a citation.
