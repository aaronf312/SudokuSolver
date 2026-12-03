"""Shared constants and validation helpers for Sudoku puzzles.

The backend and its tests use this module so the external API URL, the
local puzzle store location, and the definition of a well-formed board
never drift apart.
"""

import os
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent

PUZZLE_API_URL = "https://sudoku-api.vercel.app/api/dosuku"
PUZZLE_API_QUERY = "{newboard(limit:1){grids{value,solution}}}"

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
