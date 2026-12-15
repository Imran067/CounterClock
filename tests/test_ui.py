"""Exercise real presentation paths, including a bounded Streamlit run and rerenders."""

import csv
import json
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from countercheck import config
from countercheck import reporting as view

APP = config.ROOT / "app" / "streamlit_app.py"


@pytest.mark.integration
def test_dashboard_run_cache_stale_and_exports(tmp_path, monkeypatch):
    from countercheck import experiments

    # Isolate only the presentation destination. Never write reports into users' demo directories.
    monkeypatch.setattr(config, "ROOT", tmp_path)
    (tmp_path / "configs").symlink_to(APP.parents[1] / "configs", target_is_directory=True)
    app = AppTest.from_file(str(APP), default_timeout=40).run()
    assert not app.exception
    assert app.subheader[0].value == "Ready to run"
    assert app.selectbox[0].value == "Population shift · Simpson"
    app.selectbox[0].select("Quick check · smoke").run()
    assert all("chance of action" in m.label for m in app.metric)
    assert not (tmp_path / "artifacts").exists()
    assert all(w.label for w in [*app.slider, *app.checkbox, *app.button, *app.number_input])

    app.button[0].click().run()
    assert not app.exception and not app.error, [e.value for e in app.error]
    (directory,) = (tmp_path / "artifacts" / "dashboard").iterdir()
    record = json.loads((directory / "run.json").read_text())
    dr = next(e for e in record["estimates"] if e["method"] == "dr")
    expected = [f"{value * 100:+.2f} pp" for value in (record["naive"]["gap"], dr["uplift"])]
    assert [w.value for w in app.metric] == expected
    html = (directory / "verdict.html").read_text()
    assert all(
        text in html for text in [*expected, record["run_id"], "DR · primary", "percentage points"]
    )
    assert "data:image/png;base64," in html and 'src="http' not in html
    with (directory / "comparison.csv").open() as f:
        exported = next(e for e in csv.DictReader(f) if e["method"] == "dr")
    assert float(exported["uplift"]) == dr["uplift"]
    assert float(exported["uplift_lower"]) == view.interval(dr)["lower"]
    assert (directory / "figures" / "composition.png").is_file()

    def failed_fit(*args):
        raise ValueError("deliberate fit failure")

    monkeypatch.setattr(experiments, "run", failed_fit)
    app.button[0].click().run()
    assert not app.error and any("Cached" in w.value for w in app.caption)
    app.slider[0].set_value(0.35).run()
    assert any("Settings changed" in w.value for w in app.warning)
    assert not app.error
    app.button[0].click().run()
    assert any("deliberate fit failure" in w.value for w in app.error)
    assert [w.value for w in app.metric] == expected
    assert len(list(directory.parent.iterdir())) == 1

    app.radio[0].set_value("Saved synthetic run").run()
    assert not app.error and not app.exception, [error.value for error in app.error]
    assert [w.value for w in app.metric] == expected

    app.radio[0].set_value("Real-data evaluation").run()
    assert not app.exception and not app.metric
    assert any("No saved result" in w.value for w in app.info)
    # Even a genuine synthetic result has no place in the OBD viewer.
    wrong = tmp_path / "artifacts" / "obd" / "random_to_bts"
    wrong.mkdir(parents=True)
    (wrong / "run.json").write_text(json.dumps(record))
    app.run()
    assert any("Expected a real-data record" in w.value for w in app.error)
    assert not app.metric


@pytest.mark.integration
def test_no_verdict_and_re_render_from_json(tmp_path: Path):
    from countercheck.experiments import run

    c = config.load("configs/smoke.yaml")
    c.diagnostics.min_positive_rewards = c.simulation.n_before + 1
    c.sensitivity.enabled = False
    c.name = "<script>escaped</script>"
    run(c, tmp_path)
    before = (tmp_path / "run.json").read_bytes()
    record = json.loads(before)
    assert record["verdict"]["status"] == "no_verdict"
    view.render(record, tmp_path)
    assert (tmp_path / "run.json").read_bytes() == before
    card = (tmp_path / "verdict.html").read_text()
    assert "No reliable verdict" in card
    assert "<script>" not in card
    assert "Tipping level unavailable" in card
    assert not (tmp_path / "figures" / "sensitivity.png").exists()
    record["naive"]["gap"] = float("nan")
    with pytest.raises(ValueError):
        view.render(record, tmp_path)


def test_status_and_units():
    assert view.points(-0.0072) == "-0.72 pp"
    assert view.rate(1.02) == "102.000%"
    assert view.bounds({}) == "Unavailable"
    assert view.VERDICTS["inconclusive"] == "Inconclusive"
    assert view.VERDICTS["harmed"] == "Evidence of harm"
    assert "multi-action" in view.tipping({"tipping": {"status": "not_supported"}})
    assert "greater than 8" in view.tipping(
        {"tipping": {"status": "beyond_grid", "direction": "harm"}, "bounds": [{"lambda": 8}]}
    )
    assert "between Λ = 1 and 2" in view.tipping(
        {"tipping": {"status": "crossed", "direction": "improvement", "bracket": [1, 2]}}
    )


@pytest.mark.integration
def test_interval_at_zero_and_support_flag(tmp_path: Path):
    from countercheck.experiments import run
    from countercheck.inference import verdict

    c = config.load("configs/smoke.yaml")
    c.simulation.target_action1_probability = c.simulation.reference_action1_probability
    record = run(c, tmp_path)
    assert record["verdict"]["status"] == "inconclusive"
    assert "Inconclusive" in (tmp_path / "verdict.html").read_text()
    # Stress the renderer using an explicit support-failure scenario.
    d = record["diagnostics"]
    d["support_assessment"] = "violated"
    d["support_reason"] = "A target action is unsupported."
    d["warnings"] = [d["support_reason"]]
    record["verdict"] = verdict(record["estimates"], d["warnings"])
    view.render(record, tmp_path / "support_case")
    card = (tmp_path / "support_case" / "verdict.html").read_text()
    assert "No reliable verdict" in card and d["support_reason"] in card


@pytest.mark.obd
def test_saved_full_campaigns():
    base = config.ROOT / "artifacts/full-study"
    if not all(
        (base / g / d / "run.json").exists()
        for g in ("all", "men", "women")
        for d in ("random_to_bts", "bts_to_random")
    ):
        pytest.skip("Full release results are optional")
    app = AppTest.from_file(str(APP), default_timeout=40).run()
    app.radio[0].set_value("Real-data evaluation").run()
    for g in ("all", "men", "women"):
        app.selectbox[1].set_value("Full release · " + g).run()
        for d in ("random_to_bts", "bts_to_random"):
            app.selectbox[0].set_value(d).run()
            assert not app.exception and not app.error
            record = json.loads((base / g / d / "run.json").read_text())
            assert any(record["run_id"] in w.value for w in app.caption)
            dr = next(e for e in record["estimates"] if e["method"] == "dr")
            assert f"{dr['uplift'] * 100:+.2f} pp" in [w.value for w in app.metric]


@pytest.mark.integration
def test_study_results_and_missing_report(tmp_path, monkeypatch):
    app = AppTest.from_file(str(APP), default_timeout=30).run()
    app.radio[0].set_value("Study results").run()
    assert not app.exception
    report = (config.ROOT / "docs/STUDY_RESULTS.md").read_text().strip()
    assert report in [element.value for element in app.markdown]
    assert "6.51% higher" in report and "zero reliable verdicts" in report
    assert len(app.get("download_button")) == 1
    monkeypatch.setattr(config, "ROOT", tmp_path)
    app.run()
    assert not app.exception and "unavailable" in app.warning[0].value
    assert not app.get("download_button")
