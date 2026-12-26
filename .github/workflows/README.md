# GitHub Actions

This directory contains the committed [`ci.yml`](ci.yml) workflow and its
documentation. The workflow runs a single engine-independent `test` job on
`ubuntu-latest` using `actions/checkout@v4` and `actions/setup-python@v5`
(Python 3.15.2). The full project runs its
[declared local gate](../../config/local_validation.yaml) through the
[local validation runner](../../docs/local_validation.md) because its engine
dependency is a private sibling checkout. Repository settings and external
checks are visible on the pull request separately.
