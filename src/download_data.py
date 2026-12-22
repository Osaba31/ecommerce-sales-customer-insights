"""Download the UCI Online Retail dataset (CC BY 4.0) into data/raw/.

Source: Chen, D. (2015). Online Retail [Dataset]. UCI Machine Learning
Repository. https://doi.org/10.24432/C5BW33
"""

from __future__ import annotations

import io
import urllib.request
import zipfile
from pathlib import Path

URL = "https://archive.ics.uci.edu/static/public/352/online+retail.zip"
TARGET = Path(__file__).resolve().parents[1] / "data" / "raw" / "Online Retail.xlsx"


def download(target: Path = TARGET) -> Path:
    if target.exists():
        print(f"Already present: {target}")
        return target
    target.parent.mkdir(parents=True, exist_ok=True)
    print(f"Downloading {URL} ...")
    with urllib.request.urlopen(URL) as response:
        payload = response.read()
    with zipfile.ZipFile(io.BytesIO(payload)) as archive:
        archive.extract("Online Retail.xlsx", target.parent)
    print(f"Saved {target} ({target.stat().st_size / 1e6:.1f} MB)")
    return target


if __name__ == "__main__":
    download()
