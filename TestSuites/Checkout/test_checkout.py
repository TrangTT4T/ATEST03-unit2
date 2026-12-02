"""Checkout (risk R02, Critical): information form, overview totals, order complete, PDF receipt.

The cases come from Inputs/checkout.json, the messages from Inputs/messages.json; the customer is
made up by Faker for every test. Requirement: @checkout (REQ-03).
"""
import re
from datetime import datetime

import pytest
from playwright.sync_api import expect

from TestSuites.test_setup import LoggedInTest
from utilities.DocumentUtil.pdf_receipt import PdfReceipt
from utilities.TestDataUtil.test_data import TestData

pytestmark = [pytest.mark.critical, pytest.mark.checkout]
CHECKOUT = TestData.read_input_file("checkout")


class TestCheckout(LoggedInTest):
    def start_checkout(self, product_names: list[str]):
        """Put ``product_names`` in the cart, open it and click Checkout."""
        self.add_products(product_names)
        self.shop.header.open_cart()
        self.shop.cart.click_checkout()

    @pytest.mark.smoke
    def test_customer_completes_an_order(self, checkout_information):
        """Cart -> information -> overview -> Finish: the order is confirmed and the cart is empty."""
        # Test data
        customer = checkout_information  # made up by Faker

        # Execution steps
        step_number = 1
        with self.step(step_number, "Put Sauce Labs Backpack in the cart and check out"):
            self.start_checkout(["Sauce Labs Backpack"])
        step_number += 1
        with self.step(step_number, f"Fill in {customer['first_name']} {customer['last_name']} and continue"):
            self.shop.checkout_information.fill_customer_information_and_continue(
                customer["first_name"], customer["last_name"], customer["postal_code"])
        step_number += 1
        with self.step(step_number, "Click Finish"):
            self.shop.checkout_overview.click_finish()
        step_number += 1
        with self.step(step_number, "Verify the order is confirmed and the cart is empty"):
            self.messages.expect_message(self.shop.checkout_complete.confirmation_message, "checkout.order_complete")
            expect(self.shop.header.cart_badge).to_be_hidden()

    @pytest.mark.regression
    @pytest.mark.parametrize("case", CHECKOUT["totals"], ids=[case["id"] for case in CHECKOUT["totals"]])
    def test_checkout_overview_shows_the_items_and_totals(self, checkout_information, case):
        """The overview lists the products, the item total, the 8% tax and the total (Inputs/checkout.json)."""
        # Test data
        customer = checkout_information

        # Execution steps
        step_number = 1
        with self.step(step_number, f"Put {len(case['products'])} products in the cart and check out"):
            self.start_checkout(case["products"])
        step_number += 1
        with self.step(step_number, "Fill in the customer and continue to the overview"):
            self.shop.checkout_information.fill_customer_information_and_continue(
                customer["first_name"], customer["last_name"], customer["postal_code"])
        step_number += 1
        with self.step(step_number, "Verify the overview lists exactly these products"):
            assert sorted(self.shop.checkout_overview.get_product_names()) == sorted(case["products"])
        step_number += 1
        totals = f"item total {case['item_total']}, tax {case['tax']}, total {case['total']}"
        with self.step(step_number, f"Verify {totals}"):
            expect(self.shop.checkout_overview.item_total).to_have_text(f"Item total: {case['item_total']}")
            expect(self.shop.checkout_overview.tax).to_have_text(f"Tax: {case['tax']}")
            expect(self.shop.checkout_overview.total).to_have_text(f"Total: {case['total']}")

    @pytest.mark.regression
    @pytest.mark.negative
    @pytest.mark.parametrize("case", CHECKOUT["missing_information"],
                             ids=[case["id"] for case in CHECKOUT["missing_information"]])
    def test_checkout_information_is_required(self, checkout_information, case):
        """Each empty field of the information form stops the checkout with its error (Inputs/checkout.json)."""
        # Test data
        customer = {**checkout_information, case["missing"]: ""}

        # Execution steps
        step_number = 1
        with self.step(step_number, "Put Sauce Labs Onesie in the cart and check out"):
            self.start_checkout(["Sauce Labs Onesie"])
        step_number += 1
        with self.step(step_number, f"Fill in the form without {case['missing']} and click Continue"):
            self.shop.checkout_information.fill_customer_information(
                customer["first_name"], customer["last_name"], customer["postal_code"])
        step_number += 1
        with self.step(step_number, f"Verify the error {case['error']!r} and that the overview is not opened"):
            self.messages.expect_message(self.shop.checkout_information.error_message, case["error"])
            expect(self.shop.header.page_title).to_have_text("Checkout: Your Information")

    @pytest.mark.regression
    @pytest.mark.parametrize("case", CHECKOUT["totals"], ids=[case["id"] for case in CHECKOUT["totals"]])
    def test_order_pdf_matches_the_order(self, checkout_information, tmp_path, case):
        """The "Generate PDF order" receipt holds the same customer, products, prices and totals as the order.

        Every field is checked with SoftAssert: a receipt with several wrong fields reports them all.
        """
        # Test data
        customer = checkout_information  # made up by Faker
        receipt_data = CHECKOUT["pdf_receipt"]
        expected_items = {name: self.products[name]["price"] for name in case["products"]}
        expected_name = f"{customer['first_name']} {customer['last_name']}"
        today = datetime.now()

        # Execution steps
        step_number = 1
        with self.step(step_number, f"Order {len(case['products'])} products as {customer['first_name']}"):
            self.start_checkout(case["products"])
            self.shop.checkout_information.fill_customer_information_and_continue(
                customer["first_name"], customer["last_name"], customer["postal_code"])
            self.shop.checkout_overview.click_finish()
        step_number += 1
        with self.step(step_number, "Click Generate PDF order and save the download"):
            pdf_path = self.shop.checkout_complete.download_pdf_order(tmp_path)
            receipt = PdfReceipt(pdf_path)
        step_number += 1
        with self.step(step_number, f"Verify every field of {pdf_path.name} (all failures reported together)"):
            self.soft.check_that(re.match(receipt_data["file_name_pattern"], pdf_path.name) is not None,
                            f"file name {pdf_path.name!r} does not match {receipt_data['file_name_pattern']!r}")
            self.soft.check_equal(receipt.page_count, receipt_data["pages"], "page count")
            self.soft.check_that(receipt.contains(receipt_data["title"]), f"title {receipt_data['title']!r} not in the PDF")
            self.soft.check_that(receipt.order_date.startswith(f"{today:%B} {today.day}, {today.year}"),
                            f"order date {receipt.order_date!r} is not today")
            self.soft.check_that(receipt.ships_to(expected_name),
                            f"ships to {receipt.customer_name!r}, expected {expected_name!r}")
            self.soft.check_equal(receipt.postal_code, customer["postal_code"], "postal code")
            self.soft.check_equal(receipt.item_count, len(expected_items), "number of product lines")
            self.soft.check_equal(receipt.item_prices(case["products"]), expected_items, "products and prices")
            self.soft.check_equal(receipt.totals, {"item_total": case["item_total"], "tax": case["tax"],
                                             "total": case["total"]}, "totals")
            self.soft.check_that(receipt.contains(self.messages.get_message("checkout.order_complete")),
                            "the thank-you text is not in the PDF")
            self.soft.assert_all()
