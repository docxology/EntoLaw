# Testing

Provision the declared locked Python 3.15.2 environment (see
[local validation](../local_validation.md)):

```bash
uv sync --locked --offline --extra dev --no-python-downloads
```

Tests live under `tests/` and run with:

```bash
.venv/bin/python -m pytest -q
```

CI in `.github/workflows/ci.yml` invokes the engine-independent test subset.
Keep tests deterministic, offline, and based on real files or crafted temporary
fixtures.
