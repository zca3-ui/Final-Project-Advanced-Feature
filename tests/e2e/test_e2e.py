
import uuid

import pytest
from playwright.sync_api import Page, expect


BASE_URL = "http://127.0.0.1:8000"


def create_test_account(page: Page):
    """Create a unique test account through the registration API."""

    unique_id = uuid.uuid4().hex[:10]

    account = {
        "username": f"testuser_{unique_id}",
        "email": f"test_{unique_id}@example.com",
        "password": "Password123!"
    }

    response = page.request.post(
        f"{BASE_URL}/register",
        data=account
    )

    assert response.status == 201

    return account


def authenticate_page(page: Page):
    """Create an account and authenticate the browser with its JWT."""

    account = create_test_account(page)

    response = page.request.post(
        f"{BASE_URL}/login",
        data={
            "email": account["email"],
            "password": account["password"]
        }
    )

    assert response.status == 200

    token = response.json()["access_token"]

    page.goto(BASE_URL)

    page.evaluate(
        "(token) => localStorage.setItem('access_token', token)",
        token
    )

    page.reload()

    return account


@pytest.mark.e2e
def test_hello_world(page: Page, fastapi_server):
    """Verify that the homepage displays the Hello World heading."""

    page.goto(BASE_URL)

    expect(page.locator("h1")).to_have_text("Hello World")


@pytest.mark.e2e
def test_calculator_add(page: Page, fastapi_server):
    """Verify that the calculator correctly adds two numbers."""

    page.goto(BASE_URL)

    page.locator("#a").fill("10")
    page.locator("#b").fill("5")

    page.get_by_role("button", name="Add").click()

    expect(page.locator("#result")).to_contain_text("Result: 15")


@pytest.mark.e2e
def test_calculator_subtract(page: Page, fastapi_server):
    """Verify that the calculator correctly subtracts two numbers."""

    page.goto(BASE_URL)

    page.locator("#a").fill("10")
    page.locator("#b").fill("5")

    page.get_by_role("button", name="Subtract").click()

    expect(page.locator("#result")).to_contain_text("Result: 5")


@pytest.mark.e2e
def test_calculator_multiply(page: Page, fastapi_server):
    """Verify that the calculator correctly multiplies two numbers."""

    page.goto(BASE_URL)

    page.locator("#a").fill("10")
    page.locator("#b").fill("5")

    page.get_by_role("button", name="Multiply").click()

    expect(page.locator("#result")).to_contain_text("Result: 50")


@pytest.mark.e2e
def test_calculator_divide(page: Page, fastapi_server):
    """Verify that the calculator correctly divides two numbers."""

    page.goto(BASE_URL)

    page.locator("#a").fill("10")
    page.locator("#b").fill("5")

    page.get_by_role("button", name="Divide").click()

    expect(page.locator("#result")).to_contain_text("Result: 2")


@pytest.mark.e2e
def test_calculator_divide_by_zero(page: Page, fastapi_server):
    """Verify that dividing by zero displays an error."""

    page.goto(BASE_URL)

    page.locator("#a").fill("10")
    page.locator("#b").fill("0")

    page.get_by_role("button", name="Divide").click()

    expect(page.locator("#result")).to_contain_text(
        "Error: Cannot divide by zero!"
    )


@pytest.mark.e2e
def test_user_registration(page: Page, fastapi_server):
    """Verify that a user can register successfully through the frontend."""

    page.on(
        "pageerror",
        lambda error: print("JAVASCRIPT ERROR:", error)
    )

    page.on(
        "console",
        lambda message: print("BROWSER CONSOLE:", message.text)
    )

    page.on(
        "requestfailed",
        lambda request: print(
            "REQUEST FAILED:", request.url, request.failure
        )
    )

    page.on(
        "response",
        lambda response: print(
            "REGISTER RESPONSE:",
            response.status,
            response.url
        ) if "/register" in response.url else None
    )

    unique_id = uuid.uuid4().hex[:10]

    page.goto(f"{BASE_URL}/register")

    page.locator("#username").fill(f"newuser_{unique_id}")
    page.locator("#email").fill(f"newuser_{unique_id}@example.com")
    page.locator("#password").fill("Password123!")
    page.locator("#confirmPassword").fill("Password123!")

    form_status = page.locator("#registerForm").evaluate(
        """form => ({
            valid: form.checkValidity(),
            fields: Array.from(form.elements).map(element => ({
                id: element.id,
                valid: element.validity.valid,
                message: element.validationMessage
            }))
        })"""
    )

    print("FORM STATUS:", form_status)

    page.get_by_role("button", name="Register").click()

    expect(page.locator("#message")).to_contain_text(
        "Registration successful!"
    )

    access_token = page.evaluate(
        "localStorage.getItem('access_token')"
    )

    assert access_token is not None
    assert len(access_token) > 0


@pytest.mark.e2e
def test_user_login(page: Page, fastapi_server):
    """Verify login, JWT storage, and access to the protected profile."""

    account = create_test_account(page)

    page.goto(f"{BASE_URL}/login")

    page.locator("#email").fill(account["email"])
    page.locator("#password").fill(account["password"])

    page.get_by_role("button", name="Login").click()

    expect(page.locator("#message")).to_have_text(
        "Login successful!"
    )

    expect(page.locator("#profile")).to_be_visible()

    expect(page.locator("#username")).to_contain_text(
        account["username"]
    )

    expect(page.locator("#userEmail")).to_contain_text(
        account["email"]
    )

    access_token = page.evaluate(
        "localStorage.getItem('access_token')"
    )

    assert access_token is not None
    assert len(access_token) > 0


@pytest.mark.e2e
def test_registration_short_password(page: Page, fastapi_server):
    """Verify that the registration form rejects short passwords."""

    unique_id = uuid.uuid4().hex[:10]

    page.goto(f"{BASE_URL}/register")

    page.locator("#username").fill(f"shortuser_{unique_id}")
    page.locator("#email").fill(f"short_{unique_id}@example.com")
    page.locator("#password").fill("short")
    page.locator("#confirmPassword").fill("short")

    is_password_too_short = page.locator("#password").evaluate(
        "(element) => element.validity.tooShort"
    )

    assert is_password_too_short is True

    assert page.locator("#password").evaluate(
        "(element) => element.validationMessage"
    )


@pytest.mark.e2e
def test_user_login_wrong_password(page: Page, fastapi_server):
    """Verify that an incorrect password is rejected."""

    account = create_test_account(page)

    page.goto(f"{BASE_URL}/login")

    page.locator("#email").fill(account["email"])
    page.locator("#password").fill("WrongPassword123!")

    page.get_by_role("button", name="Login").click()

    expect(page.locator("#message")).to_contain_text(
        "Invalid email or password."
    )

    access_token = page.evaluate(
        "localStorage.getItem('access_token')"
    )

    assert access_token is None


@pytest.mark.e2e
def test_calculations_bread_workflow(page: Page, fastapi_server):
    """Verify Browse, Create, Read, Update, and Delete through the frontend."""

    authenticate_page(page)

    # Browse: A new account should have no calculations.
    page.get_by_role(
        "button", name="Browse Calculations"
    ).click()

    expect(page.locator("#calculationList")).to_contain_text(
        "No calculations found."
    )

    # Create: Add a calculation.
    page.locator("#createA").fill("10")
    page.locator("#createB").fill("5")
    page.locator("#createType").select_option("Add")

    page.get_by_role(
        "button", name="Create Calculation"
    ).click()

    calculation_item = page.locator(
        "#calculationList .calculation-item"
    )

    expect(calculation_item).to_contain_text("10 Add 5 = 15")

    calculation_text = calculation_item.inner_text()
    calculation_id = calculation_text.split("ID: ")[1].split(" |")[0]

    # Read: Retrieve the calculation by its ID.
    page.locator("#readId").fill(calculation_id)

    page.get_by_role(
        "button", name="Read Calculation"
    ).click()

    expect(page.locator("#readResult")).to_contain_text(
        "10 Add 5 = 15"
    )

    # Update: Change the calculation to 20 multiplied by 5.
    page.locator("#updateId").fill(calculation_id)
    page.locator("#updateA").fill("20")
    page.locator("#updateB").fill("5")
    page.locator("#updateType").select_option("Multiply")

    page.get_by_role(
        "button", name="Update Calculation"
    ).click()

    expect(page.locator("#calculationList")).to_contain_text(
        "20 Multiply 5 = 100"
    )

    # Delete: Remove the calculation.
    page.locator("#deleteId").fill(calculation_id)

    page.get_by_role(
        "button", name="Delete Calculation"
    ).click()

    expect(page.locator("#calculationList")).to_contain_text(
        "No calculations found."
    )


@pytest.mark.e2e
def test_calculation_frontend_validation(page: Page, fastapi_server):
    """Verify that the frontend rejects missing calculation inputs."""

    authenticate_page(page)

    page.get_by_role(
        "button", name="Create Calculation"
    ).click()

    expect(page.locator("#message")).to_contain_text(
        "Please enter both numbers and select an operation."
    )


@pytest.mark.e2e
def test_calculations_require_login(page: Page, fastapi_server):
    """Verify that unauthenticated users cannot browse calculations."""

    page.goto(BASE_URL)

    page.get_by_role(
        "button", name="Browse Calculations"
    ).click()

    expect(page.locator("#message")).to_contain_text(
        "Please log in before managing calculations."
    )
