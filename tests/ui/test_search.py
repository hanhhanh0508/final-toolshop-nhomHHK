"""UI tests for search, sorting, and pagination (UI-01 to UI-04)."""
import json
from pathlib import Path

import pytest
from playwright.sync_api import expect

from pages.home_page import HomePage

KEYWORDS = json.loads(
    (Path(__file__).parents[2] / "data" / "search_keywords.json").read_text(encoding="utf-8")
)


@pytest.mark.smoke
@pytest.mark.ui
@pytest.mark.parametrize("case", KEYWORDS, ids=[item["keyword"] for item in KEYWORDS])
def test_search_valid_keyword_displays_matching_products(page, case):
    """Goal: Verify searching with valid keywords from JSON returns matching products.
    Precondition: Toolshop home page is open and search_keywords.json is loaded.
    Expected: Non-empty product list is displayed and every name contains the keyword."""
    home = HomePage(page).open()
    home.search(case["keyword"])

    expect(home.search_completed).to_be_visible()
    names = home.names()
    assert len(names) > 0
    assert all(case["must_contain"] in name.lower() for name in names)


@pytest.mark.ui
def test_search_nonexistent_keyword_displays_no_results_message(page):
    """Goal: Verify searching for a non-existent keyword shows an empty result state.
    Precondition: Toolshop home page is open.
    Expected: Zero product cards are shown and 'There are no products found.' appears."""
    home = HomePage(page).open()
    home.search("nonexistent_tool_xyz_999")

    expect(home.no_results).to_have_text("There are no products found.")
    expect(home.product_names).to_have_count(0)


@pytest.mark.ui
@pytest.mark.parametrize("sort_value, reverse", [("price,asc", False), ("price,desc", True)])
def test_sort_products_by_price_orders_displayed_prices(page, sort_value, reverse):
    """Goal: Verify sorting products by price ascending and descending orders prices properly.
    Precondition: Toolshop home page displays products with unit prices.
    Expected: Displayed prices follow ascending or descending order accordingly."""
    home = HomePage(page).open()
    home.sort_by(sort_value)

    expect(home.sorting_completed).to_be_visible()
    prices = home.prices()
    assert len(prices) > 0
    assert prices == sorted(prices, reverse=reverse)


@pytest.mark.ui
def test_pagination_next_button_navigates_to_page_two(page):
    """Goal: Verify clicking Next navigates to page 2 when multiple pages exist.
    Precondition: Catalog contains multiple pages of products.
    Expected: Clicking Next opens page 2 with products."""
    home = HomePage(page).open()
    assert home.product_names.count() == 9
    home.go_to_next_page()
    expect(home.active_page).to_have_text("2")
