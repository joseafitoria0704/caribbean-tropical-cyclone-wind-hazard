"""Generate probabilistic tropical-cyclone wind-hazard GeoTIFFs with CLIMADA.

The workflow is configuration-driven and processes countries sequentially.
It is intended for research reproducibility, not operational forecasting.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import json
import logging
import platform
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np
import rasterio
import yaml
from climada.entity import LitPop
from climada.hazard import Centroids, TCTracks, TropCyclone
from rasterio.transform import from_origin

LOGGER = logging.getLogger("tc_wind_hazard")
VALID_WIND_MODELS = {"H1980", "H08", "H10", "ER11"}
VALID_EXCEEDANCE_METHODS = {
    "interpolate",
    "extrapolate",
    "extrapolate_constant",
    "stepfunction",
}


def load_config(path: str | Path) -> dict[str, Any]:
    """Read and validate a YAML configuration."""
    config_path = Path(path)
    with config_path.open("r", encoding="utf-8") as stream:
        config = yaml.safe_load(stream)

    required_sections = {"project", "tracks", "hazard", "exposure", "countries"}
    missing = required_sections.difference(config or {})
    if missing:
        raise ValueError(f"Missing configuration sections: {sorted(missing)}")

    if not config["countries"]:
        raise ValueError("The configuration must contain at least one country.")

    model = str(config["hazard"]["wind_model"])
    if model not in VALID_WIND_MODELS:
        raise ValueError(
            f"Invalid wind model '{model}'. Valid values: {sorted(VALID_WIND_MODELS)}"
        )

    method = str(config["hazard"]["local_exceedance_method"])
    if method not in VALID_EXCEEDANCE_METHODS:
        raise ValueError(
            f"Invalid exceedance method '{method}'. "
            f"Valid values: {sorted(VALID_EXCEEDANCE_METHODS)}"
        )

    return_periods = config["hazard"]["return_periods"]
    if not return_periods or any(float(rp) <= 0 for rp in return_periods):
        raise ValueError("All return periods must be positive.")

    for country in config["countries"]:
        iso3 = str(country["iso3"]).upper()
        if len(iso3) != 3:
            raise ValueError(f"Country code must be ISO3: {iso3!r}")
        if float(country["resolution_arcsec"]) <= 0:
            raise ValueError(f"Resolution must be positive for {iso3}.")

    return config


def package_version(package_name: str) -> str:
    """Return an installed package version or 'unknown'."""
    try:
        return importlib.metadata.version(package_name)
    except importlib.metadata.PackageNotFoundError:
        return "unknown"


def sha256_file(path: Path) -> str:
    """Calculate the SHA-256 checksum of a file."""
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def build_tracks(config: dict[str, Any]) -> tuple[TCTracks, int]:
    """Download historical tracks, interpolate them, and add synthetic tracks."""
    track_cfg = config["tracks"]
    seed = track_cfg.get("random_seed")
    if seed is not None:
        np.random.seed(int(seed))
        LOGGER.info("Random seed set to %s.", seed)

    tracks = TCTracks.from_ibtracs_netcdf(
        provider=str(track_cfg["provider"]),
        basin=str(track_cfg["basin"]),
        year_range=(int(track_cfg["start_year"]), int(track_cfg["end_year"])),
        estimate_missing=True,
    )
    historical_count = tracks.size
    LOGGER.info("Historical tracks: %s", historical_count)

    tracks.equal_timestep(float(track_cfg["timestep_hours"]))
    tracks.calc_perturbed_trajectories(
        nb_synth_tracks=int(track_cfg["synthetic_tracks_per_historical"])
    )
    LOGGER.info("Historical plus synthetic tracks: %s", tracks.size)
    return tracks, historical_count


def create_centroids(
    country_iso3: str,
    resolution_arcsec: float,
    financial_mode: str,
) -> tuple[Centroids, int]:
    """Create calculation centroids from a country-level LitPop exposure."""
    exposure = LitPop.from_countries(
        countries=[country_iso3],
        res_arcsec=float(resolution_arcsec),
        fin_mode=financial_mode,
    )
    exposure.check()

    if exposure.gdf.empty:
        raise ValueError(f"LitPop returned no points for {country_iso3}.")

    lat = exposure.gdf.geometry.y.to_numpy()
    lon = exposure.gdf.geometry.x.to_numpy()
    centroids = Centroids.from_lat_lon(lat, lon)
    return centroids, len(exposure.gdf)


def regular_grid_from_points(
    x: np.ndarray,
    y: np.ndarray,
    values: np.ndarray,
    nodata: float = -9999.0,
) -> tuple[np.ndarray, Any]:
    """Convert regularly spaced point values into a north-up raster grid."""
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    values = np.asarray(values, dtype=float)

    if not (x.size == y.size == values.size):
        raise ValueError("x, y, and values must have the same length.")
    if x.size == 0:
        raise ValueError("Cannot create a raster from zero points.")

    unique_x = np.sort(np.unique(x))
    unique_y = np.sort(np.unique(y))
    if unique_x.size < 2 or unique_y.size < 2:
        raise ValueError("At least two unique x and y coordinates are required.")

    dx = float(np.min(np.diff(unique_x)))
    dy = float(np.min(np.diff(unique_y)))
    if dx <= 0 or dy <= 0:
        raise ValueError("Grid resolution must be positive.")

    xmin = float(unique_x.min())
    ymax = float(unique_y.max())
    width = int(round((unique_x.max() - xmin) / dx)) + 1
    height = int(round((ymax - unique_y.min()) / dy)) + 1

    grid = np.full((height, width), nodata, dtype=np.float32)
    cols = np.rint((x - xmin) / dx).astype(int)
    rows = np.rint((ymax - y) / dy).astype(int)

    valid = (
        (rows >= 0)
        & (rows < height)
        & (cols >= 0)
        & (cols < width)
        & np.isfinite(values)
    )
    grid[rows[valid], cols[valid]] = values[valid].astype(np.float32)

    transform = from_origin(xmin - dx / 2, ymax + dy / 2, dx, dy)
    return grid, transform


def export_return_period_rasters(
    hazard: TropCyclone,
    country_iso3: str,
    output_dir: Path,
    hazard_cfg: dict[str, Any],
) -> list[Path]:
    """Compute local exceedance intensities and export one GeoTIFF per return period."""
    return_periods = [float(rp) for rp in hazard_cfg["return_periods"]]
    method = str(hazard_cfg["local_exceedance_method"])

    gdf, _, _ = hazard.local_exceedance_intensity(
        return_periods=return_periods,
        method=method,
        log_frequency=bool(hazard_cfg.get("log_frequency", True)),
        log_intensity=bool(hazard_cfg.get("log_intensity", True)),
        bin_decimals=hazard_cfg.get("bin_decimals"),
    )

    output_dir.mkdir(parents=True, exist_ok=True)
    x = gdf.geometry.x.to_numpy()
    y = gdf.geometry.y.to_numpy()
    exported: list[Path] = []

    for rp in return_periods:
        column = str(int(rp)) if rp.is_integer() else str(rp)
        if column not in gdf.columns:
            raise KeyError(
                f"Return-period column {column!r} not found. "
                f"Available columns: {list(gdf.columns)}"
            )

        values = gdf[column].to_numpy(dtype=float)
        grid, transform = regular_grid_from_points(x, y, values)
        rp_label = int(rp) if rp.is_integer() else rp
        output_path = output_dir / f"tc_wind_intensity_rp{rp_label}.tif"

        with rasterio.open(
            output_path,
            "w",
            driver="GTiff",
            height=grid.shape[0],
            width=grid.shape[1],
            count=1,
            dtype="float32",
            crs="EPSG:4326",
            transform=transform,
            nodata=-9999.0,
            compress="deflate",
            predictor=3,
        ) as dataset:
            dataset.write(grid, 1)
            dataset.set_band_description(1, "TC wind exceedance intensity")
            dataset.update_tags(
                country_iso3=country_iso3,
                return_period_years=str(rp_label),
                wind_model=str(hazard_cfg["wind_model"]),
                wind_units="m s-1",
                wind_definition="maximum 1-minute sustained wind at 10 m",
                local_exceedance_method=method,
                intensity_threshold_ms=str(hazard_cfg["intensity_threshold_ms"]),
            )

        LOGGER.info("Saved %s", output_path)
        exported.append(output_path)

    return exported


def write_run_metadata(
    config_path: Path,
    config: dict[str, Any],
    historical_track_count: int,
    total_track_count: int,
    country_summaries: list[dict[str, Any]],
    output_root: Path,
) -> Path:
    """Write machine-readable metadata for the run."""
    timestamp = datetime.now(timezone.utc)
    metadata = {
        "created_utc": timestamp.isoformat(),
        "config_file": str(config_path),
        "config_sha256": sha256_file(config_path),
        "python": sys.version,
        "platform": platform.platform(),
        "package_versions": {
            "climada": package_version("climada"),
            "numpy": package_version("numpy"),
            "rasterio": package_version("rasterio"),
            "pyyaml": package_version("PyYAML"),
        },
        "tracks": {
            "historical_count": historical_track_count,
            "total_count": total_track_count,
            **config["tracks"],
        },
        "hazard": config["hazard"],
        "countries": country_summaries,
        "reproducibility_note": (
            "Exact replication also depends on the IBTrACS snapshot and all "
            "CLIMADA auxiliary-data snapshots used during this run."
        ),
    }

    output_root.mkdir(parents=True, exist_ok=True)
    metadata_path = output_root / (
        f"run_metadata_{timestamp.strftime('%Y%m%dT%H%M%SZ')}.json"
    )
    metadata_path.write_text(
        json.dumps(metadata, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    LOGGER.info("Run metadata saved to %s", metadata_path)
    return metadata_path


def run(config_path: str | Path) -> None:
    """Execute the complete workflow."""
    config_path = Path(config_path).resolve()
    config = load_config(config_path)

    output_root = Path(config["project"]["output_dir"])
    if not output_root.is_absolute():
        # Configuration files are stored under <repository>/config/.
        output_root = config_path.parent.parent / output_root
    output_root = output_root.resolve()

    tracks, historical_count = build_tracks(config)
    country_summaries: list[dict[str, Any]] = []

    for country_cfg in config["countries"]:
        iso3 = str(country_cfg["iso3"]).upper()
        resolution = float(country_cfg["resolution_arcsec"])
        country_output = output_root / iso3
        LOGGER.info("Processing %s at %s arc-seconds.", iso3, resolution)

        try:
            centroids, centroid_count = create_centroids(
                country_iso3=iso3,
                resolution_arcsec=resolution,
                financial_mode=str(config["exposure"]["financial_mode"]),
            )
            hazard = TropCyclone.from_tracks(
                tracks,
                centroids=centroids,
                model=str(config["hazard"]["wind_model"]),
                intensity_thres=float(
                    config["hazard"]["intensity_threshold_ms"]
                ),
                max_memory_gb=float(config["hazard"]["max_memory_gb"]),
            )
            hazard.check()

            exported = export_return_period_rasters(
                hazard=hazard,
                country_iso3=iso3,
                output_dir=country_output,
                hazard_cfg=config["hazard"],
            )
            country_summaries.append(
                {
                    "iso3": iso3,
                    "name": country_cfg.get("name"),
                    "resolution_arcsec": resolution,
                    "centroid_count": centroid_count,
                    "exported_files": [str(path) for path in exported],
                    "status": "completed",
                }
            )
        except Exception as exc:
            LOGGER.exception("Country %s failed: %s", iso3, exc)
            country_summaries.append(
                {
                    "iso3": iso3,
                    "name": country_cfg.get("name"),
                    "resolution_arcsec": resolution,
                    "status": "failed",
                    "error": str(exc),
                }
            )

    write_run_metadata(
        config_path=config_path,
        config=config,
        historical_track_count=historical_count,
        total_track_count=tracks.size,
        country_summaries=country_summaries,
        output_root=output_root,
    )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate probabilistic tropical-cyclone wind-hazard GeoTIFFs."
    )
    parser.add_argument(
        "--config",
        required=True,
        help="Path to a YAML configuration file.",
    )
    parser.add_argument(
        "--log-level",
        default="INFO",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    logging.basicConfig(
        level=getattr(logging, args.log_level),
        format="%(asctime)s | %(levelname)s | %(message)s",
    )
    run(args.config)


if __name__ == "__main__":
    main()
