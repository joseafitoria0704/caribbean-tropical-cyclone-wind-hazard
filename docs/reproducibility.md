# Reproducibility

## What the repository preserves

The repository preserves:

- the workflow logic;
- all explicit model parameters;
- a pinned CLIMADA environment;
- country and resolution configuration;
- return periods and local exceedance settings;
- output naming and raster metadata; and
- a NumPy random seed applied before synthetic tracks are generated.

## What exact replication also depends on

Exact numerical replication of a run also depends on elements that the repository does not store:

1. the IBTrACS snapshot used during the run;
2. the LitPop, population, night-light, and geographic auxiliary datasets, which may be updated independently;
3. the exact versions of CLIMADA and its dependencies; and
4. the random state used to generate the synthetic tracks.

Each run writes `run_metadata_<date>.json`, which records the configuration file and its SHA-256 checksum, the Python and package versions, the number of historical and total tracks, and the status of each country.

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

## Quality control after execution

Review:

- the generated `run_metadata_*.json`;
- warnings and discarded events;
- raster NoData percentages;
- minimum and maximum wind speed;
- spatial continuity and boundary artefacts;
- consistency with known historical events;
- sensitivity to spatial resolution and return-period method.

Large data and rasters should be archived in an appropriate data repository rather than in Git.
