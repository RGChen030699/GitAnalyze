"""Admin sign-in where the username ignores case and the password doesn't (AUTH9)."""

from typing import Any

from django.contrib.auth import get_user_model
from django.contrib.auth.backends import ModelBackend
from django.contrib.auth.base_user import AbstractBaseUser
from django.http import HttpRequest


class CaseInsensitiveUsernameBackend(ModelBackend):
    """Like Django's ModelBackend, but "admin6983" finds "Admin6983".

    If two accounts differ only by case, only the exact spelling signs in, so the match is
    never a guess.
    """

    def authenticate(
        self,
        request: HttpRequest | None,
        username: str | None = None,
        password: str | None = None,
        **kwargs: Any,
    ) -> AbstractBaseUser | None:
        user_model = get_user_model()
        username = username or kwargs.get(user_model.USERNAME_FIELD)
        if not username or password is None:
            return None
        user = self._find(username)
        if user is None:
            user_model().set_password(password)  # same time cost as a real check
            return None
        if user.check_password(password) and self.user_can_authenticate(user):
            return user
        return None

    def _find(self, username: str) -> AbstractBaseUser | None:
        user_model = get_user_model()
        lookup = {f"{user_model.USERNAME_FIELD}__iexact": username}
        matches = list(user_model._default_manager.filter(**lookup)[:10])
        exact = [user for user in matches if user.get_username() == username]
        if exact:
            return exact[0]
        return matches[0] if len(matches) == 1 else None
