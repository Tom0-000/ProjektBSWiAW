
# [W-03] Dowód braku domyślnych kont.
#
# Uruchomic na produkcji:  python manage.py audit_default_accounts
# Sprawdza, czy którekolwiek konto ma hasło z listy typowych domyślnych haseł albo hasło równe nazwie użytkownika (admin/admin, test/test). Kod wyjścia != 0, jeśli coś znaleziono — nadaje się też do CI / smoke testu po wdrożeniu.

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError

DEFAULT_PASSWORDS = [
    "admin", "administrator", "root", "test", "password", "haslo", "changeme",
    "123456", "12345678", "qwerty", "admin123", "password123", "test123", "letmein",
]


class Command(BaseCommand):
    help = "Wykrywa konta z domyślnymi/trywialnymi hasłami."

    def handle(self, *args, **options):
        found = []
        for user in get_user_model().objects.all():
            candidates = DEFAULT_PASSWORDS + [user.username, user.username.lower()]
            if any(user.check_password(pw) for pw in candidates):
                found.append(user.username)
        if found:
            raise CommandError(f"Konta z domyślnym hasłem: {', '.join(found)}")
        self.stdout.write(self.style.SUCCESS("OK: brak kont z domyślnymi hasłami."))
