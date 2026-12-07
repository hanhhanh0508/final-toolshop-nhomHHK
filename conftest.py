"""Shared pytest fixtures for Toolshop Automation (Nhom HHK).

- URLs are loaded strictly from BASE_URL, API_URL, and ROUTE_PREFIX.
- Playwright test id attribute ('data-test') is configured here, never in pytest.ini.
- Provides reusable API and authenticated browser fixtures for PROD and BUGGY.
"""
import json
import os
import re
import secrets
import string
import uuid
from pathlib import Path

import pytest
from playwright.sync_api import APIRequestContext, Playwright, expect

from pages.base_page import BasePage
from pages.login_page import LoginPage


def _load_dotenv(path: Path = Path(__file__).with_name(".env")) -> None:
    """Read KEY=VALUE pairs from .env without overriding existing shell variables."""
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip())


_load_dotenv()


def _require_env(name: str) -> str:
    value = os.getenv(name, "").rstrip("/")
    if not value:
        raise pytest.UsageError(
            f"{name} is not set. Copy .env.example to .env or export {name} in the shell."
        )
    return value


@pytest.fixture(scope="session")
def base_url() -> str:
    return _require_env("BASE_URL")


@pytest.fixture(scope="session")
def api_url() -> str:
    return _require_env("API_URL")


@pytest.fixture(scope="session", autouse=True)
def configure_playwright(playwright: Playwright) -> None:
    playwright.selectors.set_test_id_attribute("data-test")
    expect.set_options(timeout=15_000)
    BasePage.route_prefix = os.getenv("ROUTE_PREFIX", "")


@pytest.fixture(scope="session")
def api(playwright: Playwright, api_url: str) -> APIRequestContext:
    context = playwright.request.new_context(
        base_url=api_url,
        extra_http_headers={"Accept": "application/json"},
    )
    try:
        yield context
    finally:
        context.dispose()


def strong_password() -> str:
    alphabet = string.ascii_letters + string.digits
    return "Qa!" + "".join(secrets.choice(alphabet) for _ in range(10)) + "1a"


def new_email() -> str:
    return f"qa-{uuid.uuid4().hex[:12]}@example.com"


def register_user(api: APIRequestContext, email: str, password: str):
    """Register a fresh user supporting both PROD (nested address) and BUGGY (flat address)."""
    payload = {
        "first_name": "QA",
        "last_name": "Bot",
        "address": {
            "street": "1 Test St",
            "city": "Hanoi",
            "state": "HN",
            "country": "VN",
            "postal_code": "100000",
        },
        "phone": "0123456789",
        "dob": "1995-01-01",
        "password": password,
        "email": email,
    }
    response = api.post("/users/register", data=payload)
    if response.status == 422 and "address" in response.json():
        legacy = {
            **payload,
            "address": "1 Test St",
            "city": "Hanoi",
            "state": "HN",
            "country": "VN",
            "postcode": "100000",
        }
        response = api.post("/users/register", data=legacy)
    return response


@pytest.fixture(scope="session")
def test_user(api: APIRequestContext) -> dict:
    email, password = new_email(), strong_password()
    response = register_user(api, email, password)
    if response.status != 201:
        pytest.fail(f"User registration failed: HTTP {response.status}")
    return {"email": email, "password": password, "id": response.json()["id"]}


@pytest.fixture(scope="session")
def auth_token(api: APIRequestContext, test_user: dict) -> str:
    response = api.post(
        "/users/login",
        data={"email": test_user["email"], "password": test_user["password"]},
    )
    if response.status != 200:
        pytest.fail(f"Login failed: HTTP {response.status}")
    return response.json()["access_token"]


@pytest.fixture(scope="session")
def auth_headers(auth_token: str) -> dict:
    return {"Authorization": f"Bearer {auth_token}"}


@pytest.fixture(scope="session")
def _authenticated_state(browser, browser_context_args, base_url: str, test_user: dict,
                         tmp_path_factory) -> dict:
    """Log in once per worker; keep sessionStorage separate from storage_state."""
    path = tmp_path_factory.mktemp("auth") / "state.json"
    context = browser.new_context(**{**browser_context_args, "base_url": base_url})
    try:
        page = context.new_page()
        LoginPage(page).open().login(test_user["email"], test_user["password"])
        expect(page).to_have_url(re.compile(r"/account$"))
        context.storage_state(path=str(path))
        return {
            "storage_state": str(path),
            "origin": page.evaluate("() => location.origin"),
            "session_storage": page.evaluate("() => Object.fromEntries(Object.entries(sessionStorage))"),
        }
    finally:
        context.close()


@pytest.fixture(scope="session")
def auth_state(_authenticated_state: dict) -> str:
    """Public contract: path to cookies/localStorage, reusable by Huyen's tests."""
    return _authenticated_state["storage_state"]


@pytest.fixture
def logged_in_page(new_context, auth_state: str, _authenticated_state: dict):
    """Fresh context per test; restore BUGGY sessionStorage before application code."""
    context = new_context(storage_state=auth_state)
    snapshot = json.dumps({
        "origin": _authenticated_state["origin"],
        "entries": _authenticated_state["session_storage"],
    })
    context.add_init_script("""(snapshot => {
        if (location.origin === snapshot.origin) {
            for (const [key, value] of Object.entries(snapshot.entries)) {
                sessionStorage.setItem(key, value);
            }
        }
    })(""" + snapshot + ");")
    return context.new_page()


@pytest.fixture
def new_cart(api: APIRequestContext) -> str:
    """Create a separate cart per test; missing BUGGY /carts is an environment error."""
    response = api.post("/carts")
    if response.status != 201:
        pytest.fail(
            f"POST /carts expected 201, got {response.status}. "
            "If BUGGY does not provide /carts, classify this as an environment difference, not a bug."
        )
    return response.json()["id"]
