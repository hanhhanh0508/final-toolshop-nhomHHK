"""Internal offline checks, run explicitly; not counted as Toolshop assignment cases."""

from types import SimpleNamespace
from unittest.mock import Mock
from urllib.parse import urlsplit

import pytest

from conftest import _restore_session_storage, new_cart, register_user


def response(status, body):
    return SimpleNamespace(status=status, json=lambda: body)


@pytest.mark.parametrize("nested", [False, True], ids=["flat-errors", "nested-errors"])
def test_registration_legacy_address_retries_only_schema(nested):
    """Goal: Support both validation-envelope shapes when BUGGY rejects nested address.
    Precondition: A fake API returns address validation followed by successful creation.
    Expected: Exactly two calls with unchanged identity and flattened address on retry."""
    errors = {"address": ["The address must be a string."]}
    created = response(201, {"id": "own-user"})
    api = Mock()
    api.post.side_effect = [response(422, {"errors": errors} if nested else errors), created]
    assert register_user(api, "own@example.test", "NotARealCredential123!") is created
    first, retry = [call.kwargs["data"] for call in api.post.call_args_list]
    assert isinstance(first["address"], dict)
    assert isinstance(retry["address"], str)
    assert retry["email"] == first["email"]
    assert retry["password"] == first["password"]
    assert retry["postcode"] == first["address"]["postal_code"]


@pytest.mark.parametrize("status, body", [(201, {"id": "own-user"}), (422, {"email": ["Invalid"]}), (500, {})])
def test_registration_unrelated_response_does_not_retry(status, body):
    """Goal: Do not hide successful responses or unrelated server/validation failures.
    Precondition: A fake API responds without an address schema error.
    Expected: The original response is returned after exactly one POST."""
    api = Mock()
    api.post.return_value = response(status, body)
    result = register_user(api, "own@example.test", "NotARealCredential123!")
    assert result is api.post.return_value
    api.post.assert_called_once()


def test_cart_two_fixture_calls_create_independent_ids():
    """Goal: Each function-scoped invocation owns a different cart.
    Precondition: Fake API allocates two unique cart IDs.
    Expected: Both fixtures yield their own IDs and delete only those IDs."""
    api = Mock()
    api.post.side_effect = [response(201, {"id": "cart-a"}), response(201, {"id": "cart-b"})]
    api.delete.return_value = response(204, {})
    first, second = new_cart.__wrapped__(api), new_cart.__wrapped__(api)
    assert next(first) == "cart-a"
    assert next(second) == "cart-b"
    first.close()
    second.close()
    assert [call.args[0] for call in api.delete.call_args_list] == ["/carts/cart-a", "/carts/cart-b"]


def test_cart_test_failure_still_cleans_owned_cart():
    """Goal: Cleanup works even when a test assertion fails.
    Precondition: A fixture has yielded a successfully created cart.
    Expected: The assertion propagates and only this cart is deleted."""
    api = Mock()
    api.post.return_value = response(201, {"id": "own-cart"})
    api.delete.return_value = response(204, {})
    fixture = new_cart.__wrapped__(api)
    next(fixture)
    with pytest.raises(AssertionError, match="simulated failure"):
        fixture.throw(AssertionError("simulated failure"))
    api.delete.assert_called_once_with("/carts/own-cart")


def test_cart_missing_endpoint_reports_environment_error():
    """Goal: Missing BUGGY carts stays visible rather than being skipped or counted as a bug.
    Precondition: A fake API returns 404 for cart creation.
    Expected: Setup fails with an environment classification; no DELETE is attempted."""
    api = Mock()
    api.post.return_value = response(404, {})
    with pytest.raises(pytest.fail.Exception, match="environment difference"):
        next(new_cart.__wrapped__(api))
    api.delete.assert_not_called()


def test_cart_cleanup_failure_warns_without_masking_test_failure():
    """Goal: A cleanup HTTP failure must not replace the original test failure.
    Precondition: The owned cart's DELETE returns HTTP 500.
    Expected: A warning is emitted and the original assertion still propagates."""
    api = Mock()
    api.post.return_value = response(201, {"id": "own-cart"})
    api.delete.return_value = response(500, {})
    fixture = new_cart.__wrapped__(api)
    next(fixture)
    with pytest.warns(UserWarning, match="HTTP 500"):
        with pytest.raises(AssertionError, match="original failure"):
            fixture.throw(AssertionError("original failure"))


@pytest.mark.parametrize("same_origin", [True, False], ids=["own-origin", "other-origin"])
def test_session_restore_origin_guard_runs_before_application(browser, base_url, same_origin):
    """Goal: Restore sessionStorage before app code without leaking it to other origins.
    Precondition: All navigation is mocked; the snapshot includes quotes and backslashes.
    Expected: Only the matching origin sees the exact value at its first script execution."""
    parsed = urlsplit(base_url)
    origin = f"{parsed.scheme}://{parsed.netloc}"
    snapshot = {"origin": origin if same_origin else "null", "session_storage": {"probe": "quote'\\value\n"}}
    context = browser.new_context()
    try:
        _restore_session_storage(context, snapshot)
        context.route("**/*", lambda route: route.fulfill(
            content_type="text/html",
            body="<script>window.initialValue = sessionStorage.getItem('probe');</script>",
        ))
        page = context.new_page()
        page.goto(base_url)
        expected = snapshot["session_storage"]["probe"] if same_origin else None
        assert page.evaluate("() => window.initialValue") == expected
    finally:
        context.close()
