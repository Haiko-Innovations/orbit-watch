"""The orbit fit measured on simulated networks (phase 6, step 6.4, part 2; decision
D-71). The full measurement runs in CI with ``orbit-watch measure-orbit-fit --check``;
here one trial of each scenario, and what the committed results say. SIMULATED."""

import json

from orbit_watch import fit_accuracy as fa
from orbit_watch import fit_nights, orbit_fit, validation
from orbit_watch.sim.simulator import DeterministicRandom


def committed(repo_root):
    return json.loads((repo_root / "validation/orbit-fit/results.json").read_text())


def by_id(results):
    return {s["id"]: s for s in results["scenarios"]}


def test_one_trial_of_each_scenario_fills_the_documents_tables(repo_root):
    results = fa.measure(trials=1)
    assert [s["id"] for s in results["scenarios"]] == [s.id for s in fa.SCENARIOS]
    assert results["simulated"] is True and results["method"]["version"] == "1.1.0"
    text = (repo_root / "docs/orbit-determination.md").read_text()
    nights = json.loads((repo_root / "validation/orbit-fit/real-nights.json").read_text())
    updated = validation.update_document(text, fa.tables(results) | fit_nights.tables(nights))
    assert "| one station, one pass |" in updated


def test_a_start_set_is_drawn_the_same_for_the_same_seed():
    truth = fa._truth().element_sets(fa.fit_example.NORAD_ID)[0]
    one = fa.start_set(truth, DeterministicRandom(5))
    again = fa.start_set(truth, DeterministicRandom(5))
    other = fa.start_set(truth, DeterministicRandom(6))
    assert one.sha256 == again.sha256 != other.sha256


def test_the_committed_measurement_is_of_this_method(repo_root):
    results = committed(repo_root)
    assert results["method"] == {"name": orbit_fit.METHOD_NAME, "version": orbit_fit.METHOD_VERSION}
    assert results["settings"]["trials"] == fa.TRIALS
    assert all(len(s["trials"]) == fa.TRIALS for s in results["scenarios"])


def test_one_night_brings_the_fit_within_tens_of_metres(repo_root):
    for scenario in by_id(committed(repo_root)).values():
        assert scenario["summary"]["converged"] == fa.TRIALS
    s = by_id(committed(repo_root))
    for name in ("one-night", "three-stations-one-night", "three-stations-three-nights"):
        last = s[name]["summary"]["fit_off_km"]["last"]
        assert all(last[d]["median"] < 0.05 for d in fa.DIRECTIONS), name
    # One pass predicts the next day to kilometres, one night to hundreds of metres.
    one_pass = s["one-pass"]["summary"]["fit_off_km"]["a_day_later"]["in_track"]["median"]
    night = s["one-night"]["summary"]["fit_off_km"]["a_day_later"]["in_track"]["median"]
    assert one_pass > 1.0 and night < 0.5


def test_one_stations_clock_error_is_invisible_alone_and_shows_beside_others(repo_root):
    s = by_id(committed(repo_root))
    alone = s["clock-alone"]["summary"]
    assert alone["fit_off_km"]["last"]["in_track"]["median"] > 0.5  # 0.1 s of motion
    assert alone["off_in_sigma"]["in_track"]["median"] > 10
    assert alone["rms_normalised_residual_median"] < 1.0  # and nothing shows it
    beside = s["clock-one-of-three"]["summary"]
    assert beside["rms_normalised_residual_median"] > 2.0
    assert beside["fit_off_km"]["last"]["in_track"]["median"] < 0.2
