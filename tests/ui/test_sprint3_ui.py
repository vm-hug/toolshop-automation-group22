"""Sprint 3 coverage for catalogue, contact, navigation and account."""

import re
from urllib.parse import urlsplit

import pytest
from playwright.sync_api import expect

from pages.account_page import AccountPage
from pages.contact_page import ContactPage
from pages.home_page import PRODUCT_LIST, HomePage


pytestmark = pytest.mark.ui


def test_catalogue_lower_price_limit_filters_displayed_products(page):
    """Goal: verify that the maximum price updates catalogue results.
    Precondition: the initial catalogue and price slider are visible.
    Expected: lowering the limit refreshes the grid with matching prices."""
    home = HomePage(page).open()
    expect(home.product_names.first).to_be_visible()
    slider = home.price_slider_max
    expect(slider).to_be_visible()
    initial_limit = int(slider.get_attribute("aria-valuenow"))

    with page.expect_response(
        lambda response: PRODUCT_LIST.search(response.url) is not None
    ) as filtered:
        slider.press("PageDown")

    response = filtered.value
    assert response.ok, f"Filtering returned HTTP {response.status}"
    limit = int(slider.get_attribute("aria-valuenow"))
    assert limit < initial_limit
    names = [product["name"] for product in response.json()["data"]]
    assert names, f"No items returned for the price limit {limit}"
    expect(home.product_names).to_have_text(names)
    prices = home.prices()
    assert len(prices) == len(names)
    assert all(price <= limit for price in prices), prices


def test_contact_nonempty_attachment_shows_file_validation(page, tmp_path):
    """Goal: verify the contact form validates an attached file.
    Precondition: a nonempty file is attached to an otherwise empty form.
    Expected: the form rejects the attachment with its validation message."""
    attachment = tmp_path / "nonempty.txt"
    attachment.write_text("Sprint 3 attachment", encoding="utf-8")

    contact = ContactPage(page).open()
    contact.attach(attachment).submit()

    expect(contact.attachment_error).to_have_text("File should be empty.")


def test_footer_github_link_opens_repository_in_new_tab(page):
    """Goal: verify the footer opens the Toolshop source repository in a new tab.
    Precondition: the GitHub link is visible.
    Expected: the new tab targets the source repository and home stays open."""
    home = HomePage(page).open()
    expect(home.footer_github).to_be_visible()
    original_url = page.url
    destination = home.footer_github.get_attribute("href")
    assert destination, "GitHub link has no destination"
    target = urlsplit(destination)
    assert target.scheme == "https" and target.netloc == "github.com"
    assert target.path == "/testsmith-io/practice-software-testing"

    # Validate the popup navigation without relying on availability of GitHub.
    page.context.route(destination, lambda route: route.fulfill(body="Toolshop repository"))
    with page.expect_popup() as new_tab:
        home.footer_github.click()
    popup = new_tab.value
    try:
        expect(popup).to_have_url(destination)
        expect(page).to_have_url(original_url)
    finally:
        popup.close()


def test_product_details_show_selected_name_and_unit_price(page):
    """Goal: verify the detail page for a selected product.
    Precondition: Claw Hammer is present in the catalogue.
    Expected: the detail view displays its title and a positive unit price."""
    product = HomePage(page).open().open_product("Claw Hammer")
    expect(product.name).to_have_text("Claw Hammer")
    expect(product.unit_price).to_be_visible()
    assert product.price() > 0


def test_account_restored_login_can_open_profile(logged_in_page):
    """Goal: verify that saved login state gives access to the account.
    Precondition: the browser context was created from a saved login session.
    Expected: the account stays open and shows the profile link."""
    account = AccountPage(logged_in_page).open()
    expect(logged_in_page).to_have_url(re.compile(r"/account$"))
    expect(account.nav_profile).to_be_visible()
