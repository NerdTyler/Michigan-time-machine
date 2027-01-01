# Time Machine — Wikipedia-style regions + cleanup, 2026-12-28

the maintainer order (2026-12-28 14:09 ET): "i want people to be able to make
a region from nothing, or go through and clean things up based on
their own knowledge so we have a sort of wikipedia thing going on"

Context rulings same day: Michigan = extension of Port Huron
(flagship, specific love); museum-grade both; contributor rules
v1.2.0 academic standards already live (primary sources, citations,
provenance, confidence tiers, peer review, corrections/appeals).

## Design intent
- Create a region from nothing: name + bbox -> scaffold package
  (manifest, pipeline config, REFERENCES, checkpoint, contributor
  checklist) -> open-data bake (OSM/MS/DEM/aerial) -> validate ->
  submit for review -> published as a region in the one Time
  Machine. A person or their agent can run it.
- Clean up from local knowledge: in-map "Improve" proposals on a
  building/landmark/town/era fact — field, current value, proposed
  value, basis (local knowledge = oral-history tier, named
  contributor), source/citation if any, confidence tier. Signed
  submission (Nostr, Argutus login/relay) and/or GitHub PR path.
  Peer review before publish (museum bar), full edit history,
  revert, discussion/dispute per CONTRIBUTING s11. Local knowledge
  never silently upgrades to documented; tiers never blended.
- Anti-abuse: signed identity, rate limits, review queue, maintainer
  final approver, fabricated citations = removal offence (existing
  rule), private-home boundary, personal data never shipped.

## Bounds / sequencing
- File fence while REGION-CONTROLS lane runs: new files only
  (design doc, pipeline/new_region.py, proposal schema/tools,
  tests). Do NOT edit site/index.html, site/museum.js, CHECKPOINT.md
  or CONTRIBUTING.md until REGION-CONTROLS completion marker exists
  in REGION-CONTROLS-2026-12-28.md; then UI integration
  (Create region / Improve buttons, submission flow) + rules bump.
- Destination delton-time-machine; output cap 500MB; no accounts
  created, no museum contact, old zips retained.
- Prove scaffold on a throwaway test region bbox (small, e.g. a
  Michigan town not yet covered) in a temp dir — bake or dry-run
  with counts; do not publish a test region live without review.

## Phase log
- 2026-12-28 14:09 ET: order received, lane dispatched (fenced).
- 2026-12-28 ~14:15 ET: phase 1 started. REGION-CONTROLS lane still
  running (no completion marker) — file fence holds, new files only.
  Read CONTRIBUTING v1.2.0 (s1/s3/s6/s7/s11/s13), pipeline/common.py
  + fetchers (bbox/origin hardcoded in common.py; fetchers import
  BBOX/paths from it), manifest/regions schema, validate.py.
- 2026-12-28 ~14:20 ET: PHASE 1 COMPLETE (new files only, fence held;
  site/index.html, site/museum.js, CHECKPOINT.md, CONTRIBUTING.md
  untouched; nothing deployed).
  - docs/wiki-regions.md: Wikipedia model under museum law — region
    lifecycle proposed->scaffolded->baked->validated->reviewed->
    published->maintained; local knowledge = oral-history tier
    (named contributor, basis stated, can bracket/estimate/trigger
    research, never silently documented); identity via Nostr-signed
    proposals (relay.argutus.party, signer-side signing, no nsec
    paste form) + GitHub PR path (NerdTyler/Michigan-time-machine,
    Port-Huron-time-machine); review queue, history/revert/
    discussion per CONTRIBUTING s11; anti-abuse (signed identity,
    rate limits, maintainer final approver, fabricated citation =
    removal, private-home/personal-data boundaries); Port Huron
    flagship detail rule.
  - pipeline/new_region.py: plan (dry-run estimates), scaffold
    (manifest skeleton current schema, region.json config,
    REFERENCES/CHECKPOINT/checklist/validate_region.py, proposals/
    drop folder), validate, fetch-osm slice. Parameterized; existing
    hardcoded pipeline untouched.
  - pipeline/proposal_schema.json + pipeline/proposals.py:
    validator (tier honesty: documented requires citation;
    anonymous rejected; basis required; personal-data/nsec
    tripwires) + queue list from local folder; relay read-only path
    designed, honestly blocked on kind decision + no websocket
    client in VM. No test events posted, no accounts/keys created.
  - pipeline/fixtures/proposals/: 3 samples from real gaps (Ransom
    District Library year unknown/estimated, estimated tree
    placement cleanup, Hastings region claim), all "sample": true.
  - pipeline/test_wiki_regions.py: 14 tests, ALL PASS.
  - Scaffold proof (throwaway, /tmp/wiki-region-proof/hastings, NOT
    published): Hastings 42.646,-85.292 r=3km, bbox
    [-85.328582,42.618994,-85.255418,42.673006], 6.0x6.0km/36km2,
    est. 12 aerial chunks, DEM 600x600, 4 vector tiles/layer, MS
    quadkey 030222310; scaffold validate ALL OK; live OSM slice
    2026-12-28: places 1 (Hastings, town), buildings 4,286 elements.
- PHASE 2 GATED: REGION-CONTROLS-2026-12-28.md has no completion
  marker as of ~14:20 ET (controls math + PH data inspection logged,
  ship not recorded). Queue when gate opens, in order:
  1. Re-read REGION-CONTROLS checkpoint + site/index.html (post-lane).
  2. UI in Port Huron shell style: "Create a region" entry (flow,
     scaffold/docs links, region-request proposal form) + "Improve"
     on landmark/town/place (proposal form; Nostr sign via existing
     Argutus patterns if present, else signed-event export + GitHub
     path; no fake submission success).
  3. CONTRIBUTING wiki-regions section, rules bump (minor, s6),
     site/contributing.md sync.
  4. Version bump, validate, private scan, package, deploy proven
     route, live-verify.
- the maintainer decisions owed: (1) Nostr proposal event kind (replaceable
  30000-range vs regular) + relay write policy; (2) review staffing
  / queue turnaround; (3) region creation approval before scaffold
  (current s8 reading) vs only before publish.

## the maintainer decisions (2026-12-28 14:13 ET, approved Gord recommendations)
1. Proposal events: append-only regular Nostr events (immutable edit
   history), exact kind chosen in phase 2 avoiding Argutus collisions;
   relay writes open to signed identities, rate-limited, review queue
   is the gate.
2. Review: maintainer (the maintainer) final approver, Gord first reviewer,
   region stewards as they emerge; no turnaround promise yet.
3. Region approval at PUBLISH gate only, not scaffold — anyone can
   start a region; nothing goes live without review.
Phase 2 remains gated on REGION-CONTROLS completion + index claim.
Relay note: relay.argutus.party historically whitelist-only except DM
kinds — phase 2 must add a proposal-kind exemption (same pattern as
kind 4/1059) or a separate instance; never open all kinds, never
disable whitelist.

## Phase 2 claim (2026-12-28 ~14:21 ET)
REGION-CONTROLS completion marker present (v0.4.0 LIVE). Wiki
phase 2 lane CLAIMS site/index.html now; parity lane queues behind.
the maintainer decisions applied: append-only regular proposal events,
relay writes open signed+rate-limited, the maintainer final/Gord first
review, publish-gate region approval. Ship target v0.5.0.

## Phase 2 COMPLETE 2026-12-28 ~14:35 ET — v0.5.0 LIVE, index RELEASED
UI: HUD Improve this place / Create a region, search-result Improve
buttons, download-panel + regions-card entries, ?contribute deep
link, gamepad D-pad right = improve, B/Esc close, touch/mouse/
keyboard focus. Proposal builder mirrors validator (basis 20+,
name required, documented needs citation, personal-data/nsec
tripwires); UI-shape proposal passes pipeline validator, fixtures
3/3, test_wiki_regions ALL OK.
Kind: 1837 append-only regular (Michigan statehood; no Argutus/NIP
collision found), tags t=time-machine-proposal/region/proposal/tier.
Submission proven vs gated: GitHub issue (prefilled proposal JSON)
+ proposal/signed-event JSON download/copy = working today;
NIP-07 signer-extension signing wired (never nsec paste);
relay.argutus.party publish attempted with honest refusal handling
— GATED: live config verified flat pubkey whitelist (6 keys),
nostr-rs-relay cannot per-kind exempt (same blocker as DM kinds
2026-12-03); whitelist untouched, all kinds never opened. Route:
filtering proxy or separate proposal-only relay instance (kind
[1837], rate/size limits, own hostname) = maintainer infra call.
No test proposal posted.
Rules: CONTRIBUTING v1.3.0 s15 + s8 publish-gate exception, synced
site/contributing.md, AGENTS + docs/wiki-regions decisions updated.
Ship: JS syntax OK, wiring audit 142 checks ALL OK, validate.py
ALL OK (counts unchanged 203,704/868/48), private scan clean,
zip 323,229,328 B sha256 069ef138..., testzip clean, old zips kept.
Deploy rsync site/ (--delete, download excluded) + zip to ThinkPad
argutus-craft-site/games/michigan-time-machine/. Live-verified:
version.json 0.5.0, live index sha256 d1011437... == local,
contributing 1.3.0 live, manifest 0.5.0 counts, zip range 206,
siblings games 200 / Port Huron 1.0.91 unchanged. Screenshots NOT
taken (renderer blocked, as before).
INDEX CLAIM RELEASED — parity lane may claim site/index.html.
the maintainer QA owed: Improve/Create forms desktop/Deck/phone, D-pad
right, sign with his extension (expect honest relay refusal +
signed download until proposal relay exists), GitHub issue path.
