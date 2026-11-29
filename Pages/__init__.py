"""Page objects by area of the shop (Login/, Inventory/, Cart/, Checkout/) and the parts every page
shares (CommonPages/: header, side menu). One class per file, its locators at the bottom of the class."""
from .Cart.cart_page import CartPage
from .Checkout.checkout_complete_page import CheckoutCompletePage
from .Checkout.checkout_information_page import CheckoutInformationPage
from .Checkout.checkout_overview_page import CheckoutOverviewPage
from .CommonPages.header import Header
from .CommonPages.side_menu import SideMenu
from .Inventory.inventory_page import InventoryPage
from .Inventory.product_page import ProductPage
from .Login.login_page import LoginPage

__all__ = [
    "CartPage", "CheckoutCompletePage", "CheckoutInformationPage", "CheckoutOverviewPage", "Header",
    "InventoryPage", "LoginPage", "ProductPage", "SideMenu",
]
