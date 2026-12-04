# Probabilistic Tropical Cyclone Wind Hazard in the Caribbean

[Versión en español](README_es.md)

A reproducible workflow to generate country-level tropical cyclone wind-hazard maps for the Caribbean and adjacent countries using **CLIMADA**, **IBTrACS**, synthetic tropical-cyclone tracks, and centroids derived from **LitPop**.

## Scope

This repository estimates **wind hazard**, expressed as maximum **1-minute sustained wind speed at 10 m above ground** in metres per second, for selected return periods. It does **not** calculate physical damage, economic losses, affected population, or total tropical-cyclone risk.

The workflow:

1. downloads historical North Atlantic tropical-cyclone tracks from IBTrACS;
2. estimates missing track variables where supported by CLIMADA;
3. interpolates tracks to a common time step;
4. generates synthetic tracks by perturbing historical trajectories;
5. creates country-level calculation centroids from LitPop locations;
6. computes tropical-cyclone wind fields with CLIMADA;
7. estimates local exceedance intensities for selected return periods; and
8. exports one GeoTIFF per country and return period.

## Scientific configuration represented in the source material

- IBTrACS provider: `usa`
- Basin: North Atlantic (`NA`)
- Historical period: 1950–2024
- Time step: 0.5 hours
- Synthetic tracks per historical track: 50
- Wind model: `H08` explicitly set in the repository configuration
- Output CRS: EPSG:4326
- Output units: m/s
- Example country: Saint Kitts and Nevis (`KNA`)
- Example spatial resolution: 33.2 arc-seconds
- Configurable return periods: 1–1000 years

The original notebook reported 1,204 historical tracks and 61,404 historical-plus-synthetic tracks. Exact reproduction of that catalogue requires the same IBTrACS snapshot, CLIMADA version, parameters, and random state. See [Reproducibility](docs/reproducibility.md).

## Repository structure

```text
.
├── config/                     Run configurations
├── data/                       Data-availability notes; raw data are not committed
├── docs/                       Methodology, reproducibility, and publication guidance
├── notebooks/                  Didactic notebook that calls the reusable source code
├── outputs/                    Generated outputs are excluded from Git
├── src/                        Reusable Python workflow
├── tests/                      Lightweight validation tests
├── CITATION.cff                Citation metadata
├── environment.yml             Reproducible Conda/Mamba environment
└── README.md
```

## Installation

The recommended installation uses Miniforge/Mamba because CLIMADA has geospatial and scientific dependencies.

```bash
mamba env create -f environment.yml
mamba activate caribbean-tc-wind-hazard
```

Register the environment as a Jupyter kernel:

```bash
python -m ipykernel install --user \
  --name caribbean-tc-wind-hazard \
  --display-name "Python (Caribbean TC Wind Hazard)"
```

## Run the example

From the repository root:

```bash
python src/tc_wind_hazard.py --config config/example_kna.yml
```

Or open:

```text
notebooks/01_generate_tc_wind_hazard.ipynb
```

The first execution may download IBTrACS, LitPop, population, night-light, and geographic reference data used by CLIMADA. Runtime and storage requirements can be substantial because the catalogue contains tens of thousands of events.

## Run multiple countries

Edit `config/caribbean_region.yml`, review every ISO3 code and resolution, and run:

```bash
python src/tc_wind_hazard.py --config config/caribbean_region.yml
```

Countries are processed sequentially to reduce memory pressure.

## Outputs

GeoTIFFs are written to:

```text
outputs/hazard_maps_per_country/<ISO3>/tc_wind_intensity_rp<RP>.tif
```

Each raster includes metadata tags for the country, return period, wind model, wind units, averaging period, and local exceedance method.

Generated rasters, downloaded data, and large intermediate files are intentionally excluded from Git. See [Data availability](data/README.md).

## Important methodological choices

The configuration makes choices that were implicit in the original notebook explicit:

- `wind_model: H08`
- `intensity_threshold_ms: 17.5`
- `local_exceedance_method: interpolate`
- `log_frequency: true`
- `log_intensity: true`
- `random_seed: 42`

The seed `42` is a **new reproducibility setting for future runs**. It does not prove exact reproduction of the original unseeded run.

The default local exceedance method is `interpolate`, matching CLIMADA's default. Depending on the local event set, return periods outside the supported range can produce `NaN`. Changing this to `extrapolate`, `extrapolate_constant`, or `stepfunction` is a scientific decision and must be documented.

## Limitations

Key limitations include:

- uncertainty in historical track and intensity observations;
- uncertainty introduced by estimating missing IBTrACS variables;
- synthetic tracks perturb trajectories but do not represent every source of cyclone uncertainty;
- the parametric wind model simplifies cyclone structure and terrain effects;
- LitPop locations are used as calculation centroids and may not align exactly with administrative boundaries;
- results depend on data snapshots, software versions, random state, spatial resolution, and exceedance-method choices;
- wind hazard is only one component of tropical-cyclone risk and excludes rainfall, river flooding, storm surge, exposure, and vulnerability.

See [Methodology](docs/methodology_es.md) and [Technical review before release](docs/technical_review_before_release_es.md).

## Citation

Use the repository citation available through GitHub's **Cite this repository** function, generated from [CITATION.cff](CITATION.cff). Update the repository URL, version, release date, ORCID, affiliation, and licence before the first public release.

## Licence and publication status

**A licence has intentionally not been assigned.** Before making the repository public, confirm ownership and publication authorization for:

- the code;
- the technical report;
- institutional branding and logos;
- figures and maps;
- derived outputs; and
- any employer or client work product.

Review [Licence decision required](LICENSE_DECISION_REQUIRED.md) and the [publication checklist](docs/github_publication_step_by_step_es.md).

## Acknowledgements

This work uses CLIMADA and IBTrACS. Add institutional acknowledgements only after confirming the wording and authorization with the relevant organization or project.
