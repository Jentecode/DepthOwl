from pathlib import Path

from depthowl import config


def test_data_dir_default(monkeypatch):
    monkeypatch.delenv("DEPTHOWL_DATA_DIR", raising=False)
    assert config.get_data_dir() == Path("data")
    assert config.get_raw_dir() == Path("data") / "raw"


def test_data_dir_override(monkeypatch, tmp_path):
    monkeypatch.setenv("DEPTHOWL_DATA_DIR", str(tmp_path))
    assert config.get_data_dir() == tmp_path
    assert config.get_raw_dir() == tmp_path / "raw"
