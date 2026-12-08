"""Khoi: independent product/cart scenarios UI-07 through UI-10."""

from decimal import Decimal

import pytest
from playwright.sync_api import expect

from pages.home_page import HomePage

pytestmark = [pytest.mark.ui, pytest.mark.regression]


@pytest.fixture
def buyable_products(api):
    """Select current, non-rental stock rather than hard-coding a product ID."""
    response = api.get("/products", params={"page": 1})
    assert response.status == 200, "Catalog precondition: GET /products must succeed"
    products = [
        item for item in response.json()["data"]
        if item.get("in_stock", item.get("stock", 0) >= 3)
        and ("stock" not in item or item["stock"] >= 3)
        and not item.get("is_rental")
    ]
    assert len(products) >= 2, "Catalog precondition: need two buyable products on page 1"
    return products


@pytest.fixture
def product(page, buyable_products):
    result = HomePage(page).open().open_product(buyable_products[0]["name"])
    expect(result.quantity).to_be_enabled()
    expect(result.unit_price).to_be_visible()
    return result


@pytest.mark.smoke
def test_product_add_three_updates_cart_badge(product):
    """Goal: UI-07 verifies quantity is reflected in the cart badge.
    Precondition: A fresh browser context and an in-stock, non-rental product.
    Expected: Adding quantity 3 displays badge 3."""
    product.add_to_cart(3)
    expect(product.cart_quantity).to_have_text("3")


def test_product_add_displays_success_toast(product):
    """Goal: UI-08 verifies the successful add-to-cart notification.
    Precondition: A fresh browser context and a buyable product.
    Expected: The exact success message is displayed."""
    product.add_to_cart()
    expect(product.toast).to_have_text("Product added to shopping cart.")


def test_cart_multiple_quantity_has_correct_line_and_total(product, page, buyable_products):
    """Goal: UI-09 verifies line arithmetic and the sum of cart lines.
    Precondition: A fresh cart with two distinct buyable products, quantities 3 and 2.
    Expected: Line total equals unit price times quantity; cart total equals sum."""
    first_name = product.name.inner_text().strip()
    first_price = Decimal(str(product.price()))
    product.add_to_cart(3)
    expect(product.cart_quantity).to_have_text("3")
    second = HomePage(page).open().open_product(buyable_products[1]["name"])
    expect(second.quantity).to_be_enabled()
    expect(second.unit_price).to_be_visible()
    second_name = second.name.inner_text().strip()
    second_price = Decimal(str(second.price()))
    second.add_to_cart(2)
    expect(second.cart_quantity).to_have_text("5")
    cart = second.go_to_cart()
    expect(cart.product_titles).to_have_count(2)
    expect(cart.line_prices).to_have_count(2)
    expect(cart.total).to_be_visible()
    expected_lines = [(first_name, first_price * 3, 3), (second_name, second_price * 2, 2)]
    for name, subtotal, quantity in expected_lines:
        expect(cart.quantity_for(name)).to_have_value(str(quantity))
        expect(cart.line_price_for(name)).to_have_text(f"${subtotal:.2f}")
    expected_total = sum(subtotal for _, subtotal, _ in expected_lines)
    expect(cart.total).to_have_text(f"${expected_total:.2f}")


def test_cart_continue_shopping_returns_product_list(product, page):
    """Goal: UI-10 verifies navigation back to the catalog.
    Precondition: One product added; badge 1 is awaited before opening the cart.
    Expected: Continue Shopping displays the product list again."""
    name = product.name.inner_text().strip()
    product.add_to_cart()
    expect(product.cart_quantity).to_have_text("1")
    cart = product.go_to_cart()
    expect(cart.product_title(name)).to_be_visible()
    cart.continue_shopping.click()
    expect(HomePage(page).product_names.first).to_be_visible()
