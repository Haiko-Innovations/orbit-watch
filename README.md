# Orbit Watch

**Order satellite observations, have every delivery verified independently, and
pay only for results that hold up.**

After a launch, dozens of small satellites are deployed at once, and CubeSat
teams often do not know which public orbit record is theirs. On Orbit Watch a
team posts a request ("identify and track object X in window Y"). Stations
observe, and every delivery is verified automatically and reproducibly against
public orbit data. Any party can challenge a result before the payment settles,
and independent reviewers decide. Observers get value from day one: a quality
meter that tells them how accurate their station is.

> **Status: the public testnet service is open (phase 4, version 0.5.0):
> <https://orbit-watch-tan.vercel.app>.** Requests,
> optimistic verification, an HTTP API, a command-line client and a web
> application, with settlement on the Base Sepolia **testnet**: an escrow
> contract, EAS attestations and every party signing with its own wallet, with
> testnet USDC of **no value** ([base-sepolia.md](docs/base-sepolia.md)). The
> service runs on Vercel and Neon ([deployment.md](docs/deployment.md)). No
> mainnet, no real money. Requests
> target civilian objects only.
> **Simulated data is always labelled as simulated**, and automated
> verification is a prototype, not production-ready scientific validation.
> See the [roadmap](docs/roadmap.md), the
> [phase 5 summary](docs/phase-5-summary.md) and the [changelog](CHANGELOG.md).

## Try it (three commands)

You need Python 3.12 or newer.

```sh
pip install "orbit-watch @ git+https://github.com/Haiko-Innovations/orbit-watch.git@v0.4.0#subdirectory=core"
orbit-watch demo
cat orbit-watch-demo/datasets/wrong_target/report.txt
```

`orbit-watch demo` simulates six deliveries for one request and verifies each:

| Dataset | What it is | Verdict |
|---|---|---|
| `acceptable` | a good CMOS station with GPS timing | pass |
| `invalid` | a broken file | fail: format |
| `late` | observed after the requested window | fail: time window, minimum observations |
| `duplicate` | the same observations delivered again | fail: duplicates |
| `wrong_target` | the neighbouring CubeSat, labelled as the requested one | fail: orbit residuals |
| `too_imprecise` | a visual observer with binoculars | fail: declared uncertainty |

Every report states the method and its version, the SHA-256 of every input and
the reason for every check. The same input gives a byte-identical report, on
any machine: CI checks this on two Python versions.

### The whole request chain (phase 1)

```sh
orbit-watch demo --phase 1
cat orbit-watch-demo-phase1/transcript.md
```

Five simulated requests on a simulated clock: accepted, rejected after a
challenge, rejected without one, disputed, and expired. The transcript shows
every step, the points and the reviewer profiles. To run the chain yourself
through the HTTP API (`pip install "orbit-watch[api] @ …"`, then
`orbit-watch serve`), see [docs/api.md](docs/api.md).

## Check your own station

```sh
orbit-watch fetch-gp --group cubesat -o cubesat.csv      # public orbits from CelesTrak
orbit-watch score-station my-night.iod --sites my-site.json --catalog cubesat.csv
```

The quality meter shows your angle and timing precision, finds clock errors
that several objects share, and shows how your station develops night by
night. See [docs/quality-meter.md](docs/quality-meter.md) and
[examples/real-iod/](examples/real-iod).

## What is in it

| Part | Command | Docs |
|---|---|---|
| Observation format (JSON Schema), IOD and CCSDS TDM converters | `convert` | [observation-format.md](docs/observation-format.md) |
| Station simulator (SGP4, noise, timing errors, dropouts) | `simulate` | [simulator.md](docs/simulator.md) |
| Deterministic, versioned verification engine | `validate` | [verification.md](docs/verification.md) |
| Station quality meter | `score-station` | [quality-meter.md](docs/quality-meter.md) |
| Public orbit data and the civilian allow-list | `fetch-gp`, `fetch-satchecker`, `fetch-orbits`, `allowlist build` | [data-sources.md](docs/data-sources.md) |
| Real observations that observers published in SCORE (CC BY 4.0) | `fetch-score`, `convert-score` | [data-sources.md](docs/data-sources.md#real-observations-score), [examples/real/](examples/real) |
| Orbit determination: SGP4's elements fitted to observations, deterministic, and measured on simulated networks | `fit-orbit`, `measure-orbit-fit` | [orbit-determination.md](docs/orbit-determination.md), [examples/orbit-fit/](examples/orbit-fit) |
| The verification method measured on real data, with faults put into copies of real tracks | `measure-method` | [real-data-validation.md](docs/real-data-validation.md), [validation/real/](validation/real) |
| Request lifecycle, optimistic verification, reviewer rounds | | [lifecycle.md](docs/lifecycle.md), [optimistic-verification.md](docs/optimistic-verification.md) |
| Settlement rules and the points ledger | | [settlement.md](docs/settlement.md) |
| Reviewer accuracy with known-answer tasks | | [reviewer-accuracy.md](docs/reviewer-accuracy.md) |
| Storage (PostgreSQL, files by hash) | | [storage.md](docs/storage.md) |
| HTTP API and command-line client | `serve`, `request`, `reserve`, `submit`, `challenge`, `review`, `admin` | [api.md](docs/api.md) |
| Open data (CC BY 4.0, embargo, permanent URLs) | `public` | [data-publication.md](docs/data-publication.md) |
| Escrow contract, EAS attestations and reviewer registry for the Base Sepolia **testnet** (phase 2) | `forge test` | [escrow.md](docs/escrow.md), [attestations.md](docs/attestations.md), [who can change what](contracts/README.md#privileges-who-can-change-what) |
| Testnet settlement adapter (Python, `evm` extra) | | [evm-adapter.md](docs/evm-adapter.md) |
| Service, API and command line on the **testnet**: own wallets, signing with your own keystore, transactions with explorer links | `orbit-watch serve --network base-sepolia …`, `orbit-watch wallet register` | [chain-service.md](docs/chain-service.md) |
| The contracts on **Base Sepolia**: addresses, faucets, who holds which key, deploying | `forge script script/DeployOrbitWatch.s.sol` | [base-sepolia.md](docs/base-sepolia.md) |
| Web application (phase 3): public pages with an attestation browser and the station quality meter, signing in with a wallet, withdrawals, and views for requesters, observers, reviewers and administrators, served by the service; a local stack for development; the phase 3 demo on Base Sepolia | `orbit-watch serve --web web/dist`, `core/tests/local_stack.py` | [web.md](docs/web.md) |
| The public testnet service (phase 4) on Vercel and Neon, open since 0.5.0: deploying and rolling back, encrypted daily backups, an uptime check, read-only mode and runbooks | `orbit-watch backup create`, `orbit-watch backup restore`, `orbit-watch serve --read-only` | [deployment.md](docs/deployment.md), [operations.md](docs/operations.md) |

The Python code is in [`core/`](core), the Solidity contracts in [`contracts/`](contracts) and the web application in [`web/`](web). Simulated examples are in
[`examples/`](examples), and real observations from SCORE in
[`examples/real/`](examples/real) and [`validation/real/`](validation/real).

### What is simulated, and what is real

- All stations, observations and test datasets in this repository are SIMULATED,
  except [`examples/real/`](examples/real) and [`validation/real/`](validation/real),
  as are the four objects in the built-in catalogue (numbers 339001–339009, marked
  `(SIMULATED)`).
- [`examples/real/`](examples/real) and the validation set
  [`validation/real/`](validation/real) hold **real** observations that their observers
  published in the IAU CPS's [SCORE](https://score.cps.iau.org) under CC BY 4.0, with
  credits to each observer. `fetch-score` and `convert-score` fetch and convert more.
- Simulated files say so themselves (`"simulated": true`, or a marker line in
  IOD and TDM), and a simulated delivery can never satisfy a real request.
- Real orbit data is never committed: `fetch-gp` downloads current sets from
  CelesTrak and `fetch-satchecker` past ones from SatChecker when you need them.

### Allow-list: civilian objects only

Requests may only target objects on an allow-list. Build one from civilian
groups of the public catalogue, minus the military group:

```sh
orbit-watch fetch-gp --group cubesat -o cubesat.csv
orbit-watch fetch-gp --group military -o military.csv
orbit-watch allowlist build --include cubesat.csv --exclude military.csv -o allowlist.json
```

The builder also drops names that match conservative military and intelligence
patterns. Classified objects have no public orbit, so they can never be on the
list. The public service builds its list the same way, from CelesTrak's small
civilian groups once a day, plus the objects whose operators publish their
orbits, from CelesTrak's supplemental GP, and objects an administrator adds with
a public reason ([operations.md](docs/operations.md#the-allow-list)).

## Contribute

Amateur observers, astronomers and developers are all welcome. Issues
labelled [good first issue](https://github.com/Haiko-Innovations/orbit-watch/labels/good%20first%20issue)
are small and self-contained: a new verification check, a new observation
format or a new simulated station profile. Start with
[CONTRIBUTING.md](CONTRIBUTING.md) and follow the
[Code of Conduct](CODE_OF_CONDUCT.md).

## Roadmap

Current status and the next steps: [docs/roadmap.md](docs/roadmap.md).
Decisions and their reasons: [docs/decisions.md](docs/decisions.md).
The full starting plan: [docs/plan.md](docs/plan.md).

- **Phase 0 (done, 0.1.0):** open core: format, simulator, verification, quality meter, CLI.
- **Phase 1 (done, 0.2.0):** requests with a state machine, optimistic
  verification with a challenge period and a 2-of-3 reviewer round, an API, and
  a points-only "ledger" settlement adapter.
- **Phase 2 (done, 0.3.0):** settlement on the Base Sepolia **testnet** with
  an escrow contract and EAS attestations. No mainnet, no token of our own.
- **Phase 3 (done, 0.4.0):** a web application with role views and wallets in
  the browser.
- **Phase 4 (done, 0.5.0):** the service and the web application online as a
  public sandbox on the testnet, still SIMULATED, at
  <https://orbit-watch-tan.vercel.app>
  ([phase 4 summary](docs/phase-4-summary.md)).
- **Phase 5 (done, 0.6.0):** real reference orbits and real published observations
  on the testnet, beside the simulated ones, each labelled by its source; still
  testnet money ([phase 5 summary](docs/phase-5-summary.md)).
- **Phase 6 (planned, 0.7.0):** more precise reference orbits, from operators' own
  orbits and an orbit determination of our own, and identification of an object
  among one launch's objects; still testnet money
  ([#137](https://github.com/Haiko-Innovations/orbit-watch/issues/137)).

## Open questions

- **Name:** "Orbit Watch" is a working name; trademark and domain checks have
  not been done (close ones: "Orbital Watch" and DARPA OrbitOutlook).
- **Bonds** for reservations and reviewers against rubber-stamping and collusion.
- **Full dispute resolution.**
- **Decentralisation:** in the long run, no dependence on a single person,
  machine or company, and a network the community runs and decides on; a
  direction, not yet a plan ([decentralisation.md](docs/decentralisation.md)).
- **Collaboration:** IAU CPS (SatChecker and SCORE), Unistellar and SETI,
  SatNOGS and the SeeSat-L amateur community.
- **Regulation**, if real money is ever involved (MiCA, payment services). The
  contract will never hold funds on anyone's behalf.

## Licence

Code: [Apache License 2.0](LICENSE). Observation data published through Orbit
Watch defaults to CC BY 4.0. Orbit Watch is maintained by
[Haiko Innovations](https://haikoinnovations.com) and its contributors.
