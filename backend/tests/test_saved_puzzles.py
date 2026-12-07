"""Checks that the backend actually ships a usable local puzzle store.

These tests avoid the external API: they verify the committed store exists,
is well formed and unique, and that every puzzle can be solved by /solve.
"""

import json

from fastapi.testclient import TestClient

import api
from puzzle_utils import PUZZLES_PATH, validate_board

EXPECTED_COUNT = 60


def load_stored_puzzles():
    if not PUZZLES_PATH.is_file():
        return []
    with PUZZLES_PATH.open(encoding="utf-8") as puzzle_file:
        return json.load(puzzle_file)


def test_puzzle_file_exists():
    assert PUZZLES_PATH.is_file(), f"missing puzzle store: {PUZZLES_PATH}"


def test_puzzle_file_contains_enough_puzzles():
    assert len(load_stored_puzzles()) >= EXPECTED_COUNT


def test_every_stored_puzzle_is_well_formed():
    puzzles = load_stored_puzzles()
    assert puzzles
    assert all(validate_board(puzzle) for puzzle in puzzles)


def test_stored_puzzles_are_unique():
    puzzles = load_stored_puzzles()
    assert puzzles
    keys = [tuple(tuple(row) for row in puzzle) for puzzle in puzzles]
    assert len(set(keys)) == len(keys)


def test_every_stored_puzzle_is_solvable():
    puzzles = load_stored_puzzles()
    assert puzzles
    client = TestClient(api.app)
    for puzzle in puzzles:
        response = client.post("/solve", json={"board": puzzle})
        assert response.status_code == 200, f"unsolvable puzzle: {puzzle}"
        assert validate_board(response.json()["solution"])
