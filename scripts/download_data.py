"""Download version 2 of johnsmith88's Heart Disease Dataset from Kaggle."""

from hashlib import sha256
from io import BytesIO
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile

URL = (
    "https://www.kaggle.com/api/v1/datasets/download/"
    "johnsmith88/heart-disease-dataset?datasetVersionNumber=2"
)
CSV_SHA256 = "ddb2996b2f4db2e00aad13f4518200179ff69f79093838e3c21ffa672ebec0f1"
OUTPUT = Path(__file__).resolve().parents[1] / "data" / "heart.csv"


def main() -> None:
    with urlopen(URL, timeout=60) as response:
        with ZipFile(BytesIO(response.read())) as archive:
            data = archive.read("heart.csv")

    if sha256(data).hexdigest() != CSV_SHA256:
        raise ValueError("Unexpected heart.csv checksum. Check the Kaggle dataset version.")

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_bytes(data)
    print(f"Saved {OUTPUT}")


if __name__ == "__main__":
    main()
