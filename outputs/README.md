# Outputs

This directory is intentionally kept empty in Git.

The workflow generates country-level GeoTIFF files under:

```text
outputs/hazard_maps_per_country/<ISO3>/
```

Do not commit full-resolution rasters or large intermediate hazard catalogues directly to the repository. For a scientific release, archive them separately with checksums, metadata, licence information, and a link from the GitHub release.
