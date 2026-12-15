"""End-to-end smoke test: the real pages in a real browser, against the real API.

Covers the paths a visitor and a maintainer take: rankings load from the API, the theme button
works, the Admin button points at the maintainer login, visitors are kept out of the admin, and a
maintainer can sign in and see the watch list.
"""

import os
from collections.abc import Iterator

import pytest
from playwright.sync_api import Browser, Page, expect, sync_playwright

SITE = os.environ.get("E2E_SITE", "http://127.0.0.1:8766")
BACKEND = os.environ.get("E2E_BACKEND", "http://127.0.0.1:8000")
SEEDED = ["django/django", "pallets/flask", "psf/requests", "anthropics/skills"]


@pytest.fixture(scope="session")
def browser() -> Iterator[Browser]:
    with sync_playwright() as p:
        browser = p.chromium.launch()
        yield browser
        browser.close()


@pytest.fixture
def page(browser: Browser) -> Iterator[Page]:
    context = browser.new_context(viewport={"width": 1280, "height": 900})
    page = context.new_page()
    errors: list[str] = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    yield page
    context.close()
    assert errors == [], f"JavaScript errors on the page: {errors}"


def test_E2E_home_page_lists_ranked_repositories_from_the_api(page: Page) -> None:
    page.goto(SITE + "/")

    rows = page.locator("#tbody tr")
    expect(rows.first).to_contain_text("django/django")
    for name in SEEDED:
        expect(page.locator("#tbody")).to_contain_text(name)


def test_E2E_theme_button_switches_mode_and_label(page: Page) -> None:
    page.goto(SITE + "/")
    page.evaluate("localStorage.setItem('ga-theme', 'light')")
    page.reload()

    page.click("#themeBtn")

    expect(page.locator("html")).to_have_attribute("data-theme", "dark")
    expect(page.locator("#themeBtn")).to_contain_text("Light mode")


def test_E2E_admin_button_opens_the_maintainer_login(page: Page) -> None:
    page.goto(SITE + "/")

    link = page.locator("#adminLink")
    expect(link).to_have_text("Admin")
    expect(link).to_have_attribute("href", "https://gitanalyze-backend.vercel.app/admin/")


def test_E2E_visitors_are_sent_to_the_admin_sign_in(page: Page) -> None:
    page.goto(BACKEND + "/admin/repositories/repository/")

    expect(page).to_have_url(BACKEND + "/admin/login/?next=/admin/repositories/repository/")
    expect(page.locator("h1")).to_have_text("Admin sign-in")


@pytest.mark.skipif(not os.environ.get("E2E_ADMIN_PASSWORD"), reason="needs E2E_ADMIN_PASSWORD")
def test_E2E_maintainer_signs_in_and_sees_the_watch_list(page: Page) -> None:
    page.goto(BACKEND + "/admin/login/?next=/admin/repositories/repository/")

    page.fill("#id_username", "e2e-maintainer")
    page.fill("#id_password", os.environ["E2E_ADMIN_PASSWORD"])
    page.click("input[type=submit]")

    expect(page.locator("#result_list")).to_contain_text("pallets/flask")
    expect(page.locator("#user-tools")).to_contain_text("e2e-maintainer")
