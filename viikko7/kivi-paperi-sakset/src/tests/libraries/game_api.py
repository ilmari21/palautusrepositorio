import json
from urllib.error import HTTPError
from urllib.request import Request, urlopen


DEFAULT_BASE_URL = "http://127.0.0.1:8000"


def get_page(path="/"):
    return _request("GET", path)


def create_game(mode):
    return _request("POST", "/api/games", {"mode": mode})


def play_move(game_id, move):
    return _request("POST", f"/api/games/{game_id}/move", {"move": move})


def delete_game(game_id):
    return _request("DELETE", f"/api/games/{game_id}")


def _request(method, path, payload=None):
    body = json.dumps(payload).encode("utf-8") if payload is not None else None
    headers = {"Content-Type": "application/json"} if body is not None else {}
    request = Request(
        f"{DEFAULT_BASE_URL}{path}",
        data=body,
        headers=headers,
        method=method,
    )

    try:
        with urlopen(request, timeout=5) as response:
            status = response.status
            response_body = response.read().decode("utf-8")
    except HTTPError as error:
        status = error.code
        response_body = error.read().decode("utf-8")

    if response_body.startswith("{"):
        response_body = json.loads(response_body)

    return status, response_body
