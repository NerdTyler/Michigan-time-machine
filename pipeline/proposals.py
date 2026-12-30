#!/usr/bin/env python3
"""Improvement-proposal validator + review-queue reader.

Wikipedia-model cleanup (docs/wiki-regions.md): proposals are signed
records (schema: proposal_schema.json) that enter review; nothing
publishes itself. This tool validates proposal JSON and lists the
pending queue from a local folder (the GitHub path). Relay reading
(the Nostr path) is read-only and only runs when the event-kind
decision is recorded and a websocket client is available; it never
posts, signs, or creates keys/accounts, and fails honestly otherwise.

Usage:
  proposals.py validate FILE [FILE...]
  proposals.py list DIR [--status proposed] [--include-samples]
  proposals.py relay --relay wss://relay.argutus.party --kind KIND
"""
import argparse, glob, json, os, re, sys

SCHEMA_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "proposal_schema.json")
TIERS = ("documented", "bracketed", "estimated", "oral_history")
KINDS = ("correction", "cleanup", "addition", "region_claim", "revert")
STATUSES = ("proposed", "in_review", "accepted", "accepted_tier_adjusted",
            "rejected", "needs_source", "superseded", "reverted")
# Personal-data tripwires: a proposal carrying these is rejected and
# the data is not republished (docs/wiki-regions.md s5).
PERSONAL_PATTERNS = [
    (re.compile(r"\b\d{3}[-. ]\d{3}[-. ]\d{4}\b"), "phone-number-like string"),
    (re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+"), "email-like string"),
    (re.compile(r"\bnsec1[0-9a-z]+\b"), "nsec (private key) — never submit this"),
]


def validate_proposal(p):
    """Return list of error strings; empty = valid."""
    errs = []
    if not isinstance(p, dict):
        return ["proposal is not a JSON object"]
    for field in ("schema_version", "id", "kind", "region", "target",
                  "basis", "confidence_tier", "contributor",
                  "created_at", "status"):
        if field not in p:
            errs.append(f"missing required field: {field}")
    if errs:
        return errs
    if p["schema_version"] != 1:
        errs.append(f"schema_version must be 1, got {p['schema_version']!r}")
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{2,63}", str(p["id"])):
        errs.append("id must be a slug (a-z, 0-9, hyphen)")
    if p["kind"] not in KINDS:
        errs.append(f"kind must be one of {KINDS}")
    if p["confidence_tier"] not in TIERS:
        errs.append(f"confidence_tier must be one of {TIERS}")
    if p["status"] not in STATUSES:
        errs.append(f"status must be one of {STATUSES}")
    if not isinstance(p["basis"], str) or len(p["basis"].strip()) < 20:
        errs.append("basis must state how the contributor knows (20+ chars)")
    target = p["target"]
    if not isinstance(target, dict) or not target.get("type") or not target.get("label"):
        errs.append("target requires type and label")
    contributor = p["contributor"]
    if not isinstance(contributor, dict) or not contributor.get("name"):
        errs.append("contributor.name required (signed identity; no anonymous edits)")
    else:
        pk = contributor.get("nostr_pubkey")
        if pk and not re.fullmatch(r"([0-9a-f]{64}|npub1[0-9a-z]+)", pk):
            errs.append("contributor.nostr_pubkey malformed")
    # Tier honesty: documented requires a checkable citation.
    if p["confidence_tier"] == "documented" and not p.get("citation"):
        errs.append("documented tier requires a citation (primary source); "
                    "local knowledge alone is oral_history")
    if p["kind"] in ("correction", "cleanup", "revert") and "proposed_value" not in p:
        errs.append(f"{p['kind']} requires proposed_value")
    if p["kind"] == "revert" and not p.get("reverts"):
        errs.append("revert requires reverts=<accepted proposal id>")
    blob = json.dumps(p)
    for pattern, why in PERSONAL_PATTERNS:
        if pattern.search(blob):
            errs.append(f"personal-data tripwire: {why}")
    # Optional full JSON-Schema check when the library is present.
    try:
        import jsonschema
        schema = json.load(open(SCHEMA_PATH))
        for e in jsonschema.Draft202012Validator(schema).iter_errors(p):
            errs.append(f"schema: {e.message}")
    except ImportError:
        pass
    return errs


def load_proposals(directory):
    out = []
    for path in sorted(glob.glob(os.path.join(directory, "*.json"))):
        try:
            p = json.load(open(path))
        except Exception as ex:  # noqa: BLE001
            out.append((path, None, [f"unreadable JSON: {ex}"]))
            continue
        out.append((path, p, validate_proposal(p)))
    return out


def cmd_validate(files):
    bad = 0
    for path in files:
        try:
            p = json.load(open(path))
            errs = validate_proposal(p)
        except Exception as ex:  # noqa: BLE001
            errs = [f"unreadable JSON: {ex}"]
        print(("OK  " if not errs else "FAIL"), path,
              "" if not errs else "; ".join(errs))
        bad += bool(errs)
    print(f"{len(files) - bad}/{len(files)} valid")
    return 1 if bad else 0


def cmd_list(directory, status=None, include_samples=False):
    rows = load_proposals(directory)
    shown = 0
    for path, p, errs in rows:
        if p is None:
            print(f"INVALID {path}: {'; '.join(errs)}")
            continue
        if p.get("sample") and not include_samples:
            continue
        if status and p["status"] != status:
            continue
        shown += 1
        print(f"{p['status']:22} {p['region']:28} {p['kind']:12} "
              f"{p['confidence_tier']:12} {p['id']}  "
              f"({p['target']['label']}) by {p['contributor']['name']}"
              + ("  [INVALID: " + "; ".join(errs) + "]" if errs else ""))
    print(f"{shown} proposal(s) shown from {directory}"
          + ("" if include_samples else " (samples hidden)"))
    return 0


def cmd_relay(relay, kind):
    """Read-only relay queue listing. Honest failure when not possible."""
    if kind is None:
        print("No kind given. Proposal kind is 1837 (append-only regular, "
              "docs/wiki-regions.md s8).")
        return 2
    try:
        import websockets  # noqa: F401
    except ImportError:
        print("No websocket client available in this environment "
              "(pip package 'websockets' missing). Not faking a relay "
              "read. Local-folder queue works: proposals.py list DIR")
        return 2
    print("Relay queue read designed (REQ kind=%s, #t=time-machine-"
          "proposal). Writes to relay.argutus.party are whitelist-gated "
          "today (nostr-rs-relay flat whitelist, no per-kind exemption; "
          "docs/wiki-regions.md s8) — signed-event export + GitHub are "
          "the working submission paths." % kind)
    return 2


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    vp = sub.add_parser("validate"); vp.add_argument("files", nargs="+")
    lp = sub.add_parser("list"); lp.add_argument("dir")
    lp.add_argument("--status", choices=STATUSES)
    lp.add_argument("--include-samples", action="store_true")
    rp = sub.add_parser("relay")
    rp.add_argument("--relay", default="wss://relay.argutus.party")
    rp.add_argument("--kind", type=int, default=1837)
    args = ap.parse_args(argv)
    if args.cmd == "validate":
        return cmd_validate(args.files)
    if args.cmd == "list":
        return cmd_list(args.dir, args.status, args.include_samples)
    if args.cmd == "relay":
        return cmd_relay(args.relay, args.kind)
    return 0


if __name__ == "__main__":
    sys.exit(main())
