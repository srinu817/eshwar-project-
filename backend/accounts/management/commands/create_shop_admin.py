from django.core.management.base import BaseCommand, CommandError
from getpass import getpass
from accounts.models import User
class Command(BaseCommand):
    help = "Create an admin or superadmin account interactively."
    def add_arguments(self, parser): parser.add_argument("--role", choices=["ADMIN", "SUPERADMIN"], default="ADMIN")
    def handle(self, *args, **options):
        username = input("Username: "); email = input("Email: "); password = getpass("Password: ")
        if User.objects.filter(username=username).exists(): raise CommandError("Username already exists")
        user = User.objects.create_user(username=username, email=email, password=password, role=options["role"], is_staff=True, is_superuser=options["role"] == "SUPERADMIN")
        self.stdout.write(self.style.SUCCESS(f"Created {user.role} account {user.username}"))
