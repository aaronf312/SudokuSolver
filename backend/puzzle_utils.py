"""Shared constants and validation helpers for Sudoku puzzles.

The backend and its tests use this module so the external API URL, the
local puzzle store location, and the definition of a well-formed board
never drift apart.
"""

import json
import os
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent

PUZZLE_API_URL = "https://sudoku-api.vercel.app/api/dosuku"


def puzzle_query(limit=1):
    """Build the Dosuku GraphQL-style query for `limit` new boards."""
    return "{{newboard(limit:{}){{grids{{value,solution}}}}}}".format(limit)


PUZZLE_API_QUERY = puzzle_query(1)

PUZZLES_PATH = Path(
    os.environ.get("SUDOKU_PUZZLES_PATH", BACKEND_DIR / "puzzles.json")
)


def validate_board(board):
    """Return True when board is a 9x9 grid of integers in the range 0..9."""
    if not isinstance(board, list) or len(board) != 9:
        return False
    for row in board:
        if not isinstance(row, list) or len(row) != 9:
            return False
        for value in row:
            if isinstance(value, bool) or not isinstance(value, int):
                return False
            if not 0 <= value <= 9:
                return False
    return True


def board_key(board):
    """Return a hashable representation of a board, for deduplication."""
    return tuple(tuple(row) for row in board)


def load_puzzles(path=None):
    """Load the local puzzle store, rejecting missing or malformed data."""
    store_path = Path(path) if path is not None else PUZZLES_PATH
    with store_path.open(encoding="utf-8") as puzzle_file:
        puzzles = json.load(puzzle_file)
    if not isinstance(puzzles, list) or not all(validate_board(p) for p in puzzles):
        raise ValueError(f"invalid puzzle store: {store_path}")
    return puzzles
