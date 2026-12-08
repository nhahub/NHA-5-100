"""Retrieve the pinned Open Repair Alliance originals and verify their bytes."""
from hashlib import file_digest, sha256
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.request import urlopen
import shutil

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
COMMIT = "d1b2ab5a7b05c96645f5d4afec7951fc912639e1"
FILES = {
    "OpenRepairData_v0.3_aggregate_202607_eee.csv": "c1362071b53405619e1fa89f8a0b6d0c6ebdfec71b6002e3458223654a29a157",
    "OpenRepairData_v0.3_Product_Categories_eee.csv": "c9309e6146bd64f2bc635bc296926413ead8fe8bb9dee14479b4d8e978ab4ba1",
    "tableschema.json": None,
    "README.md": None,
}


def digest(file):
    with file.open("rb") as stream:
        return file_digest(stream, sha256).hexdigest()


def download():
    RAW.mkdir(parents=True, exist_ok=True)
    for name, expected in FILES.items():
        target = RAW / name
        if target.exists() and (not expected or digest(target) == expected):
            continue
        folder = "media.githubusercontent.com/media" if expected else "raw.githubusercontent.com"
        url = f"https://{folder}/openrepair/data/{COMMIT}/{name}"
        with NamedTemporaryFile(dir=RAW, delete=False) as tmp:
            temporary = Path(tmp.name)
        try:
            with urlopen(url, timeout=90) as response, temporary.open("wb") as output:
                shutil.copyfileobj(response, output)
            if expected and digest(temporary) != expected:
                raise ValueError(f"Checksum mismatch for {name}")
            temporary.replace(target)
        finally:
            temporary.unlink(missing_ok=True)


if __name__ == "__main__":
    download()
