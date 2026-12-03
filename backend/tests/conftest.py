"""Shared fixtures for the backend test suite."""

import pytest

VALID_BOARD = [
    [5, 3, 0, 0, 7, 0, 0, 0, 0],
    [6, 0, 0, 1, 9, 5, 0, 0, 0],
    [0, 9, 8, 0, 0, 0, 0, 6, 0],
    [8, 0, 0, 0, 6, 0, 0, 0, 3],
    [4, 0, 0, 8, 0, 3, 0, 0, 1],
    [7, 0, 0, 0, 2, 0, 0, 0, 6],
    [0, 6, 0, 0, 0, 0, 2, 8, 0],
    [0, 0, 0, 4, 1, 9, 0, 0, 5],
    [0, 0, 0, 0, 8, 0, 0, 7, 9],
]

SOLVED_BOARD = [
    [5, 3, 4, 6, 7, 8, 9, 1, 2],
    [6, 7, 2, 1, 9, 5, 3, 4, 8],
    [1, 9, 8, 3, 4, 2, 5, 6, 7],
    [8, 5, 9, 7, 6, 1, 4, 2, 3],
    [4, 2, 6, 8, 5, 3, 7, 9, 1],
    [7, 1, 3, 9, 2, 4, 8, 5, 6],
    [9, 6, 1, 5, 3, 7, 2, 8, 4],
    [2, 8, 7, 4, 1, 9, 6, 3, 5],
    [3, 4, 5, 2, 8, 6, 1, 7, 9],
]


@pytest.fixture
def valid_board():
    return [row[:] for row in VALID_BOARD]


@pytest.fixture
def api_response(valid_board):
    """A canned Dosuku response in the shape returned by the external API."""
    return {
        "newboard": {
            "grids": [{"value": valid_board, "solution": SOLVED_BOARD}]
        }
    }


@pytest.fixture
def client():
    from fastapi.testclient import TestClient

    import api

    return TestClient(api.app)


@pytest.fixture
def stub_api_response(api_response, monkeypatch):
    """Stub out requests.get so offline tests never touch the external API.

    Returns the list of (args, kwargs) the endpoint was called with.
    """
    import api

    calls = []

    class StubResponse:
        def raise_for_status(self):
            pass

        def json(self):
            return api_response

    def fake_get(*args, **kwargs):
        calls.append((args, kwargs))
        return StubResponse()

    monkeypatch.setattr(api.requests, "get", fake_get)
    return calls
