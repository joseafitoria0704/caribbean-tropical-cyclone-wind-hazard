# Contributing

Contributions should preserve scientific traceability.

Before opening a pull request:

1. create a branch;
2. document every methodological change;
3. update the relevant YAML configuration;
4. update the methodology or reproducibility notes;
5. run `python -m compileall src`;
6. run `pytest -q`;
7. avoid committing raw data, caches, or large outputs; and
8. include a concise description of numerical differences caused by the change.

Scientific changes to wind models, track generation, return-period estimation, thresholds, resolution, or source datasets should not be mixed with purely editorial changes.
