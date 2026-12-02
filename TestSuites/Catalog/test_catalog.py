"""Product list and product pages (risks R03 and R05, High; sorting R07, Medium).

Requirements: @browse_catalog (REQ-06), @product_details (REQ-04).
The products come from Inputs/products.json, the sort options from Inputs/catalog.json (SortOption).
"""
import pytest
from playwright.sync_api import expect

from TestSuites.test_setup import LoggedInTest
from utilities.converters.money_converter import MoneyConverter
from utilities.enum.sort_option import SortOption
from utilities.TestDataUtil.test_data import TestData

pytestmark = [pytest.mark.regression]
PRODUCTS = TestData.read_input_file("products")["products"]
CATALOG = TestData.read_input_file("catalog")


class TestCatalog(LoggedInTest):
    @pytest.mark.high
    @pytest.mark.browse_catalog
    @pytest.mark.parametrize("name", sorted(PRODUCTS))
    def test_products_page_shows_the_name_description_and_price(self, name):
        """Every product of Inputs/products.json has a card with its name, description and price."""
        # Test data
        product = self.products[name]

        # Execution steps
        step_number = 1
        with self.step(step_number, f"Find the card of {name}"):
            card = self.shop.inventory.product_card(name)
        step_number += 1
        with self.step(step_number, f"Verify the card shows the description and the price {product['price']}"):
            expect(card).to_contain_text(product["description"])
            expect(card).to_contain_text(product["price"])
            expect(self.shop.inventory.cart_button(name)).to_have_text("Add to cart")

    @pytest.mark.medium
    @pytest.mark.browse_catalog
    @pytest.mark.parametrize("case", CATALOG["sorting"], ids=[case["id"] for case in CATALOG["sorting"]])
    def test_sort_products(self, case):
        """Each sort option orders the list by name or price (Inputs/catalog.json)."""
        # Test data
        option = SortOption(case["option"])
        if option.sorts_by_price:
            prices = (MoneyConverter.to_float(product["price"]) for product in self.products.values())
            expected = sorted(prices, reverse=option.descending)
        else:
            expected = sorted(self.products, reverse=option.descending)

        # Execution steps
        step_number = 1
        with self.step(step_number, f"Sort by {option.value!r}"):
            self.shop.inventory.sort_products(option)
        step_number += 1
        with self.step(step_number, f"Verify the products are in the order of {option.value!r}"):
            if option.sorts_by_price:  # two products share a price, so the prices are compared, not the names
                assert self.shop.inventory.get_product_prices() == expected
            else:
                assert self.shop.inventory.get_product_names() == expected

    @pytest.mark.high
    @pytest.mark.product_details
    @pytest.mark.parametrize("name", sorted(PRODUCTS))
    def test_product_page_shows_the_same_name_description_and_price(self, name):
        """The product page shows the same name, description and price as Inputs/products.json."""
        # Test data
        product = self.products[name]

        # Execution steps
        step_number = 1
        with self.step(step_number, f"Open the product page of {name} from the products page"):
            self.shop.inventory.open_product_page(name)
        step_number += 1
        with self.step(step_number, f"Verify the name, the description and the price {product['price']}"):
            expect(self.shop.product.product_name).to_have_text(name)
            expect(self.shop.product.product_description).to_have_text(product["description"])
            expect(self.shop.product.product_price).to_have_text(product["price"])
