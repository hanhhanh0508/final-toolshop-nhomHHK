from playwright.sync_api import Page


class BasePage:
    """Shared navigation locators and page actions across Toolshop pages."""

    path = "/"
    route_prefix = ""

    def __init__(self, page: Page):
        self.page = page
        self.nav_home = page.get_by_test_id("nav-home")
        self.nav_contact = page.get_by_test_id("nav-contact")
        self.nav_sign_in = page.get_by_test_id("nav-sign-in")
        self.nav_cart = page.get_by_test_id("nav-cart")
        self.cart_quantity = page.get_by_test_id("cart-quantity")
        self.nav_menu = page.get_by_test_id("nav-menu").or_(
            page.get_by_test_id("nav-user-menu")
        )
        self.toast = page.get_by_role("alert")

    def open(self):
        self.page.goto(self.route_prefix + self.path)
        return self

    def go_to_cart(self):
        from pages.cart_page import CartPage

        self.nav_cart.click()
        return CartPage(self.page)

    def go_to_contact(self):
        from pages.contact_page import ContactPage

        self.nav_contact.click()
        return ContactPage(self.page)
