"""UI tests for category filter and price range slider (UI-05 and UI-06)."""
import pytest
from playwright.sync_api import expect

from pages.home_page import HomePage


@pytest.mark.ui
def test_filter_hammer_category_displays_only_hammer_products(page):
    """Goal: Verify filtering by Hammer category shows only hammer products.
    Precondition: Toolshop home page is open.
    Expected: Every displayed product name contains 'hammer' (case-insensitive)."""
    home = HomePage(page).open()
    home.filter_by_category("Hammer")

    expect(home.filter_completed).to_be_visible()
    names = home.names()
    assert len(names) > 0
    assert all("hammer" in name.lower() for name in names)


@pytest.mark.ui
def test_filter_price_slider_max_twenty_displays_products_within_limit(page):
    """Goal: Verify lowering max price slider to 20 filters out products over 20.
    Precondition: Toolshop home page is open with default price range.
    Expected: All displayed product prices are less than or equal to 20."""
    home = HomePage(page).open()
    home.set_max_price(20)

    prices = home.prices()
    assert len(prices) > 0
    assert all(price <= 20 for price in prices)
