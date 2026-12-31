import os
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from accounts.models import User


class Command(BaseCommand):
    help = "Create the initial Django superuser from DJANGO_SUPERUSER_* environment variables."

    def handle(self, *args, **options):
        username = os.environ.get("DJANGO_SUPERUSER_USERNAME", "").strip()
        if not username:
            raise CommandError("DJANGO_SUPERUSER_USERNAME is required.")

        existing = User.objects.filter(username=username).first()
        if existing:
            if existing.is_active and existing.is_staff and existing.is_superuser and existing.role == User.Role.SUPERADMIN:
                self.stdout.write(f"Superuser {username} already exists; no changes made.")
                return
            raise CommandError(f"User {username} already exists but is not an active configured superuser; no changes made.")

        email = os.environ.get("DJANGO_SUPERUSER_EMAIL", "").strip()
        password = os.environ.get("DJANGO_SUPERUSER_PASSWORD")
        if not email or not password:
            raise CommandError("DJANGO_SUPERUSER_EMAIL and DJANGO_SUPERUSER_PASSWORD are required for a new account.")

        try:
            User._meta.get_field("username").clean(username, None)
            User._meta.get_field("email").clean(email, None)
            validate_password(password, user=User(username=username, email=email))
        except ValidationError:
            raise CommandError("The username, email, or password does not meet the configured validation rules.")

        with transaction.atomic():
            user = User.objects.create_superuser(
                username=username,
                email=email,
                password=password,
                role=User.Role.SUPERADMIN,
            )
        self.stdout.write(self.style.SUCCESS(f"Created Django superuser {user.username}."))
