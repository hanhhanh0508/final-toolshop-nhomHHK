"""UI-11 and UI-12. Login validation on Toolshop."""

import re
from uuid import uuid4

import pytest
from playwright.sync_api import expect

from pages.login_page import LoginPage


pytestmark = pytest.mark.ui


@pytest.mark.smoke
def test_login_unknown_email_shows_invalid_credentials(page):
    """Goal: Reject an unregistered email.
    Precondition: Use a fresh random email and a nonempty password.
    Expected: The invalid-credentials message appears and the login page stays open."""
    login = LoginPage(page).open()
    login.login(f"missing-{uuid4().hex}@example.com", "WrongLogin712!")
    expect(login.error).to_be_visible()
    expect(login.error).to_have_text("Invalid email or password")
    expect(page).to_have_url(re.compile(r"/auth/login$"))


@pytest.mark.regression
def test_login_empty_form_shows_required_errors(page):
    """Goal: Validate both required login fields.
    Precondition: Start with an empty form.
    Expected: The email and password fields each show their required message."""
    login = LoginPage(page).open()
    login.submit_button.click()
    expect(login.email_error).to_be_visible()
    expect(login.email_error).to_have_text("Email is required")
    expect(login.password_error).to_be_visible()
    expect(login.password_error).to_have_text("Password is required")
    expect(page).to_have_url(re.compile(r"/auth/login$"))
