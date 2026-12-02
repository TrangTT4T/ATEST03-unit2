# Unit 2 – Playwright End-to-End Automation (Swag Labs)

pytest + Playwright (pytest-playwright) · Application under test: https://www.saucedemo.com (Swag Labs) · Code: `ATEST03-unit2/`

Unit 2 is plain Playwright: pytest tests that drive page objects, with no Gherkin layer (BDD is Unit 1's subject; BDD on top of Playwright is the mock project in Unit 5). The tests are built on Day 5, then gain tracing, saved login and parallel runs (Day 6), are applied to the prioritised workflows in the lab (Day 7), and are made reliable with failure analysis and flaky-test control (Day 8). Everything runs with the `pytest` command.

Why Swag Labs: the first version of this unit tested the Shopify store of Unit 1 (sauce-demo.myshopify.com). Its Cloudflare protection and rate limit (HTTP 429, "Just a moment...") stopped the browser tests on some networks, and a bot check must never be bypassed. Swag Labs is a demo shop made for test automation: no bot protection, no rate limit, `data-test` attributes on its elements, demo accounts listed on its login page.

| Day | Content | LO | Delivery | Minutes | Format |
| --- | --- | --- | --- | --- | --- |
| Day 5 | Playwright architecture, browser contexts, locators, fixtures, assertions, isolation | LO3 | Concept/Lecture | 120 | Virtual |
| Day 6 | Tracing, authentication state, parallel execution, reporting patterns | LO3 | Concept/Lecture | 120 | Virtual |
| Day 7 | Playwright implementation lab: prioritised end-to-end workflows with fixtures and tracing | LO3 | Assignment/Lab | 150 | Hybrid |
| Day 8 | Topic revision | LO3 | Guides/Review | 60 | Virtual |
| Day 8 | Reliability and maintainability: failure analysis, flaky-test control, tracing diagnostics, stability | LO3 | Concept/Lecture | 120 | Virtual |

Contents: Day 5 – Architecture · Day 6 – Tracing, auth, parallel · Day 7 – Lab · Day 8 – Revision + reliability

```text
ATEST03-unit2/
├── conftest.py                  # root: --account, run_config, base_url, browser_factory; loads the fixture modules
├── pytest.ini                   # tracing, reports, markers (--strict-markers); testpaths = TestSuites
├── requirements.txt
├── .env.example                 # the demo account variables; copy to .env (git ignores it)
├── config/CONFIG.json           # run settings: base URL, viewport, locale, timeouts
├── Inputs/                      # test data, one JSON file per area: TestData.read_input_file("<area>")
│   ├── products.json  login.json  catalog.json  cart.json  checkout.json
│   └── messages.json            #   every error/confirmation text of the shop, by key (ErrorMsgValidator)
├── Pages/                       # Page Objects by area, one class per file, XPath locators at the bottom
│   ├── Login/  Inventory/  Cart/  Checkout/
│   └── CommonPages/             #   header.py (title, cart badge), side_menu.py (logout, reset)
├── playwright_wrapper/          # the framework core
│   ├── base_page.py             #   BasePage: find/click/type/select/download/screenshot, waits, @retry on page loads
│   ├── element_finder.py        #   ElementFinder: locator string -> Playwright selector
│   ├── run_config.py            #   RunConfig: the settings of config/CONFIG.json
│   └── browser_factory.py       #   BrowserFactory: extra contexts (another account, a phone) with the env's settings
├── utilities/
│   ├── pytest_fixture/          #   data_fixtures.py, login_fixtures.py, page_fixtures.py
│   ├── Reporting/               #   report_hooks.py (Allure categories, environment, evidence), steps.py
│   ├── Assertions/              #   SoftAssert: several checks, one failure listing them all
│   ├── Validations/             #   ErrorMsgValidator: messages by key from Inputs/messages.json
│   ├── LoginStrategy/           #   LoginStrategy: form login, saved login state, cookie reuse
│   ├── Setting/                 #   CredentialsManager: the demo accounts from .env
│   ├── TestDataUtil/            #   TestData: Inputs/*.json + Faker data
│   ├── Decorators/  enum/  converters/   # @retry, Account/SortOption, MoneyConverter
│   ├── DocumentUtil/            #   PdfReceipt: the order PDF read into fields (pypdf)
│   └── Visual/                  #   VisualComparison: two screenshots, pixel by pixel (Pillow)
├── TestSuites/
│   ├── test_setup.py            # BaseTest / LoggedInTest: self.shop, self.step, self.products, self.soft, self.messages
│   ├── Login/  Catalog/  Cart/  Checkout/  Visual/  Mobile/      # one folder per area, test classes inside
├── AutoClassification/          # auto_classify.py + rules.json: sort the failures of a run, CSV + summary (Day 8)
├── tools/flaky_report.py        # run the suite N times: stable / failing / flaky tests (Day 8)
└── allure/categories.json       # Allure failure categories
```

### Requirements and risks

| Requirement | Marker | Risk | Level |
| --- | --- | --- | --- |
| REQ-01 Add products to the cart | `add_to_cart` | R01 Wrong cart contents | Critical |
| REQ-02 Remove products from the cart | `update_cart` | R01 Wrong cart contents | Critical |
| REQ-03 Check out: information, overview totals, order complete | `checkout` | R02 Wrong total or lost order | Critical |
| REQ-04 Correct product information | `product_details` | R03 Product page differs from the list | High |
| REQ-05 Log in and out securely | `secure_login` | R04 Wrong user gets in, or a valid user cannot | High |
| REQ-06 Browse and sort the product list | `browse_catalog` | R05 Wrong name or price in the list (High); R07 Wrong sort order (Medium) | High / Medium |

---

## Day 5 – Playwright Architecture: Browser Contexts, Locators, Fixtures, Assertions & Isolation

Unit 2 · LO3 · Concept/Lecture · 120 min · Virtual

Unit 2 keeps the working method of Unit 1 (requirements, risks, data files, page objects) and changes the tool: plain pytest tests drive Playwright page objects, markers replace Gherkin tags, and pytest fixtures replace behave hooks.

### 1. What is inherited from Unit 1, what is new

| Unit 1 (behave + Selenium) | Unit 2 (pytest + Playwright) | Status |
| --- | --- | --- |
| `*.feature` scenarios | One pytest test per scenario in `TestSuites/<Area>/test_<area>.py`; Examples tables become `@pytest.mark.parametrize` over a data file | Rewritten as plain tests |
| Requirement tags `@add_to_cart` … | Markers `@pytest.mark.add_to_cart` …, declared in `pytest.ini` | Inherited |
| `Inputs/*.json` | One JSON file per area, read with `TestData.read_input_file("<area>")` | Inherited |
| Tags `@critical`, `@smoke`, `@negative` | Same names as pytest markers: `pytest -m smoke`; the area is the file: `pytest TestSuites/Cart/test_cart.py` | Inherited |
| Page Objects, plain XPath locators at the bottom, `ElementFinder.by_locator` | Same layout; Playwright `Locator` instead of `WebElement` | Ported |
| `environment.py` hooks | `conftest.py` fixtures | Replaced |
| `WebDriverWait` explicit waits | Auto-waiting actions + retrying `expect()` | Replaced |
| Fresh browser per scenario | Fresh **browser context** per test (much cheaper) | Improved |
| Screenshot on failure | Screenshot + video + **trace** on failure | Extended (Day 6) |
| — | Saved login state, parallel runs | New (Day 6) |

### 1b. Framework architecture

The repository is laid out like a company test framework: tests, pages, the framework core, shared utilities and test data each have their own folder, and a test only talks to the layer right under it.

| Layer | Folder | What it holds | A test uses it as |
| --- | --- | --- | --- |
| Tests | `TestSuites/<Area>/` | test classes on `BaseTest` / `LoggedInTest` (`TestSuites/test_setup.py`) | — |
| Page objects | `Pages/<Area>/`, `Pages/CommonPages/` | one class per page or shared part (header, side menu); locators at the bottom | `self.shop.cart`, `self.shop.header` … |
| Framework core | `playwright_wrapper/` | `BasePage`, `ElementFinder`, `RunConfig`, `BrowserFactory` | through the pages and fixtures |
| Utilities | `utilities/` | fixtures (`pytest_fixture/`), reporting, `SoftAssert`, `ErrorMsgValidator`, `LoginStrategy`, `CredentialsManager`, `TestData`, `@retry`, exceptions, enums | `self.soft`, `self.messages`, `TestData.read_input_file(...)` |
| Data and settings | `Inputs/`, `config/`, `.env` | test data, messages, run settings, accounts | `self.products`, `--account` |
| Tools | `AutoClassification/`, `tools/` | failure classification, flaky report | after a run |

`BaseTest` binds, through an autouse fixture, what every test needs before its first step; `LoggedInTest` also logs the shop in with the saved cookie:

```python
class BaseTest:
    @pytest.fixture(autouse=True)
    def _bind_test_tools(self, shop, step, products):
        self.shop = shop                       # every page object of this test's page
        self.step = step                       # numbered steps
        self.products = products               # Inputs/products.json
        self.soft = SoftAssert()               # several checks, one failure listing them all
        self.messages = ErrorMsgValidator()    # the shop's messages by key


class LoggedInTest(BaseTest):
    @pytest.fixture(autouse=True)
    def _log_in(self, logged_in_shop):        # LoginStrategy: the saved cookie, no login form
        self.shop = logged_in_shop
```

| Utility | Example | Why |
| --- | --- | --- |
| `RunConfig` + `config/CONFIG.json` | `pytest` (`--base-url` overrides the address) | base URL, viewport, locale and the three timeouts of the one site under test; a missing value is reported by name |
| `CredentialsManager` | `.env` → `swag_accounts[Account.VISUAL]` | the only place that reads accounts; a missing variable skips the test with the names to set |
| `ErrorMsgValidator` + `Inputs/messages.json` | `self.messages.expect_message(self.shop.login.error_message, "login.locked_out")` | a reworded message changes one file, not every test |
| `SoftAssert` | `self.soft.check_equal(receipt.postal_code, "12345", "postal code")` … `self.soft.assert_all()` | the PDF receipt test reports every wrong field at once |
| `@retry` | `@retry(times=2, on=(PlaywrightTimeoutError,))` on `BasePage.open_page` | a page load that timed out once is tried again (logged); assertions are never retried |
| `Account`, `SortOption` (enums) | `SortOption("Price (low to high)").sorts_by_price` | no magic strings; the sort test derives the expected order from the option |
| Set-up errors | built-in `FileNotFoundError`, `LookupError`, `KeyError`, `RuntimeError` with clear messages | a set-up problem names its cause and is never counted as a product defect |

### 2. Playwright architecture

```text
pytest session
└── playwright  (driver process, one per worker)
    └── browser  (Chromium / Firefox / WebKit, one per worker, session scope)
        └── context  (one per test: own cookies, localStorage → own login, own cart)
            └── page  (one tab per test)
```

A context costs milliseconds, so every test starts logged out with an empty cart without restarting the browser. Swag Labs keeps the login in a cookie (`session-username`) and the cart in localStorage (`cart-contents`): both belong to the context, so no test sees another test's cart.

#### Contexts beyond isolation: a phone

A context can also emulate a device. `phone_shop` (`conftest.py`) opens Swag Labs as an iPhone 13 from Playwright's device list — 390×844 screen, touch, mobile user agent, pixel density 3 — in Chromium, logged in with the saved cookie. `TestSuites/Mobile/test_mobile.py` checks that the products page fits the phone (one full-width card per row, no sideways scroll) and that a customer can order on it. Other browsers: `pytest --browser firefox --browser webkit` runs the suite in each (install them first with `playwright install firefox webkit`).

### 3. Locators

Swag Labs marks its elements with `data-test` attributes, made for test automation. They do not change when the layout or the text changes, so they come first:

| Priority | Locator (plain XPath) | Example in `Pages/` |
| --- | --- | --- |
| 1 | `data-test` attribute | `//*[@data-test='checkout']`, `//*[@data-test='shopping-cart-badge']`, `//*[@data-test='error']` |
| 2 | Id | `//*[@id='react-burger-menu-btn']` (the menu button has no `data-test`) |
| 3 | Scoped to a parent by its text | `//*[@data-test='inventory-item'][.//*[@data-test='inventory-item-name' and normalize-space()='{}']]//button` — the button of one product card |
| 4 | Button text inside a scope | `…//button[normalize-space()='Remove']` |
| Never | Position | `(//button)[3]`, `//div[2]/a` |

`testid=checkout` is a short form of `//*[@data-test='checkout']` (the prefix `testid` in `ElementFinder.by_locator`); the pages keep the full XPath, the short form is there for quick checks and new pages.

#### Locators and the custom BasePage methods (the same layout as Unit 1)

Locators are plain XPath strings that describe the element, grouped under a comment that names the area of the page; a template uses `{}` and `.format()`:

```python
    # --- Locators -------------------------------------------------------------
    # Cart items. .format(product_name): the line whose name is exactly product_name
    _item_names = "//*[@data-test='cart-list']//*[@data-test='inventory-item-name']"
    _item_line = "//*[@data-test='cart-list']//*[@data-test='inventory-item'][.//*[normalize-space()='{}']]"
    _remove_button = _item_line + "//button[normalize-space()='Remove']"
    # Cart buttons
    _continue_shopping_button = "//*[@data-test='continue-shopping']"
    _checkout_button = "//*[@data-test='checkout']"
```

`ElementFinder.to_playwright_selector()` (`playwright_wrapper/element_finder.py`, the same prefixes as Unit 1) turns a locator into a Playwright selector:

| Locator | Playwright selector |
| --- | --- |
| `//*[@data-test='checkout']` (no prefix: what the pages write) | `xpath=//*[@data-test='checkout']` |
| `id=checkout` or `id:checkout` | `id=checkout` |
| `name=user-name` | `xpath=//*[@name='user-name']` |
| `link=About` / `partial link=Abo` | `xpath=//a[normalize-space()='…']` / `xpath=//a[contains(normalize-space(),'…')]` |
| `css=#checkout`, `tag_name=h3`, `class_name=error`, `xpath=//h3` | `css=#checkout`, `css=h3`, `css=.error`, `xpath=//h3` |
| `testid=checkout` | `xpath=//*[@data-test='checkout']` |
| `foo=bar` | `ValueError: Element locator with prefix 'foo' is not supported: 'foo=bar'` |

Pages never call `self.page`: they call the `BasePage` methods, which log the action (shown in the report of a failed test, passwords as `***`):

| Group | Methods |
| --- | --- |
| Navigation | `open_page(path)`, `wait_until_url_contains(fragment)`, `wait_until_url_ends_with(suffix)` |
| Locators | `find_element(locator)` (first match), `find_elements(locator)` (all matches), `get_texts(locator)` — Playwright locators are lazy: they wait when an action or `expect()` uses them |
| Actions | `click_element`, `type_text(locator, text, secret=False)`, `select_option(locator, label)` |
| State | `is_element_visible(locator, timeout=0)` — waits for the state up to `timeout` seconds, never a fixed sleep |
| Header (`Pages/CommonPages/header.py`, `self.shop.header`) | `page_title`, `cart_badge`, `get_cart_badge_count()`, `open_cart()` |
| Side menu (`Pages/CommonPages/side_menu.py`, `self.shop.menu`) | `logout()`, `reset_app_state()` |

Swag Labs is a single-page app: a click changes the address without loading a new page. So the pages wait for the address (`wait_until_url_contains("/cart.html")`), not for a page load. Every wait and action runs inside `_report_timeout()`: a Playwright timeout logs an ERROR line and says what the test was doing and on which page ("Clicking '//*[@data-test='checkout']' timed out on https://www.saucedemo.com/cart.html"), followed by Playwright's call log.

No method returns the page for chaining: call a method, then use the page, on two lines. Only methods the pages or tests use are kept.

### 4. Fixtures (`conftest.py` + `utilities/pytest_fixture/`)

The root `conftest.py` holds the `--account` option and the settings fixtures, and loads one fixture module per concern through `pytest_plugins`:

| Fixture | Module | Scope | Replaces in Unit 1 | Does |
| --- | --- | --- | --- | --- |
| `browser`, `context`, `page` | pytest-playwright | session / test / test | `before_scenario` + `after_scenario` | Provided by pytest-playwright |
| `run_config`, `base_url`, `browser_context_args` | `conftest.py` | session | `behave.ini` userdata | config/CONFIG.json: base URL, viewport, locale, timeouts |
| `browser_factory` | `conftest.py` | test | `_make_driver()` | Extra contexts (another account, a phone), closed after the test |
| `products`, `checkout_information` | `data_fixtures.py` | session / test | `before_all` loading JSON | `Inputs/products.json`; a Faker customer |
| `credentials`, `swag_accounts`, `shopper`, `accounts` | `data_fixtures.py` | session / test | — | Accounts from `.env` (`CredentialsManager`), the `--account` user, the logins of `Inputs/login.json` |
| `login_strategy`, `saved_login_state` | `login_fixtures.py` | session / test | — | Login form once per session, saved cookie (Day 6) |
| `shop`, `logged_in_shop`, `phone_shop`, `open_shop_as` | `page_fixtures.py` | test | `Helper.create_page_object()` | Page objects of this test's page, logged in, on a phone, or for another account |
| `step` | `utilities/Reporting/report_hooks.py` | test | — | Numbered steps (section 5) |

Tests do not ask for most of these themselves: `BaseTest` / `LoggedInTest` (section 1b) bind them to `self`.

### 4b. Test data (`Inputs/`) and random data (Faker)

Tests hold no values of their own: they read one JSON file per area through `TestData.read_input_file("<area>")`, and a parametrized test runs once per case. A new case is a new line in the file, not new code.

| File | Holds | Used by |
| --- | --- | --- |
| `products.json` | 6 products: `id` (the product page is `/inventory-item.html?id=<id>`), `price`, `description` | `products` fixture: list, product page, cart, sorting |
| `login.json` | `rejected`: account name → message key (unknown user, wrong password, locked-out user, missing username, missing password) | `test_login.py` |
| `catalog.json` | `sorting`: the 4 options; `SortOption` knows whether each sorts by name or price, ascending or descending | `test_catalog.py` |
| `cart.json` | `add` (lists of products), `remove` (products + the one to remove) | `test_cart.py` |
| `checkout.json` | `totals` (products → item total, 8% tax, total), `missing_information` (empty field → message key), `pdf_receipt` (file name pattern, pages, title) | `test_checkout.py` |
| `messages.json` | every error and confirmation text of the shop, by key (`login.locked_out`, `checkout.first_name_required` …) | `ErrorMsgValidator` |

```python
CART = TestData.read_input_file("cart")

class TestAddToCart(LoggedInTest):
    @pytest.mark.parametrize("case", CART["add"], ids=[case["id"] for case in CART["add"]])
    def test_add_products_to_the_cart(self, case):
        ...
```

Account data is never written in a file that goes to GitHub. The Swag Labs demo accounts (listed on its login page) live in `.env`, which git ignores; `.env.example` has only the names of the variables. Everything else is made up by Faker for every test: an unknown username, a wrong password, the checkout customer.

What pages and tests share lives in `playwright_wrapper/` and `utilities/` (section 1b): `ElementFinder.to_playwright_selector()` (an unknown prefix raises `ValueError`), `TestData.read_input_file(area)` (a missing file raises `FileNotFoundError` listing the areas), `MoneyConverter.to_float("$1,120.00")` → 1120.0, and the Faker data `TestData.random_customer()`, `random_unregistered_login()`, `random_password()`.

### 5. Assertions

`expect()` retries until the condition holds or the timeout (5 s) ends, so no explicit waits are written:

```python
class TestAddToCart(LoggedInTest):                 # TestSuites/test_setup.py: logged in with the saved cookie
    @pytest.mark.smoke
    @pytest.mark.add_to_cart                       # requirement REQ-01 (the file adds @critical)
    def test_add_one_product_to_the_cart(self):
        """A customer adds one product: the badge shows 1, the button turns into Remove, the cart lists it."""
        # Test data
        backpack = "Sauce Labs Backpack"
        price = self.products[backpack]["price"]

        # Execution steps
        step_number = 1
        with self.step(step_number, f"Add {backpack} from the products page"):
            self.shop.inventory.add_product_to_cart(backpack)
        step_number += 1
        with self.step(step_number, "Verify the cart badge shows 1 and the button says Remove"):
            expect(self.shop.header.cart_badge).to_have_text("1")
            expect(self.shop.inventory.cart_button(backpack)).to_have_text("Remove")
        step_number += 1
        with self.step(step_number, f"Open the cart and verify it holds {backpack} at {price}"):
            self.shop.header.open_cart()
            assert self.shop.cart.get_product_names() == [backpack]
            assert self.shop.cart.get_product_price(backpack) == price
```

| Unit 1 | Unit 2 |
| --- | --- |
| `self.wait.until(EC.url_contains("checkout"))` | `expect(page).to_have_url(re.compile("checkout"))` |
| `assert badge.text == "1"` after a wait | `expect(shop.header.cart_badge).to_have_text("1")` |
| `assert error_text().strip()` | `expect(shop.login.error_message).to_have_text("Epic sadface: …")` |
| `assert not badge.is_displayed()` | `expect(shop.header.cart_badge).to_be_hidden()` |

#### Test layout: test data, then numbered steps

Every test reads the same way: a docstring saying what it proves, `# Test data` (plain assignments), then `# Execution steps` — only `with step(step_number, "..."):` blocks. The test counts its steps like the workplace pattern `with allure.step(f"Step {step_index}: ...")`: `step_number = 1` before the first step, `step_number += 1` before each next one. The `step` fixture (`utilities/Reporting/steps.py`) checks the counter — a skipped number or a forgotten `+= 1` (two "Step 2") stops the test with a clear `ValueError` — and turns each block into:

| Where | What you see |
| --- | --- |
| Allure report | The test as a list "Step 1: … / Step 2: … / Step 3: …", the failed step in red; the docstring is the description, the markers are tags |
| Trace Viewer | The clicks and waits of a failed test grouped under the step name |
| HTML / JUnit report | The error ends with `failed in Step 3: Open the cart and verify it holds …` |

Page objects follow the same idea: methods are grouped under a banner naming the area of the page, every public method has a docstring, locators stay at the bottom:

```python
class CartPage(BasePage):
    ############################################################################
    # Navigation methods
    # Scope: Cart page > Continue Shopping, Checkout
    ############################################################################
    def click_checkout(self):
        """Click "Checkout" and wait for the checkout information page."""
        self.click_element(self._checkout_button)
        self.wait_until_url_contains("/checkout-step-one.html")
```

Both rules are part of the review checklist (Day 8, B4).

### 5b. Other demo accounts (`--account`)

Swag Labs has six demo accounts; four have defects on purpose. `pytest --account <name>` (an option added in `conftest.py` with `pytest_addoption`) makes `logged_in_shop` and the login smoke test use that account; the header of the run names it. The same 43 tests then become a defect finder:

| Account (`--account`) | Result | What the failures show |
| --- | --- | --- |
| `standard-user` (default) | 42 passed, 1 xfailed | — |
| `performance-glitch-user` | 42 passed, 1 xfailed, about 3.5× slower | the login takes several seconds; auto-waiting absorbs it, no test needs a longer timeout |
| `visual-user` | 8 failed | the products page shows wrong prices (e.g. Backpack $88.21 instead of $29.99), so price sorting is wrong too; cart and checkout totals stay right |
| `error-user` | 15 failed | sorting does nothing; only 3 of the 6 products can be added; Remove on the products page does nothing; the product page has no description; the last name field takes no text, yet the form goes on without it; Finish does not complete the order |
| `problem-user` | 19 failed | sorting does nothing; product names open the wrong product page (Fleece Jacket: "ITEM NOT FOUND"); only 3 products can be added, Remove on the products page does nothing; typing the last name overwrites the first name, so checkout never gets past the information form |

### 5c. Visual comparison (`TestSuites/Visual/test_visual.py`)

Text assertions miss what a customer sees: a wrong picture, a button out of place. Playwright for Python has no screenshot assertion, so `VisualComparison` (`utilities/Visual/visual_comparison.py`, Pillow) compares two screenshots pixel by pixel: a pixel differs when a colour channel moves by more than 16 (anti-aliasing noise stays below), and the test allows at most 0.1 % differing pixels. The expected, actual and diff images (differing pixels in red) are saved and attached to Allure.

The reference is the standard user's products page, taken in the same run, browser and viewport (`BasePage.take_screenshot()` waits for no network traffic and loaded fonts): no baseline image is stored, so fonts and rendering never differ between machines.

| Case | Result |
| --- | --- |
| `standard-user` against itself | passes: the comparison is stable |
| `visual-user` | **xfail, finding V1**: 2.8 % of the pixels differ — the Backpack shows a dog, wrong prices, shifted titles and button, the cart icon moved onto the sort list |

### 6. Isolation check

`TestSuites/Login/test_auth_state.py::test_login_state_does_not_leak_into_other_tests` proves that a test using the default `page` is not logged in even when another test in the same session uses the saved login.

### 7. Run

```bash
cd ATEST03-unit2
pip install -r requirements.txt
playwright install chromium
cp .env.example .env              # fill in the demo accounts shown on https://www.saucedemo.com
pytest --collect-only -q          # 50 tests
pytest -m smoke                   # 3 tests: login, add to cart, complete an order
pytest --headed --slowmo 300      # watch it run
```

### 8. Review questions

1. Why does a new browser context give the same isolation as a new browser, and why is it cheaper?
2. Where does Swag Labs keep the cart, and why does that make the context the right unit of isolation?
3. Rewrite `self.wait.until(lambda d: badge().text == "2")` as a Playwright assertion.
4. Why is `//*[@data-test='checkout']` preferred over `//button[2]` or `//button[text()='Checkout']`?

---

## Day 6 – Tracing, Authentication State, Parallel Execution & Reporting

Unit 2 · LO3 · Concept/Lecture · 120 min · Virtual

Day 6 adds what Unit 1 did not have: a full trace of every failed test, login reuse and parallel runs.

### 1. Tracing (extends Unit 1's screenshot on failure)

Configured once in `pytest.ini`:

```ini
addopts =
    --tracing retain-on-failure
    --screenshot only-on-failure
    --video retain-on-failure
    --output test-results
```

| Unit 1 | Unit 2 |
| --- | --- |
| `after_step` saves one PNG | `test-results/<test>/trace.zip`, `test-failed-1.png`, `video.webm` |
| Shows the last screen only | Every action, DOM snapshot before/after, console, network, source line, the numbered steps |

```bash
playwright show-trace test-results/<test-folder>/trace.zip   # open a trace
pytest --tracing on                                          # keep traces for every test while debugging
```

### 2. Known defects: `xfail(strict=True)`

**Finding F1:** after **Reset App State** (side menu) the cart is empty — the badge disappears — but the product's button still says "Remove" instead of "Add to cart". A customer sees a product as "in the cart" when it is not.

```python
@pytest.mark.xfail(strict=True, reason="Finding F1: after Reset App State the cart is empty but the product's button "
                                        "still says Remove (checked 2026-11-27)")
def test_reset_app_state_empties_the_cart_and_resets_the_buttons(self):
```

The test states the expected behaviour and is marked `xfail(strict=True)` with the finding: the report lists it as a known defect, and when the shop is fixed the test passes and `strict` makes the run fail, so the marker is removed. Run it without the marker to see the failing step: `pytest --runxfail TestSuites/Cart/test_cart.py -k reset`.

### 2b. Downloads: the PDF receipt

The order-complete page has a **Generate PDF order** button that downloads the receipt (`swag-labs-order-<date>_<time>.pdf`). `BasePage.click_and_download(locator, folder)` wraps Playwright's `expect_download()` and saves the file under its own name in pytest's `tmp_path`; `CheckoutCompletePage.download_pdf_order(folder)` uses it.

`PdfReceipt` (`utilities/DocumentUtil/pdf_receipt.py`, pypdf) reads the PDF into fields, so the test compares data, not raw text:

| Field | Compared with |
| --- | --- |
| file name, page count, title | `checkout.json` `pdf_receipt` (name pattern, 1 page, "Order Receipt") |
| order date | today |
| ship to: name, postal code | the Faker customer the test typed in |
| items: name → price | `products.json` prices of the products the test ordered (and no other line) |
| item total, tax, total | the case in `checkout.json` `totals` |
| thank-you text | `messages.json` `checkout.order_complete` |

The PDF's text comes out letter-spaced in places ("T ax $ 3.20", "Sauce Labs Bolt T -Shirt"), so `PdfReceipt` compares labels and product names without spaces.

### 3. Authentication state: log in once, reuse the cookie

Unit 1 typed credentials in every scenario that needed a login. Here the login form is used **once per session** (once per worker with `-n`): `saved_login_state` logs in, saves cookies and localStorage with `context.storage_state()`, and every test that only needs to be logged in (`logged_in_shop`) puts that cookie into its own context and opens the products page directly:

```python
# utilities/LoginStrategy/login_strategy.py
def saved_state_file(self, credentials: dict) -> Path:
    username = credentials["username"]
    saved = self._saved.get(username)
    if saved is None or time.monotonic() - saved[1] > self.MAX_AGE_SECONDS:      # 9 minutes
        path = self.auth_dir / f"{username}_{os.getpid()}.json"                  # one file per xdist worker
        context = self.browser.new_context(**self.context_options, base_url=self.base_url)
        self.log_in_with_form(LoginPage(context.new_page()), credentials)
        context.storage_state(path=str(path))
        context.close()
        self._saved[username] = (path, time.monotonic())
    return self._saved[username][0]

def log_in_with_saved_state(self, inventory_page: InventoryPage, state_file: Path):
    inventory_page.add_login_cookies(state_file)     # only the cookie: every test still has an empty cart
    inventory_page.open_page()
    inventory_page.wait_for_products_page()    # RuntimeError when the cookie did not hold
```

| Check (serial run) | Result |
| --- | --- |
| Tests that start logged in (`LoggedInTest`, `phone_shop`) | 39, all with the saved cookie |
| Clicks on the Login button | 11: the one saved login + the 6 tests about the login itself (valid login, 5 rejected logins) + the 2 visual tests, which log 2 accounts in, each in a context of its own |
| Swag Labs' session cookie | expires 10 minutes after the login: the saved state is renewed when it is older than 9 minutes (checked with the limit set to 3 seconds: the session logged in again every few seconds and the cart and checkout tests passed) |

Only the cookie is copied: Swag Labs keeps the cart in localStorage, so every test still starts with an empty cart. `TestSuites/Login/test_auth_state.py` (risk R04) shows the other way to use the file — a new context created with `storage_state=` — and checks that the default `page` stays logged out. `.auth/` holds sessions: it is in `.gitignore`, never commit it.

### 4. Parallel execution

```bash
pytest -n auto        # pytest-xdist, one worker per CPU
pytest -n 4
```

Safe because every test has its own context (Day 5) and no test depends on another. Swag Labs is a static site, so parallel runs do not load a shared server.

### 5. Reporting patterns

| Report | Produced by | Path |
| --- | --- | --- |
| HTML | pytest-html (`--html` in `pytest.ini`) | `reports/report.html` |
| JUnit XML | `--junitxml` | `reports/junit.xml` |
| Allure results (numbered steps) | allure-pytest (`--alluredir`); view with `allure serve reports/allure-results` (Allure CLI) | `reports/allure-results/` |
| Trace, screenshot, video | pytest-playwright | `test-results/` |

Every test carries one requirement marker (`@pytest.mark.add_to_cart` …) and one risk-level marker: `pytest -m add_to_cart` runs one requirement, `pytest -m critical --collect-only -q` lists every Critical-risk test, and the markers appear in the HTML report. `-rfEs` in `pytest.ini` lists failures, errors and skips (with their reason) at the end of the run.

#### Allure: failure categories, environment, evidence

`conftest.py` prepares the Allure results at the start of every run (Day 8, failure analysis):

| What | Where it comes from | What the report shows |
| --- | --- | --- |
| Categories | `allure/categories.json`, copied into the results | every failure sorted: **Product defects** (an assertion failed: the shop showed a wrong value), **Test or environment problems** (an exception: a timeout, a missing element), **Known defects** (xfail), **Set-up** (skipped for a missing `.env` value) |
| Environment | `environment.properties`, written by `pytest_configure` | base URL, browsers, `--account`, Python and Playwright versions of the run |
| Evidence of a failure | `pytest_runtest_makereport` | in the failed test: a full-page screenshot, the page address, the **Playwright trace** (`trace.zip`, open it with `playwright show-trace`) and the video |

### 6. Review questions

1. What does a trace show that a screenshot cannot?
2. Why is F1 an `xfail(strict=True)` and not a skipped or deleted test?
3. Why must `saved_login_state` be session-scoped, and why must `.auth/` stay out of git?
4. Why is `pytest -n auto` safe for this suite?

---

## Day 7 – Playwright Implementation Lab: Prioritised End-to-End Workflows with Fixtures & Tracing

Unit 2 · LO3 · Assignment/Lab · 150 min · Hybrid

The lab automates the risk priorities on Playwright: 50 tests, all in the default run (Swag Labs needs no manual or data-creating exclusions).

### 1. Prioritised workflows (from the risk table)

| Priority | Workflow | Risk | Tests | Unit 2 technique |
| --- | --- | --- | --- | --- |
| P1 | Add to cart, remove, keep while shopping, reset | R01 Critical | `test_cart.py`: 10 tests (cases from `Inputs/cart.json`), 1 of them `xfail` (F1) | `LoggedInTest.add_products()`, `parametrize`, `to_be_hidden()` |
| P1 | Checkout: information, totals, complete | R02 Critical | `test_checkout.py`: 10 tests (cases from `Inputs/checkout.json`), 3 of them compare the downloaded PDF receipt | Faker customer, `to_have_text` on totals, `expect_download` + `PdfReceipt` |
| P1 | Product page = product list | R03 High | `test_catalog.py`: 6 cases (one per product) | `parametrize` over `products.json` |
| P1 | Login, logout, locked-out user, saved session | R04 High | `test_login.py` 8 tests + `test_auth_state.py` 2 tests | `accounts` from `.env` + Faker, `saved_login_state` |
| P1 | Product list names, descriptions and prices | R05 High | `test_catalog.py`: 6 cases | `product_card(name)` |
| P2 | Looks right: visual comparison | R05 High | `test_visual.py`: 2 cases, 1 `xfail` (V1) | `VisualComparison`, reference taken in the same run |
| P2 | Works on a phone | R01/R05 Medium | `test_mobile.py`: 2 tests | iPhone 13 context from `playwright.devices` |
| P2 | Sorting | R07 Medium | `test_catalog.py`: 4 cases (`Inputs/catalog.json`) | expected order computed from `products.json` |

### 2. Files

| File | Role |
| --- | --- |
| `TestSuites/<Area>/test_<area>.py` | One file per area; every test has a risk, a suite and a requirement marker |
| `conftest.py` | Fixtures: data, accounts, page objects, logged-in shop, cart factory, saved login, steps |
| `TestSuites/Login/test_auth_state.py` | Saved login and isolation check |
| `tools/flaky_report.py` | Flaky-test report over N runs (Day 8) |
| `AutoClassification/` | Failure classification of a run: rules.json + CSV (Day 8) |
| `TestSuites/test_setup.py` | `BaseTest` / `LoggedInTest`: what every test gets on `self` |
| `config/CONFIG.json` | Run settings: base URL, viewport, locale, timeouts |
| `allure/categories.json` | Failure categories of the Allure report |
| `Pages/` | Page Objects, one per page of the shop |
| `Inputs/` | Test data, one file per area |
| `pytest.ini` | base URL, tracing, reports, marker list (`--strict-markers`) |

### 3. Run the lab

```bash
cd ATEST03-unit2
pip install -r requirements.txt
playwright install chromium
cp .env.example .env                # fill in the demo accounts
pytest                              # the whole suite
pytest -m smoke                     # login + add to cart + complete an order
pytest -n auto                      # parallel
pytest -m critical                  # every Critical-risk test
pytest -m "critical and not negative"
pytest TestSuites/Checkout/test_checkout.py       # one area
```

### 4. Expected results

| Check | Result |
| --- | --- |
| `pytest` | 48 passed, 2 xfailed (findings F1, V1), about 72 s |
| `pytest -n 4` | 48 passed, 2 xfailed, about 31 s |
| `pytest` without `.env` | every test that needs an account is skipped, with the variables to set |
| Failed test | `test-results/<test>/trace.zip`, screenshot, video |

Verified on www.saucedemo.com (2026-11-27).

### 5. Lab tasks

1. Add a checkout case for three products to `Inputs/checkout.json` (compute the 8% tax yourself). Which test runs it, without a code change?
2. Make `test_product_page_shows_the_same_name_description_and_price` fail by changing a price in `products.json`, then open its trace and find the failing step.
3. Add a login case for `problem_user` (a demo account that logs in but shows wrong images): which fixture and which `.env` variable does it need?
4. Run `pytest -n auto` three times and compare durations with the serial run.

---

## Day 8 – Topic Revision + Playwright Reliability & Maintainability: Failure Analysis, Flaky-Test Control, Tracing Diagnostics

Unit 2 · LO3 · Guides/Review (60 min) + Concept/Lecture (120 min) · Virtual

Day 8 closes both units: part A revises Unit 2 against Unit 1, part B makes the suite reliable with a trace-driven failure analysis routine, repeated runs to expose flaky tests and a maintainability checklist.

### Part A – Topic revision (60 min)

| Topic | Unit 1 (Day 1–4) | Unit 2 (Day 5–7) |
| --- | --- | --- |
| Specification | Gherkin features, tags | Plain pytest tests; markers for requirement, risk and suite |
| Engine | Selenium WebDriver | Playwright (auto-wait, contexts) |
| Setup / teardown | behave hooks | pytest fixtures (`conftest.py`) |
| Isolation | New browser per scenario | New context per test |
| Waiting | `WebDriverWait` | Actions auto-wait, `expect()` retries |
| Failure evidence | Screenshot | Trace + screenshot + video |
| Login | UI login each time | Login form once per session, then the saved cookie |
| Speed | Serial | `-n auto` parallel |
| Selection | `behave --tags=@cart` | `pytest TestSuites/Cart/test_cart.py`, `pytest -m add_to_cart` |
| Application | Shopify demo store | Swag Labs (no bot protection: see the introduction) |

Revision questions:

1. Which parts of Unit 1 (data files, page-object layout, markers) carry over unchanged, and why is that useful?
2. Why did Unit 2 move from the Shopify store to Swag Labs, and why is bypassing a bot check never the answer?
3. Which Unit 1 review findings does Unit 2 address? (F3 stability: auto-wait and `expect()`; F7 and F8 form-submit races: every click that changes the page waits for the new address.)

### Part B – Reliability and maintainability (120 min)

#### B1. Failure analysis routine

```text
test fails
 ├─ 1. read the assertion message in reports/report.html ("failed in Step N: ...")
 ├─ 2. open test-results/<test>/trace.zip   (playwright show-trace)
 │     ├─ Actions tab: which step, which locator, how long it waited
 │     ├─ Snapshots: DOM before/after the action
 │     └─ Console tab: errors of the shop's JavaScript
 ├─ 3. classify
 │     ├─ product defect   → wrong total, wrong button text → raise a bug with the trace, xfail(strict) meanwhile
 │     ├─ test defect      → locator changed, wrong assumption → fix in Pages/ or the data file
 │     └─ environment      → site down, network, missing .env → retry later, or fix the set-up
 └─ 4. if it passes on rerun without a change → flaky: see B2
```

#### B1b. AutoClassification: the classification as one command

Step 3 of the routine is automated by `AutoClassification/auto_classify.py`. It reads the JUnit XML of a run (`reports/junit.xml` by default, or several files) and gives every failed, errored, skipped and xfailed test the category of the first matching rule of `AutoClassification/rules.json`, with the failed step and the action:

```bash
pytest --account problem-user -n 4
python AutoClassification/auto_classify.py          # summary + reports/auto_classification.csv
```

| Category (rules.json, in order) | Matches | Action |
| --- | --- | --- |
| Known defect | xfail with "Finding" | none until the shop is fixed |
| Set-up or test data | a missing test data file, message or setting, a missing `.env` value | fix `.env`, `config/` or `Inputs/` |
| Login did not hold | "the login did not hold" | check the saved login, rerun |
| Browser or environment | `net::ERR_`, `ECONNREFUSED`, a closed browser | check network/browser, rerun |
| Element not found | Playwright waited for a locator that never resolved | open the trace, fix `Pages/` or raise a bug |
| Timeout | `Timeout …ms exceeded`, "timed out" | slow page or wrong wait: trace, Actions tab |
| Product defect | any other assertion (the element exists, its value is wrong) | raise a bug with trace and step |

On the run as `problem_user` (25 tests to look at) it sorted 14 product defects, 8 timeouts (checkout stuck on the information form), 1 element not found and the 2 known defects. A new kind of failure is a new rule in `rules.json`, not new code.

#### B2. Flaky-test control

`tools/flaky_report.py` does the comparison: it runs the suite N times (or reads JUnit files) and sorts every test:

```bash
python tools/flaky_report.py --runs 3                        # runs pytest 3 times, then reports
python tools/flaky_report.py --runs 5 -- TestSuites/Checkout/test_checkout.py -k pdf   # extra pytest arguments after --
python tools/flaky_report.py reports/run_1.xml reports/run_2.xml        # existing JUnit files
```

It prints the stable, failing and flaky tests, with the outcome of each run, and exits with 1 when a test is failing or flaky. It found a real flaky test while this page was written: the PDF receipt letter-spaces some names ("T onya Jordan"), so a receipt test failed only when Faker made up such a name; the name is now compared without spaces.


| Result over the runs | Meaning | Action |
| --- | --- | --- |
| passed every time | stable | — |
| failed every time | real defect or broken test | analyse the trace (B1) |
| passed some times, failed others | flaky | quarantine, find the root cause |

Quarantine while the root cause is found (pytest-rerunfailures is installed):

```python
@pytest.mark.flaky(reruns=2, reruns_delay=1)   # temporary, with a ticket number in the commit
def test_something_flaky(...):
    ...
```

`pytest --reruns 1` on a whole run also exposes flaky tests: the HTML report marks them "rerun". Reruns hide problems, so they are a temporary label, never a default for the suite.

Typical root causes and the fix used in this code:

| Root cause | Fix in this repository |
| --- | --- |
| Fixed waits | None used; `expect()` and `wait_for_url` only |
| Next action before the page changed | Every click that changes the page waits for the new address (`wait_until_url_contains`); the single-page app loads no new document, so a load-state wait would return at once |
| Shared state between tests | One context per test (own cookie, own localStorage cart); `test_login_state_does_not_leak_into_other_tests` |
| Positional selectors | Not used; `data-test` attributes and text inside a scope only |
| Ties in sorted data | Two products share a price ($15.99): price sorting compares the prices, not the names |

#### B3. Stability checks before a commit

Quick searches (PowerShell; use `grep -rnE` in Git Bash):

```powershell
Get-ChildItem -Recurse TestSuites, Pages -Filter *.py | Select-String -Pattern 'wait_for_timeout|time\.sleep'   # fixed waits
Get-ChildItem -Recurse TestSuites, Pages -Filter *.py | Select-String -Pattern 'force=True'                     # forced clicks
Get-ChildItem -Recurse TestSuites -Filter *.py | Select-String -Pattern ':nth-child|nth=|\.nth\('                     # positional selectors
```

| Rule | Why |
| --- | --- |
| No `wait_for_timeout(` / `time.sleep(` | Fixed waits are slow and still flaky |
| No `force=True` | Hides elements that a user could not click |
| No positional selectors in tests | Breaks when the layout changes |
| No raw CSS/XPath in tests | Locators belong in `Pages/` |
| Every test has a risk-level marker (`critical`, `high`, `medium`) and exactly one requirement marker | Keeps `pytest -m critical` and `pytest -m <requirement>` complete |

#### B4. Maintainability criteria (checklist)

- [ ] Every requirement REQ-01 … REQ-06 has a test: `pytest -m <requirement> --collect-only -q`
- [ ] Tests read like the requirement: actions and checks through page objects, no URL or locator in tests
- [ ] No locator outside `Pages/`; test values in `Inputs/`, not in the tests
- [ ] Every test has a docstring, `# Test data`, then only `with step(step_number, ...)` blocks; every page method has a docstring under a `# Scope:` banner (review)
- [ ] No fixed waits, no `force=True` (B3 searches return nothing)
- [ ] 0 flaky tests in 3 consecutive runs (B2)
- [ ] Every failure leaves a trace, screenshot and video
- [ ] Suite passes with `-n auto`
- [ ] Accounts (`.env`) and sessions (`.auth/`) are never committed

### Expected results

| Check | Result |
| --- | --- |
| B3 searches | no matches |
| Serial run, parallel run (`-n 4`), `tools/flaky_report.py --runs 3 -- -n 4` | 48 passed + 2 xfailed each time; the flaky report: 50 stable, 0 failing, 0 flaky |
| Forced failure | `trace.zip`, `test-failed-1.png`, `video.webm` in `test-results/` |
