# Roadmap and status

This page says where Orbit Watch is now and what comes next. The full starting
plan is in [plan.md](plan.md); decisions and their reasons are in
[decisions.md](decisions.md); released changes are in the
[changelog](../CHANGELOG.md). Work is tracked in
[GitHub milestones](https://github.com/Haiko-Innovations/orbit-watch/milestones).

Every pull request that finishes a roadmap step also updates this page.

## Status (2026-11-26)

**Phase 6 is under way**: more precise reference orbits and identification, on the
testnet. Its decisions P6-01 to P6-12 were approved on 2026-11-23
([#137](https://github.com/Haiko-Innovations/orbit-watch/issues/137)), and its first
step measures how far CelesTrak's GP sets are from operators' own orbits. Step 6.1
is in two parts; in the first, the core fetches operators' orbits from CelesTrak's
SupGP and every past GP set of an object over a period from SatChecker
([D-59](decisions.md#d-59-operators-orbits-and-past-sets-over-a-period)); in the second,
the measurement. In its first run a fresh GP set was a median 0.17 to 0.54 km off in
low orbits, but the error grew along the track to a median of 29 km at seven to ten days
([reference-orbit-accuracy.md](reference-orbit-accuracy.md),
[D-60](decisions.md#d-60-reference-orbits-measured-against-operators-orbits)). Step 6.1
is done.

Step 6.2 lets verification use operators' orbits. Its first part measures how they
age: an operator's set a few hours to a day old was a median 0.1 to 0.9 km from a
later one, and closer than the newest GP set of its time in 18 of 30 pairs, against 10
([D-61](decisions.md#d-61-how-operators-orbits-age)). In its second part the allow-list
gains 1,246 objects whose operators publish their orbits, read once a day from six SupGP
sources, and Starlink objects one at a time; GPS, GLONASS, BeiDou and dual-use satellites
stay off ([D-62](decisions.md#d-62-objects-whose-operators-publish-their-orbits-on-the-allow-list)).
In its third part the follower fetches an open request's object from SupGP too, and keeps
its operator's orbit beside the GP sets
([D-63](decisions.md#d-63-the-follower-fetches-operators-orbits)). Verification then uses
it: the operator's set latest at or before the window, up to a day old, or three days for
a laser-ranging prediction, as a third run on 2026-11-26 showed
([D-66](decisions.md#d-66-verification-uses-the-operators-orbit)). Step 6.2 is done.

Step 6.3 makes method 3.0.0, with an orbit term along the track and one across it, by the
orbit's source, orbit class and age. Its first part measures what the method needs: with
the method as it is, a track shifted in time passed against sets under a day old as D-46
found, but at two to three days 5 km rejected half the good tracks of satellites that
manoeuvre ([D-67](decisions.md#d-67-the-measurement-for-method-300)). In its second part the
engine runs method 3.0.0 beside 2.1.0: on real data every published track keeps its
result, and a clock half a second wrong passes in 7 of 32 low-orbit tracks, against 33
of 35 ([D-68](decisions.md#d-68-method-300)). In its last part new requests name 3.0.0,
while those made before keep 2.1.0 and their reports, and the service's age limits follow
each request's method ([D-69](decisions.md#d-69-new-requests-use-method-300)). Step 6.3 is
done.

Step 6.4 brings orbit determination into the core, in three parts. The first is the fit
and `orbit-watch fit-orbit`. From a set 4 km off, three simulated stations' night brings
it within about 20 metres of the truth, and it is repeated byte for byte
([D-70](decisions.md#d-70-orbit-determination-in-the-core),
[orbit-determination.md](orbit-determination.md)). The second part measures it on
simulated networks. One night of passes predicts the next day to some hundred metres,
and three nights to some tens of metres. One station's clock 0.1 s fast moves the orbit
some 750 m along the track without a trace in its residuals, and shows beside two other
stations ([D-71](decisions.md#d-71-the-orbit-fit-on-simulated-networks)). The third part
uses SCORE's real nights from one video camera, 4 to 16 days apart. A fit of a night
predicts the next one as well as its start set does, and the newest GP set is by far
the best. Method 1.1.0 holds the mean motion with the start set's measured ages
([D-72](decisions.md#d-72-the-orbit-fit-on-real-nights)). Step 6.4 is done.

**Phase 5 is done** and released as version 0.6.0: real orbits and real observations
on the testnet, beside the simulated ones. On the public service, a replay of real
SCORE observations and a request for a real object with simulated observations both
settled on Base Sepolia. See the [phase 5 summary](phase-5-summary.md).

How phase 5 went, step by step: real orbits and real observations on the testnet.
Its decisions P5-01 to P5-15 were approved on 2026-11-21
([#103](https://github.com/Haiko-Innovations/orbit-watch/issues/103)). Step 5.1
is done: catalogues with several element sets per object, verification against
the set nearest the observations (method 2.1.0), past sets from SatChecker,
and reference-orbit manifests with a cache outside the repository
([D-44](decisions.md#d-44-reference-orbits-in-the-core)). Step 5.2 is done: 18
tracks of real observations from SCORE in [`examples/real/`](../examples/real),
credited to their observers, with the quality meter's report for each of 7 stations
([D-45](decisions.md#d-45-real-observations-from-score)). Step 5.3 is done: the
method measured, unchanged, on 56 real tracks, with faults put into copies of them
([real-data-validation.md](real-data-validation.md),
[D-46](decisions.md#d-46-the-method-measured-on-real-data)). Step 5.4 is done, in three
parts: the service keeps real element sets and verifies against the nearest
([D-47](decisions.md#d-47-reference-orbits-in-the-service)); the follower fetches them
from CelesTrak and SatChecker, and stops and alerts at the first answer that is not 200
([D-48](decisions.md#d-48-the-follower-fetches-reference-orbits)); real objects come
onto the allow-list from CelesTrak's civilian groups and an administrator's additions
with public reasons ([D-49](decisions.md#d-49-real-objects-on-the-allow-list)). Step
5.5 is in three parts; in the first, simulated stations observe real objects along
their stored element sets
([D-50](decisions.md#d-50-simulated-stations-on-real-objects)); in the second, an
administrator creates replays of published observations, which a replay station
delivers ([D-51](decisions.md#d-51-replays)); in the third, every page labels objects,
reference orbits and observations by their source
([D-52](decisions.md#d-52-labels-by-source-on-every-page)), and the local stack runs a
stand-in for a real object and a replay beside the SIMULATED requests
([D-53](decisions.md#d-53-a-stand-in-for-a-real-object-in-the-local-stack)). Step 5.5 is
done. Step 5.6 is done, in two parts: the observer chooses how precisely the station's place is
published
([D-54](decisions.md#d-54-the-observer-chooses-how-precisely-the-place-is-published)), and
the profile is the station's place for every format
([D-55](decisions.md#d-55-the-profile-is-the-stations-place-for-every-format)). Step 5.7
is in three parts; in the first, the core computes the Sun's place from a short formula,
measured against JPL's DE421 ([visibility.md](visibility.md),
[D-56](decisions.md#d-56-the-suns-place-from-a-short-formula)); in the second, the
simulator observes only what a station can see
([D-57](decisions.md#d-57-the-simulator-observes-only-what-a-station-can-see)); in the
third, a station sees its visible passes for a request
([D-58](decisions.md#d-58-a-stations-visible-passes-for-a-request)). Step 5.7 is done.

**Phase 4 is done** and released as version 0.5.0: the public testnet
service. The service and the web application run at
<https://orbit-watch-tan.vercel.app> on Vercel and Neon in Frankfurt, on Base
Sepolia only and still SIMULATED. They have:
- PostgreSQL wherever the service keeps state;
- a follower that settles requests on its own;
- limits against abuse, and a dedicated RPC endpoint;
- a privacy notice and terms of use;
- daily encrypted backups, monitoring and runbooks;
- a review before the launch.

The first request with real wallets went from funding to settlement and found
three faults, all fixed. See the [phase 4 summary](phase-4-summary.md). The
screen reader test follows the web application's redesign
([D-42](decisions.md#d-42-the-screen-reader-test-after-the-redesign)).

Phase 3 was released as version 0.4.0 ([phase 3 summary](phase-3-summary.md)).
Phase 2 was released as version 0.3.0 ([phase 2 summary](phase-2-summary.md)),
phase 1 as version 0.2.0 ([phase 1 summary](phase-1-summary.md)) and phase 0
as [version 0.1.0](https://github.com/Haiko-Innovations/orbit-watch/releases/tag/v0.1.0);
phase 0's last open criterion, a real public example, was met in phase 5's step 5.2
with observations published in SCORE
([#8](https://github.com/Haiko-Innovations/orbit-watch/issues/8)).

## Next steps

### Phase 0 follow-up (milestone "Phase 0 follow-up")

In parallel with phase 1, mostly for the community:

- ✅ Release 0.1.0. Pin the repository on the Haiko Innovations profile.
- ✅ A real example of a civilian object ([#8](https://github.com/Haiko-Innovations/orbit-watch/issues/8)): met with SCORE's observations in step 5.2, in Orbit Watch's format.
- Good first issues: older IOD equinoxes ([#4](https://github.com/Haiko-Innovations/orbit-watch/issues/4)),
  a track-order check ([#5](https://github.com/Haiko-Innovations/orbit-watch/issues/5)),
  a DSLR station profile ([#6](https://github.com/Haiko-Innovations/orbit-watch/issues/6)).
- Simulator illumination ([#7](https://github.com/Haiko-Innovations/orbit-watch/issues/7)), proposed as phase 5's step 5.7.

### Phase 1: requests, optimistic verification and API (target version 0.2.0)

Phase 1 turns single verifications into a full request lifecycle, still
without money: a points-only "ledger" adapter follows exactly the rules that
monetary settlement will follow later. The steps below are in dependency
order; each is one pull request (two at most). The domain logic comes first,
without storage or network, so that it can be tested exhaustively; storage and
the API come after.

| Step | Content | Done when |
|---|---|---|
| ✅ **1.1 Request lifecycle** ([#11](https://github.com/Haiko-Innovations/orbit-watch/issues/11)) | State machine: draft → open → (funded) → reserved → delivered → verified → challenge period → accepted / rejected / disputed → settled, plus expired. Terms snapshot with a hash. Injected clock for timeouts. | Every transition and every forbidden transition is tested; state diagram in the docs. |
| ✅ **1.2 Settlement adapter and ledger** ([#12](https://github.com/Haiko-Innovations/orbit-watch/issues/12)) | Interface `fund`, `reserve`, `attest`, `settle`, `refund`. Ledger adapter: integer points, double-entry journal, idempotency keys. A scenario suite that any adapter must pass. | Deposit = rewards + refunds in every scenario; a repeated settle has no second effect. |
| ✅ **1.3 Optimistic verification** ([#13](https://github.com/Haiko-Innovations/orbit-watch/issues/13)) | Automated report → challenge period (default 24 h, fixed in the terms) → if challenged, three pre-approved reviewers, 2 of 3 decides, nobody reviews their own delivery. Dispute rule. Reviewers are paid for completed reviews whatever the outcome. | Unchallenged, challenged-accepted, challenged-rejected and no-majority (dispute) cases tested end to end with the ledger. |
| ✅ **1.4 Reviewer accuracy** ([#14](https://github.com/Haiko-Innovations/orbit-watch/issues/14)) | Known-answer datasets from the simulator are mixed into reviewer assignments; accuracy per reviewer. | A reviewer who approves everything shows low accuracy; tested. |
| ✅ **1.5 Storage** ([#15](https://github.com/Haiko-Innovations/orbit-watch/issues/15)) | SQLite schema and migrations for requests, reservations, deliveries, reports, challenges and the ledger journal; content-addressed file storage. | State survives a restart; migrations tested from empty. |
| ✅ **1.6 API** ([#16](https://github.com/Haiko-Innovations/orbit-watch/issues/16)) | HTTP API for the lifecycle. Role-scoped API keys: a station key can only deliver, never move points. Idempotency keys on every mutating call. | Double delivery and double settlement have no double effect; tested through the API. |
| ✅ **1.7 CLI** ([#17](https://github.com/Haiko-Innovations/orbit-watch/issues/17)) | `submit` and new commands for requests, reservations, challenges and reviews against the API. | The whole chain runs from the command line. |
| ✅ **1.8 Data publication and phase 1 demo** ([#18](https://github.com/Haiko-Innovations/orbit-watch/issues/18)) | Licence (CC BY 4.0 by default), embargo of at most 30 days, file retention and permanent download URLs. A phase 1 demo and the phase 1 report. | The phase 1 completion criteria in [plan.md](plan.md#phase-1-requests-optimistic-verification-and-api-python-or-typescript-lightweight-database) are met; release 0.2.0. |

The decisions P-01 to P-07 in [decisions.md](decisions.md#phase-1-decisions) were
approved on 2026-11-11 ([#10](https://github.com/Haiko-Innovations/orbit-watch/issues/10)).
Step 1.1 is described in [lifecycle.md](lifecycle.md), step 1.2 in
[settlement.md](settlement.md), step 1.3 in
[optimistic-verification.md](optimistic-verification.md), step 1.4 in
[reviewer-accuracy.md](reviewer-accuracy.md), step 1.5 in [storage.md](storage.md),
steps 1.6 and 1.7 in [api.md](api.md), step 1.8 in
[data-publication.md](data-publication.md).

### Phase 2: settlement on a testnet (target version 0.3.0)

Phase 2 moves settlement from the points ledger to an escrow contract on an
EVM L2 **testnet**, with automated results and reviewer votes as **EAS
attestations**. The rules stay exactly those of phase 1: the testnet adapter
must pass the same settlement scenario suite as the ledger. No mainnet, no
token of our own, no real money: testnet USDC has no value.

The choices behind this plan are **decisions P2-01 to P2-11** in
[decisions.md](decisions.md#phase-2-decisions), approved on 2026-11-11
([#27](https://github.com/Haiko-Innovations/orbit-watch/issues/27)). In short: **Base Sepolia**, Circle's **testnet USDC**,
EAS at its predeploy address, **Foundry** and **OpenZeppelin Contracts**, a
non-upgradeable escrow, a reviewer registry behind a **Safe multisig and a
public timelock**, and a Python adapter on **web3.py**.

| Step | Content | Done when |
|---|---|---|
| ✅ **2.1 Contracts project** ([#28](https://github.com/Haiko-Innovations/orbit-watch/issues/28)) | `contracts/` Foundry project, OpenZeppelin pinned, built and tested in the `tarkistus` check; escrow skeleton with `fund` and `refund`; refuses to run on any chain but Base Sepolia or a local Anvil chain. | `forge test` runs in CI; funding and refunding work on a local chain. |
| ✅ **2.2 Settlement rules on chain** ([#29](https://github.com/Haiko-Innovations/orbit-watch/issues/29)) | The phase 1 settlement rules in Solidity: split locked at funding, deadlines on chain, permissionless and idempotent settlement, no administrator access to deposits. | Fuzz and invariant tests: deposit = rewards + refunds, a request is settled once, unauthorised parties cannot withdraw. |
| ✅ **2.3 Attestations** ([#30](https://github.com/Haiko-Innovations/orbit-watch/issues/30)) | EAS schemas for the automated result and for reviewer votes; the escrow reads the automated attestation, opens the challenge period and counts 2-of-3 votes from registered reviewers. | Unchallenged, challenged-accepted, challenged-rejected and dispute settle on chain from attestations. |
| ✅ **2.4 Reviewer registry** ([#31](https://github.com/Haiko-Innovations/orbit-watch/issues/31)) | Registry of reviewer addresses owned by an OpenZeppelin TimelockController whose proposer is a Safe multisig; the privileges are documented in the README. | Adding and removing reviewers works only through the multisig and the timelock; tested. |
| ✅ **2.5 Testnet adapter** ([#32](https://github.com/Haiko-Innovations/orbit-watch/issues/32)) | `evm-testnet` settlement adapter in Python (web3.py): `fund`, `reserve`, `attest`, `settle`, `refund` as transactions and attestations. | The adapter passes the settlement scenario suite against a local Anvil chain in CI. |
| ✅ **2.6 Service, API and CLI** ([#33](https://github.com/Haiko-Innovations/orbit-watch/issues/33)) | Wallet addresses per party; pending, confirmed and failed transactions shown apart; the chain is the source of truth for payments; explorer links; signing with the user's own wallet or keystore. | The whole chain runs from the CLI and the API against a local chain; no key ever leaves its owner. |
| ✅ **2.7 Testnet deployment** ([#34](https://github.com/Haiko-Innovations/orbit-watch/issues/34)) | Deployment scripts and settings for Base Sepolia, schema registration, faucet instructions (testnet ETH and USDC), testnet labels everywhere. | The contracts run on Base Sepolia from the documented instructions. |
| ✅ **2.8 Phase 2 demo** ([#35](https://github.com/Haiko-Innovations/orbit-watch/issues/35)) | A demo on Base Sepolia with separate wallets per party, and the phase 2 summary. | The phase 2 completion criteria in [plan.md](plan.md#phase-2-monetary-settlement-on-a-testnet-evm-l2--eas) are met; release 0.3.0. |

### Phase 3: web application (target version 0.4.0)

Phase 3 puts the phase 2 system in the browser: one web application with
views for requesters, observers, reviewers and administrators, a station
quality meter and a public attestation browser. Every party signs with its
own wallet in the browser, and the browser holds no privilege the API does not
give: the rules stay in the service and the contracts. Still the testnet only,
and still no public deployment unless decided otherwise.

The choices behind this plan are **decisions P3-01 to P3-11** in
[decisions.md](decisions.md#phase-3-decisions), approved on 2026-11-13
([#46](https://github.com/Haiko-Innovations/orbit-watch/issues/46)). In short: a **TypeScript and React** single-page app built with
**Vite** and served by the Python service, wallets through **viem** and
**EIP-6963**, **Sign-In with Ethereum** with a session cookie, **Biome** and
**TypeScript 7**, end-to-end tests with **Playwright** against a local chain,
and **WCAG 2.2 AA**.

| Step | Content | Done when |
|---|---|---|
| ✅ **3.1 Web project and local stack** ([#47](https://github.com/Haiko-Innovations/orbit-watch/issues/47)) | `web/`: a TypeScript and React single-page app built with Vite, checked in the `tarkistus` check (Biome, type check, unit tests, build) with npm installs that run no scripts; `orbit-watch serve --web` serves it on the API's origin; a local stack in one command (Anvil, contracts, service, simulated parties); public pages for the network and the open requests. | CI builds and tests the app; a Playwright test opens it against the local stack; every page shows the testnet label. |
| ✅ **3.2 Sign in with a wallet** ([#48](https://github.com/Haiko-Innovations/orbit-watch/issues/48)) | Wallet discovery (EIP-6963), the right chain, Sign-In with Ethereum (ERC-4361) with a session cookie, sign-out; requesters and stations sign up themselves. | An end-to-end test signs in with a test wallet; replayed, expired and foreign messages are refused; no key or secret reaches the browser, tested. |
| ✅ **3.3 Transactions in the browser** ([#49](https://github.com/Haiko-Innovations/orbit-watch/issues/49)) | One flow for every prepared transaction: what it does, the wallet signs and sends, pending, confirmed or failed with explorer links; wrong chain, rejected signature and revert explained; balances and withdrawals. | A withdrawal runs end to end in the browser; each failure case is shown and tested. |
| ✅ **3.4 Requester view** ([#50](https://github.com/Haiko-Innovations/orbit-watch/issues/50)) | Create a request (target from the allow-list, window, deadline, delivery requirements), see the split and fees before funding, fund, follow and challenge, download the data and report, see payments and refunds. | End to end: a request created and funded in the browser is delivered and settled, and its report downloaded. |
| ✅ **3.5 Observer view** ([#51](https://github.com/Haiko-Innovations/orbit-watch/issues/51)) | Register a simulated station, browse and reserve open requests, upload observations (SHA-256 checked), see why a delivery was accepted or rejected, challenge, follow rewards. | End to end: reserve and deliver in the browser; accepted and rejected deliveries show their reasons. |
| ✅ **3.6 Reviewer view** ([#52](https://github.com/Haiko-Innovations/orbit-watch/issues/52)) | Assigned tasks, the report and checks, approve or reject with a reason signed as an EAS attestation, rewards and accuracy. | End to end: votes cast in the browser are attestations on the local chain, and the round settles. |
| ✅ **3.7 Administrator view and public pages** ([#53](https://github.com/Haiko-Innovations/orbit-watch/issues/53)) | Requests, deliveries, payments, errors and the event log; `tick`; the reviewer registry, the timelock's queue and Safe transactions to propose in the Safe's own app; simulator and demo datasets; the station quality meter and a public attestation browser. | End to end for the administrator; the view can do nothing the API refuses, tested; public pages work without signing in. |
| ✅ **3.8 Phase 3 demo** ([#54](https://github.com/Haiko-Innovations/orbit-watch/issues/54)) | The whole chain in the browser on Base Sepolia with a wallet per role, an accessibility review of every view, and the phase 3 summary. | The phase 3 completion criteria below are met; release 0.4.0. |

**Phase 3 completion criteria** ([P3-11](decisions.md#p3-11-phase-3-completion-criteria);
the starting plan gives none for phase 3):

1. The web application starts with the documented instructions, on a local
   chain and on Base Sepolia.
2. Each role signs in with its own wallet; no private key, seed phrase or
   server secret reaches the browser or the service, tested.
3. A requester creates, funds and follows a request, downloads its data and
   report, and sees payments and refunds in the browser.
4. An observer registers a simulated station, reserves a request, delivers
   and follows rewards in the browser.
5. A reviewer sees assigned tasks, signs votes with reasons as EAS
   attestations, and sees rewards and accuracy in the browser.
6. An administrator sees requests, deliveries, payments, errors and the event
   log, prepares reviewer changes for the Safe and the timelock, and starts the
   simulator, with no privilege the API does not give, tested.
7. Pending, confirmed and failed transactions are shown apart, with explorer
   links.
8. The station quality meter and the public attestation browser work without
   signing in.
9. The testnet label is visible on every page, and simulated data is labelled.
10. End-to-end tests of every role and accessibility checks of every view run
    in CI against a local chain.

### Phase 4: a public testnet service (target version 0.5.0)

Phase 4 puts the service and the web application online, so that observers
and requesters can try the whole chain with their own wallets without
installing anything. It is still the Base Sepolia testnet only, and everything
is still SIMULATED: no real money, no real observations. On the way, the
service moves to PostgreSQL, becomes stateless and runs on its own. It gets
limits against abuse, a privacy notice and terms, backups, monitoring and a
review before it is announced.

The choices behind this plan are **decisions P4-01 to P4-16** in
[decisions.md](decisions.md#phase-4-decisions), proposed in [#67](https://github.com/Haiko-Innovations/orbit-watch/issues/67) and
approved on 2026-11-14. In short:
- **Vercel and Neon** on the plans Haiko Innovations already has, at
  **Vercel's own address** to begin with;
- **PostgreSQL wherever the service keeps state**, replacing SQLite (P-02);
- **a stateless service** that runs on its own, with a follower every 15
  minutes and a dedicated RPC endpoint;
- **portable by design**: the same release also runs as a container against
  any PostgreSQL;
- **limits** without third-party CAPTCHAs, and a **privacy notice and terms**;
- the **database protected** by roles and secrets, and **only the verifier
  key** among the secrets;
- releases deployed from **`main`** with Vercel's **instant rollback**,
  **daily encrypted backups**, and **monitoring**;
- **nothing that closes the way to a network run by the community**
  ([decentralisation.md](decentralisation.md)).

| Step | Content | Done when |
|---|---|---|
| ✅ **4.1 PostgreSQL** ([#68](https://github.com/Haiko-Innovations/orbit-watch/issues/68)) | The service's storage on PostgreSQL, files included, replacing SQLite; the local stack starts PostgreSQL in a container; tests that need a database run in CI always and locally when PostgreSQL is there. | Every test passes on PostgreSQL in CI; the local stack starts in one command; the open core's command-line tools need no database. |
| ✅ **4.2 A stateless service that runs on its own** ([#69](https://github.com/Haiko-Innovations/orbit-watch/issues/69)) | No state outside the database: a transaction per call and an advisory lock for changes; a follower as an authenticated call (schedule, timer or `serve --follow`) that applies events, attests, settles and applies deadlines, up to a confirmation depth; a health endpoint; the container image built and tested in CI. | Two instances never apply one change twice; a request settles and another expires without `tick`; the image passes the end-to-end tests; tested. |
| ✅ **4.3 Limits and a dedicated RPC endpoint** ([#70](https://github.com/Haiko-Innovations/orbit-watch/issues/70)) | Limits per IP address and per party in the database, Vercel's firewall in front; bodies at most 4 MB; the chain read through a dedicated RPC endpoint whose key is a secret. | Every public and sign-in endpoint's limits tested; the RPC key never in a response, log or the browser, tested. |
| ✅ **4.4 Privacy notice and terms** ([#71](https://github.com/Haiko-Innovations/orbit-watch/issues/71)) | Both linked from every page; station coordinates to about a kilometre; deleting a station profile and ending sessions; log retention; the session cookie checked against the law, with its source. | The pages work without signing in; deletion and coordinate precision tested; the data inventory documented. |
| ✅ **4.5 Vercel and Neon** ([#72](https://github.com/Haiko-Innovations/orbit-watch/issues/72)) | The Vercel project and the Neon database in Haiko Innovations' accounts, at Vercel's own address, the two database roles, secrets only in production, previews without them, production from `main` ([D-38](decisions.md#d-38-the-service-on-vercel-and-neon)). | The service answers over HTTPS, not yet announced; a deployment by merging to `main`, and a rollback with Vercel's instant rollback. |
| ✅ **4.6 Backups, monitoring and runbooks** ([#73](https://github.com/Haiko-Innovations/orbit-watch/issues/73)) | A daily encrypted `pg_dump` by GitHub Actions kept 14 days; an uptime check with alerts; a check of Neon's hours; a read-only mode; runbooks. | A restore drill passed; an alert reached the maintainer; the runbooks documented. |
| ✅ **4.7 Keys and the review before the launch** ([#74](https://github.com/Haiko-Innovations/orbit-watch/issues/74)) | The verifier key to the production secret and off the maintainer's machine; the Safe's signers as decided; a security checklist and a real wallet extension. The screen reader test by a person follows the redesign after 0.5.0 ([D-42](decisions.md#d-42-the-screen-reader-test-after-the-redesign)). | The review done; each finding fixed or recorded. |
| ✅ **4.8 Launch and phase 4 summary** ([#75](https://github.com/Haiko-Innovations/orbit-watch/issues/75)) | The service opens, with a short announcement for the maintainer to post; the phase 4 summary. | The phase 4 completion criteria below are met; release 0.5.0. |

**Phase 4 completion criteria** ([P4-16](decisions.md#p4-16-phase-4-completion-criteria)):

1. The service and the web application run publicly at their address over
   HTTPS, on Base Sepolia only, with the testnet label and the SIMULATED label
   on every page.
2. Requests are attested, settled and expired on time without anyone calling
   `tick`. The service keeps no state outside PostgreSQL, and two instances
   never apply one change twice, tested.
3. PostgreSQL is the service's only database, in production, in the local
   stack and in CI, and the local stack still starts in one command.
4. The same release also runs as a container against any PostgreSQL with
   documented commands, and CI tests the image end to end.
5. Every public and sign-in endpoint has documented limits, tested.
6. The privacy notice and the terms are linked from every page, and personal
   data, its retention and its deletion are documented and implemented.
7. Only the production environment holds the verifier key and the database
   password. No secret is in the repository, a preview, the image or the
   browser, tested. The runbooks for a leaked key and a leaked password are
   written.
8. A release is deployed by merging to `main`, and a rollback has been done.
9. Encrypted backups run every day outside Vercel and Neon, a restore drill
   has passed, and monitoring has alerted the maintainer once.
10. The review before the launch is done, each finding fixed or recorded;
    every CI check still passes, including every role's end-to-end test;
    release 0.5.0.

### After phase 4: the web application's redesign

After release 0.5.0 the maintainer plans to redesign and restyle the whole web
application. A person then tests the new pages with a screen reader
([D-42](decisions.md#d-42-the-screen-reader-test-after-the-redesign),
[#97](https://github.com/Haiko-Innovations/orbit-watch/issues/97)).

### Phase 5: real orbits and real observations on the testnet (target version 0.6.0)

Phase 5 brings real data into Orbit Watch, beside the simulated data:
- reference orbits of real civilian objects, from CelesTrak and from the IAU
  CPS's SatChecker;
- real observations that observers have published in the IAU CPS's SCORE
  under CC BY 4.0.

The verification method is measured on real data first, and changed only
afterwards, by a decision of its own. Real and simulated data run side by
side, and each says which it is. Observers choose how precisely their
station's place is published. The money stays testnet USDC on Base Sepolia.

The choices behind this plan are **decisions P5-01 to P5-15** in
[decisions.md](decisions.md#phase-5-decisions), proposed in [#103](https://github.com/Haiko-Innovations/orbit-watch/issues/103) and
approved on 2026-11-21. In short:
- **reference orbits fetched one object at a time**, as CelesTrak's usage
  policy asks, and from SatChecker for the past; the element set **nearest
  the observations**;
- **no real element set in the repository**: examples name their sets, and
  one command fetches them;
- **real observations from SCORE**, credited to their observers, in the
  repository and replayed through the service under the observers' names;
- **measure first**, then propose changes to the method;
- **the observer chooses** whether the station's place is published exactly
  or to about a kilometre, with nothing chosen in advance;
- **visibility**: lit by the Sun, a dark sky, and a station's visible passes;
- **follow-ups at the end**: whatever needs the maintainer or someone outside
  the repository waits as an issue until the end of the phase, and no step
  waits for it.

| Step | Content | Done when |
|---|---|---|
| ✅ **5.1 Reference orbits in the core** ([#104](https://github.com/Haiko-Innovations/orbit-watch/issues/104)) | Catalogues with several element sets per object, and the set nearest the observations, named in the report (a new minor method version); `fetch-gp` asks for CSV with gzip; a command fetches past sets from SatChecker; examples name their sets in a manifest, and one command fills a cache outside the repository. | Every committed example's verdicts and residuals are unchanged; the nearest set is chosen and named, tested; the fetchers stop at the first answer that is not 200, tested against local stand-ins; tests that need the cache are skipped without it. |
| ✅ **5.2 Real observations from SCORE** ([#105](https://github.com/Haiko-Innovations/orbit-watch/issues/105)) | A command fetches one satellite's observations from SCORE politely and converts them; a selected set of real tracks in `examples/real/` with a credits file; the quality meter on real data; GDPR article 14 checked and recorded. | The set passes the format checks and the quality meter in CI; every file names its source, observers and licence; phase 0's last criterion is met and [#8](https://github.com/Haiko-Innovations/orbit-watch/issues/8) closed. |
| ✅ **5.3 The method measured on real data** ([#106](https://github.com/Haiko-Innovations/orbit-watch/issues/106)) | Method 2.0.0 run over the committed set and a larger set fetched politely: residuals, pass rates, the limit's terms, the reference orbit's age, injected faults, the cost of rounding a station's place; real tracks in the known-answer datasets. | `docs/real-data-validation.md` gives the numbers, reproducible with one command; the method's checks and parameters are unchanged. |
| ✅ **5.4 Reference orbits and real objects in the service** ([#107](https://github.com/Haiko-Innovations/orbit-watch/issues/107)) | Element sets in PostgreSQL; the follower fetches each open request's object from CelesTrak at most once per update, and SatChecker's sets for replays; it stops at the first answer that is not 200, and a health endpoint reports the stop to the uptime check; uploads by hand; real objects on the allow-list. | A delivery is verified against the nearest stored set, named in its report; an answer that is not 200 stops fetching and fails the health endpoint; tested against a local stand-in, with no outside call in CI. |
| ✅ **5.5 Real and simulated side by side, and replays** ([#108](https://github.com/Haiko-Innovations/orbit-watch/issues/108)) | Labels by source on objects, reference orbits and observations; simulated stations on real objects; replay requests by an administrator, delivered by a replay station under the observers' names. | In the local stack a request for a real object and a SIMULATED one run side by side, and a replay settles; the labels tested end to end on every page. |
| ✅ **5.6 The station's place** ([#109](https://github.com/Haiko-Innovations/orbit-watch/issues/109)) | The observer's choice, exact or about a kilometre, with nothing chosen in advance and changeable later; existing stations stay rounded; the profile as the place for IOD, TDM and JSON; the privacy notice and the data inventory. | A station cannot be saved without the choice; a delivery from another place is refused; changing the choice tested; the notice's version date updated. |
| ✅ **5.7 Visibility** ([#110](https://github.com/Haiko-Innovations/orbit-watch/issues/110)) | The Sun from a short formula in the core; the simulator observes only objects the Sun lights, under a dark sky ([#7](https://github.com/Haiko-Innovations/orbit-watch/issues/7)); a station's visible passes for a request, in the API and the observer's view. | The Sun's error against a JPL ephemeris measured and recorded; the committed simulated examples regenerated and their changes explained; the pass list tested. |
| ✅ **5.8 Real data end to end and phase 5 summary** ([#111](https://github.com/Haiko-Innovations/orbit-watch/issues/111)) | On the public service, with the testnet keystores ([D-24](decisions.md#d-24-the-base-sepolia-deployment)): a replay of real SCORE observations, and a request for a real object observed by simulated stations against CelesTrak's orbit; the phase 5 summary. | The phase 5 completion criteria below are met; release 0.6.0. |

**Follow-ups at the end of phase 5** ([P5-14](decisions.md#p5-14-follow-ups-at-the-end-not-in-the-way)):
work that needs the maintainer or someone outside the repository. No step
waits for them, and they are not completion criteria.
- Tell SCORE that Orbit Watch uses its data ([#113](https://github.com/Haiko-Innovations/orbit-watch/issues/113)).
- Read Space-Track's user agreement on redistributing element sets
  ([#114](https://github.com/Haiko-Innovations/orbit-watch/issues/114)).

Both moved to phase 6: #113 stays a follow-up, and #114 comes before fitted
orbits are published ([P6-07](decisions.md#p6-07-a-fitted-orbit-as-a-reference-and-space-tracks-terms-first)).

**Phase 5 completion criteria** ([P5-15](decisions.md#p5-15-phase-5-completion-criteria)):

1. The service verifies deliveries for real objects against real reference
   orbits: CelesTrak's for current requests and SatChecker's for replays. It
   uses the element set nearest the observations, and the report names it.
2. Every fetch from CelesTrak, SatChecker and SCORE follows that source's
   rules, stops at the first answer that is not 200, and tells a person. This
   is tested against local stand-ins. No test in CI calls an outside service,
   except to fill its cache.
3. A set of real observations from SCORE is committed, credited under CC BY
   4.0 with the statements the sources ask for. No real element set is in the
   repository.
4. The method's behaviour on real data is measured and published,
   reproducible with one command. Real tracks are in the known-answer
   datasets.
5. Real objects are on the allow-list under D-05's rules, and an
   administrator's additions show their reasons.
6. Every page labels objects, reference orbits and observations by their
   source. SIMULATED is on all simulated data and on nothing else, and the
   testnet label is on every page; tested end to end.
7. Replays name their observers and never appear as them.
8. The observer chooses how precisely the station's place is published, with
   nothing chosen in advance. The profile is the place for every format, and a
   delivery from another place is refused; tested. The privacy notice and the
   data inventory say so.
9. The simulator observes only objects the Sun lights under a dark sky, and an
   observer sees the station's visible passes for a request.
10. On the public service, a replay of real observations and a request for a
    real object with simulated observations have both settled on Base Sepolia.
    Every CI check passes; release 0.6.0.

### Phase 6: more precise reference orbits and identification (target version 0.7.0)

Phase 6 makes the reference orbit more precise, and then uses it to identify
objects:
- **operators' own orbits**, through CelesTrak's supplemental GP (SupGP), where an
  operator publishes them;
- **an orbit determination of our own**, fitted to accepted deliveries;
- **identification** of an object among one launch's objects.

Public data for an orbit determination of our own is thin: on 2026-11-23 dense
positional data in SCORE came from two observers, and only a handful of windows
had the same object seen by two or more stations within a few days. So the phase
first uses the precise orbits that exist, measured before the method changes. The
money stays testnet USDC on Base Sepolia, real data comes from public sources,
and the web application gains only the labels and views a step needs.

The choices behind this plan are **decisions P6-01 to P6-12** in
[decisions.md](decisions.md#phase-6-decisions), proposed in
[#137](https://github.com/Haiko-Innovations/orbit-watch/issues/137) and approved on
2026-11-23. In short:
- **measure first**: how far GP sets are from operators' orbits, by source, orbit
  and age;
- **operators' orbits from SupGP**, one object at a time, as CelesTrak's usage
  policy asks; replays keep SatChecker's GP;
- **objects whose operators publish their orbits** on the allow-list: Starlink,
  OneWeb, Kuiper, AST SpaceMobile, Planet, the ISS and the laser-ranging
  satellites, not GPS or GLONASS;
- **method 3.0.0**: the orbit term by the orbit's source and age, in place of a
  fixed 5 km;
- **an orbit determination of our own**, deterministic and measured, used as a
  reference only when it is more precise and never from the delivery itself; its
  elements are published only after Space-Track's user agreement is read;
- **identification** among one launch's objects, "identified" only with a
  measured margin;
- **follow-ups at the end**, and no step waits for them.

| Step | Content | Done when |
|---|---|---|
| ✅ **6.1 Measure the reference orbits first** ([#138](https://github.com/Haiko-Innovations/orbit-watch/issues/138)) | GP sets of different ages from SatChecker against fresh SupGP sets fitted to operators' orbits, along track, cross track and radially, by orbit class, source and age; SCORE's coverage for orbit determination. | A page in `docs/` gives the numbers step 6.3 needs, reproducible with one command; every fetch stops at the first answer that is not 200, tested against local stand-ins. |
| ✅ **6.2 Operators' orbits from SupGP** ([#139](https://github.com/Haiko-Innovations/orbit-watch/issues/139)) | `orbit-watch fetch-supgp`; the follower fetches an open request's object from SupGP; verification against the operator-derived set latest at or before the window; the report and labels name the source; objects whose operators publish their orbits on the allow-list; credits. | A delivery for an operator-tracked object is verified against its SupGP set, named in the report; the set's choice and the allow-list rule are tested; fetching stops and the health endpoint reports it, with no outside call in CI. |
| ✅ **6.3 Method 3.0.0** ([#140](https://github.com/Haiko-Innovations/orbit-watch/issues/140)) | The limit's orbit term by the orbit's source, age and orbit class, from step 6.1, in place of D-08's 5 km and the 7-day limit; a major method version. | Examples, known answers and the measurement on real data regenerated and their changes explained; D-46's time shifts measured again with operators' orbits; a settled request's report unchanged. |
| ✅ **6.4 Orbit determination in the core** ([#141](https://github.com/Haiko-Innovations/orbit-watch/issues/141)) | Batch least squares of SGP4's mean elements and B* with numpy and sgp4; deterministic, with its own method version; `orbit-watch fit-orbit`; the limit of one station's fit stated. | Reproducible byte for byte; measured on simulated networks against the truth and on SCORE's real nights by predicting the next night, reproducible with one command. |
| **6.5 A fitted orbit as a reference** ([#142](https://github.com/Haiko-Innovations/orbit-watch/issues/142)) | Fitted from other accepted deliveries, never from the one under verification; used only when more precise; refitted by the follower; named in the report and labels; Space-Track's user agreement read before fitted elements are published ([#114](https://github.com/Haiko-Innovations/orbit-watch/issues/114)). | Both rules tested; fitted elements published only after #114 is read. |
| **6.6 Identification in the core** ([#143](https://github.com/Haiko-Innovations/orbit-watch/issues/143)) | A track against one launch's candidates from GP and SupGP, with SpaceX's rideshare deployment vectors while they exist; "identified", "ambiguous" or "none"; a launch with an object off the allow-list refused. | The margin measured on simulated deployments and real tracks of known objects, reproducible with one command; the results and the refusal tested. |
| **6.7 Identification requests** ([#144](https://github.com/Haiko-Innovations/orbit-watch/issues/144)) | Request format 1.2 with an `identify` block; a minor report format with the ranking; the API, the CLI and the views such a request needs. | An identification request runs from creation to settlement in the local stack, tested end to end and labelled. |
| **6.8 Real data end to end and phase 6 summary** ([#145](https://github.com/Haiko-Innovations/orbit-watch/issues/145)) | On the public service, with the testnet keystores ([D-24](decisions.md#d-24-the-base-sepolia-deployment)): a request verified against an operator's orbit, one against a fitted orbit, and an identification request; the phase 6 summary. | The phase 6 completion criteria below are met; release 0.7.0. |

**Follow-ups at the end of phase 6** ([P6-11](decisions.md#p6-11-follow-ups-at-the-end)):
no step waits for them, and they are not completion criteria.
- Tell SCORE that Orbit Watch uses its data ([#113](https://github.com/Haiko-Innovations/orbit-watch/issues/113)).
- A real rideshare identification, once a Transporter or Bandwagon flight gives
  deployment vectors and someone has published observations of it.

**Phase 6 completion criteria** ([P6-12](decisions.md#p6-12-phase-6-completion-criteria)):

1. How far GP sets are from operators' orbits is measured and published by
   source, orbit class and age, reproducible with one command; no element set
   is committed.
2. The service verifies a delivery against an operator's orbit when the object
   has one, against CelesTrak's GP otherwise, and against SatChecker's GP for
   replays. The report names the source. Fetching follows CelesTrak's rules,
   tested against local stand-ins.
3. Objects whose operators publish their orbits are on the allow-list by P6-04's
   rule, and GPS and GLONASS are not; the name patterns still apply; tested.
4. Method 3.0.0 gives the orbit term by source and age from the measurement; the
   examples and known answers are regenerated and their changes explained;
   earlier reports keep their versions.
5. Orbit determination in the core is deterministic, measured on simulated
   networks against the truth and on real tracks by predicting the next night,
   and reproducible with one command.
6. A fitted orbit is a reference only when it is more precise, and never from
   the delivery under verification; tested. Fitted elements are published only
   after Space-Track's user agreement is read.
7. Identification ranks a launch's candidates and says "identified" only with a
   measured margin; a launch with an excluded object is refused; tested.
8. Identification requests run through the API, the CLI and the views they
   need, labelled; tested end to end.
9. On the public service, a request verified against an operator's orbit, one
   verified against a fitted orbit, and an identification request have each
   settled on Base Sepolia. Every CI check passes; release 0.7.0.

### Later: a network the community runs

In the long run Orbit Watch should depend on no single person, machine or
company, and the community should decide how its network is run: a public
proposal process, Safe signers from the community, stateless nodes that anyone
can run, and verifier nodes that agree k of n instead of one key. This is a
direction, not a plan: see [decentralisation.md](decentralisation.md). It
needs help from the community
([#77](https://github.com/Haiko-Innovations/orbit-watch/issues/77)).

## How we work

- One pull request at a time, branched from `main`, squash-merged by a
  maintainer after the `tarkistus` check passes. No stacked pull requests:
  with squash merges they conflict ([D-10](decisions.md#d-10-one-pull-request-at-a-time-on-main)).
- Every pull request with user-visible changes adds a line to the
  `Unreleased` section of the [changelog](../CHANGELOG.md).
- Releases follow [releasing.md](releasing.md): one minor version per phase
  while the version is 0.x, patch versions for fixes.
