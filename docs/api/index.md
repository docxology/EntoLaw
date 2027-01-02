# EntoLaw API index

Run the examples from the repository root in the locked development environment.
Pass the project directory to functions that need registry or metadata files.

| Module | Call | Result |
| --- | --- | --- |
| [Metrics](../../src/metrics.py) | `compute()` | A `FieldMetrics` summary of the registries |
| [Metrics](../../src/metrics.py) | `role_coverage_matrix()` | A nested mapping of role coverage counts |
| [Validation](../../src/validation.py) | `validate_registries(project_root)` | A `ValidationSummary` of registry findings |
| [Manuscript variables](../../src/manuscript_variables.py) | `generate_variables(project_root)` | A dictionary of substitution names and values |
| [Manuscript variables](../../src/manuscript_variables.py) | `save_variables(variables, output_path)` | Writes the mapping to disk and returns the output path |
| [Release metadata](../../src/release_metadata.py) | `collect_metadata(project_root)` | Parsed metadata keyed by filename |
| [Release metadata](../../src/release_metadata.py) | `check_metadata_consistency(project_root)` | A list of discrepancies, empty when the checks pass |

## Check a draft

```python
from pathlib import Path
from src.release_metadata import check_metadata_consistency

for message in check_metadata_consistency(Path.cwd()):
    print(message)
```

The [command-line check](../../scripts/check_metadata_consistency.py)
runs the same comparisons. Run `python scripts/check_metadata_consistency.py`
to fail a build when the draft and archive metadata disagree.
See the [versioning guide](../guides/versioning-and-releases.md) for
the distinction between a planned edition and an archived manuscript.
