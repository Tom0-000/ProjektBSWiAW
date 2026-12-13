# Samoocena ASVS 5.0.0, poziom L1: rozdziały V6, V7, V8 (R-12)

Autor: Osoba A (aplikacja). Opisy wymagań są skrócone i własnymi słowami; numery i pełne
brzmienie trzeba zweryfikować w oficjalnym ASVS 5.0.0 przed oddaniem. Status:
**T** spełnione · **C** częściowo · **N** nie dotyczy · **X** niespełnione (świadomie).
Dowodem są testy w `tests/` (uruchamiane w CI) i wskazane pliki.

## V6 Uwierzytelnianie

| Wymaganie (skrót) | Status | Realizacja / dowód |
|---|---|---|
| Min. 8 znaków hasła (V6.2.1) | T | `MinimumLengthValidator`, `test_W14_short_password_rejected` |
| Zmiana hasła wymaga obecnego hasła (V6.2.2, V6.2.3) | T | `PasswordChangeView`, `test_W15_*` |
| Hasła nie są obcinane, brak sztucznych reguł składu (V6.2.4, V6.2.5) | T | brak wymuszania znaków specjalnych; `CommonPasswordValidator` |
| Sprawdzanie haseł ze słownika popularnych (V6.2.4) | C | lista Django (ok. 20 tys. haseł), bez sprawdzania wycieków (HIBP) |
| Ochrona przed zgadywaniem haseł (V6.1.1, V6.3.1) | T | django-axes: 5 prób, blokada 15 min dla pary IP+login; `test_W29_*` |
| Brak domyślnych kont (V6.3.2) | T | brak `django.contrib.admin`, `audit_default_accounts`, `test_W03_*` |
| Hasła haszowane silnym algorytmem (V11.4.2) | T | tylko Argon2id, `test_W02_*` |
| Drugi składnik uwierzytelniania (V6.3.3) | T | TOTP (django-otp) jako opcja, `test_R03_*`, anty-replay kodu |
| MFA obowiązkowe dla wszystkich | X | świadomie opcjonalne; ryzyko: konta bez MFA zależą od siły hasła |
| Odzyskiwanie hasła przez e-mail | N | funkcja nie istnieje (brak resetu hasła) |
| Jednakowa odpowiedź przy złym loginie i złym haśle | T | `AuthenticationForm` zwraca ten sam komunikat |
| Błędny kod MFA liczy się jako nieudane logowanie | T | `test_R03_wrong_otp_counts_towards_lockout` |

## V7 Zarządzanie sesją

| Wymaganie (skrót) | Status | Realizacja / dowód |
|---|---|---|
| Identyfikator sesji generowany losowo po stronie serwera | T | sesje Django (db), 128-bitowy losowy klucz |
| Nowa sesja po zalogowaniu (V7.2.4) | T | `test_W05_new_session_id_after_login` |
| Wylogowanie unieważnia sesję na serwerze (V7.4.1) | T | `test_W05_logout_invalidates_session_on_server` |
| Wygasanie sesji po bezczynności (V7.3.1) | T | `SESSION_COOKIE_AGE`=30 min odświeżane każdym żądaniem, `test_R11_idle_timeout_configured` |
| Bezwzględny maksymalny czas sesji (V7.3.2) | T | 8 h, `SecurityEventsMiddleware`, `test_R11_absolute_timeout_logs_out` |
| Ponowne uwierzytelnienie przy wrażliwych operacjach (V7.5.1) | T | zmiana hasła, e-maila, włączenie/wyłączenie MFA wymagają hasła; `test_R11_email_change_requires_password` |
| Ciasteczka Secure, HttpOnly, SameSite (V3.3.x) | T | `test_W04_session_cookie_flags` |
| Unieważnianie innych sesji po zmianie hasła | C | Django unieważnia hash sesji innych urządzeń po zmianie hasła (`SessionAuthenticationHash`); brak widoku „aktywne sesje” |
| Użytkownik widzi i kończy własne aktywne sesje | X | niezaimplementowane, ryzyko niskie przy 30 min timeoutu |

## V8 Autoryzacja

| Wymaganie (skrót) | Status | Realizacja / dowód |
|---|---|---|
| Kontrola dostępu egzekwowana po stronie serwera (V8.2.1) | T | `login_required`, `get_owned_or_403`, `test_W07_*` |
| Dostęp do konkretnych obiektów tylko dla właściciela, brak IDOR (V8.2.2, V8.3.1) | T | `test_W07_other_user_cannot_*` |
| Autor brany z sesji, nie z danych formularza | T | `test_W07_author_cannot_be_spoofed` |
| Zmiany stanu tylko metodą POST + CSRF | T | `test_W06_*` |
| Odmowa dostępu jest logowana | T | `SecurityEventsMiddleware`, `test_W30_access_denied_logged` |
| Role uprzywilejowane (admin, moderator) | N | aplikacja ich nie ma; brak panelu admina |
| Domyślna odmowa (deny by default) dla nowych widoków | C | zależy od dyscypliny: nowy widok wymaga ręcznie `@login_required`; brak globalnego middleware |
| Odczyt postów publiczny | T | decyzja projektowa: lista i szczegóły postów są publiczne (tylko do odczytu) |

## Wnioski

Największe luki: brak obowiązkowego MFA, brak listy aktywnych sesji, brak globalnego
„deny by default” dla widoków. Pozostałe punkty L1 w V6, V7, V8 są spełnione i objęte testami.
