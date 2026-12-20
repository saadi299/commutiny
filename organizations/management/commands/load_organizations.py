"""
Load the supported Canadian universities into the database.

Run:  python manage.py load_organizations

Unlike `seed`, this command runs in production: it loads only the real
organization list (no demo accounts), so members can sign up with their
organization email. It is safe to run on every deploy.
"""

from django.core.management.base import BaseCommand

from organizations.loader import load_canadian_universities


class Command(BaseCommand):
    help = "Load the supported Canadian universities, email domains and campuses."

    def handle(self, *args, **options):
        load_canadian_universities(self.stdout)
        self.stdout.write(self.style.SUCCESS("Organizations loaded."))
