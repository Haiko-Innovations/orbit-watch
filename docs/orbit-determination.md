# Orbit determination

Orbit Watch fits an orbit to observations itself (phase 6, step 6.4,
[P6-06](decisions.md#p6-06-orbit-determination-in-the-core),
[D-70](decisions.md#d-70-orbit-determination-in-the-core)). The fit is a batch least
squares fit of SGP4's mean elements to the angles of one or more observation sets, and
of B\* too when the arc is long enough. It starts from a reference orbit, the **start
set**. Later steps use it: step 6.5 as a reference orbit when it is more precise than
the operator's orbit or the GP set
([P6-07](decisions.md#p6-07-a-fitted-orbit-as-a-reference-and-space-tracks-terms-first)),
and step 6.6 to identify objects.

```
orbit-watch fit-orbit observations/*.json --catalog catalog.json --out fit.json
```

The inputs are observation files in any supported format (`--sites` for IOD and TDM)
and a catalogue to start from. The start set is the catalogue's set whose epoch is
nearest the middle of the observations, as verification picks one
([P5-04](decisions.md#p5-04-the-element-set-nearest-the-observations)). The fitted set
keeps the start set's epoch. `--norad-id` chooses the object when the files have
several.

## The method (orbit-watch-orbit-fit 1.0.0)

The fit moves six elements, and B\* over at least two days:

| Element | |
|---|---|
| `mean_motion_rev_per_day` | SGP4's mean motion |
| `af`, `ag` | the eccentricity vector, `e·cos(ω+Ω)` and `e·sin(ω+Ω)` |
| `chi`, `psi` | the inclination's, `tan(i/2)·sin Ω` and `tan(i/2)·cos Ω` |
| `mean_longitude_rad` | `M + ω + Ω` |
| `bstar` | the drag term, only when the observations span at least two days |

**Equinoctial elements** (D-70, choice a). In a near-circular low orbit, the argument of
perigee and the mean anomaly are nearly undefined apart; their sum is not. With these
elements a circular orbit is fitted like any other.

**B\* over two days** (choice b). Over a shorter arc drag hardly shows, and fitting it
would trade it against the mean motion. Below two days the start set's B\* is kept, and
`method.fitted` says which elements were fitted.

**The start set is a measurement** (choice c). Angles from one place over a short arc
measure the direction well and the range poorly. So, at the start set's epoch and at
the middle of each track, the fit's position is held to the start set's: radially,
along the track and across it. Each direction is weighted by the error that step 6.1
measured for sets of that kind and age. This is
[method 3.0.0's orbit term](verification.md#automated-verification), with its 90th
percentile taken as 1.645 standard deviations. Observations less than 15 minutes apart
are one track. Those times are treated as independent. This weighs the start set a
little more than the correlation of its errors over time would. Times past the term's
last age carry no weight. `result.start_set_terms` lists each time with its term.

**Residuals and weights.** Each observation gives two residuals, along the object's
apparent motion and across it, as in verification. They are weighted by the declared
angle uncertainty, plus the declared time uncertainty times the motion's rate along the
motion. The directions are those of the current orbit and are held fixed while the
derivatives are taken.

**The iteration.** Levenberg–Marquardt with central differences. Each element has a
fixed step of some hundred metres to a few kilometres in position: 10⁻⁴ in each element
and 10⁻⁵ in B\*. The problem is nearly linear at that scale. Smaller steps let rounding
in the predictions into the derivatives. Damping starts at 10⁻³ of the normal matrix's
diagonal and changes by a factor of 10. The fit stops after an accepted step smaller
than 10⁻⁴ of every element's standard deviation, after a step that lowers the cost by
less than 10⁻⁹ of it, when no step lowers the cost, or after 30 iterations.
`result.converged` is false only in the last case, and `orbit-watch fit-orbit` then
exits with 1.

The fit then takes two full Gauss–Newton steps, which `result.iterations` does not
count. Near the minimum, whether a step lowers the cost is decided by rounding. In a
direction the observations hardly measure, such as the perigee of a near-circular
orbit, that rounding would decide where the fit stops. Gauss–Newton steps go to the
linear least squares solution itself, which rounding hardly moves.

**Outliers** (choice d). After the fit, the observation furthest off is dropped and the
fit made again, if it is more than three standard deviations off. This is done one
observation at a time, and at most a tenth of the observations are dropped. Dropping
every observation above the threshold at once would also drop good ones that a far
observation pulled the first fit away from. `per_observation` marks the dropped ones
with `"used": false`.

## The fit's document (format 1.0)

`orbit-watch/orbit-fit`, format 1.0:

- `fit_id`: the SHA-256 of the method's name and version, the start set's SHA-256 and
  the observation sets' SHA-256s (each set as compact canonical JSON, whatever its file
  format). The same inputs give the same name.
- `method`: the name, the version, the parameters and the elements fitted.
- `inputs`: the start set (object, epoch, SHA-256, kind) and each observation set.
- `result`:
  - whether the fit converged, and the observations used and dropped;
  - the RMS residuals along the motion and across it, and normalised (about 1 when the
    declared uncertainties are right);
  - the start set's terms;
  - the position's standard deviation at the last observation, and how far the fit
    moved from the start set there, radially, along the track and across it;
  - the fitted elements' standard deviations and correlations, in the order of
    `covariance.parameters`;
  - the fitted set as an OMM record (`omm`), which reads as any catalogue's.
- `per_observation`: each observation's residuals and whether it was used.

**Repeated byte for byte.** Fixed steps and rules, and rounded output:

| Value | Rounded to |
|---|---|
| Mean motion, eccentricity | 9 decimals |
| Inclination, node, mean anomaly | 7 decimals of a degree |
| Argument of perigee | 5 decimals of a degree |
| B\* | 7 significant digits |
| Standard deviations of the elements | 4 significant digits |
| Correlations | 4 decimals |
| Residuals | 0.01″ |
| Positions | 1 m |

The mean anomaly is computed from the mean longitude and the rounded perigee. So the
object's place on its orbit keeps 7 decimals. Rounding the perigee moves the position
by less than a millimetre in a near-circular orbit, and by a few metres at most in a
highly elliptical one. Correlations are rounded absolutely, because near-zero
covariances carry relative rounding noise.

The last evaluation uses the rounded set, so the document describes the set it gives.

**The same on every machine.** The example was first made on aarch64, and CI on x86
found its perigee and covariance different in the last digits. The changes above make a
test pass: inputs changed by 10⁻¹⁰ degrees, far below any observation's precision, give
the same document with three stations and with one, over one day and over three.
The example in [`examples/orbit-fit/`](../examples/orbit-fit) is made again in CI and
compared byte for byte (`orbit-watch demo --orbit-fit`). In it, three simulated stations
see a simulated object on one night. The fit starts from its set moved 4.3 km along the
track and ends within about 20 metres of the truth.

## Its limits

- **One station's clock.** A fit to one station's tracks takes that station's constant
  clock error into the orbit, along the track: the track is simply a little earlier or
  later on the fitted orbit. Only another station, or an operator's orbit, shows such
  an error. Step 6.4 measures this on simulated networks.
- **Range from one place.** A short arc from one place measures the range poorly. The
  start set's weight keeps the fit near it where the angles say little.
- **SGP4's own model.** The fit gives SGP4 mean elements, as GP sets are. A fit cannot
  be better than SGP4's model of the orbit over the arc.
- **Real objects' elements are not published.** A fit starts from a GP or SupGP set.
  Until Space-Track's user agreement is read
  ([#114](https://github.com/Haiko-Innovations/orbit-watch/issues/114)), Orbit Watch
  publishes no fitted elements of real objects. The document of such a fit says so in
  its `notice`, and the measurements publish only residuals, differences and SHA-256s
  (P6-07).

## Measured on simulated networks

`orbit-watch measure-orbit-fit` fits SIMULATED observations of the object of the fit's
example and compares each fit with the true orbit
([D-71](decisions.md#d-71-the-orbit-fit-on-simulated-networks);
[validation/orbit-fit/results.json](../validation/orbit-fit/results.json)). Nothing is
fetched, and the measurement is deterministic: CI runs it with `--check`.

**How.** Each scenario has 20 trials:

- The stations are the example's simulated stations near Espoo, Graz and Madrid. The
  CMOS camera profile measures to 5″ and 5 ms, and declares 10″ and 10 ms.
- Each trial starts from the true set moved by an error drawn like a GP set's in a low
  orbit up to a day old. That is method 3.0.0's orbit term, 0.5, 4 and 0.5 km at the
  90th percentile, taken as 1.645 standard deviations. On top of it there is a drift
  along the track like that from one day's age to two, 5 km a day at the 90th
  percentile.
- The fit and the start set are compared with the truth radially, along the track and
  across it, at the last observation and a day later.

Each cell is the median, with the 90th percentile in brackets:

<!-- measured:fit_accuracy -->
| Scenario | Observations | Start set along the track | Fit: radially | along the track | across it | A day later, along the track | Start set then |
|---|---|---|---|---|---|---|---|
| one station, one pass | 7.5 | 2.8 km (5.7 km) | 34 m (88 m) | 13 m (27 m) | 46 m (98 m) | 3.6 km (6.2 km) | 3.2 km (9.1 km) |
| one station, one night | 15 | 3.1 km (6.7 km) | 7 m (18 m) | 10 m (21 m) | 7 m (25 m) | 252 m (640 m) | 5.0 km (9.4 km) |
| three stations, one night | 27.5 | 1.5 km (5.2 km) | 17 m (44 m) | 15 m (28 m) | 15 m (38 m) | 112 m (348 m) | 3.5 km (8.4 km) |
| one station, three nights | 40 | 4.4 km (16.1 km) | 5 m (19 m) | 8 m (21 m) | 2 m (4 m) | 70 m (123 m) | 5.6 km (22.6 km) |
| three stations, three nights | 91 | 7.0 km (16.4 km) | 4 m (5 m) | 7 m (17 m) | 4 m (11 m) | 30 m (78 m) | 9.7 km (22.4 km) |
<!-- /measured:fit_accuracy -->

- **From a start set kilometres off, one night brings the fit within metres to tens of
  metres** of the true orbit at the last observation. The start set's error along the
  track is taken out.
- **One pass predicts poorly.** A few minutes of one pass fit the pass, but the next
  day's position is no better than the start set's. One night of passes predicts
  the next day to some hundred metres, and three nights to some tens of metres.
- **The stated standard deviation is conservative here.** The error is mostly well
  under one standard deviation, and the normalised residuals are about 0.7, because the
  simulated station declares twice the noise it has. With honest declarations both
  would be about 1.

<!-- measured:fit_sigma -->
| Scenario | Stated standard deviation along the track | Error in standard deviations: radially | along the track | across it | Normalised residual | Converged |
|---|---|---|---|---|---|---|
| one station, one pass | 34 m | 0.41 (1.06) | 0.38 (0.78) | 0.39 (0.83) | 0.64 | 20 of 20 |
| one station, one night | 30 m | 0.38 (0.91) | 0.33 (0.68) | 0.38 (1.27) | 0.65 | 20 of 20 |
| three stations, one night | 35 m | 0.34 (0.83) | 0.41 (0.79) | 0.39 (0.89) | 0.64 | 20 of 20 |
| one station, three nights | 28 m | 0.25 (0.94) | 0.30 (0.73) | 0.29 (0.57) | 0.69 | 20 of 20 |
| three stations, three nights | 18 m | 0.50 (0.71) | 0.41 (0.90) | 0.29 (0.84) | 0.71 | 20 of 20 |
| one station 0.1 s fast, one night | 30 m | 0.38 (0.72) | 24.97 (25.89) | 1.12 (1.60) | 0.66 | 20 of 20 |
| three stations, one of them 0.1 s fast, one night | 36 m | 3.60 (4.29) | 2.14 (3.34) | 3.56 (4.15) | 3.05 | 20 of 20 |
<!-- /measured:fit_sigma -->

### One station's clock

The last two scenarios give the station near Espoo a clock 0.1 seconds fast: its labels
read 0.1 s late, so the object is where the orbit puts it 0.1 s later.

<!-- measured:fit_clock -->
| Scenario | Fit along the track | Normalised residual | Mean residual along the motion, the fast station | the others | Observations dropped |
|---|---|---|---|---|---|
| one station 0.1 s fast, one night | 762 m (777 m) | 0.66 | 0″ | – | 0 |
| three stations, one of them 0.1 s fast, one night | 80 m (123 m) | 3.05 | -46.5″ | 86.8″, -1.1″ | 40 |
<!-- /measured:fit_clock -->

- **Alone, the error is invisible.** The fit moves the orbit along the track by what
  the object covers in 0.1 s, some 750 metres. That is many standard deviations, but
  its residuals are as small as without the error. Nothing in the fit shows it: this
  is the limit P6-06 states.
- **Beside two others, it shows.** The stations disagree, and the normalised residuals
  rise to about 3. The fit drops some observations as outliers and moves the orbit by
  less, and the stations' mean residuals along the motion differ by tens to a hundred
  arcseconds. A fit that is to be a reference therefore needs more than one station,
  and its normalised residual near 1 (step 6.5).

## Measured on real nights

Step 6.4's third part uses SCORE's real nights from the video camera, of ACS 3 and
PELICAN 3001. A fit of the earlier nights predicts the next night, and the prediction is
compared with the GP set available then. Its results will be on this page.
