"""Tests for the puzzle refresh CLI. These never touch the external API."""

import json

import pytest
import requests

import fetch_puzzles
from puzzle_utils import board_key


def different_board(board):
    changed = [row[:] for row in board]
    changed[0][0] = 2 if changed[0][0] != 2 else 3
    return changed


def malformed_board():
    return [[0] * 9] * 8 + [[0] * 8]


def test_collect_puzzles_skips_duplicates_and_invalid_boards(valid_board):
    second = different_board(valid_board)
    batches = iter([[valid_board, valid_board, malformed_board()], [second]])
    fetch = lambda limit, timeout: next(batches)

    puzzles = fetch_puzzles.collect_puzzles(2, delay=0, fetch=fetch)

    assert [board_key(puzzle) for puzzle in puzzles] == [
        board_key(valid_board),
        board_key(second),
    ]


def test_collect_puzzles_retries_transient_failures(valid_board):
    second = different_board(valid_board)
    attempts = []

    def fetch(limit, timeout):
        attempts.append((limit, timeout))
        if len(attempts) == 1:
            raise requests.RequestException("temporary outage")
        return [valid_board, second]

    puzzles = fetch_puzzles.collect_puzzles(
        2, delay=0.01, timeout=7, fetch=fetch, sleep=lambda seconds: None
    )

    assert len(attempts) == 2
    assert attempts[0] == (10, 7)
    assert len(puzzles) == 2


def test_collect_puzzles_resumes_without_duplicates(valid_board):
    second = different_board(valid_board)
    batches = iter([[valid_board, second]])
    progress = []
    puzzles = fetch_puzzles.collect_puzzles(
        2,
        delay=0,
        fetch=lambda limit, timeout: next(batches),
        initial=[valid_board],
        on_progress=lambda current: progress.append(len(current)),
    )

    assert [board_key(puzzle) for puzzle in puzzles] == [
        board_key(valid_board),
        board_key(second),
    ]
    assert progress == [2]


def test_collect_puzzles_raises_after_bounded_attempts(valid_board):
    with pytest.raises(RuntimeError, match="only collected 1 of 3 puzzles"):
        fetch_puzzles.collect_puzzles(
            3, delay=0, fetch=lambda limit, timeout: [valid_board]
        )


def test_write_puzzles_writes_json_and_leaves_no_temp_files(tmp_path, valid_board):
    path = tmp_path / "puzzles.json"

    fetch_puzzles.write_puzzles([valid_board], path)

    assert json.loads(path.read_text(encoding="utf-8")) == [valid_board]
    assert list(tmp_path.glob("*.tmp")) == []


def test_main_honors_cli_options(tmp_path, monkeypatch, valid_board):
    monkeypatch.setattr(
        fetch_puzzles,
        "collect_puzzles",
        lambda count, **kwargs: [valid_board] * count,
    )
    output = tmp_path / "custom.json"

    assert fetch_puzzles.main(["--count", "2", "--output", str(output)]) == 0
    assert json.loads(output.read_text(encoding="utf-8")) == [valid_board] * 2


def test_main_resumes_existing_store(tmp_path, monkeypatch, valid_board):
    output = tmp_path / "puzzles.json"
    output.write_text(json.dumps([valid_board]), encoding="utf-8")
    second = different_board(valid_board)

    def fake_collect(count, **kwargs):
        assert kwargs["initial"] == [valid_board]
        return kwargs["initial"] + [second]

    monkeypatch.setattr(fetch_puzzles, "collect_puzzles", fake_collect)

    assert fetch_puzzles.main(
        ["--count", "2", "--output", str(output), "--resume"]
    ) == 0
    assert json.loads(output.read_text(encoding="utf-8")) == [valid_board, second]
