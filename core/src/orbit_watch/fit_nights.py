"""The orbit fit on SCORE's real nights (phase 6, step 6.4, part 3, decision D-72).

The video camera in SCORE (a WATEC 902H2) observed PELICAN 3001 on three nights and
ACS 3 on five. For each night after the first, the fit of the night before, and the fit
of all the nights before, start from the GP set newest at the end of the last fitted
night. Each one predicts the night, and so do that GP set and the newest GP set before
the night, among the sets the real-data measurement's manifests name. The prediction is
scored by the night's median residual along the motion, in seconds, and across it.

The fit takes at most one observation per half second of each track: the camera records
some eight frames a second, whose errors are shared. The prediction is scored on every
observation of the night. The fitted elements are not kept: they start from GP sets, and
Orbit Watch publishes no fitted elements of real objects until Space-Track's user
agreement is read (P6-07). The results name element sets by epoch and SHA-256 only, and
fits by the SHA-256 of their inputs (D-06).
"""

from __future__ import annotations

from collections.abc import Callable
from datetime import datetime
from typing import Any

import numpy as np

from orbit_watch import orbit_fit
from orbit_watch.canonical import dumps_pretty
from orbit_watch.catalog import ElementSet
from orbit_watch.geometry import residuals
from orbit_watch.model import ObservationSet
from orbit_watch.timeutil import format_utc
from orbit_watch.validation import Inputs, Track

RESULTS_FORMAT = "orbit-watch/orbit-fit-real-nights"
RESULTS_FORMAT_VERSION = "1.0"
INSTRUMENT = "WATEC 902H2"  # SCORE's video camera
THIN_S = 0.5
ORBITS = ("gp_then", "fit_last_night", "fit_all_nights", "gp_newest")


def thinned(observation_set: ObservationSet, spacing_s: float = THIN_S) -> ObservationSet:
    """The first observation of each ``spacing_s`` of the track, in time order."""
    kept, last = [], None
    for o in sorted(observation_set.observations, key=lambda o: o.time):
        if last is None or (o.time - last).total_seconds() >= spacing_s:
            kept.append(o)
            last = o.time
    return ObservationSet(
        observation_set.station,
        observation_set.target,
        kept,
        observation_set.simulated,
        dict(observation_set.source),
    )


def video_nights(inputs: Inputs) -> dict[int, list[Track]]:
    nights: dict[int, list[Track]] = {}
    for track in inputs.tracks:
        if track.instrument.startswith(INSTRUMENT):
            nights.setdefault(track.norad_id, []).append(track)
    return {n: sorted(t, key=lambda t: t.middle) for n, t in sorted(nights.items())}


def newest_before(sets: list[ElementSet], when: datetime) -> ElementSet | None:
    found = [s for s in sets if s.epoch <= when]
    return max(found, key=lambda s: (s.epoch, s.sha256)) if found else None


def score(satellite, track: Track) -> dict[str, float]:
    observed = track.observation_set
    res = residuals(satellite, observed.station, observed.observations)
    return {
        "median_along_track_s": round(float(np.median(np.abs(res.along_s))), 3),
        "median_cross_track_arcsec": round(float(np.median(np.abs(res.cross_arcsec))), 1),
    }


def _set(element_set: ElementSet, night: Track) -> dict[str, Any]:
    return {
        "epoch": format_utc(element_set.epoch),
        "sha256": element_set.sha256,
        "age_days": round((night.middle - element_set.epoch).total_seconds() / 86400, 2),
    }


def _fit(start: ElementSet, tracks: list[Track]) -> tuple[Any, dict[str, Any]]:
    document = orbit_fit.fit(start, [thinned(t.observation_set) for t in tracks])
    result = document["result"]
    summary = {
        "fit_id": document["fit_id"],
        "nights": [t.middle.strftime("%Y-%m-%d") for t in tracks],
        "tracks": [t.sha256 for t in tracks],
        "observations": result["observations"],
        "used": result["used"],
        "fitted": document["method"]["fitted"],
        "converged": result["converged"],
        "rms_normalised_residual": result["rms_normalised_residual"],
    }
    return orbit_fit.satellite_of(result["omm"]), summary


def measure(
    inputs: Inputs,
    log: Callable[[str], None] = lambda message: None,
    objects: set[int] | None = None,
) -> dict:
    rows = []
    for norad, nights in video_nights(inputs).items():
        if objects is not None and norad not in objects:
            continue
        sets = inputs.parsed(norad).element_sets(norad)
        name = nights[0].observation_set.target.name or str(norad)
        for j in range(1, len(nights)):
            night, previous = nights[j], nights[j - 1]
            then = newest_before(sets, max(previous.times))
            newest = newest_before(sets, min(night.times))
            if then is None or newest is None:
                continue
            last_sat, last_fit = _fit(then, [previous])
            if j > 1:
                all_sat, all_fit = _fit(then, nights[:j])
            else:
                all_sat, all_fit = last_sat, last_fit
            rows.append(
                {
                    "norad_id": norad,
                    "name": name,
                    "night": night.middle.strftime("%Y-%m-%d"),
                    "track": night.sha256,
                    "observations": len(night.observation_set.observations),
                    "days_after_last_fitted_night": round(
                        (night.middle - previous.middle).total_seconds() / 86400, 1
                    ),
                    "gp_then": _set(then, night),
                    "gp_newest": _set(newest, night),
                    "fits": {"last_night": last_fit, "all_nights": all_fit},
                    "prediction": {
                        "gp_then": score(then.satellite, night),
                        "fit_last_night": score(last_sat, night),
                        "fit_all_nights": score(all_sat, night),
                        "gp_newest": score(newest.satellite, night),
                    },
                }
            )
            log(f"{name} {rows[-1]['night']}")
    return {
        "format": RESULTS_FORMAT,
        "format_version": RESULTS_FORMAT_VERSION,
        "simulated": False,
        "method": {"name": orbit_fit.METHOD_NAME, "version": orbit_fit.METHOD_VERSION},
        "settings": {"instrument": INSTRUMENT, "thin_s": THIN_S},
        "notice": (
            "Real observations from SCORE (CC BY 4.0). Element sets are named by epoch and "
            "SHA-256 only, and no fitted elements are kept (P6-07, D-06)."
        ),
        "nights": rows,
    }


def dumps_results(results: dict[str, Any]) -> str:
    return dumps_pretty(results, sort_keys=False)


def _cell(found: dict[str, float]) -> str:
    along = found["median_along_track_s"]
    seconds = f"{along:.2f}" if along < 10 else f"{along:.1f}"
    return f"{seconds} s, {found['median_cross_track_arcsec']:,.0f}″"


def tables(results: dict[str, Any]) -> dict[str, str]:
    header = [
        "Object",
        "Night",
        "Days after the last fitted night",
        "GP set at the fit (age)",
        "Fit of that night",
        "Fit of all earlier nights",
        "Newest GP set before the night (age)",
    ]
    lines = ["| " + " | ".join(header) + " |", "|" + "|".join("---" for _ in header) + "|"]
    for row in results["nights"]:
        p = row["prediction"]
        all_nights = (
            _cell(p["fit_all_nights"])
            if len(row["fits"]["all_nights"]["nights"]) > 1
            else "the same"
        )
        cells = [
            row["name"],
            row["night"],
            f"{row['days_after_last_fitted_night']:g}",
            f"{_cell(p['gp_then'])} ({row['gp_then']['age_days']:g} d)",
            _cell(p["fit_last_night"]),
            all_nights,
            f"{_cell(p['gp_newest'])} ({row['gp_newest']['age_days']:g} d)",
        ]
        lines.append("| " + " | ".join(cells) + " |")
    return {"fit_real_nights": "\n".join(lines)}
