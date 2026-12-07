"""UI-15. Account overview with the saved login session."""

import re

import pytest
from playwright.sync_api import expect

from pages.account_page import AccountPage


pytestmark = [pytest.mark.ui, pytest.mark.regression]


def test_account_logged_in_user_sees_own_name(logged_in_page):
    """Goal: Open the account overview using a saved login.
    Precondition: logged_in_page restores the QA Bot account registered by the fixture.
    Expected: The account URL, the My account heading and the user's name are visible."""
    account = AccountPage(logged_in_page).open()
    expect(logged_in_page).to_have_url(re.compile(r"/account/?$"))
    expect(account.title).to_have_text("My account")
    expect(account.nav_menu).to_be_visible()
    expect(account.nav_menu).to_contain_text("QA Bot")
