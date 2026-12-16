"""Tests de client_ip(): que nadie pueda saltearse el rate limit inventando su IP."""
import os

os.environ.setdefault("OPENAI_API_KEY", "test-key")

from starlette.requests import Request

from app import client_ip


def make_request(forwarded: str | None = None, peer: str = "10.0.0.1") -> Request:
    headers = [(b"x-forwarded-for", forwarded.encode())] if forwarded else []
    return Request({"type": "http", "headers": headers, "client": (peer, 1234)})


def test_without_proxy_ignores_header():
    # Desarrollo local (0 saltos): el header se ignora aunque venga
    assert client_ip(make_request("6.6.6.6"), trusted_hops=0) == "10.0.0.1"


def test_behind_one_proxy_uses_ip_added_by_proxy():
    assert client_ip(make_request("181.1.2.3"), trusted_hops=1) == "181.1.2.3"


def test_spoofed_header_is_ignored():
    # El cliente manda una IP inventada; Render agrega la real AL FINAL
    request = make_request("6.6.6.6, 181.1.2.3")
    assert client_ip(request, trusted_hops=1) == "181.1.2.3"


def test_two_proxies_count_from_the_right():
    # cliente inventa -> CDN agrega la real -> Render agrega la del CDN
    request = make_request("6.6.6.6, 181.1.2.3, 104.16.0.1")
    assert client_ip(request, trusted_hops=2) == "181.1.2.3"


def test_missing_header_falls_back_to_connection():
    assert client_ip(make_request(None), trusted_hops=1) == "10.0.0.1"
