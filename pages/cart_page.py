import re

from pages.base_page import BasePage


def money(text: str) -> float:
    return float(text.replace("$", "").replace(",", "").strip())


class CartPage(BasePage):
    """Page Object for the Toolshop checkout/cart table."""

    path = "/checkout"

    def __init__(self, page):
        super().__init__(page)
        self.product_titles = page.get_by_test_id("product-title")
        self.quantities = page.get_by_test_id("product-quantity")
        self.line_prices = page.get_by_test_id("line-price")
        self.total = page.get_by_test_id("cart-total")
        self.continue_shopping = page.get_by_role("button", name="Continue Shopping")

    def line_totals(self) -> list[float]:
        return [money(text) for text in self.line_prices.all_inner_texts()]

    def product_title(self, name: str):
        return self.product_titles.filter(
            has_text=re.compile(rf"^\s*{re.escape(name)}\s*$")
        )

    def remove_product(self, name: str):
        row = self.product_title(name).first.locator("xpath=ancestor::tr")
        row.locator("a.btn-danger").click()
        return self

    def line_price_for(self, name: str):
        """Locate a named row's subtotal without relying on cart row order."""
        row = self.product_title(name).locator("xpath=ancestor::tr")
        return row.get_by_test_id("line-price")

    def quantity_for(self, name: str):
        row = self.product_title(name).locator("xpath=ancestor::tr")
        return row.get_by_test_id("product-quantity")

    def total_value(self) -> float:
        return money(self.total.inner_text())
