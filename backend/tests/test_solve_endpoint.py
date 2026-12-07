"""Tests for POST /solve, including rejection of malformed board input."""

import pytest


def test_solve_returns_known_solution(client, valid_board, api_response):
    response = client.post("/solve", json={"board": valid_board})

    assert response.status_code == 200
    expected = api_response["newboard"]["grids"][0]["solution"]
    assert response.json()["solution"] == expected


@pytest.mark.parametrize(
    "bad_board",
    [
        [[0] * 9] * 8,                       # too few rows
        [[0] * 8] * 9,                       # too few columns
        [[0] * 9] * 8 + [[99] + [0] * 8],    # value out of range
        [[0] * 9] * 8 + [[-1] + [0] * 8],    # negative value
    ],
)
def test_solve_rejects_malformed_board(client, bad_board):
    response = client.post("/solve", json={"board": bad_board})

    assert response.status_code == 422
    assert response.json()["detail"] == "Invalid board."


def test_solve_rejects_contradictory_givens(client):
    board = [[0] * 9 for _ in range(9)]
    board[0][0] = 5
    board[0][1] = 5

    response = client.post("/solve", json={"board": board})

    assert response.status_code == 422
    assert response.json()["detail"] == "Invalid board."
