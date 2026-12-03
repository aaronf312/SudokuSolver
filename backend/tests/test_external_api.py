"""Opt-in checks that the external Dosuku API is reachable and well formed.

Run these explicitly with `pytest -m live`; they are excluded from the
default suite so normal test runs stay offline and don't spam the API.
"""

import pytest
import requests

from puzzle_utils import PUZZLE_API_QUERY, PUZZLE_API_URL, validate_board


@pytest.mark.live
def test_external_api_is_accessible():
    response = requests.get(
        PUZZLE_API_URL, params={"query": PUZZLE_API_QUERY}, timeout=5
    )
    assert response.status_code == 200

    data = response.json()
    grids = data["newboard"]["grids"]
    assert grids, "API returned no puzzles"

    grid = grids[0]
    assert validate_board(grid["value"])
    assert validate_board(grid["solution"])
