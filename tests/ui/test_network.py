"""Network interception and API mocking UI tests (NET-01 to NET-03)."""
import json
import re

import pytest
from playwright.sync_api import expect

from pages.home_page import HomePage

PRODUCT_LIST = re.compile(r"/products(\?.*)?$")
EMPTY_PRODUCTS_PAYLOAD = {
    "current_page": 1,
    "data": [],
    "from": None,
    "last_page": 1,
    "per_page": 9,
    "to": None,
    "total": 0,
}


@pytest.mark.ui
def test_network_abort_image_requests_keeps_product_list_visible(page):
    """Goal: Verify blocking image requests via route.abort() does not break product listing.
    Precondition: Image requests are intercepted and aborted before opening HomePage.
    Expected: Image requests are aborted while product cards still render normally."""
    aborted_urls = []

    def abort_images(route):
        aborted_urls.append(route.request.url)
        route.abort()

    page.route(re.compile(r"\.(png|jpg|jpeg|webp|avif|svg)(\?.*)?$"), abort_images)
    home = HomePage(page).open()

    expect(home.product_names.first).to_be_visible()
    assert len(aborted_urls) > 0


@pytest.mark.ui
def test_network_mock_empty_products_displays_no_results(page):
    """Goal: Verify mocking GET /products with an empty list shows no-results state.
    Precondition: /products endpoint is mocked to return HTTP 200 with empty data.
    Expected: Zero products are displayed and 'There are no products found.' is visible."""
    page.route(
        PRODUCT_LIST,
        lambda route: route.fulfill(
            status=200,
            content_type="application/json",
            body=json.dumps(EMPTY_PRODUCTS_PAYLOAD),
        ),
    )
    home = HomePage(page).open()

    expect(home.product_names).to_have_count(0)
    expect(home.no_results).to_contain_text("There are no products found.")


@pytest.mark.ui
def test_network_mock_products_http_500_keeps_search_usable(page):
    """Goal: Verify UI handles HTTP 500 from /products gracefully without freezing.
    Precondition: /products endpoint is mocked to return HTTP 500.
    Expected: Zero products are shown and the search input remains editable and interactive."""
    page.route(
        PRODUCT_LIST,
        lambda route: route.fulfill(
            status=500,
            content_type="application/json",
            body="{}",
        ),
    )
    home = HomePage(page).open()

    expect(home.product_names).to_have_count(0)
    expect(home.search_box).to_be_editable()
    home.search_box.fill("pliers")
    expect(home.search_box).to_have_value("pliers")
