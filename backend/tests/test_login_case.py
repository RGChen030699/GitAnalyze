"""Admin sign-in (AUTH9): the username ignores case; the password does not."""

import pytest
from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from django.test import Client

PASSWORD = "Case-Sensitive-Pass-42"


@pytest.fixture
def maintainer() -> User:
    return User.objects.create_superuser("Admin6983", "a@example.com", PASSWORD)


@pytest.mark.django_db
@pytest.mark.parametrize("typed", ["Admin6983", "admin6983", "ADMIN6983", "aDmIn6983"])
def test_AUTH9_username_ignores_case(maintainer: User, typed: str) -> None:
    assert authenticate(username=typed, password=PASSWORD) == maintainer


@pytest.mark.django_db
@pytest.mark.parametrize("typed", ["case-sensitive-pass-42", "CASE-SENSITIVE-PASS-42"])
def test_AUTH9_password_is_still_case_sensitive(maintainer: User, typed: str) -> None:
    assert authenticate(username="admin6983", password=typed) is None


@pytest.mark.django_db
def test_AUTH9_admin_login_page_accepts_a_lowercase_username(
    client: Client, maintainer: User
) -> None:
    response = client.post(
        "/admin/login/?next=/admin/",
        {"username": "admin6983", "password": PASSWORD, "next": "/admin/"},
    )

    assert response.status_code == 302
    assert response["Location"] == "/admin/"


@pytest.mark.django_db
def test_AUTH9_if_two_names_differ_only_by_case_the_exact_one_wins() -> None:
    upper = User.objects.create_user("Yue", password="pass-upper-123")
    User.objects.create_user("yue", password="pass-lower-123")

    assert authenticate(username="Yue", password="pass-upper-123") == upper
    assert authenticate(username="YUE", password="pass-upper-123") is None  # ambiguous: refuse


@pytest.mark.django_db
def test_AUTH9_unknown_or_inactive_users_cannot_sign_in(maintainer: User) -> None:
    assert authenticate(username="nobody", password=PASSWORD) is None
    maintainer.is_active = False
    maintainer.save()
    assert authenticate(username="admin6983", password=PASSWORD) is None
