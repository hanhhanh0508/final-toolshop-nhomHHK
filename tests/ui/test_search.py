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
    Precondition: Toolshop home page is open and data/search_keywords.json is loaded.
    Expected: Non-empty product list is displayed and every name contains must_contain."""
    home = HomePage(page).open()
    home.search(case["keyword"])

    expect(home.search_completed).to_be_visible()
    expect(home.search_caption).to_contain_text(case["keyword"])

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

    expect(home.search_completed).to_be_visible()
    expect(home.product_names).to_have_count(0)
    expect(home.no_results).to_have_text("There are no products found.")


@pytest.mark.ui
@pytest.mark.parametrize(
    "sort_value, reverse",
    [("price,asc", False), ("price,desc", True)],
    ids=["price_asc", "price_desc"],
)
def test_sort_products_by_price_orders_displayed_prices(page, sort_value, reverse):
    """Goal: Verify sorting products by price ascending and descending orders prices properly.
    Precondition: Toolshop home page displays products with unit prices.
    Expected: All displayed prices on the page follow the chosen ascending or descending order."""
    home = HomePage(page).open()
    home.sort_by(sort_value)

    expect(home.sorting_completed).to_be_visible()
    expect(home.product_prices.first).to_be_visible()

    prices = home.prices()
    assert len(prices) > 0
    assert prices == sorted(prices, reverse=reverse)


@pytest.mark.ui
def test_pagination_next_button_loads_second_page_products(page):
    """Goal: Verify clicking Next navigates to page 2 when the catalog spans multiple pages.
    Precondition: Catalog contains more than one page of products (checked dynamically).
    Expected: Active page switches to 2 and displays a non-empty product list distinct from page 1."""
    home = HomePage(page).open()

    expect(home.product_names.first).to_be_visible()
    assert home.pagination_pages.count() > 1
    expect(home.next_page_button).to_be_enabled()

    first_page_names = home.names()
    home.go_to_next_page()

    expect(home.active_page).to_have_text("2")
    expect(home.product_names.first).to_be_visible()

    second_page_names = home.names()
    assert len(second_page_names) > 0
    assert second_page_names != first_page_names
