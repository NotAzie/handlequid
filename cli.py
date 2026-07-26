from __future__ import annotations

import argparse
import json
import logging
import sys
from pathlib import Path

from candidates.generators import gen3
from probes.base import ProbeConfig
from probes.instagram import InstagramProbe
from session.manager import SessionConfig, SessionManager
from state.models import Handle, HandleStatus
from state.store import Store

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    datefmt="%Y-%m-%dT%H:%M:%S",
)
logger = logging.getLogger("shd")


def _handle(shd_root: Path) -> Path:
    return shd_root / "session" / "profile"


def _store_path(sd_root: Path) -> Path:
    return sd_root / "state" / "checks.db"


def _candidates_path(sd_root: Path) -> Path:
    return sd_root / "candidates" / "lists"


def main(argv: list[str] | None = None) -> int:
    sd_root = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(
        prog="shd",
        description="Short-handle discovery tool",
    )
    sub = parser.add_subparsers(dest="command")

    # session:status
    p_session = sub.add_parser("session:status", help="Report on the session profile")
    p_session.add_argument("--profile", default=None, help="override profile dir")

    # session:start (for interactive use)
    p_start = sub.add_parser("session:start", help="Start a session and leave it open")
    p_start.add_argument("--headless", action="store_true", default=False)
    p_start.add_argument("--headed", action="store_true", default=False, help="launch headed (required for some profiles)")
    p_start.add_argument("--profile", default=None, help="override profile dir")

    # check
    p_check = sub.add_parser("check", help="Check handles for availability")
    p_check.add_argument("handles", nargs="*", help="handles to check (default: read unknown.txt)")
    p_check.add_argument("--list", default=None, help="read handles from a list file")
    p_check.add_argument("--all", action="store_true", help="check every handle in candidates.txt")
    p_check.add_argument("--limit", type=int, default=50, help="max handles to check in one run")
    p_check.add_argument("--resume", action="store_true", help="skip handles already checked in store")
    p_check.add_argument("--output", default=None, help="write results JSON to path")
    p_check.add_argument("--headless", action="store_true", default=False)
    p_check.add_argument("--headed", action="store_true", default=False, help="launch headed (required for some profiles)")
    p_check.add_argument("--profile", default=None, help="override profile dir")

    # report
    p_report = sub.add_parser("report", help="Report on stored check results")
    p_report.add_argument("--status", default=None, help="filter by status")
    p_report.add_argument("--platform", default="instagram")
    p_report.add_argument("--limit", type=int, default=100)
    p_report.add_argument("--output", default=None, help="write report JSON to path")
    p_report.add_argument("--profile", default=None, help="override profile dir (unused by report)")

    # generate
    p_gen = sub.add_parser("generate", help="Generate candidate handles")
    p_gen.add_argument("--min-length", type=int, default=3)
    p_gen.add_argument("--max-length", type=int, default=3)
    p_gen.add_argument("--count", type=int, default=50)
    p_gen.add_argument("--output", default=None, help="write generated handles to path")
    p_gen.add_argument("--from-file", default=None, help="append to existing list before generating")

    args = parser.parse_args(argv)

    if args.command is None:
        parser.print_help()
        return 1

    profile_dir = Path(args.profile) if getattr(args, "profile", None) else _handle(sd_root)
    store = Store(_store_path(sd_root))
    store.migrate()

    if args.command == "session:status":
        return cmd_session_status(profile_dir, store)
    elif args.command == "session:start":
        return cmd_session_start(profile_dir, args.headless, store, headed=getattr(args, "headed", False))
    elif args.command == "check":
        headed = getattr(args, "headed", False)
        return cmd_check(args, profile_dir, store, sd_root, headed=headed)
    elif args.command == "report":
        return cmd_report(args, store)
    elif args.command == "generate":
        return cmd_generate(args, sd_root)
    else:
        logger.error("unknown command %s", args.command)
        return 1


def cmd_session_status(profile_dir: Path, store: Store) -> int:
    if not profile_dir.exists():
        print(f"Profile directory does not exist: {profile_dir}")
        return 1
    files = sorted(profile_dir.rglob("*"))
    print(f"Profile directory: {profile_dir}")
    print(f"File count: {len(files)}")
    has_cookies = (profile_dir / "Default" / "Network" / "Cookies").exists()
    has_local_state = (profile_dir / "Local State").exists()
    print(f"Has cookies DB: {has_cookies}")
    print(f"Has Local State: {has_local_state}")
    print("NOTE: this does not confirm the session is still logged in.")
    print("Run `shd session:start` or `shd check ...` to verify.")
    return 0


def cmd_session_start(profile_dir: Path, headless: bool, store: Store, *, headed: bool = False) -> int:
    config = SessionConfig(
        profile_dir=profile_dir,
        headless=headless and not headed,
    )
    mgr = SessionManager(config)
    mgr.start()
    print("Session started. Waiting for login state...")
    ok = mgr.wait_for_login(timeout=45.0)
    if not ok:
        print("WARNING: session did not confirm logged-in state.")
        print("The profile may require a headed browser, or the login may have expired.")
    print("Session is running. Press Ctrl+C to stop.")
    try:
        import time
        while True:
            time.sleep(1.0)
    except KeyboardInterrupt:
        print("\nStopping session...")
    finally:
        mgr.stop()
    return 0


def cmd_check(args, profile_dir: Path, store: Store, sd_root: Path, *, headed: bool = False) -> int:
    handles = _resolve_handles(args, store, sd_root)
    if not handles:
        print("No handles to check.")
        return 0
    if len(handles) > args.limit:
        print(f"Limiting to {args.limit} handles (--limit).")
        handles = handles[: args.limit]

    config = ProbeConfig(
        platform="instagram",
        session_profile_dir=str(profile_dir),
        headless=args.headless and not headed,
        delay_between_requests_s=1.5,
        timeout_ms=25000,
        retries=1,
    )
    mgr = SessionManager(SessionConfig(profile_dir=profile_dir, headless=args.headless and not headed))
    mgr.start()
    try:
        ok = mgr.wait_for_login(timeout=45.0)
        if not ok:
            print("ERROR: session is not logged in. Aborting checks.")
            print("Try --headed, or re-login in a normal browser and copy the profile.")
            return 1
        mgr.run_periodic_health_check()
    except Exception as e:
        print(f"ERROR starting session: {e}")
        return 1

    probe = InstagramProbe(config, mgr)
    results: list[dict] = []
    for h in handles:
        print(f"Checking {h}... ", end="", flush=True)
        existing = None
        if args.resume:
            existing = store.latest(h)
        if existing is not None and existing.status != HandleStatus.UNKNOWN:
            print(f"skipped (already {existing.status.value})")
            results.append(_record_to_dict(existing))
            continue

        result = probe.check(h)
        record = store.record(result)
        print(f"{result.status.value} ({result.confidence.value})")
        results.append(_record_to_dict(record))

    if args.output:
        out_path = Path(args.output)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(results, indent=2, default=str), encoding="utf-8")
        print(f"Wrote {len(results)} results to {out_path}")

    counts = store.count_by_status()
    print("\nStatus counts:")
    for status, count in sorted(counts.items()):
        print(f"  {status.value}: {count}")
    return 0


def _resolve_handles(args, store: Store, sd_root: Path):
    handles: list[Handle] = []
    seen: set[str] = set()

    def add(value: str) -> None:
        v = value.strip().lower()
        if not v or v in seen:
            return
        seen.add(v)
        handles.append(Handle(value=v, platform="instagram"))

    if args.all:
        candidates_file = _candidates_path(sd_root) / "candidates.txt"
        if candidates_file.exists():
            for line in candidates_file.read_text(encoding="utf-8").splitlines():
                add(line)
        else:
            print("candidates.txt not found; nothing to check with --all")
            return []
    elif args.list:
        path = Path(args.list)
        if not path.exists():
            print(f"List file not found: {path}")
            return []
        for line in path.read_text(encoding="utf-8").splitlines():
            add(line)
    elif args.handles:
        for h in args.handles:
            add(h)
    else:
        unknown_file = _candidates_path(sd_root) / "unknown.txt"
        if unknown_file.exists():
            for line in unknown_file.read_text(encoding="utf-8").splitlines():
                add(line)
        else:
            print("No handles provided and unknown.txt not found.")
            return []
    if args.resume:
        known: set[str] = set()
        for rec in store.list_latest_per_handle(platform="instagram", limit=10000):
            if rec.status != HandleStatus.UNKNOWN:
                known.add(rec.handle.value)
        handles = [h for h in handles if h.value not in known]
    return handles


def cmd_report(args, store: Store) -> int:
    limit = args.limit
    if args.status:
        status = HandleStatus(args.status)
        records = store.list_by_status(status, platform=args.platform, limit=limit)
    else:
        records = store.list_latest_per_handle(platform=args.platform, limit=limit)

    def to_dict(r):
        return {
            "id": r.id,
            "handle": r.handle.value,
            "platform": r.handle.platform,
            "status": r.status.value,
            "confidence": r.confidence.value,
            "checked_at": r.checked_at.isoformat(),
            "session_id": r.session_id,
            "error": r.error,
            "evidence": r.evidence,
            "notes": r.notes,
        }

    payload = {
        "platform": args.platform,
        "count": len(records),
        "records": [to_dict(r) for r in records],
    }

    if args.output:
        out_path = Path(args.output)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")
        print(f"Wrote report to {out_path}")
    else:
        print(f"Latest checks ({args.platform}): {len(records)}")
        for r in records:
            print(f"  {r.handle.value:8s} {r.status.value:16s} {r.confidence.value}  {r.checked_at.isoformat()}")
    return 0


def cmd_generate(args, sd_root: Path) -> int:
    lists_dir = _candidates_path(sd_root)
    blacklist = gen3.load_list(str(lists_dir / "taken.txt")) if (lists_dir / "taken.txt").exists() else set()
    # Also exclude already-known-taken from store.
    store = Store(_store_path(sd_root))
    store.migrate()
    taken_from_store: set[str] = set()
    for rec in store.list_by_status(HandleStatus.TAKEN, platform="instagram", limit=10000):
        taken_from_store.add(rec.handle.value)
    blacklist |= taken_from_store

    gen = gen3.generate_3char(
        min_length=args.min_length,
        max_length=args.max_length,
        blacklist=blacklist,
    )
    out: list[str] = []
    for handle in gen:
        out.append(handle.value)
        if len(out) >= args.count:
            break
    if args.output:
        path = Path(args.output)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("\n".join(out) + "\n", encoding="utf-8")
        print(f"Wrote {len(out)} handles to {path}")
    else:
        print("\n".join(out))
    return 0


def _record_to_dict(r):
    return {
        "id": r.id,
        "handle": r.handle.value,
        "platform": r.handle.platform,
        "status": r.status.value,
        "confidence": r.confidence.value,
        "checked_at": r.checked_at.isoformat(),
        "session_id": r.session_id,
        "error": r.error,
        "evidence": r.evidence,
        "notes": r.notes,
    }


if __name__ == "__main__":
    raise SystemExit(main())
