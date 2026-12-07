"""Download the YOLO weights used by the vision demo."""

import hashlib
import os
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.request import urlopen

URL = "https://www.brainco-hz.com/sdk/revo2_demos/models/636024306410afa1/yolo26l-seg.pt"
SHA256 = "636024306410afa1732692322fba57d22ea2b1c2f07613fcee131a93d7dd380c"
DESTINATION = Path(__file__).resolve().parent / "model/yolo/yolo26l-seg.pt"


def checksum(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    if DESTINATION.is_file() and checksum(DESTINATION) == SHA256:
        print(f"Already verified: {DESTINATION}")
        return
    DESTINATION.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=DESTINATION.parent, delete=False) as output:
        temporary = Path(output.name)
    try:
        with urlopen(URL, timeout=60) as response, temporary.open("wb") as output:
            for chunk in iter(lambda: response.read(1024 * 1024), b""):
                output.write(chunk)
        if checksum(temporary) != SHA256:
            raise ValueError("Model SHA-256 mismatch")
        os.replace(temporary, DESTINATION)
        print(f"Downloaded and verified: {DESTINATION}")
    finally:
        temporary.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
