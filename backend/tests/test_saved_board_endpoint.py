"""Tests for /getSavedBoard, the frontend's source of new puzzles."""

import pytest

import api
from puzzle_utils import validate_board


def test_get_saved_board_returns_a_stored_puzzle(client, monkeypatch, valid_board):
    second = [row[:] for row in valid_board]
    second[0][0] = 1 if second[0][0] != 1 else 2
    monkeypatch.setattr(api, "load_puzzles", lambda: [valid_board, second])

    def forbidden_external_call(*args, **kwargs):
        raise AssertionError("/getSavedBoard must not call the external API")

    monkeypatch.setattr(api.requests, "get", forbidden_external_call)

    response = client.get("/getSavedBoard")

    assert response.status_code == 200
    board = response.json()["board"]
    assert validate_board(board)
    assert board in (valid_board, second)


@pytest.mark.parametrize(
    "error", [OSError("store missing"), ValueError("malformed json")]
)
def test_get_saved_board_returns_503_when_store_is_broken(
    client, monkeypatch, error
):
    def fail_to_load():
        raise error

    monkeypatch.setattr(api, "load_puzzles", fail_to_load)

    response = client.get("/getSavedBoard")

    assert response.status_code == 503


def test_get_saved_board_returns_503_when_store_is_empty(client, monkeypatch):
    monkeypatch.setattr(api, "load_puzzles", lambda: [])

    response = client.get("/getSavedBoard")

    assert response.status_code == 503
