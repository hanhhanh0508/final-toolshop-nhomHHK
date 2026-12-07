"""UI tests for Contact form validation and file upload (UI-13 and UI-14)."""
import pytest
from playwright.sync_api import expect

from conftest import new_email
from pages.contact_page import ContactPage


@pytest.mark.smoke
@pytest.mark.ui
def test_contact_empty_form_displays_required_field_errors(page):
    """Goal: Verify submitting an empty Contact form displays required field errors.
    Precondition: Contact page is open with all inputs left blank.
    Expected: Both 'Subject is required' and 'Message is required' error messages appear."""
    contact = ContactPage(page).open()
    contact.submit()

    expect(contact.errors).to_contain_text(
        ["Subject is required", "Message is required"]
    )


@pytest.mark.ui
def test_contact_non_empty_attachment_displays_single_file_empty_error(page, tmp_path):
    """Goal: Verify uploading a non-empty .txt file shows only the empty-file validation error.
    Precondition: Valid contact fields are filled and a non-empty .txt file is created via tmp_path.
    Expected: Exactly one validation error ['File should be empty.'] is displayed."""
    non_empty_file = tmp_path / "feedback.txt"
    non_empty_file.write_text("Non-empty attachment content for QA testing.", encoding="utf-8")

    contact = ContactPage(page).open()
    contact.fill_form(
        first="Hanh",
        last="Le",
        email=new_email(),
        subject="customer-service",
        message="This automated contact message contains more than fifty valid characters.",
    )
    contact.attach(non_empty_file)
    contact.submit()

    expect(contact.errors).to_have_text(["File should be empty."])
    assert contact.errors.all_inner_texts() == ["File should be empty."]
