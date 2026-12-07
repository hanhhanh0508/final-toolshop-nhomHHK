"""Khoi: API-01 to API-04, using the shared anonymous APIRequestContext."""

import json
from pathlib import Path

import pytest
from playwright.sync_api import APIRequestContext

pytestmark = [pytest.mark.api, pytest.mark.regression]

KEYWORDS = json.loads(
    (Path(__file__).parents[2] / "data" / "search_keywords.json").read_text(encoding="utf-8")
)


@pytest.mark.smoke
def test_status_get_returns_toolshop(api: APIRequestContext):
    """Goal: API-01 verifies the service is available.
    Precondition: API_URL points to the selected Toolshop environment.
    Expected: GET /status returns 200 and app_name Toolshop."""
    response = api.get("/status")
    assert response.status == 200, f"GET /status returned {response.status}"
    assert response.json()["app_name"] == "Toolshop"


def test_products_first_page_returns_pagination_and_product_shape(api: APIRequestContext):
    """Goal: API-02 validates the product list JSON contract.
    Precondition: The environment has a seeded product catalog.
    Expected: Pagination fields have valid types and each product has id, name and price."""
    response = api.get("/products", params={"page": 1})
    assert response.status == 200, f"GET /products returned {response.status}"
    body = response.json()
    assert isinstance(body, dict)
    for field in ("current_page", "per_page", "total", "last_page"):
        assert type(body[field]) is int, f"{field} must be an integer"
    assert body["current_page"] == 1
    assert body["per_page"] > 0
    assert body["last_page"] >= 1
    assert isinstance(body["data"], list)
    assert 0 < len(body["data"]) <= body["per_page"]
    assert body["total"] >= len(body["data"])
    for product in body["data"]:
        assert isinstance(product, dict)
        assert type(product["id"]) in (str, int) and str(product["id"])
        assert isinstance(product["name"], str) and product["name"].strip()
        assert type(product["price"]) in (int, float) and product["price"] > 0


@pytest.mark.parametrize("case", KEYWORDS, ids=[case["keyword"] for case in KEYWORDS])
def test_search_json_keyword_returns_only_matching_products(api: APIRequestContext, case: dict):
    """Goal: API-03 verifies search with the shared JSON keywords.
    Precondition: The catalog contains products for pliers, hammer, saw and wrench.
    Expected: HTTP 200, nonempty results, and every name contains must_contain."""
    response = api.get("/products/search", params={"q": case["keyword"]})
    assert response.status == 200, f"Product search returned {response.status}"
    products = response.json()["data"]
    assert isinstance(products, list) and products, f"No products for {case['keyword']}"
    names = [product["name"] for product in products]
    assert all(case["must_contain"].lower() in name.lower() for name in names), names


@pytest.mark.parametrize(
    "path, expected_status",
    [("/users/me", 401), ("/products/does-not-exist", 404)],
    ids=["anonymous-profile-401", "missing-product-404"],
)
def test_resource_unauthenticated_or_missing_returns_expected_4xx(
    api: APIRequestContext, path: str, expected_status: int,
):
    """Goal: API-04 verifies access control and missing-resource status codes.
    Precondition: The shared api context has no Authorization header.
    Expected: /users/me returns 401 and /products/does-not-exist returns 404."""
    response = api.get(path)
    assert response.status == expected_status, f"GET {path} returned {response.status}"
