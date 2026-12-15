"""Admin look (admin-auth AUTH8): the maintainer admin uses GitAnalyze's design tokens, logo and
fonts, and keeps Django's light/dark button."""

import re
from pathlib import Path

import pytest
from django.conf import settings
from django.contrib.auth.models import User
from django.test import Client

REPO_ROOT = Path(__file__).resolve().parents[2]
ADMIN_CSS = REPO_ROOT / "backend" / "static" / "gitanalyze" / "admin.css"
FRONTEND_INDEX = REPO_ROOT / "frontend" / "index.html"


def token_block(css: str, selector: str) -> dict[str, str]:
    start = css.index(selector + "{")
    body = css[start + len(selector) + 1 : css.index("}", start)]
    return dict(re.findall(r"(--[\w-]+):\s*(#[0-9A-Fa-f]{6})", body))


@pytest.mark.django_db
def test_AUTH8_login_page_is_branded_gitanalyze(client: Client) -> None:
    html = client.get("/admin/login/").content.decode()

    assert "<title>Log in | GitAnalyze admin</title>" in html
    assert "Django administration" not in html
    assert "gitanalyze/admin.css" in html


@pytest.mark.django_db
def test_AUTH8_login_page_has_the_sites_light_dark_button(client: Client) -> None:
    html = client.get("/admin/login/").content.decode()

    assert 'id="themeBtn"' in html
    assert ">Dark mode<" in html
    assert "gitanalyze/admin-theme.js" in html
    assert 'class="theme-toggle"' not in html  # Django's 3-way button is replaced


@pytest.mark.django_db
def test_AUTH8_login_page_has_a_back_button_to_the_dashboard(client: Client) -> None:
    html = client.get("/admin/login/").content.decode()

    assert f'class="ga-back" href="{settings.FRONTEND_ORIGIN}/"' in html
    assert ">Back<" in html


@pytest.mark.django_db
def test_AUTH8_login_page_says_who_signs_in(client: Client) -> None:
    html = client.get("/admin/login/").content.decode()

    assert "<h1>Admin sign-in</h1>" in html
    assert (
        "Authorized users only. If you are not an authorized user, please return to the dashboard."
        in html
    )


@pytest.mark.django_db
def test_AUTH8_admin_stylesheet_is_served(client: Client) -> None:
    response = client.get("/static/gitanalyze/admin.css")

    assert response.status_code == 200


@pytest.mark.parametrize("selector", [":root", ':root[data-theme="dark"]'], ids=["light", "dark"])
def test_AUTH8_admin_colours_match_the_site_tokens(selector: str) -> None:
    site = token_block(FRONTEND_INDEX.read_text(), selector)
    admin = token_block(ADMIN_CSS.read_text(), selector)

    for name in (
        "--bg",
        "--surface",
        "--surface-2",
        "--line",
        "--ink",
        "--ink-2",
        "--ink-3",
        "--accent",
        "--accent-ink",
        "--bad",
    ):
        assert admin.get(name) == site[name], name


@pytest.mark.django_db
def test_AUTH8_view_site_goes_to_the_dashboard(client: Client) -> None:
    client.force_login(User.objects.create_superuser("yue", "y@example.com", "a-long-test-pass"))

    html = client.get("/admin/").content.decode()

    assert f'href="{settings.FRONTEND_ORIGIN}/"' in html


@pytest.mark.django_db
def test_AUTH8_the_admin_says_repositories(client: Client) -> None:
    client.force_login(User.objects.create_superuser("yue", "y@example.com", "a-long-test-pass"))

    html = client.get("/admin/repositories/repository/").content.decode()

    assert "Repositories" in html
    assert "Repositorys" not in html


@pytest.mark.django_db
def test_AUTH8_login_bar_ends_like_the_dashboards_theme_then_admin(client: Client) -> None:
    html = client.get("/admin/login/").content.decode()

    theme = html.index('id="themeBtn"')
    admin_btn = html.index('id="adminLink"')
    assert theme < admin_btn
    assert 'aria-current="page"' in html[admin_btn - 200 : admin_btn + 200]
    assert 'class="ga-tag"' not in html  # "Admin" shows once, on the button


def test_AUTH8_admin_button_on_the_login_page_uses_the_accent_fill() -> None:
    css = ADMIN_CSS.read_text()
    rule = re.search(r"#header a#adminLink\{([^}]*)\}", css)

    assert rule is not None
    assert "background:var(--accent)" in rule.group(1)
    assert "color:var(--accent-ink)" in rule.group(1)
