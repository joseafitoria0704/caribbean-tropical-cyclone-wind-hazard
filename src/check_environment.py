"""Print the versions relevant to project reproducibility."""

from __future__ import annotations

import importlib.metadata
import json
import platform
import sys


def version(name: str) -> str:
    try:
        return importlib.metadata.version(name)
    except importlib.metadata.PackageNotFoundError:
        return "not installed"


information = {
    "python": sys.version,
    "platform": platform.platform(),
    "packages": {
        name: version(name)
        for name in [
            "climada",
            "numpy",
            "rasterio",
            "PyYAML",
            "pandas",
            "geopandas",
            "matplotlib",
        ]
    },
}

print(json.dumps(information, indent=2))
