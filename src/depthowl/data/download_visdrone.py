"""Download een klein stukje van de VisDrone-dataset (dronebeelden met annotaties).

Het script haalt de zip van de VisDrone2019-DET-valset binnen en controleert met
een SHA256-hash dat het bestand echt is. Daarna pakt het de eerste 50 beelden en
hun annotaties uit naar `data/raw/visdrone/`. Staan de beelden er al, dan doet het niets.
"""

import hashlib
import urllib.request
import zipfile
from pathlib import Path

from depthowl.config import get_raw_dir

URL = "https://github.com/ultralytics/assets/releases/download/v0.0.0/VisDrone2019-DET-val.zip"
EXPECTED_SHA256 = "abeea063037e5d20398837deb11084e652402a34ddf4f207bdf541a6f2a35ef9"
MAX_IMAGES = 50
IMAGES_PREFIX = "VisDrone2019-DET-val/images/"
ANNOTATIONS_PREFIX = "VisDrone2019-DET-val/annotations/"


def download_zip(zip_path: Path) -> None:
    """Download de zip, behalve als die er al staat."""
    if not zip_path.exists():
        zip_path.parent.mkdir(parents=True, exist_ok=True)
        print(f"Downloaden van {URL} (82 MB) ...")
        urllib.request.urlretrieve(URL, zip_path)


def check_sha256(zip_path: Path, expected: str = EXPECTED_SHA256) -> None:
    """Controleer de vingerafdruk (SHA256) van de zip; bij een fout wordt de zip gewist."""
    with zip_path.open("rb") as f:
        actual = hashlib.file_digest(f, "sha256").hexdigest()
    if actual != expected:
        # Een fout of vervalst bestand willen we niet bewaren.
        zip_path.unlink()
        raise SystemExit(f"FOUT: de SHA256 van {zip_path.name} klopt niet. De zip is verwijderd.")


def extract_first_images(zip_path: Path, out_dir: Path, max_images: int = MAX_IMAGES) -> int:
    """Pak de eerste beelden (op naam) en hun annotaties uit; geeft het aantal terug."""
    images_dir = out_dir / "images"
    annotations_dir = out_dir / "annotations"
    images_dir.mkdir(parents=True, exist_ok=True)
    annotations_dir.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_path) as zf:
        names = zf.namelist()
        # Alleen .jpg-bestanden uit de map images, gesorteerd op naam.
        image_names = sorted(n for n in names if n.startswith(IMAGES_PREFIX) and n.endswith(".jpg"))
        chosen = image_names[:max_images]
        for image_name in chosen:
            # Alleen de bestandsnaam: zo kan een naam met ../ nooit buiten de map schrijven.
            file_name = Path(image_name).name
            (images_dir / file_name).write_bytes(zf.read(image_name))
            # De annotatie heeft dezelfde naam, maar met .txt.
            annotation_file = Path(file_name).stem + ".txt"
            annotation_name = ANNOTATIONS_PREFIX + annotation_file
            if annotation_name in names:
                (annotations_dir / annotation_file).write_bytes(zf.read(annotation_name))
    return len(chosen)


def main() -> None:
    """Voer alle stappen uit: controleren, downloaden, hash checken, uitpakken."""
    out_dir = get_raw_dir() / "visdrone"
    zip_path = get_raw_dir() / "VisDrone2019-DET-val.zip"

    # Stap 1: zijn de beelden er al? Dan hoeven we niets te doen.
    images_dir = out_dir / "images"
    if images_dir.is_dir() and any(images_dir.iterdir()):
        print(f"De beelden staan al in {images_dir}. Niets gedaan.")
        return
    # Stap 2 en 3: downloaden en controleren dat het bestand echt is.
    download_zip(zip_path)
    check_sha256(zip_path)
    # Stap 4: de eerste beelden uitpakken.
    count = extract_first_images(zip_path, out_dir)
    print(f"{count} beelden met annotaties uitgepakt naar {out_dir}.")


if __name__ == "__main__":
    main()
