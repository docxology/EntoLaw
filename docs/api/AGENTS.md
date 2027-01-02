# Maintaining the API index

Check signatures against [the source](../../src/README.md). Include the
input path, return value and any files written by each documented call.
When the release metadata changes, test both the CLI and the Python entry
point against the same checkout. Run `python scripts/check_docs_inventory.py`
from the project root to verify the documentation links.
