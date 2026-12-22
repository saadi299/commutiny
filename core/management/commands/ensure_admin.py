"""
Create the first admin account from environment variables.

Run:  ADMIN_USERNAME=admin ADMIN_PASSWORD=... python manage.py ensure_admin

Free hosts often have no shell for `createsuperuser`, so this runs on every
deploy. It never changes an account that already exists.
"""

import os

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Create an admin from ADMIN_USERNAME and ADMIN_PASSWORD if it does not exist."

    def handle(self, *args, **options):
        username = os.environ.get("ADMIN_USERNAME", "").strip()
        password = os.environ.get("ADMIN_PASSWORD", "")
        if not username or not password:
            self.stdout.write("ADMIN_USERNAME or ADMIN_PASSWORD is not set; no admin created.")
            return
        user_model = get_user_model()
        if user_model.objects.filter(username=username).exists():
            self.stdout.write("Admin account name already exists; nothing changed.")
            return
        user_model.objects.create_superuser(username=username, password=password)
        self.stdout.write(self.style.SUCCESS("Admin account created."))
