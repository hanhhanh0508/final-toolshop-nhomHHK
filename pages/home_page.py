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
        self.footer_github = page.get_by_role("link", name=re.compile(r"^GitHub", re.IGNORECASE))
        self.search_reset = page.get_by_test_id("search-reset")
        self.search_caption = page.get_by_test_id("search-caption")
        self.search_completed = page.get_by_test_id("search_completed")
        self.no_results = page.get_by_test_id("no-results")

        self.sort_select = page.get_by_test_id("sort")
        self.sorting_completed = page.get_by_test_id("sorting_completed")
        self.filter_completed = page.get_by_test_id("filter_completed")

        self.product_names = page.get_by_test_id("product-name")
        self.product_prices = page.get_by_test_id("product-price")

        self.price_slider_min = page.get_by_role("slider", name="ngx-slider")
        self.price_slider_max = page.get_by_role("slider", name="ngx-slider-max")

        self.next_page_button = page.get_by_label("Next")
        self.prev_page_button = page.get_by_label("Previous")
        self.pagination_pages = page.locator(
            "ul.pagination li.page-item:not(:first-child):not(:last-child)"
        )
        self.active_page = page.locator("ul.pagination li.page-item.active")

    def open(self):
        with self.page.expect_response(lambda r: PRODUCT_LIST.search(r.url) is not None):
            super().open()
        return self

    def open_github_in_new_tab(self):
        """Capture the second tab while the footer link is clicked."""
        with self.page.context.expect_page() as opened:
            self.footer_github.click()
        return opened.value

    def search(self, keyword: str):
        self.search_box.fill(keyword)
        self.search_button.click()
        return self

    def sort_by(self, value: str):
        """Select sort option: name,asc | name,desc | price,asc | price,desc."""
        self.sort_select.select_option(value)
        return self

    def go_to_next_page(self):
        with self.page.expect_response(
            lambda r: PRODUCT_LIST.search(r.url) is not None and r.status == 200
        ):
            self.next_page_button.click()
        return self

    def category_checkbox(self, category: str):
        return self.page.get_by_role("checkbox", name=category, exact=True)

    def filter_by_category(self, category: str):
        with self.page.expect_response(
            lambda r: PRODUCT_LIST.search(r.url) is not None and r.status == 200
        ):
            self.category_checkbox(category).check()
        return self

    def set_max_price(self, target_max: int = 20):
        """Move max price slider down to target_max using keyboard steps and response sync."""
        self.price_slider_max.focus()
        while int(self.price_slider_max.get_attribute("aria-valuenow") or "0") > target_max:
            current = int(self.price_slider_max.get_attribute("aria-valuenow") or "0")
            key = "PageDown" if current - 20 >= target_max else "ArrowLeft"
            with self.page.expect_response(
                lambda r: PRODUCT_LIST.search(r.url) is not None and r.status == 200
            ):
                self.price_slider_max.press(key)
        return self

    def prices(self) -> list[float]:
        return [
            float(text.replace("$", "").replace(",", "").strip())
            for text in self.product_prices.all_inner_texts()
        ]

    def names(self) -> list[str]:
        return [name.strip() for name in self.product_names.all_inner_texts()]

    def product_card(self, name: str):
        return self.product_names.filter(
            has_text=re.compile(rf"^\s*{re.escape(name)}\s*$")
        )

    def open_product(self, name: str):
        from pages.product_page import ProductPage

        self.product_card(name).first.click()
        return ProductPage(self.page)

    def open_first_product(self):
        from pages.product_page import ProductPage

        self.product_names.first.click()
        return ProductPage(self.page)
