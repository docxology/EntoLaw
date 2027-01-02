# Verification — EntoLaw

Provision the declared locked Python 3.15.2 environment from the project root
(see [local validation](local_validation.md)):

```bash
uv sync --locked --offline --extra dev --no-python-downloads
```

Run these checks from a clean checkout with the locked environment:

```bash
.venv/bin/python -m pytest -q
```

| Surface | Verified by |
| --- | --- |
| Tests | `.venv/bin/python -m pytest -q` |
| Manuscript sources | files listed in `docs/manuscript/config.yaml` exist, are non-empty, and contain no unresolved placeholders |
| Documentation | `docs/` pages and local links resolve |
| Versioning | the planned `2027.01.02` version agrees across package and manuscript metadata, with historical release identifiers checked separately |

## Expected results

Tests pass and the repository satisfies the required checks of
`docs/repository-standard.md`. Record exact command output when changing
results, figures, or manuscript claims.
