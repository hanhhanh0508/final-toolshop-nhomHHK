"""UI-16 and UI-17. Navigation labels and the external GitHub link."""

from urllib.parse import urlsplit

import pytest
from playwright.sync_api import expect

from pages.home_page import HomePage


pytestmark = [pytest.mark.ui, pytest.mark.regression]


def test_navigation_header_and_search_show_correct_labels(page):
    """Goal: Check the wording of the contact link and the search button.
    Precondition: The home page is open.
    Expected: Both controls are visible, with the exact labels Contact and Search."""
    home = HomePage(page).open()
    expect(home.nav_contact).to_be_visible()
    expect(home.nav_contact).to_have_text("Contact")
    expect(home.search_button).to_be_visible()
    expect(home.search_button).to_have_text("Search")


def test_footer_github_link_opens_project_in_new_tab(page):
    """Goal: Follow the source link while keeping the shop open.
    Precondition: The product grid is visible on the original tab.
    Expected: A second tab opens the Toolshop GitHub repo and the first tab keeps its URL and grid."""
    home = HomePage(page).open()
    expect(home.product_names.first).to_be_visible()
    original_url = page.url
    github_tab = home.open_github_in_new_tab()
    try:
        github_tab.wait_for_url(
            lambda url: urlsplit(url).hostname == "github.com"
            and urlsplit(url).path.rstrip("/") == "/testsmith-io/practice-software-testing",
            wait_until="commit",
        )
        expect(page).to_have_url(original_url)
        expect(home.product_names.first).to_be_visible()
    finally:
        github_tab.close()
