"""Offline checks of board validation and the /getBoard response shape."""

import pytest

from puzzle_utils import validate_board


def test_validate_board_accepts_valid_grid(valid_board):
    assert validate_board(valid_board) is True


@pytest.mark.parametrize(
    "bad_board",
    [
        None,
        "not a board",
        [],
        [[0] * 9] * 8,
        [[0] * 8] * 9,
        [[0] * 9] * 8 + [[0] * 10],
        [[0] * 9] * 8 + [[10] + [0] * 8],
        [[0] * 9] * 8 + [[-1] + [0] * 8],
        [[0] * 9] * 8 + [[1.5] + [0] * 8],
        [[0] * 9] * 8 + [["1"] + [0] * 8],
        [[0] * 9] * 8 + [[True] + [0] * 8],
    ],
)
def test_validate_board_rejects_malformed_grid(bad_board):
    assert validate_board(bad_board) is False


def test_get_board_returns_correct_shape(client, stub_api_response, valid_board):
    response = client.get("/getBoard")

    assert response.status_code == 200
    board = response.json()["board"]
    assert validate_board(board)
    assert board == valid_board


def test_get_board_times_out_external_request(client, stub_api_response):
    client.get("/getBoard")

    _, kwargs = stub_api_response[0]
    assert kwargs["timeout"] == 5
