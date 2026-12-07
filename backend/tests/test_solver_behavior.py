"""Behavioral checks for the solver behind POST /solve."""

from puzzle_utils import validate_board


def test_empty_board_solves_to_a_complete_grid(client):
    response = client.post("/solve", json={"board": [[0] * 9 for _ in range(9)]})

    assert response.status_code == 200
    solution = response.json()["solution"]
    assert validate_board(solution)
    assert all(cell != 0 for row in solution for cell in row)


def test_completed_board_is_returned_unchanged(client, api_response):
    solved = api_response["newboard"]["grids"][0]["solution"]

    response = client.post("/solve", json={"board": solved})

    assert response.status_code == 200
    assert response.json()["solution"] == solved


def test_solution_preserves_givens(client, valid_board):
    response = client.post("/solve", json={"board": valid_board})

    assert response.status_code == 200
    solution = response.json()["solution"]
    for row, given_row in enumerate(valid_board):
        for col, given in enumerate(given_row):
            if given:
                assert solution[row][col] == given
