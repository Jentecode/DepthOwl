"""Tests voor het downloadscript, zonder internet: we maken een nep-zip in tmp_path."""

import hashlib
import zipfile

import pytest

from depthowl.data import download_visdrone as dv


def make_fake_zip(zip_path, extra_files=()):
    """Maak een kleine nep-zip met 5 beelden, 5 annotaties en eventuele extra bestanden."""
    with zipfile.ZipFile(zip_path, "w") as zf:
        for i in range(5):
            zf.writestr(f"{dv.IMAGES_PREFIX}img_{i}.jpg", b"beeld")
            zf.writestr(f"{dv.ANNOTATIONS_PREFIX}img_{i}.txt", b"1,2,3,4,1,1,0,0\n")
        for name in extra_files:
            zf.writestr(name, b"rommel")
    return zip_path


def test_check_sha256_accepts_correct_hash(tmp_path):
    """Een juiste hash wordt aanvaard en het bestand blijft staan."""
    f = tmp_path / "x.zip"
    f.write_bytes(b"hallo")
    dv.check_sha256(f, hashlib.sha256(b"hallo").hexdigest())
    assert f.exists()


def test_check_sha256_wrong_hash_stops_and_deletes(tmp_path):
    """Een foute hash stopt het script en verwijdert het bestand."""
    f = tmp_path / "x.zip"
    f.write_bytes(b"hallo")
    with pytest.raises(SystemExit):
        dv.check_sha256(f, "0" * 64)
    assert not f.exists()


def test_extract_keeps_only_first_images(tmp_path):
    """Alleen de eerste N beelden (op naam) en hun annotaties worden uitgepakt."""
    zip_path = make_fake_zip(tmp_path / "data.zip")
    out = tmp_path / "out"
    count = dv.extract_first_images(zip_path, out, max_images=2)
    assert count == 2
    assert sorted(p.name for p in (out / "images").iterdir()) == ["img_0.jpg", "img_1.jpg"]
    assert sorted(p.name for p in (out / "annotations").iterdir()) == ["img_0.txt", "img_1.txt"]


def test_extract_malicious_name_stays_inside(tmp_path):
    """Een naam met ../ belandt nooit buiten de doelmap."""
    evil = dv.IMAGES_PREFIX + "../../evil.jpg"
    zip_path = make_fake_zip(tmp_path / "data.zip", extra_files=[evil])
    out = tmp_path / "out"
    dv.extract_first_images(zip_path, out)
    assert not (tmp_path / "evil.jpg").exists()
    assert not (out / "evil.jpg").exists()
    assert (out / "images" / "evil.jpg").exists()


def test_extract_ignores_other_files(tmp_path):
    """Andere bestanden zoals .DS_Store worden genegeerd."""
    extra = ["VisDrone2019-DET-val/.DS_Store", dv.IMAGES_PREFIX + ".DS_Store", "readme.txt"]
    zip_path = make_fake_zip(tmp_path / "data.zip", extra_files=extra)
    out = tmp_path / "out"
    dv.extract_first_images(zip_path, out)
    all_files = sorted(p.name for p in out.rglob("*") if p.is_file())
    assert ".DS_Store" not in all_files
    assert "readme.txt" not in all_files
    assert len(all_files) == 10
