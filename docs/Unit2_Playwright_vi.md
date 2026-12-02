# Unit 2 – Tự động hoá End-to-End với Playwright (Swag Labs)

pytest + Playwright (pytest-playwright) · Ứng dụng được test: https://www.saucedemo.com (Swag Labs) · Code: `ATEST03-unit2/`

Unit 2 dùng Playwright thuần: test pytest điều khiển page object, không có lớp Gherkin (BDD là chủ đề của Unit 1; BDD trên Playwright là mock project ở Unit 5). Bộ test được dựng ở Day 5, sau đó có thêm tracing, lưu phiên đăng nhập và chạy song song (Day 6), được áp vào các luồng ưu tiên trong buổi lab (Day 7), và được làm cho ổn định bằng phân tích lỗi và kiểm soát test chập chờn (Day 8). Mọi thứ chạy bằng lệnh `pytest`.

Vì sao dùng Swag Labs: phiên bản đầu của unit này test store Shopify của Unit 1 (sauce-demo.myshopify.com). Lớp bảo vệ Cloudflare và giới hạn request của store đó (HTTP 429, "Just a moment...") chặn các test trình duyệt trên một số mạng, mà kiểm tra chống bot thì không bao giờ được vượt qua. Swag Labs là shop demo làm ra để luyện test tự động: không chặn bot, không giới hạn request, các phần tử có thuộc tính `data-test`, tài khoản demo ghi sẵn trên trang đăng nhập.

| Ngày | Nội dung | LO | Hình thức | Phút | Định dạng |
| --- | --- | --- | --- | --- | --- |
| Day 5 | Kiến trúc Playwright, browser context, locator, fixture, assertion, cô lập test | LO3 | Concept/Lecture | 120 | Virtual |
| Day 6 | Tracing, trạng thái đăng nhập, chạy song song, mẫu báo cáo | LO3 | Concept/Lecture | 120 | Virtual |
| Day 7 | Lab Playwright: các luồng end-to-end ưu tiên với fixture và tracing | LO3 | Assignment/Lab | 150 | Hybrid |
| Day 8 | Ôn tập | LO3 | Guides/Review | 60 | Virtual |
| Day 8 | Độ tin cậy và khả năng bảo trì: phân tích lỗi, kiểm soát test chập chờn, chẩn đoán bằng trace, độ ổn định | LO3 | Concept/Lecture | 120 | Virtual |

Nội dung: Day 5 – Kiến trúc · Day 6 – Tracing, đăng nhập, song song · Day 7 – Lab · Day 8 – Ôn tập + độ tin cậy

```text
ATEST03-unit2/
├── conftest.py                  # gốc: --account, run_config, base_url, browser_factory; nạp các module fixture
├── pytest.ini                   # tracing, báo cáo, marker (--strict-markers); testpaths = TestSuites
├── requirements.txt
├── .env.example                 # tên biến tài khoản demo; chép thành .env (git bỏ qua)
├── config/CONFIG.json           # cấu hình chạy: base URL, viewport, locale, timeout
├── Inputs/                      # dữ liệu test, mỗi khu vực một file JSON: TestData.read_input_file("<khu vực>")
│   ├── products.json  login.json  catalog.json  cart.json  checkout.json
│   └── messages.json            #   mọi thông báo lỗi/xác nhận của shop, theo key (ErrorMsgValidator)
├── Pages/                       # Page Object theo khu vực, mỗi file một class, locator XPath ở cuối class
│   ├── Login/  Inventory/  Cart/  Checkout/
│   └── CommonPages/             #   header.py (tiêu đề, badge giỏ), side_menu.py (đăng xuất, reset)
├── playwright_wrapper/          # lõi của framework
│   ├── base_page.py             #   BasePage: tìm/click/gõ/chọn/tải file/chụp màn hình, chờ, @retry khi mở trang
│   ├── element_finder.py        #   ElementFinder: locator string -> selector Playwright
│   ├── run_config.py            #   RunConfig: cấu hình trong config/CONFIG.json
│   └── browser_factory.py       #   BrowserFactory: context phụ (tài khoản khác, điện thoại) theo cấu hình môi trường
├── utilities/
│   ├── pytest_fixture/          #   data_fixtures.py, login_fixtures.py, page_fixtures.py
│   ├── Reporting/               #   report_hooks.py (phân loại, môi trường, bằng chứng trong Allure), steps.py
│   ├── Assertions/              #   SoftAssert: kiểm tra nhiều điều, fail một lần liệt kê đủ
│   ├── Validations/             #   ErrorMsgValidator: thông báo theo key từ Inputs/messages.json
│   ├── LoginStrategy/           #   LoginStrategy: đăng nhập qua form, lưu phiên, dùng lại cookie
│   ├── Setting/                 #   CredentialsManager: tài khoản demo từ .env
│   ├── TestDataUtil/            #   TestData: Inputs/*.json + dữ liệu Faker
│   ├── Decorators/  enum/  converters/   # @retry, Account/SortOption, MoneyConverter
│   ├── DocumentUtil/            #   PdfReceipt: đọc PDF đơn hàng thành từng trường (pypdf)
│   └── Visual/                  #   VisualComparison: so hai ảnh chụp từng pixel (Pillow)
├── TestSuites/
│   ├── test_setup.py            # BaseTest / LoggedInTest: self.shop, self.step, self.products, self.soft, self.messages
│   ├── Login/  Catalog/  Cart/  Checkout/  Visual/  Mobile/      # mỗi khu vực một thư mục, test viết dạng class
├── AutoClassification/          # auto_classify.py + rules.json: phân loại lỗi của một lần chạy, CSV + tóm tắt (Day 8)
├── tools/flaky_report.py        # chạy bộ test N lần: test ổn định / luôn fail / chập chờn (Day 8)
└── allure/categories.json       # phân loại lỗi trong Allure
```

### Yêu cầu và rủi ro

| Yêu cầu | Marker | Rủi ro | Mức |
| --- | --- | --- | --- |
| REQ-01 Thêm sản phẩm vào giỏ | `add_to_cart` | R01 Giỏ hàng sai | Critical |
| REQ-02 Xoá sản phẩm khỏi giỏ | `update_cart` | R01 Giỏ hàng sai | Critical |
| REQ-03 Checkout: thông tin, tổng tiền, hoàn tất đơn | `checkout` | R02 Sai tổng tiền hoặc mất đơn | Critical |
| REQ-04 Thông tin sản phẩm đúng | `product_details` | R03 Trang sản phẩm khác danh sách | High |
| REQ-05 Đăng nhập, đăng xuất an toàn | `secure_login` | R04 Người không có quyền vào được, hoặc người dùng hợp lệ không vào được | High |
| REQ-06 Xem và sắp xếp danh sách sản phẩm | `browse_catalog` | R05 Sai tên hoặc giá trong danh sách (High); R07 Sắp xếp sai (Medium) | High / Medium |

---

## Day 5 – Kiến trúc Playwright: Browser Context, Locator, Fixture, Assertion & Cô lập

Unit 2 · LO3 · Concept/Lecture · 120 phút · Virtual

Unit 2 giữ cách làm của Unit 1 (yêu cầu, rủi ro, file dữ liệu, page object) và đổi công cụ: test pytest thuần điều khiển page object Playwright, marker thay tag Gherkin, fixture pytest thay hook của behave.

### 1. Phần kế thừa từ Unit 1, phần mới

| Unit 1 (behave + Selenium) | Unit 2 (pytest + Playwright) | Trạng thái |
| --- | --- | --- |
| Các scenario `*.feature` | Mỗi scenario là một test pytest trong `TestSuites/<Khu vực>/test_<khu_vực>.py`; bảng Examples thành `@pytest.mark.parametrize` trên file dữ liệu | Viết lại thành test thuần |
| Tag yêu cầu `@add_to_cart` … | Marker `@pytest.mark.add_to_cart` …, khai báo trong `pytest.ini` | Kế thừa |
| `Inputs/*.json` | Mỗi khu vực một file JSON, đọc bằng `TestData.read_input_file("<khu vực>")` | Kế thừa |
| Tag `@critical`, `@smoke`, `@negative` | Marker cùng tên: `pytest -m smoke`; khu vực là file: `pytest TestSuites/Cart/test_cart.py` | Kế thừa |
| Page Object, locator XPath ở cuối class, `ElementFinder.by_locator` | Cùng bố cục; `Locator` của Playwright thay `WebElement` | Chuyển sang |
| Hook trong `environment.py` | Fixture trong `conftest.py` | Thay thế |
| Chờ tường minh `WebDriverWait` | Thao tác tự chờ + `expect()` tự thử lại | Thay thế |
| Trình duyệt mới cho mỗi scenario | **Browser context** mới cho mỗi test (rẻ hơn nhiều) | Cải tiến |
| Chụp màn hình khi fail | Ảnh + video + **trace** khi fail | Mở rộng (Day 6) |
| — | Lưu phiên đăng nhập, chạy song song | Mới (Day 6) |

### 1b. Kiến trúc framework

Repo được tổ chức như một framework test ở công ty: test, page, lõi framework, tiện ích dùng chung và dữ liệu test mỗi thứ một thư mục, và test chỉ làm việc với lớp ngay bên dưới nó.

| Lớp | Thư mục | Chứa gì | Test dùng như thế nào |
| --- | --- | --- | --- |
| Test | `TestSuites/<Khu vực>/` | các class test kế thừa `BaseTest` / `LoggedInTest` (`TestSuites/test_setup.py`) | — |
| Page object | `Pages/<Khu vực>/`, `Pages/CommonPages/` | mỗi trang hoặc phần dùng chung (header, menu bên) một class; locator ở cuối | `self.shop.cart`, `self.shop.header` … |
| Lõi framework | `playwright_wrapper/` | `BasePage`, `ElementFinder`, `RunConfig`, `BrowserFactory` | thông qua page và fixture |
| Tiện ích | `utilities/` | fixture (`pytest_fixture/`), báo cáo, `SoftAssert`, `ErrorMsgValidator`, `LoginStrategy`, `CredentialsManager`, `TestData`, `@retry`, exception, enum | `self.soft`, `self.messages`, `TestData.read_input_file(...)` |
| Dữ liệu và cấu hình | `Inputs/`, `config/`, `.env` | dữ liệu test, thông báo, cấu hình chạy, tài khoản | `self.products`, `--account` |
| Công cụ | `AutoClassification/`, `tools/` | phân loại lỗi, báo cáo test chập chờn | sau một lần chạy |

`BaseTest` dùng một fixture autouse để gắn sẵn những gì test nào cũng cần trước bước đầu tiên; `LoggedInTest` còn đăng nhập shop bằng cookie đã lưu:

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

| Tiện ích | Ví dụ | Vì sao |
| --- | --- | --- |
| `RunConfig` + `config/CONFIG.json` | `pytest` (`--base-url` ghi đè địa chỉ) | base URL, viewport, locale và ba loại timeout của site duy nhất đang test; thiếu giá trị nào thì báo đúng tên |
| `CredentialsManager` | `.env` → `swag_accounts[Account.VISUAL]` | nơi duy nhất đọc tài khoản; thiếu biến thì test bị bỏ qua kèm tên biến cần điền |
| `ErrorMsgValidator` + `Inputs/messages.json` | `self.messages.expect_message(self.shop.login.error_message, "login.locked_out")` | shop đổi câu chữ thì chỉ sửa một file, không sửa từng test |
| `SoftAssert` | `self.soft.check_equal(receipt.postal_code, "12345", "postal code")` … `self.soft.assert_all()` | test biên lai PDF báo đủ mọi trường sai trong một lần |
| `@retry` | `@retry(times=2, on=(PlaywrightTimeoutError,))` trên `BasePage.open_page` | lần mở trang bị timeout được thử lại một lần (có ghi log); assertion không bao giờ được thử lại |
| `Account`, `SortOption` (enum) | `SortOption("Price (low to high)").sorts_by_price` | không có chuỗi "thần bí"; test sắp xếp tự suy ra thứ tự mong đợi từ lựa chọn |
| Lỗi chuẩn bị | exception có sẵn `FileNotFoundError`, `LookupError`, `KeyError`, `RuntimeError` kèm thông báo rõ | lỗi ở phần chuẩn bị nói rõ nguyên nhân và không bao giờ bị tính là lỗi sản phẩm |

### 2. Kiến trúc Playwright

```text
pytest session
└── playwright  (tiến trình driver, mỗi worker một cái)
    └── browser  (Chromium / Firefox / WebKit, mỗi worker một cái, scope session)
        └── context  (mỗi test một cái: cookie, localStorage riêng → đăng nhập riêng, giỏ riêng)
            └── page  (mỗi test một tab)
```

Tạo một context chỉ mất vài mili giây, nên test nào cũng bắt đầu ở trạng thái chưa đăng nhập, giỏ trống, mà không phải mở lại trình duyệt. Swag Labs giữ đăng nhập trong cookie (`session-username`) và giỏ hàng trong localStorage (`cart-contents`): cả hai thuộc về context, nên không test nào thấy giỏ của test khác.

#### Context không chỉ để cô lập: giả lập điện thoại

Context còn giả lập được thiết bị. `phone_shop` (`conftest.py`) mở Swag Labs như một chiếc iPhone 13 trong danh sách thiết bị của Playwright — màn hình 390×844, cảm ứng, user agent di động, mật độ điểm ảnh 3 — trên Chromium, đã đăng nhập bằng cookie đã lưu. `TestSuites/Mobile/test_mobile.py` kiểm tra trang sản phẩm vừa màn hình điện thoại (mỗi hàng một thẻ sản phẩm rộng hết màn hình, không cuộn ngang) và khách đặt hàng được trên điện thoại. Trình duyệt khác: `pytest --browser firefox --browser webkit` chạy bộ test trên từng trình duyệt (cài trước bằng `playwright install firefox webkit`).

### 3. Locator

Swag Labs gắn thuộc tính `data-test` lên các phần tử, làm riêng cho test tự động. Thuộc tính này không đổi khi bố cục hay chữ trên trang thay đổi, nên được ưu tiên trước:

| Ưu tiên | Locator (XPath) | Ví dụ trong `Pages/` |
| --- | --- | --- |
| 1 | Thuộc tính `data-test` | `//*[@data-test='checkout']`, `//*[@data-test='shopping-cart-badge']`, `//*[@data-test='error']` |
| 2 | Id | `//*[@id='react-burger-menu-btn']` (nút menu không có `data-test`) |
| 3 | Giới hạn trong phần tử cha theo chữ | `//*[@data-test='inventory-item'][.//*[@data-test='inventory-item-name' and normalize-space()='{}']]//button` — nút của một thẻ sản phẩm |
| 4 | Chữ trên nút, trong phạm vi đó | `…//button[normalize-space()='Remove']` |
| Không bao giờ | Vị trí | `(//button)[3]`, `//div[2]/a` |

`testid=checkout` là cách viết ngắn của `//*[@data-test='checkout']` (prefix `testid` trong `ElementFinder.by_locator`); các page vẫn giữ XPath đầy đủ, cách viết ngắn dùng khi thử nhanh hoặc viết page mới.

#### Locator và các method riêng của BasePage (cùng bố cục với Unit 1)

Locator là chuỗi XPath mô tả phần tử, gom dưới một dòng comment ghi khu vực của trang; locator dạng mẫu dùng `{}` và `.format()`:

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

`ElementFinder.to_playwright_selector()` (`playwright_wrapper/element_finder.py`, cùng các prefix như Unit 1) đổi locator thành selector của Playwright:

| Locator | Selector Playwright |
| --- | --- |
| `//*[@data-test='checkout']` (không prefix: cách page viết) | `xpath=//*[@data-test='checkout']` |
| `id=checkout` hoặc `id:checkout` | `id=checkout` |
| `name=user-name` | `xpath=//*[@name='user-name']` |
| `link=About` / `partial link=Abo` | `xpath=//a[normalize-space()='…']` / `xpath=//a[contains(normalize-space(),'…')]` |
| `css=#checkout`, `tag_name=h3`, `class_name=error`, `xpath=//h3` | `css=#checkout`, `css=h3`, `css=.error`, `xpath=//h3` |
| `testid=checkout` | `xpath=//*[@data-test='checkout']` |
| `foo=bar` | `ValueError: Element locator with prefix 'foo' is not supported: 'foo=bar'` |

Page không bao giờ gọi `self.page`: page gọi các method của `BasePage`, các method này ghi log thao tác (hiện trong báo cáo của test fail, mật khẩu hiện `***`):

| Nhóm | Method |
| --- | --- |
| Điều hướng | `open_page(path)`, `wait_until_url_contains(fragment)`, `wait_until_url_ends_with(suffix)` |
| Locator | `find_element(locator)` (phần tử đầu), `find_elements(locator)` (mọi phần tử), `get_texts(locator)` — locator của Playwright là lazy: chỉ chờ khi một thao tác hay `expect()` dùng đến |
| Thao tác | `click_element`, `type_text(locator, text, secret=False)`, `select_option(locator, label)` |
| Trạng thái | `is_element_visible(locator, timeout=0)` — chờ trạng thái tối đa `timeout` giây, không bao giờ sleep cố định |
| Header (`Pages/CommonPages/header.py`, `self.shop.header`) | `page_title`, `cart_badge`, `get_cart_badge_count()`, `open_cart()` |
| Menu bên (`Pages/CommonPages/side_menu.py`, `self.shop.menu`) | `logout()`, `reset_app_state()` |

Swag Labs là ứng dụng một trang (single-page app): bấm nút thì địa chỉ đổi mà không tải trang mới. Vì vậy page chờ địa chỉ (`wait_until_url_contains("/cart.html")`), không chờ tải trang. Mọi thao tác chờ và thao tác chính chạy trong `_report_timeout()`: khi Playwright hết thời gian chờ thì log một dòng ERROR và nói test đang làm gì, ở trang nào ("Clicking '//*[@data-test='checkout']' timed out on https://www.saucedemo.com/cart.html"), kèm call log của Playwright.

Không method nào trả về page để gọi nối tiếp: gọi method rồi dùng page, viết hai dòng. Chỉ giữ method mà page hoặc test có dùng.

### 4. Fixture (`conftest.py` + `utilities/pytest_fixture/`)

`conftest.py` ở gốc giữ tuỳ chọn `--account` và các fixture cấu hình, rồi nạp mỗi nhóm fixture từ một module riêng qua `pytest_plugins`:

| Fixture | Module | Scope | Thay cho phần nào ở Unit 1 | Làm gì |
| --- | --- | --- | --- | --- |
| `browser`, `context`, `page` | pytest-playwright | session / test / test | `before_scenario` + `after_scenario` | pytest-playwright cung cấp |
| `run_config`, `base_url`, `browser_context_args` | `conftest.py` | session | userdata trong `behave.ini` | config/CONFIG.json: base URL, viewport, locale, timeout |
| `browser_factory` | `conftest.py` | test | `_make_driver()` | Context phụ (tài khoản khác, điện thoại), đóng sau test |
| `products`, `checkout_information` | `data_fixtures.py` | session / test | `before_all` đọc JSON | `Inputs/products.json`; khách hàng Faker |
| `credentials`, `swag_accounts`, `shopper`, `accounts` | `data_fixtures.py` | session / test | — | Tài khoản từ `.env` (`CredentialsManager`), tài khoản `--account`, các lần đăng nhập trong `Inputs/login.json` |
| `login_strategy`, `saved_login_state` | `login_fixtures.py` | session / test | — | Form login một lần mỗi phiên chạy, cookie đã lưu (Day 6) |
| `shop`, `logged_in_shop`, `phone_shop`, `open_shop_as` | `page_fixtures.py` | test | `Helper.create_page_object()` | Page object của page trong test, đã đăng nhập, trên điện thoại, hoặc cho tài khoản khác |
| `step` | `utilities/Reporting/report_hooks.py` | test | — | Bước đánh số (mục 5) |

Phần lớn các fixture này test không tự gọi: `BaseTest` / `LoggedInTest` (mục 1b) gắn sẵn vào `self`.

### 4b. Dữ liệu test (`Inputs/`) và dữ liệu sinh ngẫu nhiên (Faker)

Test không tự chứa giá trị: mỗi khu vực một file JSON, đọc bằng `TestData.read_input_file("<khu vực>")`, và test có parametrize chạy một lần cho mỗi ca. Thêm ca mới là thêm một dòng trong file, không phải viết code mới.

| File | Chứa | Dùng ở |
| --- | --- | --- |
| `products.json` | 6 sản phẩm: `id` (trang sản phẩm là `/inventory-item.html?id=<id>`), `price`, `description` | fixture `products`: danh sách, trang sản phẩm, giỏ, sắp xếp |
| `login.json` | `rejected`: tên tài khoản → key của thông báo (user không tồn tại, sai mật khẩu, user bị khoá, thiếu username, thiếu mật khẩu) | `test_login.py` |
| `catalog.json` | `sorting`: 4 lựa chọn; `SortOption` biết mỗi lựa chọn sắp theo tên hay giá, tăng hay giảm | `test_catalog.py` |
| `cart.json` | `add` (danh sách sản phẩm), `remove` (sản phẩm + món cần xoá) | `test_cart.py` |
| `checkout.json` | `totals` (sản phẩm → item total, thuế 8%, total), `missing_information` (trường để trống → key của thông báo), `pdf_receipt` (mẫu tên file, số trang, tiêu đề) | `test_checkout.py` |
| `messages.json` | mọi thông báo lỗi và xác nhận của shop, theo key (`login.locked_out`, `checkout.first_name_required` …) | `ErrorMsgValidator` |

```python
CART = TestData.read_input_file("cart")

class TestAddToCart(LoggedInTest):
    @pytest.mark.parametrize("case", CART["add"], ids=[case["id"] for case in CART["add"]])
    def test_add_products_to_the_cart(self, case):
        ...
```

Dữ liệu tài khoản không bao giờ nằm trong file được đẩy lên GitHub. Tài khoản demo của Swag Labs (ghi trên trang đăng nhập) nằm trong `.env`, git bỏ qua file này; `.env.example` chỉ có tên biến. Mọi dữ liệu khác do Faker tạo mới cho mỗi test: username không tồn tại, mật khẩu sai, khách hàng khi checkout.

Những gì page và test dùng chung nằm trong `playwright_wrapper/` và `utilities/` (mục 1b): `ElementFinder.to_playwright_selector()` (prefix lạ thì báo `ValueError`), `TestData.read_input_file(area)` (thiếu file thì báo `FileNotFoundError` kèm danh sách khu vực), `MoneyConverter.to_float("$1,120.00")` → 1120.0, và dữ liệu Faker `TestData.random_customer()`, `random_unregistered_login()`, `random_password()`.

### 5. Assertion

`expect()` tự thử lại tới khi điều kiện đúng hoặc hết thời gian chờ (5 giây), nên không cần viết lệnh chờ:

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
| `assert badge.text == "1"` sau khi chờ | `expect(shop.header.cart_badge).to_have_text("1")` |
| `assert error_text().strip()` | `expect(shop.login.error_message).to_have_text("Epic sadface: …")` |
| `assert not badge.is_displayed()` | `expect(shop.header.cart_badge).to_be_hidden()` |

#### Cấu trúc một test: dữ liệu test, rồi các bước được đánh số

Test nào cũng đọc theo cùng một khung: docstring nói test chứng minh điều gì, `# Test data` (chỉ gán biến), rồi `# Execution steps` — chỉ gồm các khối `with step(step_number, "..."):`. Test tự đếm bước giống mẫu ở công ty `with allure.step(f"Step {step_index}: ...")`: `step_number = 1` trước bước đầu, `step_number += 1` trước mỗi bước sau. Fixture `step` (`utilities/Reporting/steps.py`) kiểm tra biến đếm — nhảy số hoặc quên `+= 1` (hai bước "Step 2") thì test dừng với `ValueError` rõ ràng — và biến mỗi khối thành:

| Ở đâu | Thấy gì |
| --- | --- |
| Báo cáo Allure | Test hiện thành danh sách "Step 1: … / Step 2: … / Step 3: …", bước fail tô đỏ; docstring là phần mô tả, marker là tag |
| Trace Viewer | Các click và wait của test fail được gom dưới tên bước |
| Báo cáo HTML / JUnit | Lỗi có thêm dòng `failed in Step 3: Open the cart and verify it holds …` |

Page object theo cùng ý: method được gom dưới banner ghi khu vực của trang, method public nào cũng có docstring, locator ở cuối class:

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

Cả hai quy tắc nằm trong checklist review (Day 8, B4).

### 5b. Các tài khoản demo khác (`--account`)

Swag Labs có sáu tài khoản demo; bốn tài khoản cố ý có lỗi. `pytest --account <tên>` (tuỳ chọn thêm trong `conftest.py` bằng `pytest_addoption`) làm `logged_in_shop` và test smoke đăng nhập dùng tài khoản đó; đầu lần chạy ghi rõ tên tài khoản. Khi đó cùng 43 test trở thành công cụ tìm lỗi:

| Tài khoản (`--account`) | Kết quả | Các test fail cho thấy |
| --- | --- | --- |
| `standard-user` (mặc định) | 42 pass, 1 xfailed | — |
| `performance-glitch-user` | 42 pass, 1 xfailed, chậm hơn khoảng 3,5 lần | đăng nhập mất vài giây; cơ chế tự chờ xử lý được, không test nào cần tăng timeout |
| `visual-user` | 8 fail | trang danh sách hiện sai giá (vd. Backpack $88.21 thay vì $29.99), nên sắp theo giá cũng sai; tổng tiền ở giỏ và checkout vẫn đúng |
| `error-user` | 15 fail | sắp xếp không có tác dụng; chỉ thêm được 3/6 sản phẩm; nút Remove ở trang danh sách không có tác dụng; trang sản phẩm không có mô tả; ô họ (last name) không nhận chữ, vậy mà form vẫn cho đi tiếp; bấm Finish không hoàn tất đơn |
| `problem-user` | 19 fail | sắp xếp không có tác dụng; bấm tên sản phẩm mở nhầm trang (Fleece Jacket: "ITEM NOT FOUND"); chỉ thêm được 3 sản phẩm, nút Remove ở trang danh sách không có tác dụng; gõ họ (last name) thì đè lên tên (first name), nên checkout không qua được form thông tin |

### 5c. So sánh ảnh chụp màn hình (`TestSuites/Visual/test_visual.py`)

Assertion trên chữ không thấy được những gì khách nhìn thấy: ảnh sai, nút lệch chỗ. Playwright cho Python không có assertion so ảnh, nên `VisualComparison` (`utilities/Visual/visual_comparison.py`, Pillow) so hai ảnh chụp từng pixel: một pixel được coi là khác khi một kênh màu lệch quá 16 (nhiễu khử răng cưa nằm dưới mức này), và test cho phép tối đa 0,1 % số pixel khác nhau. Ảnh chuẩn, ảnh thực tế và ảnh đánh dấu (pixel khác tô đỏ) được lưu lại và đính kèm vào Allure.

Ảnh chuẩn là trang sản phẩm của standard user, chụp trong cùng lần chạy, cùng trình duyệt và kích thước màn hình (`BasePage.take_screenshot()` chờ hết traffic mạng và font tải xong): không lưu ảnh chuẩn vào repo, nên không bao giờ bị lệch font hay cách vẽ giữa các máy.

| Ca | Kết quả |
| --- | --- |
| `standard-user` so với chính nó | pass: phép so sánh ổn định |
| `visual-user` | **xfail, phát hiện V1**: 2,8 % số pixel khác — ảnh Backpack là một con chó, giá sai, tên sản phẩm và một nút bị lệch, icon giỏ hàng tụt xuống đè lên ô sắp xếp |

### 6. Kiểm tra cô lập

`TestSuites/Login/test_auth_state.py::test_login_state_does_not_leak_into_other_tests` chứng minh test dùng `page` mặc định không ở trạng thái đăng nhập, kể cả khi một test khác trong cùng phiên chạy dùng phiên đăng nhập đã lưu.

### 7. Chạy

```bash
cd ATEST03-unit2
pip install -r requirements.txt
playwright install chromium
cp .env.example .env              # điền tài khoản demo ghi trên https://www.saucedemo.com
pytest --collect-only -q          # 50 test
pytest -m smoke                   # 3 test: đăng nhập, thêm vào giỏ, hoàn tất đơn
pytest --headed --slowmo 300      # xem trình duyệt chạy
```

### 8. Câu hỏi ôn tập

1. Vì sao browser context mới cô lập test giống như trình duyệt mới, và vì sao nó rẻ hơn?
2. Swag Labs giữ giỏ hàng ở đâu, và vì sao điều đó làm context là đơn vị cô lập phù hợp?
3. Viết lại `self.wait.until(lambda d: badge().text == "2")` thành assertion của Playwright.
4. Vì sao `//*[@data-test='checkout']` tốt hơn `//button[2]` hay `//button[text()='Checkout']`?

---

## Day 6 – Tracing, Trạng thái đăng nhập, Chạy song song & Báo cáo

Unit 2 · LO3 · Concept/Lecture · 120 phút · Virtual

Day 6 thêm những thứ Unit 1 chưa có: trace đầy đủ cho mọi test fail, dùng lại phiên đăng nhập và chạy song song.

### 1. Tracing (mở rộng từ việc chụp màn hình khi fail ở Unit 1)

Cấu hình một lần trong `pytest.ini`:

```ini
addopts =
    --tracing retain-on-failure
    --screenshot only-on-failure
    --video retain-on-failure
    --output test-results
```

| Unit 1 | Unit 2 |
| --- | --- |
| `after_step` lưu một ảnh PNG | `test-results/<test>/trace.zip`, `test-failed-1.png`, `video.webm` |
| Chỉ thấy màn hình cuối | Mọi thao tác, DOM trước/sau, console, network, dòng code, các bước đánh số |

```bash
playwright show-trace test-results/<test-folder>/trace.zip   # mở một trace
pytest --tracing on                                          # giữ trace cho mọi test khi debug
```

### 2. Lỗi đã biết: `xfail(strict=True)`

**Phát hiện F1:** sau khi bấm **Reset App State** (menu bên), giỏ đã trống — badge biến mất — nhưng nút của sản phẩm vẫn ghi "Remove" thay vì "Add to cart". Khách thấy sản phẩm như đang "nằm trong giỏ" dù thực tế không có.

```python
@pytest.mark.xfail(strict=True, reason="Finding F1: after Reset App State the cart is empty but the product's button "
                                        "still says Remove (checked 2026-11-27)")
def test_reset_app_state_empties_the_cart_and_resets_the_buttons(self):
```

Test ghi hành vi đúng và được đánh dấu `xfail(strict=True)` kèm mô tả phát hiện: báo cáo liệt kê nó là lỗi đã biết, và khi shop sửa xong thì test pass, `strict` làm lần chạy fail để nhắc bỏ marker. Chạy bỏ qua marker để xem bước fail: `pytest --runxfail TestSuites/Cart/test_cart.py -k reset`.

### 2b. Tải file: biên lai PDF

Trang hoàn tất đơn có nút **Generate PDF order** tải về biên lai (`swag-labs-order-<ngày>_<giờ>.pdf`). `BasePage.click_and_download(locator, folder)` bọc `expect_download()` của Playwright và lưu file với tên gốc vào `tmp_path` của pytest; `CheckoutCompletePage.download_pdf_order(folder)` dùng method này.

`PdfReceipt` (`utilities/DocumentUtil/pdf_receipt.py`, pypdf) đọc PDF thành từng trường, nên test so dữ liệu chứ không so nguyên văn:

| Trường | So với |
| --- | --- |
| tên file, số trang, tiêu đề | `pdf_receipt` trong `checkout.json` (mẫu tên file, 1 trang, "Order Receipt") |
| ngày đặt | hôm nay |
| người nhận: tên, mã bưu điện | khách hàng Faker mà test đã nhập |
| sản phẩm: tên → giá | giá trong `products.json` của các sản phẩm test đã đặt (không thừa dòng nào) |
| item total, thuế, total | ca tương ứng trong `totals` của `checkout.json` |
| lời cảm ơn | `checkout.order_complete` trong `messages.json` |

Chữ trích từ PDF bị dãn ở vài chỗ ("T ax $ 3.20", "Sauce Labs Bolt T -Shirt"), nên `PdfReceipt` so nhãn và tên sản phẩm sau khi bỏ khoảng trắng.

### 3. Trạng thái đăng nhập: đăng nhập một lần, dùng lại cookie

Ở Unit 1, scenario nào cần đăng nhập cũng phải gõ tài khoản. Ở đây form login chỉ được dùng **một lần cho mỗi phiên chạy** (mỗi worker một lần khi chạy `-n`): `saved_login_state` đăng nhập, lưu cookie và localStorage bằng `context.storage_state()`, rồi test nào chỉ cần ở trạng thái đăng nhập (`logged_in_shop`) sẽ nạp cookie đó vào context riêng của mình và mở thẳng trang sản phẩm:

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

| Kiểm tra (chạy tuần tự) | Kết quả |
| --- | --- |
| Test bắt đầu ở trạng thái đăng nhập (`LoggedInTest`, `phone_shop`) | 39, tất cả dùng cookie đã lưu |
| Số lần bấm nút Login | 11: một lần để lưu phiên + 6 test về chính việc đăng nhập (đăng nhập đúng, 5 kiểu bị từ chối) + 2 test so sánh ảnh, mỗi test đăng nhập 2 tài khoản, mỗi tài khoản một context riêng |
| Cookie phiên của Swag Labs | hết hạn 10 phút sau khi đăng nhập: phiên đã lưu được làm mới khi quá 9 phút (đã thử đặt giới hạn 3 giây: phiên đăng nhập lại sau mỗi vài giây, các test giỏ hàng và checkout vẫn pass) |

Chỉ chép cookie: Swag Labs giữ giỏ hàng trong localStorage, nên test nào cũng vẫn bắt đầu với giỏ trống. `TestSuites/Login/test_auth_state.py` (rủi ro R04) minh hoạ cách dùng file còn lại — tạo context mới với `storage_state=` — và kiểm tra `page` mặc định vẫn ở trạng thái chưa đăng nhập. `.auth/` chứa phiên đăng nhập: đã có trong `.gitignore`, không bao giờ commit.

### 4. Chạy song song

```bash
pytest -n auto        # pytest-xdist, mỗi CPU một worker
pytest -n 4
```

An toàn vì mỗi test có context riêng (Day 5) và không test nào phụ thuộc test khác. Swag Labs là site tĩnh, nên chạy song song không làm nặng máy chủ dùng chung nào.

### 5. Mẫu báo cáo

| Báo cáo | Do đâu tạo | Đường dẫn |
| --- | --- | --- |
| HTML | pytest-html (`--html` trong `pytest.ini`) | `reports/report.html` |
| JUnit XML | `--junitxml` | `reports/junit.xml` |
| Kết quả Allure (bước đánh số) | allure-pytest (`--alluredir`); xem bằng `allure serve reports/allure-results` (Allure CLI) | `reports/allure-results/` |
| Trace, ảnh, video | pytest-playwright | `test-results/` |

Test nào cũng mang một marker yêu cầu (`@pytest.mark.add_to_cart` …) và một marker mức rủi ro: `pytest -m add_to_cart` chạy một yêu cầu, `pytest -m critical --collect-only -q` liệt kê mọi test rủi ro Critical, và marker hiện trong báo cáo HTML. `-rfEs` trong `pytest.ini` liệt kê test fail, lỗi và test bị bỏ qua (kèm lý do) ở cuối lần chạy.

#### Allure: phân loại lỗi, môi trường, bằng chứng

`conftest.py` chuẩn bị kết quả Allure ở đầu mỗi lần chạy (Day 8, phân tích lỗi):

| Thành phần | Lấy từ đâu | Báo cáo hiển thị gì |
| --- | --- | --- |
| Phân loại (categories) | `allure/categories.json`, được chép vào thư mục kết quả | mỗi test fail được xếp vào: **Product defects** (assertion sai: shop hiện sai giá trị), **Test or environment problems** (exception: timeout, không tìm thấy phần tử), **Known defects** (xfail), **Set-up** (bị bỏ qua vì thiếu giá trị trong `.env`) |
| Môi trường | `environment.properties`, do `pytest_configure` ghi | base URL, trình duyệt, `--account`, phiên bản Python và Playwright của lần chạy |
| Bằng chứng khi fail | `pytest_runtest_makereport` | ngay trong test fail: ảnh chụp cả trang, địa chỉ trang, **Playwright trace** (`trace.zip`, mở bằng `playwright show-trace`) và video |

### 6. Câu hỏi ôn tập

1. Trace cho thấy những gì mà ảnh chụp màn hình không thấy?
2. Vì sao F1 là `xfail(strict=True)` chứ không skip hay xoá test?
3. Vì sao `saved_login_state` phải có scope session, và vì sao `.auth/` không được đưa vào git?
4. Vì sao `pytest -n auto` an toàn với bộ test này?

---

## Day 7 – Lab Playwright: Các luồng End-to-End ưu tiên với Fixture & Tracing

Unit 2 · LO3 · Assignment/Lab · 150 phút · Hybrid

Buổi lab tự động hoá các ưu tiên theo rủi ro trên Playwright: 50 test, tất cả đều chạy mặc định (Swag Labs không cần loại test manual hay tạo dữ liệu thật).

### 1. Các luồng ưu tiên (từ bảng rủi ro)

| Ưu tiên | Luồng | Rủi ro | Test | Kỹ thuật Unit 2 |
| --- | --- | --- | --- | --- |
| P1 | Thêm vào giỏ, xoá, giữ giỏ khi mua tiếp, reset | R01 Critical | `test_cart.py`: 10 test (ca trong `Inputs/cart.json`), 1 test `xfail` (F1) | `LoggedInTest.add_products()`, `parametrize`, `to_be_hidden()` |
| P1 | Checkout: thông tin, tổng tiền, hoàn tất | R02 Critical | `test_checkout.py`: 10 test (ca trong `Inputs/checkout.json`), 3 test so biên lai PDF tải về | khách hàng Faker, `to_have_text` trên tổng tiền, `expect_download` + `PdfReceipt` |
| P1 | Trang sản phẩm = danh sách | R03 High | `test_catalog.py`: 6 ca (mỗi sản phẩm một) | `parametrize` trên `products.json` |
| P1 | Đăng nhập, đăng xuất, user bị khoá, phiên đã lưu | R04 High | `test_login.py` 8 test + `test_auth_state.py` 2 test | `accounts` từ `.env` + Faker, `saved_login_state` |
| P1 | Tên, mô tả, giá trong danh sách | R05 High | `test_catalog.py`: 6 ca | `product_card(name)` |
| P2 | Hiển thị đúng: so ảnh chụp | R05 High | `test_visual.py`: 2 ca, 1 ca `xfail` (V1) | `VisualComparison`, ảnh chuẩn chụp trong cùng lần chạy |
| P2 | Dùng được trên điện thoại | R01/R05 Medium | `test_mobile.py`: 2 test | context iPhone 13 từ `playwright.devices` |
| P2 | Sắp xếp | R07 Medium | `test_catalog.py`: 4 ca (`Inputs/catalog.json`) | thứ tự mong đợi tính từ `products.json` |

### 2. File

| File | Vai trò |
| --- | --- |
| `TestSuites/<Khu vực>/test_<khu_vực>.py` | Mỗi khu vực một file; test nào cũng có marker rủi ro, bộ chạy và yêu cầu |
| `conftest.py` | Fixture: dữ liệu, tài khoản, page object, shop đã đăng nhập, factory giỏ hàng, phiên đã lưu, bước |
| `TestSuites/Login/test_auth_state.py` | Phiên đăng nhập đã lưu và kiểm tra cô lập |
| `tools/flaky_report.py` | Báo cáo test chập chờn qua N lần chạy (Day 8) |
| `AutoClassification/` | Phân loại lỗi của một lần chạy: rules.json + CSV (Day 8) |
| `TestSuites/test_setup.py` | `BaseTest` / `LoggedInTest`: những gì test nào cũng có trên `self` |
| `config/CONFIG.json` | Cấu hình chạy: base URL, viewport, locale, timeout |
| `allure/categories.json` | Phân loại lỗi của báo cáo Allure |
| `Pages/` | Page Object, mỗi trang của shop một class |
| `Inputs/` | Dữ liệu test, mỗi khu vực một file |
| `pytest.ini` | base URL, tracing, báo cáo, danh sách marker (`--strict-markers`) |

### 3. Chạy lab

```bash
cd ATEST03-unit2
pip install -r requirements.txt
playwright install chromium
cp .env.example .env                # điền tài khoản demo
pytest                              # cả bộ test
pytest -m smoke                     # đăng nhập + thêm vào giỏ + hoàn tất đơn
pytest -n auto                      # song song
pytest -m critical                  # mọi test rủi ro Critical
pytest -m "critical and not negative"
pytest TestSuites/Checkout/test_checkout.py       # một khu vực
```

### 4. Kết quả mong đợi

| Kiểm tra | Kết quả |
| --- | --- |
| `pytest` | 48 pass, 2 xfailed (phát hiện F1, V1), khoảng 72 giây |
| `pytest -n 4` | 48 pass, 2 xfailed, khoảng 31 giây |
| `pytest` khi chưa có `.env` | mọi test cần tài khoản được bỏ qua, kèm tên biến cần điền |
| Test fail | `test-results/<test>/trace.zip`, ảnh, video |

Đã chạy trên www.saucedemo.com (2026-11-27).

### 5. Nhiệm vụ lab

1. Thêm một ca checkout ba sản phẩm vào `Inputs/checkout.json` (tự tính thuế 8%). Test nào chạy ca đó mà không cần sửa code?
2. Làm `test_product_page_shows_the_same_name_description_and_price` fail bằng cách đổi một giá trong `products.json`, mở trace và tìm bước bị fail.
3. Thêm một ca đăng nhập cho `problem_user` (tài khoản demo đăng nhập được nhưng hiện sai ảnh): cần fixture nào và biến `.env` nào?
4. Chạy `pytest -n auto` ba lần, so thời gian với chạy tuần tự.

---

## Day 8 – Ôn tập + Độ tin cậy & khả năng bảo trì với Playwright: Phân tích lỗi, Kiểm soát test chập chờn, Chẩn đoán bằng Trace

Unit 2 · LO3 · Guides/Review (60 phút) + Concept/Lecture (120 phút) · Virtual

Day 8 khép lại cả hai unit: phần A ôn Unit 2 so với Unit 1, phần B làm bộ test ổn định bằng quy trình phân tích lỗi dựa trên trace, chạy lặp lại để lộ test chập chờn, và checklist bảo trì.

### Phần A – Ôn tập (60 phút)

| Chủ đề | Unit 1 (Day 1–4) | Unit 2 (Day 5–7) |
| --- | --- | --- |
| Đặc tả | Feature Gherkin, tag | Test pytest thuần; marker cho yêu cầu, rủi ro và bộ chạy |
| Engine | Selenium WebDriver | Playwright (tự chờ, context) |
| Chuẩn bị / dọn dẹp | Hook của behave | Fixture pytest (`conftest.py`) |
| Cô lập | Trình duyệt mới mỗi scenario | Context mới mỗi test |
| Chờ | `WebDriverWait` | Thao tác tự chờ, `expect()` tự thử lại |
| Bằng chứng khi fail | Ảnh chụp màn hình | Trace + ảnh + video |
| Đăng nhập | Đăng nhập qua UI mỗi lần | Form login một lần mỗi phiên chạy, sau đó dùng cookie đã lưu |
| Tốc độ | Tuần tự | Song song `-n auto` |
| Chọn test | `behave --tags=@cart` | `pytest TestSuites/Cart/test_cart.py`, `pytest -m add_to_cart` |
| Ứng dụng | Store demo Shopify | Swag Labs (không chặn bot: xem phần mở đầu) |

Câu hỏi ôn tập:

1. Những phần nào của Unit 1 (file dữ liệu, bố cục page object, marker) giữ nguyên được, và vì sao điều đó có ích?
2. Vì sao Unit 2 chuyển từ store Shopify sang Swag Labs, và vì sao vượt qua kiểm tra chống bot không bao giờ là cách giải quyết?
3. Unit 2 xử lý những phát hiện review nào của Unit 1? (F3 độ ổn định: tự chờ và `expect()`; F7 và F8 race khi submit form: mọi click làm đổi trang đều chờ địa chỉ mới.)

### Phần B – Độ tin cậy và khả năng bảo trì (120 phút)

#### B1. Quy trình phân tích lỗi

```text
test fail
 ├─ 1. đọc thông báo assertion trong reports/report.html ("failed in Step N: ...")
 ├─ 2. mở test-results/<test>/trace.zip   (playwright show-trace)
 │     ├─ tab Actions: bước nào, locator nào, chờ bao lâu
 │     ├─ Snapshots: DOM trước/sau thao tác
 │     └─ tab Console: lỗi JavaScript của shop
 ├─ 3. phân loại
 │     ├─ lỗi sản phẩm   → sai tổng tiền, sai chữ trên nút → báo bug kèm trace, tạm xfail(strict)
 │     ├─ lỗi test       → locator đổi, giả định sai → sửa trong Pages/ hoặc file dữ liệu
 │     └─ môi trường     → site sập, mạng, thiếu .env → chạy lại sau, hoặc sửa phần chuẩn bị
 └─ 4. nếu chạy lại không sửa gì mà pass → chập chờn: xem B2
```

#### B1b. AutoClassification: phân loại lỗi bằng một lệnh

Bước 3 của quy trình được tự động hoá bằng `AutoClassification/auto_classify.py`. Script đọc file JUnit XML của lần chạy (mặc định `reports/junit.xml`, hoặc nhiều file), rồi gán cho mỗi test fail, lỗi, bị bỏ qua hoặc xfail nhóm của luật đầu tiên khớp trong `AutoClassification/rules.json`, kèm bước bị fail và việc cần làm:

```bash
pytest --account problem-user -n 4
python AutoClassification/auto_classify.py          # tóm tắt + reports/auto_classification.csv
```

| Nhóm (rules.json, theo thứ tự) | Khớp khi | Việc cần làm |
| --- | --- | --- |
| Known defect | xfail có chữ "Finding" | chưa cần làm gì tới khi shop sửa |
| Set-up or test data | thiếu file dữ liệu, thông báo hay cấu hình, thiếu giá trị trong `.env` | sửa `.env`, `config/` hoặc `Inputs/` |
| Login did not hold | "the login did not hold" | kiểm tra phiên đăng nhập đã lưu, chạy lại |
| Browser or environment | `net::ERR_`, `ECONNREFUSED`, trình duyệt bị đóng | kiểm tra mạng/trình duyệt, chạy lại |
| Element not found | Playwright chờ một locator mà không tìm thấy phần tử nào | mở trace, sửa `Pages/` hoặc báo bug |
| Timeout | `Timeout …ms exceeded`, "timed out" | trang chậm hoặc chờ sai điều kiện: xem trace, tab Actions |
| Product defect | mọi assertion còn lại (phần tử có, giá trị sai) | báo bug kèm trace và bước |

Với lần chạy bằng `problem_user` (25 test cần xem), script xếp được 14 lỗi sản phẩm, 8 timeout (checkout kẹt ở form thông tin), 1 không tìm thấy phần tử và 2 lỗi đã biết. Gặp loại lỗi mới thì thêm một luật vào `rules.json`, không cần viết code.

#### B2. Kiểm soát test chập chờn

`tools/flaky_report.py` làm việc so sánh đó: chạy bộ test N lần (hoặc đọc các file JUnit) rồi xếp từng test vào nhóm:

```bash
python tools/flaky_report.py --runs 3                        # chạy pytest 3 lần rồi báo cáo
python tools/flaky_report.py --runs 5 -- TestSuites/Checkout/test_checkout.py -k pdf   # tham số pytest đặt sau --
python tools/flaky_report.py reports/run_1.xml reports/run_2.xml        # các file JUnit có sẵn
```

Script in ra các test ổn định, luôn fail và chập chờn, kèm kết quả từng lần chạy, và trả mã thoát 1 khi có test fail hoặc chập chờn. Trong lúc viết phần này, nó đã tìm ra một test chập chờn thật: biên lai PDF dãn chữ một số tên ("T onya Jordan"), nên test biên lai chỉ fail khi Faker sinh ra tên như vậy; giờ tên được so sau khi bỏ khoảng trắng.


| Kết quả qua các lần chạy | Ý nghĩa | Việc cần làm |
| --- | --- | --- |
| lần nào cũng pass | ổn định | — |
| lần nào cũng fail | lỗi thật hoặc test hỏng | phân tích trace (B1) |
| lúc pass lúc fail | chập chờn | cách ly, tìm nguyên nhân gốc |

Cách ly trong lúc tìm nguyên nhân (đã cài pytest-rerunfailures):

```python
@pytest.mark.flaky(reruns=2, reruns_delay=1)   # temporary, with a ticket number in the commit
def test_something_flaky(...):
    ...
```

`pytest --reruns 1` cho cả lần chạy cũng làm lộ test chập chờn: báo cáo HTML đánh dấu chúng là "rerun". Chạy lại che giấu vấn đề, nên chỉ là nhãn tạm thời, không bao giờ là mặc định của bộ test.

Nguyên nhân gốc thường gặp và cách sửa trong code này:

| Nguyên nhân | Cách sửa trong repository này |
| --- | --- |
| Chờ cố định | Không dùng; chỉ `expect()` và `wait_for_url` |
| Thao tác tiếp theo chạy trước khi trang đổi xong | Mọi click làm đổi trang đều chờ địa chỉ mới (`wait_until_url_contains`); ứng dụng một trang không tải tài liệu mới, nên chờ load state sẽ trả về ngay |
| Trạng thái dùng chung giữa các test | Mỗi test một context (cookie riêng, giỏ trong localStorage riêng); `test_login_state_does_not_leak_into_other_tests` |
| Selector theo vị trí | Không dùng; chỉ thuộc tính `data-test` và chữ trong phạm vi |
| Giá trị trùng khi sắp xếp | Hai sản phẩm cùng giá ($15.99): sắp theo giá thì so danh sách giá, không so tên |

#### B3. Kiểm tra độ ổn định trước khi commit

Tìm nhanh (PowerShell; trong Git Bash dùng `grep -rnE`):

```powershell
Get-ChildItem -Recurse TestSuites, Pages -Filter *.py | Select-String -Pattern 'wait_for_timeout|time\.sleep'   # chờ cố định
Get-ChildItem -Recurse TestSuites, Pages -Filter *.py | Select-String -Pattern 'force=True'                     # click cưỡng ép
Get-ChildItem -Recurse TestSuites -Filter *.py | Select-String -Pattern ':nth-child|nth=|\.nth\('                     # selector theo vị trí
```

| Quy tắc | Lý do |
| --- | --- |
| Không `wait_for_timeout(` / `time.sleep(` | Chờ cố định vừa chậm vừa vẫn chập chờn |
| Không `force=True` | Che mất phần tử mà người dùng không bấm được |
| Không selector theo vị trí trong test | Hỏng khi bố cục thay đổi |
| Không CSS/XPath trực tiếp trong test | Locator thuộc về `Pages/` |
| Test nào cũng có marker mức rủi ro (`critical`, `high`, `medium`) và đúng một marker yêu cầu | Giữ cho `pytest -m critical` và `pytest -m <yêu cầu>` đầy đủ |

#### B4. Tiêu chí bảo trì (checklist)

- [ ] Yêu cầu REQ-01 … REQ-06 nào cũng có test: `pytest -m <yêu cầu> --collect-only -q`
- [ ] Test đọc như yêu cầu: thao tác và kiểm tra qua page object, không có URL hay locator trong test
- [ ] Không locator nào nằm ngoài `Pages/`; giá trị test nằm trong `Inputs/`, không nằm trong test
- [ ] Test nào cũng có docstring, `# Test data`, rồi chỉ các khối `with step(step_number, ...)`; method page nào cũng có docstring dưới banner `# Scope:` (review)
- [ ] Không chờ cố định, không `force=True` (các lệnh tìm ở B3 không ra kết quả)
- [ ] 0 test chập chờn qua 3 lần chạy liên tiếp (B2)
- [ ] Test fail nào cũng để lại trace, ảnh và video
- [ ] Bộ test pass với `-n auto`
- [ ] Tài khoản (`.env`) và phiên đăng nhập (`.auth/`) không bao giờ được commit

### Kết quả mong đợi

| Kiểm tra | Kết quả |
| --- | --- |
| Các lệnh tìm ở B3 | không có kết quả |
| Chạy tuần tự, chạy song song (`-n 4`), `tools/flaky_report.py --runs 3 -- -n 4` | mỗi lần 48 pass + 2 xfailed; báo cáo chập chờn: 50 ổn định, 0 luôn fail, 0 chập chờn |
| Cố ý làm fail | `trace.zip`, `test-failed-1.png`, `video.webm` trong `test-results/` |
