import re

from pages.base_page import BasePage

PRODUCT_LIST = re.compile(r"/products(\?.*)?$")


class HomePage(BasePage):
    """Page Object for the Toolshop catalog home page."""

    path = "/"

    def __init__(self, page):
        super().__init__(page)
        self.search_box = page.get_by_test_id("search-query")
        self.search_button = page.get_by_test_id("search-submit")
        self.search_caption = page.get_by_test_id("search-caption")
        self.search_completed = page.get_by_test_id("search_completed")
        self.no_results = page.get_by_test_id("no-results")

        self.sort_select = page.get_by_test_id("sort")
        self.sorting_completed = page.get_by_test_id("sorting_completed")
        self.filter_completed = page.get_by_test_id("filter_completed")

        self.product_names = page.get_by_test_id("product-name")
        self.product_prices = page.get_by_test_id("product-price")

        # Draft CSS locator for slider and pagination
        self.price_slider_max = page.locator(".ngx-slider-pointer-max")
        self.next_page_button = page.locator("a[aria-label='Next'], button[aria-label='Next']")
        self.pagination_pages = page.locator("ul.pagination li.page-item")
        self.active_page = page.locator("ul.pagination li.page-item.active")

    def open(self):
        with self.page.expect_response(lambda r: PRODUCT_LIST.search(r.url) is not None):
            super().open()
        return self

    def search(self, keyword: str):
        self.search_box.fill(keyword)
        self.search_button.click()
        return self

    def sort_by(self, value: str):
        self.sort_select.select_option(value)
        return self

    def go_to_next_page(self):
        self.next_page_button.click()
        return self

    def category_checkbox(self, category: str):
        return self.page.get_by_role("checkbox", name=category, exact=True)

    def filter_by_category(self, category: str):
        self.category_checkbox(category).check()
        return self

    def set_max_price(self, target_max: int = 20):
        self.price_slider_max.focus()
        for _ in range(4):
            self.price_slider_max.press("PageDown")
        return self

    def prices(self) -> list[float]:
        return [
            float(text.replace("$", "").replace(",", "").strip())
            for text in self.product_prices.all_inner_texts()
        ]

    def names(self) -> list[str]:
        return [name.strip() for name in self.product_names.all_inner_texts()]

    def open_first_product(self):
        from pages.product_page import ProductPage

        self.product_names.first.click()
        return ProductPage(self.page)
