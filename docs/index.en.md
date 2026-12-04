# Probabilistic Tropical Cyclone Wind Hazard in the Caribbean

A reproducible workflow to generate country-level tropical cyclone wind-hazard maps for the Caribbean and adjacent countries using **CLIMADA**, **IBTrACS**, synthetic tropical-cyclone tracks, and centroids derived from **LitPop**.

## Scope

The tool estimates **wind hazard**, expressed as maximum **1-minute sustained wind speed at 10 m above ground** in metres per second, for selected return periods. It does **not** calculate physical damage, economic losses, affected population, or total tropical-cyclone risk.

The workflow:

1. downloads historical tropical-cyclone tracks from IBTrACS;
2. estimates missing track variables where supported by CLIMADA;
3. interpolates tracks to a common time step;
4. generates synthetic tracks by perturbing historical trajectories;
5. creates country-level calculation centroids from LitPop locations;
6. computes tropical-cyclone wind fields with CLIMADA;
7. estimates local exceedance intensities for selected return periods; and
8. exports one GeoTIFF per country and return period.

## Included configuration

The configurations in `config/` use:

- IBTrACS provider: `usa`;
- basin: North Atlantic (`NA`);
- historical period: 1950–2024;
- time step: 0.5 hours;
- synthetic tracks per historical track: 50;
- wind model: `H08`;
- intensity threshold: 17.5 m/s;
- exceedance method: `interpolate`, with logarithmic interpolation of frequency and intensity;
- random seed: `42`.

The one-country example (`config/example_kna.yml`) covers Saint Kitts and Nevis (`KNA`) at 33.2 arc-seconds with return periods from 1 to 1000 years. The regional configuration (`config/caribbean_region.yml`) includes 24 countries at 33.2, 60, and 90 arc-seconds with return periods from 5 to 500 years.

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

Or open the notebook `notebooks/01_generate_tc_wind_hazard.ipynb`.

During execution CLIMADA obtains the IBTrACS data and the population, night-light, and geographic auxiliary data used by LitPop; check the CLIMADA documentation for the download requirements of each dataset. Runtime and storage requirements can be substantial because the catalogue contains tens of thousands of events.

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

Each raster includes metadata tags for the country, return period, wind model, wind units, wind definition, local exceedance method, and intensity threshold. Each run also writes `run_metadata_<date>.json` with the configuration, software versions, and the status of each country.

Generated rasters, downloaded data, and intermediate files are excluded from Git.

## Important methodological choices

The configuration makes the following choices explicit:

- `wind_model: H08`
- `intensity_threshold_ms: 17.5`
- `local_exceedance_method: interpolate`
- `log_frequency: true`
- `log_intensity: true`
- `random_seed: 42`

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

See [Methodology](methodology.md) and [Reproducibility](reproducibility.md).

## Licence

The code is distributed under the IDB open-source software licence and the documentation under the CC-BY 4.0 licence; see the `LICENSE.md` file in the repository.

## Acknowledgements

This work uses CLIMADA and IBTrACS.
