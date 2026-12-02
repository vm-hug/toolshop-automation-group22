"""Sprint 3 coverage for catalogue, contact, navigation and account."""

import re
from urllib.parse import urlsplit

import pytest
from playwright.sync_api import expect

from pages.account_page import AccountPage
from pages.contact_page import ContactPage
from pages.home_page import PRODUCT_LIST, HomePage


pytestmark = [pytest.mark.ui, pytest.mark.regression]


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


def test_catalogue_category_hammer_shows_only_hammers(page):
    """Goal: verify that selecting a category narrows the catalogue.
    Precondition: the Hammer category is available on the home page.
    Expected: the refreshed grid contains only products in that category."""
    home = HomePage(page).open().filter_by_category("Hammer")
    expect(home.filter_completed).to_be_visible()
    names = home.product_names.all_inner_texts()
    assert names and all("hammer" in name.casefold() for name in names), names


@pytest.mark.parametrize(
    "direction, descending", [("asc", False), ("desc", True)], ids=["ascending", "descending"]
)
def test_catalogue_price_sort_orders_results(page, direction, descending):
    """Goal: verify both price sort directions.
    Precondition: the initial catalogue contains products with different prices.
    Expected: visible product prices match the selected sort order."""
    home = HomePage(page).open().sort_by(f"price,{direction}")
    expect(home.sorting_completed).to_be_visible()
    prices = home.prices()
    assert len(set(prices)) >= 2, prices
    assert prices == sorted(prices, reverse=descending), prices


def test_cart_continue_shopping_reopens_catalogue(page):
    """Goal: verify a shopper can return from the cart to the catalogue.
    Precondition: a fresh session has added one Claw Hammer to its cart.
    Expected: Continue Shopping returns to the home page and shows products."""
    product_name = "Claw Hammer"
    home = HomePage(page).open()
    home_url = page.url
    product = home.open_product(product_name).add_to_cart()
    expect(product.cart_quantity).to_have_text("1")
    cart = product.go_to_cart()
    expect(cart.product_titles).to_have_text([product_name])
    cart.continue_shopping.click()
    expect(page).to_have_url(home_url)
    expect(home.product_names.first).to_be_visible()
