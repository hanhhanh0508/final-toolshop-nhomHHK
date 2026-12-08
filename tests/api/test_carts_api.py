"""Khoi: API-09; each case owns its cart and uses a product ID from the live catalog."""

import pytest
from playwright.sync_api import APIRequestContext

pytestmark = [pytest.mark.api, pytest.mark.regression]


def test_cart_add_quantity_two_persists_matching_product(api: APIRequestContext, new_cart: str):
    """Goal: API-09 verifies cart writes persist the selected product and quantity.
    Precondition: A new isolated cart and a seeded catalog; /carts is available.
    Expected: POST succeeds and GET returns exactly one item with quantity 2 and the same ID."""
    catalog = api.get("/products", params={"page": 1})
    assert catalog.status == 200, f"GET /products returned {catalog.status}"
    products = catalog.json()["data"]
    assert products, "The product catalog must not be empty"
    product = next(
        (item for item in products if item.get("in_stock", True) and not item.get("is_rental", False)),
        None,
    )
    assert product is not None, "First catalog page must contain an available non-rental product"

    added = api.post(f"/carts/{new_cart}", data={"product_id": product["id"], "quantity": 2})
    assert added.status == 200, f"Adding to cart returned {added.status}"
    saved = api.get(f"/carts/{new_cart}")
    assert saved.status == 200, f"GET cart returned {saved.status}"
    items = saved.json()["cart_items"]
    assert isinstance(items, list) and len(items) == 1
    assert items[0]["quantity"] == 2
    assert str(items[0]["product_id"]) == str(product["id"])
