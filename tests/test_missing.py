from countercheck.config import load
from countercheck.real import obd_run
from countercheck.storage import read


def test_missing(tmp_path):
    c = load("configs/obd.yaml")
    c.obd.data_dir = str(tmp_path / "absent")
    for record in obd_run(c, tmp_path / "results"):
        assert record["status"] == "blocked"
        r = read(tmp_path / "results" / record["path"])
        assert r["dataset"]["n_actions"] is None and r["sensitivity"]["status"] == "not_supported"
        assert r["verdict"]["status"] == "no_verdict"
