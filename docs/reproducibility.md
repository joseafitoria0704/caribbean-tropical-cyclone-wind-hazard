# Reproducibility

## What can be reproduced from this repository

The repository preserves:

- the workflow logic;
- all explicit model parameters;
- a pinned CLIMADA environment;
- country and resolution configuration;
- return periods and local exceedance settings;
- output naming and raster metadata; and
- a future-run random seed.

## What is not sufficient for exact replication of the original run

The source notebook did not record every element needed to recreate the original numerical output exactly. In particular:

1. The synthetic-track random seed was not documented.
2. The notebook output reported an IBTrACS cache snapshot dated 2024-12-09, but that file is not included.
3. The exact CLIMADA and dependency versions used during the original run were not embedded in the notebook.
4. Auxiliary LitPop, population, night-light, and geographic datasets may be updated independently.
5. The original notebook suppressed warnings, including a warning that the cached IBTrACS file was older than 180 days.
6. The original output included absolute local Windows paths, which have been removed from the public notebook.

Therefore, the repository is a reproducible implementation for **new controlled runs**, but it should not claim bit-for-bit reproduction of the earlier results unless the original data snapshot and environment are recovered.

## Minimum reproducibility record for each official run

Archive together:

- the YAML configuration;
- `run_metadata_*.json`;
- the exact `environment.yml`;
- `mamba env export --from-history`;
- the IBTrACS filename, modification date, size, and SHA-256 checksum;
- the count of accepted and discarded historical events;
- the generated synthetic-track catalogue or a documented deterministic procedure;
- the CLIMADA data directory inventory;
- the code commit hash;
- output checksums; and
- a short quality-control report.

## Recommended release process

1. Create a Git tag such as `v0.1.0`.
2. Create a GitHub release linked to that tag.
3. Archive large data and rasters in an appropriate data repository rather than Git.
4. Add permanent identifiers to the GitHub release and `CITATION.cff`.
5. Record any differences between the released run and the technical report.
