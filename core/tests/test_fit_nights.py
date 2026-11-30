"""The orbit fit on SCORE's real nights (phase 6, step 6.4, part 3; decision D-72). The
measurement against the real element sets needs the local cache (decision P5-05); the
rest uses the committed results and SIMULATED observations."""

import json
from dataclasses import replace
from datetime import timedelta
from pathlib import Path

import pytest

from orbit_watch import fit_nights, orbit_cache, validation
from orbit_watch.catalog import parse_catalog
from orbit_watch.formats import owjson

ROOT = Path(__file__).resolve().parents[2]
RESULTS = ROOT / "validation/orbit-fit/real-nights.json"


def committed():
    return json.loads(RESULTS.read_text())


def test_a_track_is_thinned_to_one_observation_per_half_second(examples_dir):
    observed = owjson.read_observation_set(
        (examples_dir / "orbit-fit/observations/SIM-ESPOO.json").read_bytes()
    )
    first = observed.observations[0]
    frames = [replace(first, time=first.time + timedelta(seconds=0.1 * k)) for k in range(25)]
    thinned = fit_nights.thinned(replace(observed, observations=list(reversed(frames))))
    assert [round((o.time - first.time).total_seconds(), 1) for o in thinned.observations] == [
        0.0,
        0.5,
        1.0,
        1.5,
        2.0,
    ]


def test_the_newest_set_before_a_time(examples_dir):
    catalog = parse_catalog((examples_dir / "simulated/catalog.json").read_bytes())
    sets = catalog.element_sets(339001)
    epoch = sets[0].epoch
    assert fit_nights.newest_before(sets, epoch) == sets[0]
    assert fit_nights.newest_before(sets, epoch - timedelta(seconds=1)) is None


def test_the_results_keep_no_elements_and_name_sets_by_hash():
    results = committed()
    assert results["simulated"] is False and "P6-07" in results["notice"]
    text = RESULTS.read_text()
    for field in ("MEAN_MOTION", "ECCENTRICITY", "INCLINATION", "omm", "TLE_LINE"):
        assert field not in text
    for row in results["nights"]:
        assert len(row["gp_then"]["sha256"]) == len(row["gp_newest"]["sha256"]) == 64


def test_what_the_real_nights_show():
    rows = committed()["nights"]
    assert {r["name"] for r in rows} == {"PELICAN 3001", "ACS 3"} and len(rows) == 6
    for row in rows:
        p = {k: v["median_along_track_s"] for k, v in row["prediction"].items()}
        # The newest GP set before the night is the best prediction, by far.
        assert p["gp_newest"] < 0.2 and p["gp_newest"] < p["gp_then"]
        # A fit of the night before predicts as its start set does (D-72).
        assert abs(p["fit_last_night"] - p["gp_then"]) <= 0.1 * p["gp_then"]
    weeks = next(r for r in rows if r["night"] == "2024-10-05")["fits"]["all_nights"]
    assert len(weeks["nights"]) == 4 and weeks["rms_normalised_residual"] > 10


def test_the_tables_come_from_the_committed_results():
    table = fit_nights.tables(committed())["fit_real_nights"]
    text = (ROOT / "docs/orbit-determination.md").read_text()
    assert table in text


needs_cache = pytest.mark.skipif(
    bool(validation.missing_sets(ROOT, orbit_cache.default_cache_dir())),
    reason="the validation's element sets are not in the cache: run orbit-watch fetch-orbits "
    "for examples/real/reference-orbits.json and validation/real/reference-orbits.json",
)


@needs_cache
def test_pelican_3001s_nights_are_measured_again_as_committed():
    inputs = validation.load_inputs(ROOT, orbit_cache.default_cache_dir())
    again = fit_nights.measure(inputs, objects={58296})["nights"]
    assert again == [r for r in committed()["nights"] if r["norad_id"] == 58296]
