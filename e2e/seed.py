"""Seeds a small fixed watch list and one maintainer account for the end-to-end test.

Refuses to run when DATABASE_URL is set, so it can never write to the hosted (Neon) database.
The maintainer password comes from E2E_ADMIN_PASSWORD; CI makes a random one for each run.
"""

import os
import sys
from datetime import timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

if os.environ.get("DATABASE_URL"):
    sys.exit("Refusing to seed: DATABASE_URL is set, and that is the hosted database.")

import django  # noqa: E402

django.setup()

from django.contrib.auth.models import User  # noqa: E402
from django.utils import timezone  # noqa: E402
from repositories.models import Repository  # noqa: E402

REPOS = [  # full name, stars, language, status
    ("django/django", 82000, "Python", "Active"),
    ("pallets/flask", 69000, "Python", "Active"),
    ("psf/requests", 52000, "Python", "Slowing"),
    ("anthropics/skills", 31000, "Python", "Active"),
]
MAINTAINER = "e2e-maintainer"


def seed_repositories() -> None:
    now = timezone.now()
    for index, (full_name, stars, language, status) in enumerate(REPOS):
        Repository.objects.update_or_create(
            full_name=full_name,
            defaults={
                "github_id": 900_000 + index,
                "owner_login": full_name.split("/")[0],
                "owner_type": "Organization",
                "archived": False,
                "stargazers_count": stars,
                "forks_count": stars // 10,
                "open_issues_count": 10,
                "language": language,
                "status": status,
                "pushed_at": now - timedelta(days=1),
                "source": f"/repos/{full_name}",
                "fetched_at": now,
                "ranked_at": now,
                "raw": {},
            },
        )


def seed_maintainer() -> None:
    password = os.environ.get("E2E_ADMIN_PASSWORD")
    if not password:
        return  # the sign-in test skips without it
    user, _ = User.objects.get_or_create(username=MAINTAINER)
    user.is_staff = user.is_superuser = True
    user.set_password(password)
    user.save()


if __name__ == "__main__":
    seed_repositories()
    seed_maintainer()
    print(f"Seeded {len(REPOS)} repositories.")
