"""Explicit download of the four pinned ZOZO sample CSVs (10 MB total)."""

import hashlib
import json
import tempfile
from pathlib import Path
from urllib.request import urlopen

REVISION = "8cbd5fa4558b7ad2ba4781546d6604e4cc3e07c4"
BASE = f"https://raw.githubusercontent.com/st-tech/zr-obp/{REVISION}/obd"
FILES = {
    "bts/all/all.csv": (5084456, "6ac7a0573c8514dec0a9bb0d9ee60825dba5c80f"),
    "bts/all/item_context.csv": (10041, "f1666ca56cc0272c0e769171f19fa9b971037e10"),
    "random/all/all.csv": (5039451, "8ff22a297ec374cc4bfa9cc857d819da3bb9ab97"),
    "random/all/item_context.csv": (10041, "0b0d21ead6facaab4ee753c54f2bfa6ef92f0390"),
}


def fetch(root: Path) -> None:
    if root.exists() and any(root.iterdir()):
        raise FileExistsError(f"Preserving existing files in {root}")
    root.parent.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=root.parent) as temp:
        out = Path(temp) / "obd"
        checksums = {}
        for name, (size, blob) in FILES.items():
            path = out / name
            path.parent.mkdir(exist_ok=True, parents=True)
            dig = hashlib.sha1(f"blob {size}\0".encode(), usedforsecurity=False)
            sha = hashlib.sha256()
            with urlopen(f"{BASE}/{name}", timeout=60) as source, path.open("xb") as f:
                while chunk := source.read(65536):
                    f.write(chunk)
                    if f.tell() > size:
                        raise ValueError("Unexpected file size")
                    dig.update(chunk)
                    sha.update(chunk)
                if f.tell() != size or dig.hexdigest() != blob:
                    raise ValueError(f"Unexpected file: {name}")
            checksums[name] = sha.hexdigest()
        provenance = dict(
            sample="Official 10,000-row per arm sample",
            url=BASE,
            revision=REVISION,
            sha256=checksums,
            attribution="ZOZO Inc., Open Bandit Dataset. Saito, Aihara, Matsutani and Narita (2020), https://arxiv.org/abs/2008.07146",
            license="CC BY 4.0 https://creativecommons.org/licenses/by/4.0/ (https://huggingface.co/datasets/zozonext/open-bandit)",
        )
        (out / "source.json").write_text(json.dumps(provenance, indent=2) + "\n")
        out.rename(root)
        print(provenance)


if __name__ == "__main__":
    fetch(Path(__file__).resolve().parents[1] / "data/raw/obd")
