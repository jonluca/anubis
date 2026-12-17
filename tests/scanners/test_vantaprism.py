"""Mocked VantaPrism responses; no network is used."""

from types import SimpleNamespace
from unittest.mock import Mock

from anubis.scanners import vantaprism


def make_scanner(domains=None):
  return SimpleNamespace(domains=domains or [], options={"--verbose": True},
                         handle_exception=Mock())


def mock_response(monkeypatch, payload):
  get = Mock(return_value=SimpleNamespace(json=lambda: payload))
  monkeypatch.setattr(vantaprism.requests, "get", get)
  return get


def test_extracts_in_scope_subdomains(monkeypatch):
  # Same shape as the live API: data.subdomains is a list of hostnames
  get = mock_response(monkeypatch, {"data": {"subdomains": [
    "sso.example.com",
    "VPN.Example.com",
    "www.example.com",
    "example.com",
    "notexample.com",
    "example.com.evil.test",
    None,
  ]}})
  scanner = make_scanner(["www.example.com"])

  vantaprism.search_vantaprism(scanner, "example.com")

  get.assert_called_once()
  assert get.call_args.kwargs["params"] == {"value": "example.com"}
  assert scanner.domains == ["www.example.com", "sso.example.com",
                             "vpn.example.com"]
  scanner.handle_exception.assert_not_called()


def test_not_found_adds_nothing(monkeypatch):
  mock_response(monkeypatch, {"data": None})
  scanner = make_scanner()

  vantaprism.search_vantaprism(scanner, "example.com")

  assert scanner.domains == []
  scanner.handle_exception.assert_not_called()


def test_error_answer_adds_nothing(monkeypatch):
  mock_response(monkeypatch, {"error": {"code": "rate_limited",
                                        "message": "Too many requests"}})
  scanner = make_scanner()

  vantaprism.search_vantaprism(scanner, "example.com")

  assert scanner.domains == []
  scanner.handle_exception.assert_not_called()


def test_request_error_is_handled(monkeypatch):
  error = vantaprism.requests.RequestException("synthetic failure")
  monkeypatch.setattr(vantaprism.requests, "get", Mock(side_effect=error))
  scanner = make_scanner()

  vantaprism.search_vantaprism(scanner, "example.com")

  assert scanner.domains == []
  scanner.handle_exception.assert_called_once_with(error,
                                                   "Error searching VantaPrism")
