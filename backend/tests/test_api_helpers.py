"""Focused checks for the solving helpers in api.py."""

import api


def test_find_peers_uses_the_supplied_unit_list():
    unitlist = [["A1", "A2"], ["B1", "B2"]]
    values = {cell: "123456789" for cell in ("A1", "A2", "B1", "B2")}

    peers = api.findPeers(unitlist, values)

    assert peers["A1"] == {"A2"}
    assert peers["B2"] == {"B1"}
    assert "B1" not in peers["A1"]


def test_solve_does_not_print_debug_output(client, valid_board, capsys):
    response = client.post("/solve", json={"board": valid_board})

    assert response.status_code == 200
    assert capsys.readouterr().out == ""
