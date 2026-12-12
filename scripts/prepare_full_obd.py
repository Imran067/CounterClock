"""Extract only known publisher files, recording provenance for the full OBD study."""

import hashlib
import json
import shutil
from zipfile import ZipFile

from countercheck.config import ROOT, load

BASE = ROOT / "data/raw/obd_full"
CAMPAIGNS = ("all", "men", "women")
URL = "https://research.zozo.com/data_release/open_bandit_dataset.zip"


def checksum(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def prepare():
    archive = BASE / "zozo.zip"
    paths = ["README", "VERSION"]
    for campaign in CAMPAIGNS:
        for arm in ("random", "bts"):
            paths.extend(f"{arm}/{campaign}/{name}.csv" for name in ("item_context", campaign))
    hashes = {}
    with ZipFile(archive) as zipped:
        for name in paths:
            member = zipped.getinfo("open_bandit_dataset/" + name)
            dest = BASE / name
            if (
                dest.resolve().is_relative_to(BASE.resolve()) is False
                or member.file_size > 7_000_000_000
            ):
                raise ValueError(name)
            dest.parent.mkdir(exist_ok=True, parents=True)
            if not dest.exists():
                tmp = dest.with_suffix(".partial")
                with zipped.open(member) as src, tmp.open("xb") as out:
                    shutil.copyfileobj(src, out, 2**20)
                tmp.rename(dest)
            else:
                with zipped.open(member) as src:
                    if checksum(dest) != hashlib.file_digest(src, "sha256").hexdigest():
                        raise ValueError("Local data differs from archive: " + name)
            hashes[name] = checksum(dest)
            print(name, hashes[name], flush=True)
    manifest = dict(
        sample="ZOZO full Open Bandit Dataset 1.0",
        url=URL,
        license="CC BY 4.0",
        citation="Saito et al., https://arxiv.org/abs/2008.07146",
        archive_sha256=checksum(archive),
        sha256=hashes,
    )
    save_once(BASE / "source.json", manifest)
    for campaign in CAMPAIGNS:
        c = load("configs/obd.yaml").model_dump(mode="json")
        c["name"] = "obd_full_" + campaign
        c["obd"].update(
            campaign=campaign,
            data_dir="data/raw/obd_full",
            row_limit_per_arm=None,
            row_selection="all_eligible_indexed",
            policy_artifact=f"data/processed/bts_{campaign}_policy.npz",
            policy_metadata=f"data/processed/bts_{campaign}_policy.json",
        )
        path = ROOT / f"data/processed/full_{campaign}.json"
        path.parent.mkdir(exist_ok=True, parents=True)
        save_once(path, c)
        load(path)


def save_once(path, data):
    if path.exists():
        if json.loads(path.read_text()) != data:
            raise FileExistsError(path)
    else:
        with path.open("x") as f:
            json.dump(data, f, indent=2)


if __name__ == "__main__":
    prepare()
