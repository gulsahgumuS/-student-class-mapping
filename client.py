"""Simple client for the Student API. Start server.py first, then run: python client.py"""

from __future__ import annotations

import json
import sys
from urllib import error, request

BASE_URL = "http://127.0.0.1:8000"
SEMESTER = "2026-2027 Fall"


def call(method: str, path: str, data: dict | None = None) -> tuple[int, object]:
    body = json.dumps(data).encode("utf-8") if data is not None else None
    req = request.Request(BASE_URL + path, data=body, method=method)
    if body is not None:
        req.add_header("Content-Type", "application/json")
    try:
        with request.urlopen(req) as response:
            return response.status, _decode(response.read(), response.headers.get_content_type())
    except error.HTTPError as response:
        return response.code, _decode(response.read(), response.headers.get_content_type())


def _decode(raw: bytes, content_type: str) -> object:
    text = raw.decode("utf-8")
    return json.loads(text) if content_type == "application/json" and text else text


def show(title: str, result: tuple[int, object]) -> None:
    status, payload = result
    shown = payload if isinstance(payload, str) else json.dumps(payload, ensure_ascii=False)
    print(f"{title}\n  -> {status} {shown}\n")


def main() -> None:
    try:
        call("GET", "/")
    except error.URLError:
        sys.exit("Server is not running. Start it with: python server.py")

    show("POST /students", call("POST", "/students", {
        "student_number": "20221903", "name": "Gülşah Gümüş", "email": "student@example.com"}))
    show("GET /students/20221903", call("GET", "/students/20221903"))
    show("PUT /students/20221903 (new email)", call("PUT", "/students/20221903", {
        "email": "new.email@example.com"}))
    show("POST enrollment AII102 without AII101", call("POST", "/students/20221903/enrollments", {
        "course": "AII102", "semester": SEMESTER}))
    show("POST enrollment AII003", call("POST", "/students/20221903/enrollments", {
        "course": "AII003", "semester": SEMESTER}))
    show("GET /students/20221903/transcript", call("GET", "/students/20221903/transcript"))
    show("DELETE /students/20221903", call("DELETE", "/students/20221903"))
    show("GET /students/20221903 after delete", call("GET", "/students/20221903"))


if __name__ == "__main__":
    main()
