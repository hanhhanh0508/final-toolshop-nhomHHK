"""UI tests for category filter and price range slider (UI-05 and UI-06)."""
import re

import pytest
from playwright.sync_api import expect

from pages.home_page import HomePage

PRICE_AT_MOST_TWENTY = re.compile(r"^\$(?:(?:[0-9]|1[0-9])\.\d{2}|20\.00)$")


@pytest.mark.ui
def test_filter_hammer_category_displays_only_hammer_products(page):
    """Goal: Verify filtering by Hammer category shows only hammer products.
    Precondition: Toolshop home page is open with category checkboxes rendered.
    Expected: Hammer checkbox is checked and every displayed product name contains 'hammer'."""
    home = HomePage(page).open()
    home.filter_by_category("Hammer")

    expect(home.category_checkbox("Hammer")).to_be_checked()
    expect(home.filter_completed).to_be_visible()
    expect(home.product_names.first).to_be_visible()

    names = home.names()
    assert len(names) > 0
    assert all("hammer" in name.lower() for name in names)


@pytest.mark.ui
def test_filter_price_slider_max_twenty_displays_products_within_limit(page):
    """Goal: Verify lowering max price slider to 20 filters out products priced above 20.
    Precondition: Toolshop home page is open with default price slider range.
    Expected: Max slider reaches 20 and all displayed product prices are less than or equal to 20."""
    home = HomePage(page).open()
    home.set_max_price(20)

    expect(home.price_slider_max).to_have_attribute("aria-valuenow", "20")
    expect(home.product_prices.first).to_be_visible()
    expect(
        home.product_prices.filter(has_not_text=PRICE_AT_MOST_TWENTY)
    ).to_have_count(0)

    prices = home.prices()
    assert len(prices) > 0
    assert all(price <= 20 for price in prices)
