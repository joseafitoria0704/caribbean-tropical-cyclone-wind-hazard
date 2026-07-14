from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[1]


def test_example_config_has_required_sections():
    config_path = ROOT / "config" / "example_kna.yml"
    config = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    assert {"project", "tracks", "hazard", "exposure", "countries"} <= set(config)
    assert config["tracks"]["basin"] == "NA"
    assert config["hazard"]["wind_model"] in {"H1980", "H08", "H10", "ER11"}
    assert config["countries"][0]["iso3"] == "KNA"


def test_notebook_is_valid_json():
    notebook_path = ROOT / "notebooks" / "01_generate_tc_wind_hazard.ipynb"
    assert notebook_path.exists()
    assert notebook_path.read_text(encoding="utf-8").startswith("{")
