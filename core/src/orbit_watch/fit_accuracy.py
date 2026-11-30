"""The orbit fit measured on simulated networks of stations (phase 6, step 6.4, part 2,
decision D-71), where the true orbit is known.

Each scenario observes the simulated object of the fit's example with one or three
simulated stations, over one pass, one night or three nights. Each trial starts the fit
from the true set moved by an error drawn like a GP set's up to a day old (method
3.0.0's orbit term, its 90th percentile taken as 1.645 standard deviations, and a drift
along the track like that from one day to two). The fit and the start set are compared
with the truth radially, along the track and across it at the last observation and a
day later, and the fit's error with its own standard deviation. Two scenarios give one
station a clock 0.1 seconds fast: alone, the fit takes the error into the orbit and its
residuals do not show it; beside two others, that station's residuals do.

Everything here is SIMULATED and deterministic: ``orbit-watch measure-orbit-fit``
writes ``validation/orbit-fit/results.json`` and the tables of
``docs/orbit-determination.md``, and ``--check`` finds them up to date.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, replace
from datetime import datetime, timedelta
from typing import Any

import numpy as np

from orbit_watch import SIMULATION_NOTICE, orbit_fit
from orbit_watch.canonical import dumps_pretty
from orbit_watch.catalog import Catalog, ElementSet, parse_catalog
from orbit_watch.model import ObservationSet
from orbit_watch.sim import fit_example
from orbit_watch.sim.simulator import DeterministicRandom, load_profile, simulate
from orbit_watch.timeutil import format_utc
from orbit_watch.verify.orbit_terms import DASH

RESULTS_FORMAT = "orbit-watch/orbit-fit-accuracy"
RESULTS_FORMAT_VERSION = "1.0"
TRIALS = 20
PROFILE = "sim-cmos-gps"
CLOCK_OFFSET_S = 0.1
# The start set's error, one standard deviation: a GP set in low orbits up to a day old
# (method 3.0.0: 0.5, 4 and 0.5 km at the 90th percentile), and a drift along the track
# of the growth from one day to two (4 to 9 km), in km a day.
START_SIGMA_KM = {"radial": 0.5 / 1.645, "in_track": 4.0 / 1.645, "cross_track": 0.5 / 1.645}
START_DRIFT_SIGMA_KM_PER_DAY = 5.0 / 1.645
DIRECTIONS = ("radial", "in_track", "cross_track")


@dataclass(frozen=True)
class Scenario:
    id: str
    description: str
    stations: int  # the first ones of the fit's example
    days: float
    max_passes: int | None = None
    clock_station: int | None = None  # the station whose clock is CLOCK_OFFSET_S fast


SCENARIOS = (
    Scenario("one-pass", "one station, one pass", 1, 1.0, max_passes=1),
    Scenario("one-night", "one station, one night", 1, 1.0),
    Scenario("three-stations-one-night", "three stations, one night", 3, 1.0),
    Scenario("one-station-three-nights", "one station, three nights", 1, 3.0),
    Scenario("three-stations-three-nights", "three stations, three nights", 3, 3.0),
    Scenario("clock-alone", "one station 0.1 s fast, one night", 1, 1.0, clock_station=0),
    Scenario(
        "clock-one-of-three",
        "three stations, one of them 0.1 s fast, one night",
        3,
        1.0,
        clock_station=0,
    ),
)


def _truth() -> Catalog:
    return parse_catalog(fit_example._truth())


def start_set(truth: ElementSet, rng: DeterministicRandom) -> ElementSet:
    """The true set moved by an error drawn like a GP set's (module docstring)."""
    x = orbit_fit.to_equinoctial(truth.record)
    a_km = (398600.4418 / (float(truth.record["MEAN_MOTION"]) * 2 * math.pi / 86400) ** 2) ** (
        1 / 3
    )
    radial, in_track, cross = (rng.normal() * START_SIGMA_KM[d] for d in DIRECTIONS)
    radial_angle = rng.uniform() * 2 * math.pi
    cross_angle = rng.uniform() * 2 * math.pi
    drift = rng.normal() * START_DRIFT_SIGMA_KM_PER_DAY
    moved = x.copy()
    moved[0] += drift / (2 * math.pi * a_km)  # revolutions a day
    moved[1] += radial / a_km * math.cos(radial_angle)
    moved[2] += radial / a_km * math.sin(radial_angle)
    moved[3] += cross / a_km / 2 * math.sin(cross_angle)
    moved[4] += cross / a_km / 2 * math.cos(cross_angle)
    moved[5] += in_track / a_km
    record = orbit_fit.to_record(truth.record, moved, rounded=True)
    document = {
        "format": "orbit-watch/gp-catalog",
        "format_version": "1.0",
        "simulated": True,
        "records": [record],
    }
    return parse_catalog(dumps_pretty(document).encode("utf-8")).element_sets(truth.norad_id)[0]


def observe(truth: Catalog, scenario: Scenario, seed: int) -> list[ObservationSet]:
    profile = load_profile(PROFILE)
    epoch = truth.element_sets(fit_example.NORAD_ID)[0].epoch
    sets = []
    for k, station in enumerate(fit_example.STATIONS[: scenario.stations]):
        clock = CLOCK_OFFSET_S if k == scenario.clock_station else 0.0
        found = simulate(
            truth,
            fit_example.NORAD_ID,
            replace(profile, station=station, clock_offset_s=clock),
            epoch,
            epoch + timedelta(days=scenario.days),
            seed=seed + k,
            max_passes=scenario.max_passes,
        )
        if found.observations:
            sets.append(found)
    return sets


def _off(truth, other, when: datetime) -> dict[str, float]:
    """Another orbit's position minus the truth's, in the truth's directions, in km."""
    p, v = orbit_fit._positions(truth, [when])
    q, _ = orbit_fit._positions(other, [when])
    d = orbit_fit._rtn(p[0], v[0]) @ (q[0] - p[0])
    return {name: round(float(value), 3) for name, value in zip(DIRECTIONS, d, strict=True)}


def trial(truth: Catalog, scenario: Scenario, index: int, number: int) -> dict[str, Any]:
    seed = 10_000 * (number + 1) + 100 * index
    true_set = truth.element_sets(fit_example.NORAD_ID)[0]
    start = start_set(true_set, DeterministicRandom(seed))
    sets = observe(truth, scenario, seed)
    document = orbit_fit.fit(start, sets, simulated_catalog=True)
    result = document["result"]
    fitted = orbit_fit.satellite_of(result["omm"])
    last = max(o.time for s in sets for o in s.observations)
    later = last + timedelta(days=1)
    sigma = result["position_sigma_km_at_last_observation"]
    fit_last = _off(true_set.satellite, fitted, last)
    row: dict[str, Any] = {
        "trial": index,
        "seed": seed,
        "observations": result["observations"],
        "used": result["used"],
        "converged": result["converged"],
        "rms_normalised_residual": result["rms_normalised_residual"],
        "last_observation": format_utc(last),
        "start_off_km": {
            "last": _off(true_set.satellite, start.satellite, last),
            "a_day_later": _off(true_set.satellite, start.satellite, later),
        },
        "fit_off_km": {"last": fit_last, "a_day_later": _off(true_set.satellite, fitted, later)},
        "fit_sigma_km": {d: sigma[d] for d in DIRECTIONS},
        "off_in_sigma": {
            d: round(abs(fit_last[d]) / sigma[d], 2) if sigma[d] > 0 else None for d in DIRECTIONS
        },
    }
    if scenario.clock_station is not None:
        row["mean_along_track_residual_arcsec"] = _mean_along_by_station(document, sets)
    return row


def _mean_along_by_station(document: dict[str, Any], sets: list[ObservationSet]) -> dict:
    """Each station's mean residual along the motion: a clock error shows here."""
    found: dict[str, list[float]] = {}
    for p in document["per_observation"]:
        if p["used"]:
            found.setdefault(sets[p["set"]].station.id, []).append(p["along_track_arcsec"])
    return {station: round(float(np.mean(v)), 1) for station, v in found.items()}


def _stats(values: list[float]) -> dict[str, float]:
    a = np.abs(np.array(values, dtype=float))
    return {
        "median": round(float(np.median(a)), 3),
        "p90": round(float(np.percentile(a, 90)), 3),
    }


def summary(rows: list[dict[str, Any]]) -> dict[str, Any]:
    def pick(kind: str, when: str, direction: str) -> list[float]:
        return [r[kind][when][direction] for r in rows]

    out: dict[str, Any] = {
        "trials": len(rows),
        "converged": sum(r["converged"] for r in rows),
        "observations_median": float(np.median([r["observations"] for r in rows])),
        "dropped": sum(r["observations"] - r["used"] for r in rows),
        "rms_normalised_residual_median": round(
            float(np.median([r["rms_normalised_residual"] for r in rows])), 3
        ),
    }
    for kind in ("start_off_km", "fit_off_km"):
        out[kind] = {
            when: {d: _stats(pick(kind, when, d)) for d in DIRECTIONS}
            for when in ("last", "a_day_later")
        }
    out["fit_sigma_km_median"] = {
        d: round(float(np.median([r["fit_sigma_km"][d] for r in rows])), 3) for d in DIRECTIONS
    }
    out["off_in_sigma"] = {
        d: _stats([r["off_in_sigma"][d] for r in rows if r["off_in_sigma"][d] is not None])
        for d in DIRECTIONS
    }
    if "mean_along_track_residual_arcsec" in rows[0]:
        stations = sorted({s for r in rows for s in r["mean_along_track_residual_arcsec"]})
        out["mean_along_track_residual_arcsec_median"] = {
            s: round(
                float(np.median([r["mean_along_track_residual_arcsec"].get(s, 0.0) for r in rows])),
                1,
            )
            for s in stations
        }
    return out


def measure(trials: int = TRIALS, log=lambda message: None) -> dict[str, Any]:
    truth = _truth()
    scenarios = []
    for number, scenario in enumerate(SCENARIOS):
        rows = [trial(truth, scenario, index, number) for index in range(trials)]
        log(f"{scenario.id}: {trials} trial(s)")
        scenarios.append(
            {
                "id": scenario.id,
                "description": scenario.description,
                "stations": [s.id for s in fit_example.STATIONS[: scenario.stations]],
                "days": scenario.days,
                "max_passes": scenario.max_passes,
                "clock_offset_s": (
                    {fit_example.STATIONS[scenario.clock_station].id: CLOCK_OFFSET_S}
                    if scenario.clock_station is not None
                    else {}
                ),
                "summary": summary(rows),
                "trials": rows,
            }
        )
    return {
        "format": RESULTS_FORMAT,
        "format_version": RESULTS_FORMAT_VERSION,
        "simulated": True,
        "notice": SIMULATION_NOTICE,
        "method": {"name": orbit_fit.METHOD_NAME, "version": orbit_fit.METHOD_VERSION},
        "settings": {
            "object": fit_example.NORAD_ID,
            "profile": PROFILE,
            "trials": trials,
            "start_sigma_km": {d: round(v, 4) for d, v in START_SIGMA_KM.items()},
            "start_drift_sigma_km_per_day": round(START_DRIFT_SIGMA_KM_PER_DAY, 4),
            "clock_offset_s": CLOCK_OFFSET_S,
        },
        "scenarios": scenarios,
    }


def dumps_results(results: dict[str, Any]) -> str:
    return dumps_pretty(results, sort_keys=False)


# --------------------------------------------------------------------------- tables


def _length(km: float) -> str:
    return f"{km * 1000:,.0f} m" if km < 1 else f"{km:,.1f} km"


def _km(stats: dict[str, float]) -> str:
    """A median and its 90th percentile."""
    return f"{_length(stats['median'])} ({_length(stats['p90'])})"


def _table(header: list[str], rows: list[list[str]]) -> str:
    lines = ["| " + " | ".join(header) + " |", "|" + "|".join("---" for _ in header) + "|"]
    lines += ["| " + " | ".join(row) + " |" for row in rows]
    return "\n".join(lines)


def tables(results: dict[str, Any]) -> dict[str, str]:
    plain = [s for s in results["scenarios"] if not s["clock_offset_s"]]
    clock = [s for s in results["scenarios"] if s["clock_offset_s"]]
    accuracy = _table(
        [
            "Scenario",
            "Observations",
            "Start set along the track",
            "Fit: radially",
            "along the track",
            "across it",
            "A day later, along the track",
            "Start set then",
        ],
        [
            [
                s["description"],
                f"{s['summary']['observations_median']:g}",
                _km(s["summary"]["start_off_km"]["last"]["in_track"]),
                _km(s["summary"]["fit_off_km"]["last"]["radial"]),
                _km(s["summary"]["fit_off_km"]["last"]["in_track"]),
                _km(s["summary"]["fit_off_km"]["last"]["cross_track"]),
                _km(s["summary"]["fit_off_km"]["a_day_later"]["in_track"]),
                _km(s["summary"]["start_off_km"]["a_day_later"]["in_track"]),
            ]
            for s in plain
        ],
    )
    sigma = _table(
        [
            "Scenario",
            "Stated standard deviation along the track",
            "Error in standard deviations: radially",
            "along the track",
            "across it",
            "Normalised residual",
            "Converged",
        ],
        [
            [
                s["description"],
                _length(s["summary"]["fit_sigma_km_median"]["in_track"]),
                *(
                    f"{s['summary']['off_in_sigma'][d]['median']:.2f} "
                    f"({s['summary']['off_in_sigma'][d]['p90']:.2f})"
                    for d in DIRECTIONS
                ),
                f"{s['summary']['rms_normalised_residual_median']:.2f}",
                f"{s['summary']['converged']} of {s['summary']['trials']}",
            ]
            for s in results["scenarios"]
        ],
    )
    clock_rows = []
    for s in clock:
        offset = next(iter(s["clock_offset_s"]))
        means = s["summary"]["mean_along_track_residual_arcsec_median"]
        clock_rows.append(
            [
                s["description"],
                _km(s["summary"]["fit_off_km"]["last"]["in_track"]),
                f"{s['summary']['rms_normalised_residual_median']:.2f}",
                f"{means.get(offset, 0.0):g}″",
                ", ".join(f"{means[k]:g}″" for k in sorted(means) if k != offset) or DASH,
                str(s["summary"]["dropped"]),
            ]
        )
    clocks = _table(
        [
            "Scenario",
            "Fit along the track",
            "Normalised residual",
            "Mean residual along the motion, the fast station",
            "the others",
            "Observations dropped",
        ],
        clock_rows,
    )
    return {"fit_accuracy": accuracy, "fit_sigma": sigma, "fit_clock": clocks}
