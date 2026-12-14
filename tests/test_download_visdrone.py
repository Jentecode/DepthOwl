"""Tests voor het downloadscript, zonder netwerk."""

import hashlib
import stat
import zipfile

import pytest

from depthowl.data import download_visdrone as dv

ROOT = dv.ZIP_ROOT


def make_zip(path, entries):
    """Maak een zip met entries: lijst van (naam, bytes) of ZipInfo-tuples."""
    with zipfile.ZipFile(path, "w") as zf:
        for name, data in entries:
            zf.writestr(name, data)
    return path


def fake_visdrone_zip(path, n=5):
    entries = []
    for i in range(n):
        stem = f"img_{i:03d}"
        entries.append((f"{ROOT}/images/{stem}.jpg", b"jpgdata"))
        entries.append((f"{ROOT}/annotations/{stem}.txt", b"1,2,3,4,1,1,0,0\n"))
    entries.append((f"{ROOT}/.DS_Store", b"junk"))
    entries.append((f"{ROOT}/images/.DS_Store", b"junk"))
    return make_zip(path, entries)


# (a) hash-verificatie
def test_verify_sha256_ok(tmp_path):
    f = tmp_path / "x.zip"
    f.write_bytes(b"hallo")
    dv.verify_sha256(f, hashlib.sha256(b"hallo").hexdigest())
    assert f.exists()


def test_verify_sha256_mismatch_deletes_file(tmp_path):
    f = tmp_path / "x.zip"
    f.write_bytes(b"hallo")
    with pytest.raises(dv.DownloadError, match="SHA256"):
        dv.verify_sha256(f, "0" * 64)
    assert not f.exists()


def test_download_rejects_non_https(tmp_path):
    with pytest.raises(dv.DownloadError):
        dv.download(tmp_path / "x.zip", url="http://example.com/x.zip")


# (b) veilig uitpakken
@pytest.mark.parametrize("bad_name", [
    "../evil.txt",
    f"{ROOT}/annotations/../../evil.txt",
    "/etc/evil.txt",
    "/tmp/evil.txt",
])
def test_safe_extract_rejects_dangerous_paths(tmp_path, bad_name):
    zp = make_zip(tmp_path / "bad.zip", [
        (f"{ROOT}/images/a.jpg", b"x"),
        (bad_name, b"evil"),
    ])
    out = tmp_path / "out"
    with pytest.raises(dv.DownloadError):
        dv.safe_extract(zp, out)
    assert not out.exists()
    assert not (tmp_path / "evil.txt").exists()


def test_safe_extract_rejects_symlink(tmp_path):
    zp = tmp_path / "link.zip"
    info = zipfile.ZipInfo(f"{ROOT}/images/link.jpg")
    info.external_attr = (stat.S_IFLNK | 0o777) << 16
    with zipfile.ZipFile(zp, "w") as zf:
        zf.writestr(info, "/etc/passwd")
    with pytest.raises(dv.DownloadError, match="Symlink"):
        dv.safe_extract(zp, tmp_path / "out")


def test_safe_extract_skips_unexpected_files(tmp_path):
    zp = make_zip(tmp_path / "v.zip", [
        (f"{ROOT}/images/a.jpg", b"x"),
        (f"{ROOT}/annotations/a.txt", b"x"),
        (f"{ROOT}/images/script.py", b"print(1)"),
        (f"{ROOT}/other/b.jpg", b"x"),
        (f"{ROOT}/.DS_Store", b"x"),
    ])
    out = tmp_path / "out"
    dv.safe_extract(zp, out, max_images=0)
    files = sorted(p.relative_to(out).as_posix() for p in out.rglob("*") if p.is_file())
    assert files == ["annotations/a.txt", "images/a.jpg"]


def test_safe_extract_enforces_size_limit(tmp_path):
    zp = make_zip(tmp_path / "big.zip", [(f"{ROOT}/images/a.jpg", b"x" * 1000)])
    with pytest.raises(dv.DownloadError, match="limiet"):
        dv.safe_extract(zp, tmp_path / "out", max_total_bytes=500)


# (c) --max-images
def test_max_images_keeps_first_n_pairs(tmp_path):
    zp = fake_visdrone_zip(tmp_path / "v.zip", n=5)
    out = tmp_path / "out"
    n = dv.safe_extract(zp, out, max_images=3)
    assert n == 3
    assert sorted(p.name for p in (out / "images").iterdir()) == [
        "img_000.jpg", "img_001.jpg", "img_002.jpg"]
    assert sorted(p.name for p in (out / "annotations").iterdir()) == [
        "img_000.txt", "img_001.txt", "img_002.txt"]


def test_max_images_zero_means_all(tmp_path):
    zp = fake_visdrone_zip(tmp_path / "v.zip", n=5)
    assert dv.safe_extract(zp, tmp_path / "out", max_images=0) == 5


# main(): idempotent en zonder netwerk
def test_main_is_idempotent(tmp_path, monkeypatch):
    out = tmp_path / "visdrone"
    (out / "images").mkdir(parents=True)
    (out / "images" / "a.jpg").write_bytes(b"x")

    def no_network(*args, **kwargs):
        raise AssertionError("mag niet downloaden")

    monkeypatch.setattr(dv, "download", no_network)
    assert dv.main(["--out", str(out)]) == 0


def test_main_uses_existing_zip_after_hash_check(tmp_path, monkeypatch):
    out = tmp_path / "visdrone"
    out.mkdir()
    zp = fake_visdrone_zip(out / dv.ZIP_NAME, n=4)
    monkeypatch.setattr(dv, "EXPECTED_SHA256", dv.sha256_file(zp))
    monkeypatch.setattr(dv, "download", lambda *a, **k: pytest.fail("mag niet downloaden"))
    assert dv.main(["--out", str(out), "--max-images", "2"]) == 0
    assert len(list((out / "images").iterdir())) == 2


def test_main_wrong_hash_of_existing_zip_fails(tmp_path, monkeypatch):
    out = tmp_path / "visdrone"
    out.mkdir()
    zp = fake_visdrone_zip(out / dv.ZIP_NAME, n=2)
    monkeypatch.setattr(dv, "download", lambda *a, **k: pytest.fail("mag niet downloaden"))
    assert dv.main(["--out", str(out)]) == 1
    assert not zp.exists()
    assert not (out / "images").exists()


# --force en de marker (S-001)
def _own_files(out):
    (out / "images").mkdir(parents=True)
    (out / "annotations").mkdir()
    (out / "images" / "vakantie.jpg").write_bytes(b"eigen")
    (out / "annotations" / "notes.txt").write_bytes(b"eigen")


def test_force_without_marker_refuses_and_keeps_files(tmp_path, monkeypatch):
    out = tmp_path / "eigen"
    _own_files(out)
    monkeypatch.setattr(dv, "download", lambda *a, **k: pytest.fail("mag niet downloaden"))
    assert dv.main(["--out", str(out), "--force"]) == 1
    assert (out / "images" / "vakantie.jpg").read_bytes() == b"eigen"
    assert (out / "annotations" / "notes.txt").read_bytes() == b"eigen"


def test_extract_writes_marker_and_force_with_marker_works(tmp_path, monkeypatch):
    out = tmp_path / "visdrone"
    out.mkdir()
    zp = fake_visdrone_zip(out / dv.ZIP_NAME, n=4)
    monkeypatch.setattr(dv, "EXPECTED_SHA256", dv.sha256_file(zp))
    monkeypatch.setattr(dv, "download", lambda *a, **k: pytest.fail("mag niet downloaden"))
    assert dv.main(["--out", str(out), "--max-images", "3"]) == 0
    assert (out / dv.MARKER_NAME).is_file()
    (out / "images" / "oud.jpg").write_bytes(b"oud")
    assert dv.main(["--out", str(out), "--max-images", "2", "--force"]) == 0
    assert sorted(p.name for p in (out / "images").iterdir()) == ["img_000.jpg", "img_001.jpg"]
    assert (out / dv.MARKER_NAME).is_file()


def test_force_with_wrong_hash_deletes_nothing(tmp_path, monkeypatch):
    out = tmp_path / "visdrone"
    _own_files(out)
    dv.write_marker(out)
    fake_visdrone_zip(out / dv.ZIP_NAME, n=2)
    monkeypatch.setattr(dv, "download", lambda *a, **k: pytest.fail("mag niet downloaden"))
    assert dv.main(["--out", str(out), "--force"]) == 1
    assert (out / "images" / "vakantie.jpg").exists()
    assert (out / "annotations" / "notes.txt").exists()


# redirect naar http (S-005)
class _FakeResponse:
    def __init__(self, final_url, data=b"data"):
        self._url = final_url
        self._data = data

    def geturl(self):
        return self._url

    def read(self, n=-1):
        data, self._data = self._data, b""
        return data

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def test_download_rejects_redirect_to_http(tmp_path, monkeypatch):
    monkeypatch.setattr(dv.urllib.request, "urlopen",
                        lambda *a, **k: _FakeResponse("http://evil.example/x.zip"))
    dest = tmp_path / "x.zip"
    with pytest.raises(dv.DownloadError, match="niet-HTTPS"):
        dv.download(dest, expected_sha256=hashlib.sha256(b"data").hexdigest())
    assert not dest.exists()
    assert not (tmp_path / "x.zip.part").exists()


def test_download_accepts_https_redirect(tmp_path, monkeypatch):
    monkeypatch.setattr(dv.urllib.request, "urlopen",
                        lambda *a, **k: _FakeResponse("https://objects.example/x.zip"))
    dest = tmp_path / "x.zip"
    dv.download(dest, expected_sha256=hashlib.sha256(b"data").hexdigest())
    assert dest.read_bytes() == b"data"
