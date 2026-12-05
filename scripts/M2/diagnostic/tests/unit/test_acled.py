"""Mocked-HTTP tests for the ACLED client (no network)."""
from unittest.mock import MagicMock

import pytest

from src.news_intelligence.discovery.acled import (
    AcledAuthError, AcledClient, AcledRequestError,
)


def _resp(status=200, json_body=None, text=""):
    r = MagicMock(); r.status_code = status; r.text = text or str(json_body)
    r.json.return_value = json_body
    return r


def _client(post_resp, get_resps):
    c = AcledClient(email="a@b.c", password="pw")
    c.session = MagicMock()
    c.session.post.return_value = post_resp
    c.session.get.side_effect = get_resps
    return c


TOKEN = {"access_token": "T", "refresh_token": "R", "expires_in": 86400}


def test_token_request_sends_scope_authenticated():
    c = _client(_resp(200, TOKEN), [_resp(200, {"status": 200, "data": []})])
    c.read_events(event_date="2024-01-01|2024-12-31")
    data = c.session.post.call_args.kwargs["data"]
    assert data["scope"] == "authenticated"
    assert data["grant_type"] == "password" and data["client_id"] == "acled"


def test_read_paginates_and_accepts_status_200_shape():
    pages = [_resp(200, {"status": 200, "data": [{"event_id_cnty": "TUN1"}]}),
             _resp(200, {"status": 200, "data": []})]
    c = _client(_resp(200, TOKEN), pages)
    assert c.read_events() == [{"event_id_cnty": "TUN1"}]


def test_403_gives_actionable_error():
    c = _client(_resp(200, TOKEN), [_resp(403, {"message": "Access denied"})])
    with pytest.raises(AcledRequestError, match="scope=authenticated"):
        c.read_events()


def test_bad_credentials_raise_auth_error():
    c = _client(_resp(401, {"error": "invalid_grant"}), [])
    with pytest.raises(AcledAuthError):
        c.read_events()


def test_expired_token_uses_refresh_grant():
    c = _client(_resp(200, TOKEN), [_resp(200, {"status": 200, "data": []})])
    c._token = None
    c._get_valid_token()
    c._token.expires_at_epoch = 0  # force expiry
    c.session.post.return_value = _resp(200, {"access_token": "T2", "expires_in": 86400})
    assert c._get_valid_token().access_token == "T2"
    assert c.session.post.call_args.kwargs["data"]["grant_type"] == "refresh_token"
