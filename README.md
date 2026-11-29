# Swag Labs – Unit 2: Playwright End-to-End Automation

pytest + Playwright (pytest-playwright) · Application under test: https://www.saucedemo.com (Swag Labs)

Covers Day 5–8. Everything runs with the `pytest` command. The whole unit is documented in one file, with a section per day: `docs/Unit2_Playwright_vi.md` (Tiếng Việt) and `docs/Unit2_Playwright_en.md` (English).

Unit 2 is **plain Playwright**: test classes that drive page objects, with no Gherkin layer. Unit 1 (behave + Selenium) is the BDD unit; combining BDD with Playwright is the job of the mock project (Unit 5). What Unit 2 takes over from Unit 1 is the working method — requirements and risks as markers, test data in files, page objects with locators at the bottom — not the tool.

**Why Swag Labs:** the first version of this unit tested the Shopify store of Unit 1. Its Cloudflare protection and rate limit ("Just a moment...", HTTP 429) stopped the browser tests on some networks, and a bot check is never bypassed. Swag Labs is a demo shop made for test automation: no bot protection, `data-test` attributes on its elements, demo accounts listed on its login page.

## Framework layout

The repository is laid out like a company test framework: tests, pages, the framework core, shared utilities, test data and tools each have their own folder.

```text
ATEST03-unit2/
├── conftest.py                  # root: --env, --account, env_config, base_url, browser_factory; loads the fixture modules
├── pytest.ini                   # tracing, reports, markers (--strict-markers); testpaths = TestSuites
├── requirements.txt
├── .env.example                 # the demo account variables; copy to .env (git ignores .env: never pushed)
├── config/ENV_CONFIG.json       # environments: base URL, viewport, locale, timeouts (--env)
├── Inputs/                      # test data, one JSON file per area: TestData.read("<area>")
│   ├── products.json  login.json  catalog.json  cart.json  checkout.json
│   └── messages.json            #   every error/confirmation text of the shop, by key (ErrorMsgValidator)
├── Pages/                       # Page Objects by area, one class per file, XPath locators at the bottom
│   ├── Login/  Inventory/  Cart/  Checkout/
│   └── CommonPages/             #   header.py (title, cart badge), side_menu.py (logout, reset)
├── playwright_wrapper/          # the framework core
│   ├── base_page.py             #   BasePage: find/click/type/select/download/screenshot, waits, @retry on page loads
│   ├── element_finder.py        #   ElementFinder: locator string -> Playwright selector
│   ├── env_config.py            #   EnvConfig: one environment of config/ENV_CONFIG.json
│   └── browser_factory.py       #   BrowserFactory: extra contexts (another account, a phone)
├── utilities/
│   ├── pytest_fixture/          #   data_fixtures.py, login_fixtures.py, page_fixtures.py
│   ├── Reporting/               #   report_hooks.py (Allure categories, environment, evidence), steps.py
│   ├── Assertions/              #   SoftAssert
│   ├── Validations/             #   ErrorMsgValidator
│   ├── LoginStrategy/           #   LoginStrategy: form login, saved login state, cookie reuse
│   ├── Setting/                 #   CredentialsManager: the demo accounts from .env
│   ├── TestDataUtil/            #   TestData: Inputs/*.json + Faker data
│   ├── Decorators/  Exceptions/  enum/  converters/   # @retry, framework errors, Account/SortOption, MoneyConverter
│   ├── DocumentUtil/            #   PdfReceipt (pypdf)
│   └── Visual/                  #   VisualComparison (Pillow)
├── TestSuites/
│   ├── test_setup.py            # BaseTest / LoggedInTest: self.shop, self.step, self.products, self.soft, self.messages
│   └── Login/  Catalog/  Cart/  Checkout/  Visual/  Mobile/      # one folder per area, test classes inside
├── AutoClassification/          # auto_classify.py + rules.json: sort the failures of a run, CSV + summary
├── tools/flaky_report.py        # run the suite N times: stable / failing / flaky tests
├── allure/categories.json       # Allure failure categories
└── docs/Unit2_Playwright_vi.md, Unit2_Playwright_en.md
```

| Requirement | Marker | Risk | Tests |
| --- | --- | --- | --- |
| REQ-01 Add products to the cart | `add_to_cart` | Critical | `TestSuites/Cart/` |
| REQ-02 Remove products from the cart | `update_cart` | Critical | `TestSuites/Cart/` |
| REQ-03 Check out: information, totals, order complete, PDF receipt | `checkout` | Critical | `TestSuites/Checkout/`, `TestSuites/Mobile/` |
| REQ-04 Correct product information | `product_details` | High | `TestSuites/Catalog/` |
| REQ-05 Log in and out securely | `secure_login` | High | `TestSuites/Login/` |
| REQ-06 Browse and sort the product list | `browse_catalog` | High (list, visual), Medium (sorting, phone) | `TestSuites/Catalog/`, `Visual/`, `Mobile/` |

## Run

Requires **Python 3.12**: the version in `.python-version` (PyCharm, VS Code, pyenv and uv pick it up), the same in every ATEST03 repository.

```bash
pip install -r requirements.txt
playwright install chromium
cp .env.example .env                 # fill in the demo accounts shown on https://www.saucedemo.com
pytest                               # 50 tests: 48 pass, 2 xfail (findings F1, V1)
pytest -m smoke                      # login, add to cart, complete an order
pytest -m critical                   # every Critical-risk test
pytest -m add_to_cart                # every test of one requirement
pytest TestSuites/Checkout           # one area
pytest -n auto                       # parallel
pytest --env local                   # another environment of config/ENV_CONFIG.json
pytest --account problem-user        # the same suite as another demo account (see below)
pytest --browser firefox --browser webkit   # other browsers (playwright install firefox webkit)
python tools/flaky_report.py --runs 3       # stable / failing / flaky tests over 3 runs
python AutoClassification/auto_classify.py  # sort the failures of the last run (reports/junit.xml)
pytest TestSuites/Cart --headed --slowmo 300
playwright show-trace test-results/<test>/trace.zip
```

Without `.env`, every test that needs an account is skipped and the end of the run names the variables to set.

## How a test reads

Tests are classes on `BaseTest` (not logged in) or `LoggedInTest` (logged in with the saved cookie), from `TestSuites/test_setup.py`, which put everything a test needs on `self`: `self.shop` (every page object), `self.step` (numbered steps), `self.products`, `self.soft` (SoftAssert), `self.messages` (ErrorMsgValidator). Every test: a docstring, `# Test data`, then `# Execution steps` made only of `with self.step(step_number, "..."):` blocks — `step_number = 1` before the first step, `step_number += 1` before each next one (a skipped or repeated number stops the test). Steps show up in the Allure report, in the Playwright trace and in the error of a failure (`failed in Step 3: ...`).

```python
class TestAddToCart(LoggedInTest):
    @pytest.mark.smoke
    @pytest.mark.add_to_cart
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

## Page objects

Locators are plain XPath strings that describe the element — mostly Swag Labs' `data-test` attributes (`"//*[@data-test='checkout']"`) — declared at the bottom of each page class under a comment naming the area of the page; a template uses `{}` and `.format()`. `ElementFinder.by_locator()` (the same prefixes as Unit 1, plus `testid=`) turns them into Playwright selectors. Pages never touch `self.page`: they call the `BasePage` methods, which log the action and turn a timeout into an error naming the action, the locator and the page. Parts shared by every page live in `Pages/CommonPages/` (`self.shop.header`, `self.shop.menu`). No method returns the page for chaining.

## Utilities

| Utility | Use | Why |
| --- | --- | --- |
| `EnvConfig` + `config/ENV_CONFIG.json` | `pytest --env local` | base URL, viewport, locale and timeouts per environment |
| `CredentialsManager` | `.env` → the demo accounts | the only place that reads accounts; never in a pushed file |
| `LoginStrategy` | the login form once per session, then the saved cookie | 39 tests start logged in without the form; renewed after 9 minutes (Swag Labs' cookie lasts 10) |
| `ErrorMsgValidator` + `Inputs/messages.json` | `self.messages.verify(locator, "login.locked_out")` | a reworded message changes one file |
| `SoftAssert` | `self.soft.equal(...)` … `self.soft.assert_all()` | the PDF receipt test reports every wrong field at once |
| `@retry` | on `BasePage.open_page` | a page load that timed out once is tried again; assertions are never retried |
| Enums `Account`, `SortOption` | `SortOption("Price (low to high)").sorts_by_price` | no magic strings |
| Exceptions `TestDataError`, `ConfigError`, `LoginStateError` | raised by the framework | a set-up problem names its cause and is not counted as a product defect |
| `PdfReceipt`, `VisualComparison` | the order PDF; screenshots pixel by pixel | the PDF receipt and visual tests |

## Reports and failure analysis

| Output | Path | For |
| --- | --- | --- |
| HTML report | `reports/report.html` | trainer, BA, PO |
| JUnit XML | `reports/junit.xml` | CI test tab, AutoClassification, flaky report |
| Allure results: numbered steps, categories, environment; screenshot, address, trace and video of a failed test | `reports/allure-results/` (`allure serve reports/allure-results`, needs the Allure CLI) | trainer, BA, PO |
| Trace, screenshot, video of failed tests | `test-results/` | debugging |
| Failure classification | `reports/auto_classification.csv` (`python AutoClassification/auto_classify.py`) | triage |

**AutoClassification** reads the JUnit XML and gives every failed, skipped and xfailed test the category of the first matching rule of `AutoClassification/rules.json` — known defect, set-up or test data, login did not hold, browser or environment, element not found, timeout, product defect — with its failed step and the action. On a run as `problem_user` it sorted 25 tests into 14 product defects, 8 timeouts, 1 element not found and 2 known defects. A new kind of failure is a new rule, not new code.

`--strict-markers` rejects a marker typo such as `add_to_card`.

## Other demo accounts

Swag Labs has six demo accounts; four of them have defects on purpose, for practice. `pytest --account <name>` runs the logged-in tests as that account (default `standard-user`; its username goes in `.env`, see `.env.example`). The login tests always use `standard-user` and `locked-out-user`. Run on 2026-11-27 with `-n 4`, before the PDF, visual and phone tests were added:

| Account (`--account`) | Result | What the failures show |
| --- | --- | --- |
| `standard-user` (default) | 42 passed, 1 xfailed | — |
| `performance-glitch-user` | 42 passed, 1 xfailed, about 3.5× slower | the login takes several seconds; auto-waiting absorbs it, no test needs a longer timeout |
| `visual-user` | 8 failed | the products page shows wrong prices (e.g. Backpack $88.21 instead of $29.99), so price sorting is wrong too; cart and checkout totals stay right |
| `error-user` | 15 failed | sorting does nothing; only 3 of the 6 products can be added; Remove on the products page does nothing; the product page has no description; the last name field takes no text, yet the form goes on without it; Finish does not complete the order |
| `problem-user` | 19 failed | sorting does nothing; product names open the wrong product page (Fleece Jacket: "ITEM NOT FOUND"); only 3 products can be added, Remove on the products page does nothing; typing the last name overwrites the first name, so checkout never gets past the information form |

## Known defects

- **F1 — Reset App State leaves the buttons as "Remove":** after Reset App State the cart is empty, but the product's button still says "Remove" (`xfail(strict=True)` in `TestSuites/Cart/test_cart.py`).
- **V1 — visual_user's products page:** 2.8 % of the pixels differ from the standard user's page — the Backpack shows a dog, wrong prices, the cart icon moved (`xfail(strict=True)` in `TestSuites/Visual/test_visual.py`).
- Never commit `.env` or `.auth/`.

## ATEST03 course repositories

One repository per unit:

| Unit | Days | Topic | Repository |
| --- | --- | --- | --- |
| 1 | 1–4 | BDD automation design and framework practices (behave + Selenium) | [ATEST03-unit1](https://github.com/TrangTT4T/ATEST03-unit1) |
| 2 | 5–8 | Playwright end-to-end automation (pytest + Playwright) | **ATEST03-unit2** (this repository) |
| 3 | 9–12 | Mobile (Appium) and asynchronous systems | [ATEST03-unit3](https://github.com/TrangTT4T/ATEST03-unit3) |
| 4 | 13–18 | Containers, AWS cloud execution, performance (JMeter), CI/CD | [ATEST03-unit4](https://github.com/TrangTT4T/ATEST03-unit4) |
| 5 | 19–22 | Mock project: Swag Labs, end to end, without AWS | [ATEST03-unit5-mock](https://github.com/TrangTT4T/ATEST03-unit5-mock) |
