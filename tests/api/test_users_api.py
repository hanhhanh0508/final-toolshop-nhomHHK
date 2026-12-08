"""API-05 through API-08. Registration, login and current-user profile."""

import pytest

from conftest import new_email, register_user, strong_password


pytestmark = [pytest.mark.api, pytest.mark.regression]


def test_register_empty_body_returns_422_with_field_errors(api):
    """Goal: Check server-side validation of required registration fields.
    Precondition: The registration endpoint is available.
    Expected: Status 422 and at least one validation message each for email and password."""
    response = api.post("/users/register", data={})
    assert response.status == 422
    errors = response.json()
    for field in ("email", "password"):
        messages = errors[field]
        assert isinstance(messages, list) and messages, field
        assert all(isinstance(message, str) and message.strip() for message in messages), field


def test_register_valid_user_omits_password(api):
    """Goal: Check which fields registration returns to a new user.
    Precondition: Use a fresh email, a strong password and the existing registration helper.
    Expected: Status 201, an ID, the submitted email and no password field."""
    email = new_email()
    response = register_user(api, email, strong_password())
    assert response.status == 201
    body = response.json()
    assert body["id"]
    assert body["email"] == email
    fields = sorted(body)
    assert "password" not in fields, "Registration returned a password field"


def test_login_registered_user_receives_bearer_token(api, test_user):
    """Goal: Verify the session user's login response.
    Precondition: The test_user fixture has registered a fresh account.
    Expected: A nonempty bearer token identifies this user on the profile endpoint."""
    response = api.post(
        "/users/login",
        data={"email": test_user["email"], "password": test_user["password"]},
    )
    assert response.status == 200
    body = response.json()
    assert body["token_type"] == "bearer"
    token = body.get("access_token")
    assert isinstance(token, str) and token.strip()

    # Use the exact token from this login; the shared fixture obtains a separate token.
    me = api.get("/users/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status == 200
    assert me.json()["email"] == test_user["email"]


def test_users_me_with_token_returns_own_profile(api, auth_headers, test_user):
    """Goal: Read the profile of the user who owns a bearer token.
    Precondition: Use the test user's token in the headers of this request.
    Expected: Status 200 and the same email and ID as the registered test user."""
    response = api.get("/users/me", headers=auth_headers)
    assert response.status == 200
    profile = response.json()
    assert profile["email"] == test_user["email"]
    assert profile["id"] == test_user["id"]
