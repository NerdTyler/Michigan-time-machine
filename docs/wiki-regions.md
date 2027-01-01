# Wikipedia-style regions and local-knowledge cleanup

Design record, 2026-12-28. the maintainer's order: "i want people to be able
to make a region from nothing, or go through and clean things up
based on their own knowledge so we have a sort of wikipedia thing
going on."

This document is the design. It does not change the contributor
rules by itself: rules live in `CONTRIBUTING.md` (v1.3.0, section 15)
and a wiki-regions rules section is a reviewed rules bump under
CONTRIBUTING section 6 (minor: new contributor roles/templates that
do not invalidate published work). Where this design and
CONTRIBUTING conflict, CONTRIBUTING wins until amended.

## 0. What this is, in one paragraph

One Time Machine. Port Huron is the flagship region and gets
specific love (bespoke depth, hero models, interiors, era detail
concentrate there first — the maintainer, 2026-12-28). Michigan regions are
the extension for people outside Port Huron: broader coverage, same
engine, same UI, same laws, detail follows attention. The
Wikipedia model is how the extension grows: anyone — a person or
their agent — can (a) create a new region from nothing, or (b)
propose a cleanup/correction to an existing region from their own
local knowledge. Both paths end at the same gate Wikipedia does not
have and a museum needs: peer review before publish, with the
maintainer as final approver (CONTRIBUTING 1.6, 7, 8).

## 1. The two contribution paths

### 1.1 Create a region from nothing

Lifecycle, each state recorded in the region checkpoint:

1. **Proposed** — a region claim per CONTRIBUTING 13 (name, bbox,
   anchor lat/lon, towns, sources with licences, era range,
   expected counts, detail priorities, known gaps, native-eye QA
   plan, stop condition). Submitted as a proposal (section 3) or a
   GitHub issue/PR. Maintainer approves scope before bake work
   (CONTRIBUTING 8: new region = scope change).
2. **Scaffolded** — `pipeline/new_region.py` generates the complete
   region package skeleton from name + bbox (or town + radius):
   manifest skeleton in the current schema, pipeline config
   (bbox/origin/frame), `REFERENCES.md`, `CHECKPOINT.md`,
   contributor checklist, validation entry point. No data yet;
   counts are zero and labelled zero.
3. **Baked** — open-data layers fetched and baked through the
   pipeline parameterized by the scaffold config: OSM (buildings,
   roads/rail, water, addresses, POIs, places, trees/woods),
   Microsoft ML building fill, USGS 3DEP DEM, NAIP/USGS aerial
   chunks, Census TIGER address ranges. Raw caches and
   full-fidelity sidecars stay outside `site/`; personal keys
   stripped at bake (CONTRIBUTING 2.4/2.5). Every source, licence,
   vintage, and access date lands in `REFERENCES.md` as it is used.
4. **Validated** — counts per layer, registration at control
   points, personal-data scan = 0, schema checks, honest gaps list
   (year-built coverage, address coverage, aerial vintage). A
   region that cannot state its gaps is not ready for review.
5. **Reviewed** — a second reader (not the author where possible)
   checks citations, tier labels, counts re-derived from output,
   privacy scan, and wiring, per CONTRIBUTING 1.6/13 review-report
   template.
6. **Published** — region entry added to the registry
   (`site/regions.json` + manifest `regions` dict) with bbox,
   origin, anchors; version bump, download repackage, live
   verification by content/hash. The region is transportable
   in-map, in its proper geographic place; local frames are never
   merged directly (statewide truth = bbox + lat/lon anchor).
7. **Maintained** — a region steward (CONTRIBUTING 7) keeps the
   checkpoint and known-gaps list current; cleanup proposals
   (1.2) accrue against it; archival duties per CONTRIBUTING 12.

A person or their agent can run steps 2–4. That is the point of
the scaffold tool: the machinery is the same machinery that built
Delton/Kalamazoo/Battle Creek, parameterized instead of hardcoded.

### 1.2 Clean up from local knowledge

The Wikipedia edit, adapted to museum law. A contributor who knows
a place — grew up there, worked the counter, remembers when the
depot came down — proposes a change to one record or fact:

- target: region + record (landmark, building, town, era fact,
  tree placement, name, year, …) + field;
- current value (as shipped) and proposed value;
- **basis**: the contributor's local-knowledge statement in their
  own words ("I lived on this street 1978–1994; the store was a
  grocery until the fire"), plus a citation if one exists;
- **confidence tier** claimed (section 2);
- signed identity (section 3), timestamp, and supersedes/reverts
  links for edit history.

Proposals do not edit the map. They enter a review queue
(section 4). An accepted proposal becomes a recorded override in
the pipeline (CONTRIBUTING 1.5: manual corrections are override
tables with citations, never silent edits to output JSON), the
region rebakes or patches deterministically, and the correction is
logged (CONTRIBUTING 11). A rejected proposal stays visible with
its reason. Either way the edit history is public and permanent —
that is the Wikipedia part. The museum part is that nothing
publishes itself.

## 2. Confidence tiers and local knowledge

Tiers are exactly CONTRIBUTING 1.4 — documented / bracketed /
estimated — never blended, never silently upgraded. Local
knowledge maps onto them honestly:

- **Local knowledge is oral history.** A named contributor's
  memory, with basis stated, is a source class (CONTRIBUTING 11:
  "credited as that source class"). It can:
  - add a labelled alternate or note ("locally remembered as …");
  - widen or narrow a bracket when it is a dated observation
    ("standing when I graduated in 1979, gone by my 1985 visit"
    brackets demolition to 1979–1985);
  - support an **estimated** value with the prior stated;
  - trigger a research slice to find the primary source.
- It cannot, by itself, create a **documented** exact year, date,
  tenant, or quotation. Documented requires a primary source a
  reviewer can check (CONTRIBUTING 1.1/1.2). If a contributor
  brings the source — a dated photo they own, a newspaper clipping,
  a plat book page — the citation carries the tier, and the
  contributor is credited for finding it.
- **Consent and credit:** narrators are credited by name/handle
  only with consent (CONTRIBUTING 7). A proposal may be signed
  with a pseudonymous Nostr identity; the basis statement is
  still required. Anonymous unsigned proposals are not accepted
  (section 5).
- Era rendering inside a bracket follows the stated convention
  and says so in the UI, same as today.

## 3. Identity and submission paths

Two submission paths, one review queue:

1. **Nostr-signed proposals** (the Argutus path). A proposal is a
   signed Nostr event published to `relay.argutus.party` under the
   contributor's own key, using Argutus login / signer patterns.
   Signing happens in the contributor's signer (extension/bunker/
   Argutus app) — the Time Machine page never asks a visitor to
   paste an nsec into a form. (the maintainer's existing Argutus ruling
   about nsec paste on his own sites is his; this design does not
   extend it to a public museum surface, and prefers
   extension/bunker signing.) The event content is the proposal
   JSON (schema: `pipeline/proposal_schema.json`); tags carry
   region, target, and schema version for queue filtering.
   - **Open decision (maintainer):** the exact Nostr event kind
     for proposals (a parameterized replaceable kind in the
     30000 range fits "edit with history", with `d` tag =
     proposal id; a regular kind fits "append-only log"). Either
     works with the schema; the queue reader must match the
     choice. Recorded as a the maintainer decision owed in the checkpoint.
2. **GitHub path** (the package/code path). Region scaffolds,
   pipeline changes, override tables, and proposal JSON files go
   through pull requests to the project repos
   (`NerdTyler/Michigan-time-machine`,
   `NerdTyler/Port-Huron-time-machine`). This is also the path for
   contributors without a Nostr identity, and for anything too
   large for an event (a baked region package).

Both paths produce the same artifact — a proposal record matching
the schema — so review, history, and revert work identically.
A form that cannot submit must say so and give the working path;
fake submission success is prohibited (honest state labels,
CONTRIBUTING 2.12).

## 4. Review queue, history, revert, discussion

- **Queue:** pending proposals listed by region/target/tier with
  age and reviewer assignment. Tooling:
  `pipeline/proposals.py list` reads a local folder of proposal
  JSON (the GitHub path lands here) and, read-only, the relay
  (the Nostr path) once the kind decision is made. Read-only
  means read-only: queue tooling never posts, signs, or creates
  keys/accounts.
- **Review:** CONTRIBUTING 1.6 applies unchanged. Reviewer ≠
  author where possible; citations checked against sources; tier
  checked against basis; counts re-derived. Dispositions:
  accepted / accepted-as-bracketed-or-estimated (tier adjusted,
  contributor told why) / rejected with reason / needs-source
  (parked as a research slice, still visible).
- **History:** every proposal, disposition, and resulting change
  is a permanent record: who, when, basis, tier, reviewer,
  supersedes/reverts links. Superseded claims remain traceable
  (CONTRIBUTING 11: quietly rewriting history is prohibited,
  including ours).
- **Revert:** reverting is a new proposal that supersedes the
  accepted one, reviewed like any other, except emergency
  privacy/licence/safety fixes which may publish first and review
  after (CONTRIBUTING 8/11).
- **Discussion/dispute:** per CONTRIBUTING 11 — evidence first,
  stronger primary source wins, appeal by citation, maintainer
  decides publication appeals, decision recorded. Discussion
  attaches to the proposal record (relay thread or PR thread),
  not to a person's character (CONTRIBUTING 14).

## 5. Anti-abuse

- **Signed identity required.** No anonymous edits. Rate limits
  per identity on the relay/queue; new identities' proposals are
  review-gated like everyone's (nothing auto-publishes, so spam
  costs reviewers time, not map integrity).
- **Maintainer is final approver** for publication, scope, paid
  sources, licence exceptions, rules changes, museum sends.
- **Fabricated citations, invented quotations, claimed-but-
  unviewed reference = removal offence** for the contribution and
  a checkpoint-recorded incident (CONTRIBUTING 14). Repeat or
  bad-faith abuse loses queue access; the evidence record stays.
- **Private-home boundary:** no address-identifiable private-home
  interiors or floorplans, ever, from any source including local
  knowledge ("I grew up in that house" does not waive it;
  bespoke interior only with owner/family opt-in). Exterior
  facade reference — what the street sees — is fine.
- **Personal data never ships:** owner/contact/phone/email,
  resident names from directories, individual-level anything.
  Proposals containing personal data are rejected and the data is
  not republished in the rejection record.
- **Indigenous sites / burial grounds:** acknowledgment only
  unless tribal consultation supports more (existing practice);
  local-knowledge proposals do not override this.
- **Image rights:** look-notes only for Street View/review/listing
  photos; ship a photo only with item-level public-domain or
  licensed rights, credited (CONTRIBUTING 1.7/2.3). Realtor pages:
  aggregate exterior/tree look-notes only.
- **Open/free data only** for bakes; a source whose licence
  cannot be stated cannot ship (CONTRIBUTING 5).

## 6. Port Huron flagship rule

Detail budget is finite and the maintainer has ruled where it concentrates:
Port Huron gets specific love. Concretely for contributors:

- New bespoke/hero/interior work defaults to Port Huron first.
- Michigan regions get coverage, landmarks, museum surfaces
  (kiosk/tours/labels/accessibility), and hero depth by attention
  (downtowns, churches, schools, civic, main corridors —
  CONTRIBUTING 2.7).
- A contributor creating their home region is not second-class:
  their region gets the full pipeline, museum surfaces, and
  review. It does not automatically get Port Huron-depth bespoke
  modelling; that queue is ranked by attention and maintainer
  decision.
- Port Huron data is synced from its canonical build, never
  rebaked or forked in the Michigan package.

## 7. Machinery shipped with this design (phase 1)

- `pipeline/new_region.py` — scaffold CLI (name + bbox or
  town+radius; dry-run plan with estimated aerial chunks / DEM
  grid / tile counts / MS quadkeys; scaffold generation; scaffold
  validation; optional small OSM fetch slice). Parameterized by
  config; does not modify the existing hardcoded pipeline.
- `pipeline/proposal_schema.json` — proposal record schema.
- `pipeline/proposals.py` — proposal validator + review-queue
  reader (local folder; relay read-only when kind is decided and
  a websocket client is available — fails honestly otherwise).
- `pipeline/fixtures/proposals/` — sample proposals from real
  known gaps, clearly marked `"sample": true`.
- `pipeline/test_wiki_regions.py` — tests for scaffold + schema.

Phase 2 shipped 2026-12-28 as v0.5.0: Create-a-region and Improve
in the Michigan UI (HUD buttons, search-result Improve, gamepad
D-pad right), proposal builder mirroring the validator, NIP-07
signer signing, signed-event export, GitHub issue path,
CONTRIBUTING v1.3.0 section 15.

## 8. Decisions (the maintainer, 2026-12-28 14:13 ET — approved)

1. Proposal events are **append-only regular Nostr events, kind
   1837** (project-local, Michigan statehood year; regular range
   1000-9999, no known Argutus/NIP collision at choosing).
   Immutable edit history; supersedes/reverts link records.
   Relay policy: writes open to signed identities, rate-limited,
   review queue is the gate. **Implementation gate, verified
   2026-12-28:** relay.argutus.party runs nostr-rs-relay with a
   flat pubkey whitelist (6 keys) and cannot express per-kind
   exemptions, so kind-1837 writes there refuse today. Never
   disable the whitelist or open all kinds. Route to open:
   filtering WS proxy or a separate proposal-only relay instance
   (kind allowlist [1837], rate/size limits, own hostname) —
   maintainer infrastructure decision. Until then signed-event
   export + GitHub issue/PR are the working paths and the UI
   says so plainly.
2. Review: Gord first reviewer, maintainer (the maintainer) final
   approver, region stewards as they emerge; no turnaround
   promise until volume exists.
3. Region approval at the **publish gate only**: anyone may
   scaffold/bake a region; nothing goes live without review +
   maintainer approval. (CONTRIBUTING sections 8/15, v1.3.0.)
