"""Explicit live handoff checks for shared fixtures; not a replacement for Huyen's UI/API cases."""

import re
from urllib.parse import urlsplit

import pytest
from playwright.sync_api import expect

from pages.base_page import BasePage


def test_auth_token_own_identity_keeps_anonymous_context(api, auth_headers, test_user):
    """Goal: Verify shared auth fixtures before Huyen builds API-07/08 on them.
    Precondition: One fresh account registered by the worker; token sent per request.
    Expected: Bearer request returns our identity; next anonymous request still returns 401."""
    own = api.get("/users/me", headers=auth_headers)
    assert own.status == 200, f"Authenticated profile returned {own.status}"
    assert own.json()["email"] == test_user["email"]
    assert str(own.json()["id"]) == str(test_user["id"])
    anonymous = api.get("/users/me")
    assert anonymous.status == 401, f"Anonymous profile returned {anonymous.status}"


@pytest.mark.parametrize("repeat", [1, 2], ids=["fresh-context-a", "fresh-context-b"])
def test_auth_reused_state_opens_account_in_isolated_context(logged_in_page, test_user, repeat):
    """Goal: Confirm saved auth works in more than one independently created browser context.
    Precondition: Session login completed once; each invocation receives logged_in_page.
    Expected: Account opens with our name and no localStorage value from the other test."""
    page = logged_in_page
    with page.expect_response(lambda result: urlsplit(result.url).path == "/users/me") as profile:
        page.goto(BasePage.route_prefix + "/account")
    assert profile.value.status == 200, "Restored browser session must authenticate /users/me"
    assert profile.value.json()["email"] == test_user["email"]
    expect(page).to_have_url(re.compile(r"/account$"))
    expect(BasePage(page).nav_menu).to_contain_text(
        f"{test_user['first_name']} {test_user['last_name']}"
    )
    assert page.evaluate("() => localStorage.getItem('hhk-isolation-probe')") is None
    page.evaluate("value => localStorage.setItem('hhk-isolation-probe', value)", str(repeat))
