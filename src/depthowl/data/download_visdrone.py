"""Download de VisDrone2019-DET-valset en pak een (deel van de) beelden uit.

Gebruik:
    python -m depthowl.data.download_visdrone [--out MAP] [--max-images N] [--force]

Veiligheid:
- De URL staat vast in de code (HTTPS); je kan geen andere URL meegeven.
- Het zip-bestand wordt eerst naar een tijdelijk bestand gedownload en pas na
  een geslaagde SHA256-controle hernoemd.
- Bij het uitpakken wordt elke entry gecontroleerd (geen absolute paden, geen
  `..`, geen symlinks) en worden enkel .jpg-beelden en .txt-annotaties uit de
  verwachte mappen uitgepakt. De totale uitgepakte grootte is begrensd.
"""

from __future__ import annotations

import argparse
import hashlib
import shutil
import stat
import sys
import urllib.request
import zipfile
from pathlib import Path, PurePosixPath

from depthowl.config import get_raw_dir

URL = "https://github.com/ultralytics/assets/releases/download/v0.0.0/VisDrone2019-DET-val.zip"
EXPECTED_SHA256 = "abeea063037e5d20398837deb11084e652402a34ddf4f207bdf541a6f2a35ef9"
EXPECTED_SIZE = 81_638_851
ZIP_NAME = "VisDrone2019-DET-val.zip"
ZIP_ROOT = "VisDrone2019-DET-val"
# Markerbestand dat het script na een geslaagde uitpak schrijft. `--force` wist
# alleen mappen waarin deze marker staat.
MARKER_NAME = ".depthowl-visdrone"

# Toegelaten submappen in het zip en de extensie die er bij hoort.
ALLOWED_DIRS = {"images": ".jpg", "annotations": ".txt"}

DOWNLOAD_TIMEOUT_S = 60
MAX_TOTAL_UNCOMPRESSED = 200 * 1024 * 1024  # 200 MB, bescherming tegen zip-bombs
DEFAULT_MAX_IMAGES = 50
CHUNK_SIZE = 1024 * 1024


class DownloadError(Exception):
    """Fout bij downloaden, verifiëren of uitpakken."""


def sha256_file(path: Path) -> str:
    """Bereken de SHA256-hash van een bestand."""
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(CHUNK_SIZE), b""):
            digest.update(chunk)
    return digest.hexdigest()


def verify_sha256(path: Path, expected: str) -> None:
    """Controleer de hash; bij een mismatch wordt het bestand verwijderd."""
    actual = sha256_file(path)
    if actual != expected.lower():
        path.unlink(missing_ok=True)
        raise DownloadError(
            f"SHA256 klopt niet voor {path.name}: verwacht {expected}, kreeg {actual}. "
            "Het bestand is verwijderd."
        )


def download(dest: Path, url: str = URL, expected_sha256: str = EXPECTED_SHA256,
             timeout: float = DOWNLOAD_TIMEOUT_S) -> None:
    """Download `url` naar `dest` via een tijdelijk bestand en verifieer de hash."""
    if not url.startswith("https://"):
        raise DownloadError("Alleen HTTPS-downloads zijn toegelaten.")
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_name(dest.name + ".part")
    try:
        with urllib.request.urlopen(url, timeout=timeout) as response, tmp.open("wb") as out:
            # urlopen volgt redirects; weiger als we niet meer op HTTPS zitten.
            if not response.geturl().startswith("https://"):
                raise DownloadError("Redirect naar een niet-HTTPS-adres geweigerd.")
            total = 0
            while chunk := response.read(CHUNK_SIZE):
                total += len(chunk)
                if total > EXPECTED_SIZE * 2:
                    raise DownloadError("Download is veel groter dan verwacht; afgebroken.")
                out.write(chunk)
        verify_sha256(tmp, expected_sha256)
    except BaseException:
        tmp.unlink(missing_ok=True)
        raise
    tmp.replace(dest)


def _is_symlink(info: zipfile.ZipInfo) -> bool:
    mode = info.external_attr >> 16
    return stat.S_ISLNK(mode)


def check_member(info: zipfile.ZipInfo) -> None:
    """Weiger gevaarlijke entries (absolute paden, `..`, symlinks)."""
    name = info.filename
    path = PurePosixPath(name.replace("\\", "/"))
    if name.startswith(("/", "\\")) or path.is_absolute() or (len(name) > 1 and name[1] == ":"):
        raise DownloadError(f"Absoluut pad in zip geweigerd: {name!r}")
    if ".." in path.parts:
        raise DownloadError(f"Path traversal in zip geweigerd: {name!r}")
    if _is_symlink(info):
        raise DownloadError(f"Symlink in zip geweigerd: {name!r}")


def _wanted_kind(info: zipfile.ZipInfo) -> str | None:
    """Geef 'images' of 'annotations' terug als de entry uitgepakt mag worden."""
    if info.is_dir():
        return None
    parts = PurePosixPath(info.filename).parts
    if len(parts) != 3 or parts[0] != ZIP_ROOT:
        return None
    kind, filename = parts[1], parts[2]
    ext = ALLOWED_DIRS.get(kind)
    if ext is None or not filename.lower().endswith(ext) or filename.startswith("."):
        return None
    return kind


def select_members(zf: zipfile.ZipFile, max_images: int) -> list[zipfile.ZipInfo]:
    """Kies de eerste `max_images` beelden (gesorteerd) en hun annotaties.

    `max_images == 0` betekent: alles. Alle entries worden eerst gecontroleerd.
    """
    images: dict[str, zipfile.ZipInfo] = {}
    annotations: dict[str, zipfile.ZipInfo] = {}
    for info in zf.infolist():
        check_member(info)
        kind = _wanted_kind(info)
        stem = PurePosixPath(info.filename).stem
        if kind == "images":
            images[stem] = info
        elif kind == "annotations":
            annotations[stem] = info

    stems = sorted(images)
    if max_images > 0:
        stems = stems[:max_images]
    selected = [images[s] for s in stems]
    selected += [annotations[s] for s in stems if s in annotations]
    return selected


def safe_extract(zip_path: Path, out_dir: Path, max_images: int = DEFAULT_MAX_IMAGES,
                 max_total_bytes: int = MAX_TOTAL_UNCOMPRESSED) -> int:
    """Pak de gekozen entries veilig uit naar `out_dir/images` en `out_dir/annotations`.

    Geeft het aantal uitgepakte beelden terug.
    """
    with zipfile.ZipFile(zip_path) as zf:
        members = select_members(zf, max_images)
        total = sum(m.file_size for m in members)
        if total > max_total_bytes:
            raise DownloadError(
                f"Uitgepakte grootte ({total} bytes) is groter dan de limiet "
                f"({max_total_bytes} bytes); uitpakken geweigerd."
            )
        root = out_dir.resolve()
        n_images = 0
        for info in members:
            parts = PurePosixPath(info.filename).parts
            target = (root / parts[1] / parts[2]).resolve()
            if root not in target.parents:
                raise DownloadError(f"Doelpad buiten de uitvoermap geweigerd: {info.filename!r}")
            target.parent.mkdir(parents=True, exist_ok=True)
            with zf.open(info) as src, target.open("wb") as dst:
                shutil.copyfileobj(src, dst, CHUNK_SIZE)
            if parts[1] == "images":
                n_images += 1
    return n_images


def has_marker(out_dir: Path) -> bool:
    return (out_dir / MARKER_NAME).is_file()


def write_marker(out_dir: Path) -> None:
    (out_dir / MARKER_NAME).write_text(
        "Deze map is aangemaakt door depthowl.data.download_visdrone.\n", encoding="utf-8")


def is_already_present(out_dir: Path) -> bool:
    images_dir = out_dir / "images"
    return images_dir.is_dir() and any(images_dir.iterdir())


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="python -m depthowl.data.download_visdrone",
        description="Download de VisDrone2019-DET-valset (Ultralytics-mirror) en pak ze uit.",
    )
    parser.add_argument("--out", type=Path, default=None,
                        help="Uitvoermap (standaard: <DEPTHOWL_DATA_DIR>/raw/visdrone).")
    parser.add_argument("--max-images", type=int, default=DEFAULT_MAX_IMAGES,
                        help="Aantal beelden om te houden, in gesorteerde volgorde (0 = alles). "
                             f"Standaard {DEFAULT_MAX_IMAGES}.")
    parser.add_argument("--force", action="store_true",
                        help="Opnieuw uitpakken, ook als de data al bestaat (een geverifieerd zip wordt hergebruikt). "
                             f"Wist alleen mappen met de marker {MARKER_NAME}.")
    args = parser.parse_args(argv)
    if args.max_images < 0:
        parser.error("--max-images moet 0 of groter zijn.")
    return args


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    out_dir: Path = args.out if args.out is not None else get_raw_dir() / "visdrone"

    if is_already_present(out_dir) and not args.force:
        print(f"Data staat al in {out_dir}. Niets gedaan (gebruik --force om opnieuw te doen).")
        return 0

    existing = [out_dir / sub for sub in ALLOWED_DIRS if (out_dir / sub).exists()]
    if args.force and existing and not has_marker(out_dir):
        print(
            f"FOUT: {out_dir} bevat geen marker {MARKER_NAME}; dit lijkt geen map van dit script. "
            "Niets gewist. Kies een andere --out of verwijder de mappen zelf.",
            file=sys.stderr,
        )
        return 1

    zip_path = out_dir / ZIP_NAME
    try:
        if zip_path.exists():
            print(f"Bestaand zip-bestand gevonden, hash controleren: {zip_path}")
            verify_sha256(zip_path, EXPECTED_SHA256)
        else:
            print(f"Downloaden van {URL} (~{EXPECTED_SIZE / 1e6:.0f} MB) ...")
            download(zip_path)
            print("Download geverifieerd (SHA256 klopt).")
        # Pas wissen nadat het zip geverifieerd is (marker al gecontroleerd).
        if args.force:
            for sub in existing:
                shutil.rmtree(sub)
        n = safe_extract(zip_path, out_dir, max_images=args.max_images)
        write_marker(out_dir)
    except (DownloadError, OSError, zipfile.BadZipFile) as exc:
        print(f"FOUT: {exc}", file=sys.stderr)
        return 1

    print(f"{n} beelden met annotaties uitgepakt naar {out_dir}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
