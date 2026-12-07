"""BDD step definitions for shopping.feature using Page Object methods."""
import pytest
from playwright.sync_api import expect
from pytest_bdd import given, parsers, scenario, then, when

from pages.cart_page import CartPage
from pages.home_page import HomePage
from pages.product_page import ProductPage


@pytest.fixture
def shopping_context() -> dict:
    return {}


@pytest.mark.bdd
@pytest.mark.ui
@scenario("shopping.feature", "Search for a tool and add multiple items to the cart")
def test_bdd_search_and_add_multiple_items_updates_cart_total():
    """Goal: Verify searching and adding multiple items calculates accurate cart total via BDD.
    Precondition: Toolshop catalog contains in-stock products for pliers and hammer.
    Expected: Cart shows the selected product, matching quantity, and accurate total price."""


@given("the shopper opens the Toolshop home page")
def open_home_page(page):
    HomePage(page).open()


@when(parsers.parse('the shopper searches for "{keyword}"'))
def search_for_keyword(page, keyword: str):
    home = HomePage(page)
    home.search(keyword)
    expect(home.search_completed).to_be_visible()


@when("the shopper selects the first product from the results")
def select_first_product(page, shopping_context: dict):
    home = HomePage(page)
    expect(home.product_names.first).to_be_visible()
    shopping_context["product_name"] = home.product_names.first.inner_text().strip()
    home.open_first_product()


@when(parsers.parse("the shopper adds {quantity:d} items to the shopping cart"))
def add_items_to_cart(page, quantity: int, shopping_context: dict):
    product = ProductPage(page)
    expect(product.unit_price).to_be_visible()
    shopping_context["unit_price"] = product.price()
    product.add_to_cart(quantity=quantity)
    expect(product.cart_quantity).to_have_text(str(quantity))


@when("the shopper navigates to the shopping cart")
def navigate_to_cart(page):
    ProductPage(page).go_to_cart()


@then(
    parsers.parse(
        "the shopping cart displays the selected product with {quantity:d} items and accurate total"
    )
)
def verify_cart_contents_and_total(page, quantity: int, shopping_context: dict):
    cart = CartPage(page)
    product_name = shopping_context["product_name"]
    expect(cart.product_title(product_name)).to_be_visible()
    expect(cart.quantities.first).to_have_value(str(quantity))
    expect(cart.total).to_be_visible()

    expected_total = round(shopping_context["unit_price"] * quantity, 2)
    actual_total = round(cart.total_value(), 2)
    assert actual_total == expected_total
