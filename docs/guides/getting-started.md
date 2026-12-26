# Getting started

A source-anchored, reproducible reference for entomological law (legal entomology): the synthetic field where insects and the legal system collide. The reference is organized around eight registered legal roles an insect can occupy — witness, regulated threat, protected subject, 

## Run the local checks

Provision the declared locked Python 3.15.2 environment as described in
[local validation](../local_validation.md):

```bash
uv sync --locked --offline --extra dev --no-python-downloads
```

Then run the tests:

```bash
.venv/bin/python -m pytest -q
```

Inspect [../verification.md](../verification.md) for what each check proves and
[../repository-standard.md](../repository-standard.md) for the repository
contract.
