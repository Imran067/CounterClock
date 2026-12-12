"""Validate all raw rows and materialize the requested position in bounded chunks."""

from pathlib import Path

from prepare_full_obd import CAMPAIGNS

from countercheck.config import ROOT, load
from countercheck.obd import ARMS, _chunks, _items, _source
from countercheck.storage import destination, read, save


def index(c, out: Path):
    destination(out)
    o = c.obd
    root = ROOT / o.data_dir
    manifest = read(root / "source.json")
    info = {}
    for arm in ARMS:
        path = root / arm / o.campaign / (o.campaign + ".csv")
        ids = _items(path.with_name("item_context.csv")).index.tolist()
        key = str(path.relative_to(root))
        digest = _source(path)["sha256"]
        if digest != manifest["sha256"][key]:
            raise ValueError(key)
        positions = set()
        raw = 0
        parts = []
        for n, frame in enumerate(_chunks(path, c, arm, ids)):
            raw += len(frame)
            positions.update(frame.position.unique())
            sub = frame.loc[frame.position == o.position].copy()
            if sub.empty:
                continue
            sub["row_id"] = sub.index
            for col in ["item_id", "position", "click"]:
                sub[col] = sub[col].astype("int32")
            for col in sub.filter(regex="^x_"):
                sub[col] = sub[col].astype("category")
            p = out / f"{arm}-{n}.parquet"
            sub.to_parquet(p, index=False)
            parts.append([p.name, _source(p)["sha256"]])
        if positions != {0, 1, 2} or not parts:
            raise ValueError("missing positions")
        info[arm] = dict(
            raw=raw,
            parts=parts,
            sha256=digest,
            ids=ids,
            position=o.position,
            tolerance=c.diagnostics.policy_probability_tolerance,
        )
        print(o.campaign, arm, raw, flush=True)
    save(out / "index.json", info)


if __name__ == "__main__":
    import sys

    for name in sys.argv[1:] or CAMPAIGNS:
        if name not in CAMPAIGNS:
            raise ValueError(name)
        index(load(f"data/processed/full_{name}.json"), ROOT / f"data/processed/position_{name}")
