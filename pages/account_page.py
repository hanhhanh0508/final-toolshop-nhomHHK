from pages.base_page import BasePage


class AccountPage(BasePage):
    """The signed-in user's account overview."""

    path = "/account"

    def __init__(self, page):
        super().__init__(page)
        self.title = page.get_by_test_id("page-title")
