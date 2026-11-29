"""TestData: the test data of each area (Inputs/<area>.json) and data made up at run time (Faker).

    TestData.read("cart")["add"]           # the add cases of Inputs/cart.json
    TestData.random_checkout_information() # a new customer for the checkout form

No account data is written in a file: logins come from .env (CredentialsManager) or are made up here.
"""
import json
import uuid
from pathlib import Path

from faker import Faker

from utilities.Exceptions.framework_exceptions import TestDataError

INPUTS = Path(__file__).resolve().parents[2] / "Inputs"


class TestData:
    __test__ = False  # not a test class, although its name starts with "Test"
    _faker = Faker("en_US")  # Swag Labs is a US shop: US names and ZIP codes

    ############################################################################
    # File methods
    # Scope: Inputs/ > one JSON file per area
    ############################################################################
    @staticmethod
    def read(area: str) -> dict:
        """The data of one area: Inputs/<area>.json, e.g. read("cart").

        :raises TestDataError: naming the file and the areas that exist
        """
        path = INPUTS / f"{area}.json"
        if not path.exists():
            areas = sorted(p.stem for p in INPUTS.glob("*.json"))
            raise TestDataError(f"No test data file {path.name} in Inputs/; the areas are: {areas}")
        return json.loads(path.read_text(encoding="utf-8"))

    ############################################################################
    # Random data methods (Faker)
    # Scope: Login and checkout tests > data made up at run time
    ############################################################################
    @staticmethod
    def random_checkout_information() -> dict:
        """A made-up customer for the checkout form: first_name, last_name, postal_code."""
        return {
            "first_name": TestData._faker.first_name(),
            "last_name": TestData._faker.last_name(),
            "postal_code": TestData._faker.postcode(),
        }

    @staticmethod
    def random_unregistered_login() -> dict:
        """A username no Swag Labs account has and a password: e.g. {"username": "jsmith_4f2a", ...}."""
        return {"username": f"{TestData._faker.user_name()}_{uuid.uuid4().hex[:4]}",
                "password": TestData.random_password()}

    @staticmethod
    def random_password() -> str:
        """A strong made-up password (14 characters: upper case, digits, special characters)."""
        return TestData._faker.password(length=14, special_chars=True, digits=True, upper_case=True)
