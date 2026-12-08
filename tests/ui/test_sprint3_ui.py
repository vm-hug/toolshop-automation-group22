"""Sprint 3 coverage for catalogue, contact, navigation and account."""

from urllib.parse import urlsplit

import pytest
from playwright.sync_api import expect

from pages.account_page import AccountPage
from pages.contact_page import ContactPage
from pages.home_page import HomePage


pytestmark = [pytest.mark.ui, pytest.mark.regression]


MESSAGE = "Automated test message from our group, long enough to pass the validation rule."


def test_price_slider_max_20_shows_only_products_up_to_20(page):
    """Goal: verify the maximum price filter.
    Precondition: the catalogue starts with its default price range.
    Expected: four PageDown presses set the maximum to 20 and all prices are at most 20."""
    home = HomePage(page).open()
    expected_names = home.lower_max_price()
    expect(home.price_slider_max).to_have_attribute("aria-valuenow", "20")
    expect(home.product_names).to_have_text(expected_names)
    prices = home.prices()
    assert prices and all(price <= 20 for price in prices), prices


def test_contact_attachment_with_content_is_rejected(page, tmp_path):
    """Goal: verify that the contact form rejects a nonempty attachment.
    Precondition: a text file has content and all other form fields are valid.
    Expected: the only validation error is File should be empty."""
    note = tmp_path / "note.txt"
    note.write_text("not empty", encoding="utf-8")
    contact = ContactPage(page).open().fill_form(
        "QA", "Bot", "qa@example.com", "webmaster", MESSAGE
    )
    contact.attach(note).submit()
    expect(contact.errors).to_have_text(["File should be empty."])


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


def test_account_logged_in_user_sees_own_name(logged_in_page):
    """Goal: verify account identity after restoring storage_state.
    Precondition: a fresh context reuses the group's saved login.
    Expected: the account title is My account and the menu shows QA Bot."""
    account = AccountPage(logged_in_page).open()
    expect(account.title).to_have_text("My account")
    expect(account.nav_menu).to_contain_text("QA Bot")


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
    Precondition: a fresh session has added one Hammer to its cart.
    Expected: Continue Shopping returns to the home page and shows products."""
    product_name = "Hammer"
    home = HomePage(page).open()
    home_url = page.url
    product = home.open_product(product_name).add_to_cart()
    expect(product.cart_quantity).to_have_text("1")
    cart = product.go_to_cart()
    expect(cart.product_titles).to_have_text([product_name])
    cart.continue_shopping.click()
    expect(page).to_have_url(home_url)
    expect(home.product_names.first).to_be_visible()
