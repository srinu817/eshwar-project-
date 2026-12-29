from django.core.management.base import BaseCommand
from django.utils.text import slugify
from categories.models import Category

class Command(BaseCommand):
    help = "Create the standard Suresh mutton categories if they are missing."
    names = ["Fresh Mutton", "Boneless Mutton", "Mutton Curry Cut", "Mutton Keema", "Mutton Liver", "Mutton Biryani Cut", "Mutton Special Cuts"]
    def handle(self, *args, **options):
        for name in self.names:
            Category.objects.get_or_create(slug=slugify(name), defaults={"name": name, "active": True})
        self.stdout.write(self.style.SUCCESS("Suresh product categories are ready."))
