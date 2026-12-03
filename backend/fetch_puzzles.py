"""Fetch a fresh set of Sudoku puzzles from the Dosuku API.

Requests are time-limited and spaced out to avoid hammering the external
API, and the store is written atomically so an interrupted run can never
leave a half-written file behind.

Example:
    python fetch_puzzles.py --count 60 --delay 0.2 --timeout 5
    python fetch_puzzles.py --count 60 --resume  # top up after an interruption
"""

import argparse
import json
import os
import sys
import tempfile
import time
from pathlib import Path

import requests

from puzzle_utils import (
    PUZZLE_API_URL,
    PUZZLES_PATH,
    board_key,
    load_puzzles,
    puzzle_query,
    validate_board,
)

DEFAULT_COUNT = 60
DEFAULT_DELAY = 0.2
DEFAULT_TIMEOUT = 5
BATCH_SIZE = 10
MAX_BATCH_SIZE = 10  # Dosuku silently falls back to one board above this


def fetch_batch(limit, timeout):
    """Fetch up to `limit` grids from Dosuku and return their unsolved boards."""
    response = requests.get(
        PUZZLE_API_URL, params={"query": puzzle_query(limit)}, timeout=timeout
    )
    response.raise_for_status()
    grids = response.json()["newboard"]["grids"]
    return [grid["value"] for grid in grids]


def collect_puzzles(
    count,
    *,
    delay=DEFAULT_DELAY,
    timeout=DEFAULT_TIMEOUT,
    limit=BATCH_SIZE,
    fetch=fetch_batch,
    sleep=time.sleep,
    initial=None,
    on_progress=None,
):
    """Collect `count` unique, well-formed boards, retrying transient failures.

    `initial` holds puzzles already saved (for `--resume`), and `on_progress`
    is called after each batch so the CLI can checkpoint its work.
    """
    puzzles = list(initial or [])
    seen = {board_key(board) for board in puzzles}
    needed = count - len(puzzles)
    if needed <= 0:
        return puzzles[:count]
    max_attempts = needed * 3 + 10
    for attempt in range(1, max_attempts + 1):
        if len(puzzles) >= count:
            break
        try:
            batch = fetch(limit, timeout)
        except (requests.RequestException, ValueError, KeyError, TypeError) as exc:
            print(f"fetch attempt {attempt} failed: {exc}", file=sys.stderr)
            sleep(min(delay * 2 ** min(attempt, 5), 5))
            continue

        for board in batch:
            if len(puzzles) >= count:
                break
            if not validate_board(board):
                continue
            key = board_key(board)
            if key in seen:
                continue
            seen.add(key)
            puzzles.append(board)

        if on_progress is not None:
            on_progress(puzzles)
        if len(puzzles) < count and delay:
            sleep(delay)

    if len(puzzles) < count:
        raise RuntimeError(
            f"only collected {len(puzzles)} of {count} puzzles "
            f"after {max_attempts} attempts"
        )
    return puzzles


def write_puzzles(puzzles, path=PUZZLES_PATH):
    """Write the puzzle store via a temp file and an atomic replace."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temp_name = tempfile.mkstemp(
        dir=path.parent, prefix=f".{path.name}.", suffix=".tmp"
    )
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as temp_file:
            json.dump(puzzles, temp_file)
            temp_file.flush()
            os.fsync(temp_file.fileno())
        os.replace(temp_name, path)
    except BaseException:
        if os.path.exists(temp_name):
            os.unlink(temp_name)
        raise


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--count", type=int, default=DEFAULT_COUNT)
    parser.add_argument("--output", type=Path, default=PUZZLES_PATH)
    parser.add_argument(
        "--delay", type=float, default=DEFAULT_DELAY,
        help="seconds to wait between API requests",
    )
    parser.add_argument(
        "--timeout", type=float, default=DEFAULT_TIMEOUT,
        help="per-request timeout in seconds",
    )
    parser.add_argument(
        "--limit", type=int, default=BATCH_SIZE,
        help=f"puzzles per request (1-{MAX_BATCH_SIZE})",
    )
    parser.add_argument(
        "--resume", action="store_true",
        help="top up an existing store instead of starting from scratch",
    )
    args = parser.parse_args(argv)

    if args.count < 1:
        parser.error("--count must be at least 1")
    if not 1 <= args.limit <= MAX_BATCH_SIZE:
        parser.error(f"--limit must be between 1 and {MAX_BATCH_SIZE}")

    initial = load_puzzles(args.output) if args.resume and args.output.is_file() else []
    if len(initial) >= args.count:
        parser.error(
            f"{args.output} already has {len(initial)} puzzles; "
            f"--count must be greater than that"
        )

    puzzles = collect_puzzles(
        args.count,
        delay=args.delay,
        timeout=args.timeout,
        limit=args.limit,
        initial=initial,
        on_progress=lambda current: write_puzzles(current, args.output),
    )
    write_puzzles(puzzles, args.output)
    print(f"Saved {len(puzzles)} puzzles to {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
