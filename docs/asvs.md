# Samoocena ASVS 5.0.0, poziom L1: rozdziały V6, V7, V8 (R-12)

Autor: Osoba A (aplikacja). Opisy wymagań są skrócone i własnymi słowami. Numery z rozdziałów
V6, V7 i V8 sprawdzone z oficjalnym ASVS 5.0.0 (OWASP, wersja v5.0.0), numery V3 i V11 nie. Status:
**T** spełnione · **C** częściowo · **N** nie dotyczy · **X** niespełnione (świadomie).
Dowodem są testy w `tests/` (uruchamiane w CI) i wskazane pliki.

## V6 Uwierzytelnianie

| Wymaganie (skrót) | Status | Realizacja / dowód |
|---|---|---|
| Min. 8 znaków hasła (V6.2.1) | T | `MinimumLengthValidator`, `test_W14_short_password_rejected` |
| Zmiana hasła wymaga obecnego hasła (V6.2.2, V6.2.3) | T | `PasswordChange` z `accounts/views.py` (dziedziczy po `PasswordChangeView`, dodatkowo zapisuje w logu zdarzenie `password_changed`), `test_W15_*` |
| Hasła dowolnego składu, sprawdzane dokładnie tak, jak podano (V6.2.5, V6.2.8) | T | brak wymuszania znaków specjalnych w `AUTH_PASSWORD_VALIDATORS`; formularze Django nie obcinają ani nie zmieniają haseł |
| Sprawdzanie haseł ze słownikiem popularnych (V6.2.4) | T | `CommonPasswordValidator` (lista ok. 20 tys. haseł, wymagane minimum to 3000), `test_W14_common_password_rejected`. Sprawdzanie wycieków (V6.2.12) to wymaganie L2, poza zakresem L1 |
| Ochrona przed zgadywaniem haseł (V6.1.1, V6.3.1) | T | django-axes: 5 prób, blokada 15 min dla pary IP+login, opisane w `docs/security-decisions.md`; `test_W29_*` |
| Pola haseł są maskowane (V6.2.6) | T | wszystkie pola haseł (logowanie, rejestracja, zmiana hasła, konto, MFA) mają `type="password"`, sprawdzone w teście jednorazowym na 6 stronach |
| Wklejanie i menedżery haseł działają (V6.2.7) | T | brak jakiegokolwiek kodu blokującego wklejanie (`git grep -i paste` w `static/`, `templates/`, `accounts/`, `posts/` daje pusty wynik); jedyny JS (`static/js/app.js`) obsługuje tylko potwierdzenie usuwania |
| Brak haseł startowych i kodów aktywacyjnych (V6.4.1) | N | aplikacja ich nie generuje: użytkownik sam ustawia hasło przy rejestracji, nie ma wysyłki e-maili ani kont tworzonych przez administratora |
| Brak pytań pomocniczych i podpowiedzi do hasła (V6.4.2) | T | brak takich pól w modelach i formularzach (`git grep -iE "hint|secret question"` w `accounts/`, `posts/`, `templates/`, `config/` daje pusty wynik) |
| Brak domyślnych kont (V6.3.2) | T | brak `django.contrib.admin`, `audit_default_accounts`, `test_W03_*` |
| Hasła haszowane silnym algorytmem (V11.4.2) | T | tylko Argon2id, `test_W02_*` |
| Drugi składnik uwierzytelniania (V6.3.3, L2) | C | TOTP (django-otp) jest dostępny dla każdego konta, ale nie jest wymagany; `test_R03_*` |
| Kod TOTP można użyć tylko raz (V6.5.1, L2) | T | zabezpieczenie przed ponownym użyciem kodu w django-otp, `test_R03_otp_code_cannot_be_replayed` |
| MFA obowiązkowe dla wszystkich (V6.3.3, L2) | X | świadomie opcjonalne; ryzyko: konta bez MFA zależą od siły hasła |
| Odzyskiwanie hasła przez e-mail | N | funkcja nie istnieje (brak resetu hasła) |
| Jednakowa odpowiedź przy złym loginie i złym haśle (V6.3.8, L3) | C | `AuthenticationForm` zwraca ten sam komunikat dla złego loginu i hasła. Zły kod MFA ma jednak osobny komunikat, który ujawnia, że hasło było poprawne (ryzyko ograniczone blokadą axes) |
| Błędny kod MFA liczy się jako nieudane logowanie | T | `test_R03_wrong_otp_counts_towards_lockout` |

## V7 Zarządzanie sesją

| Wymaganie (skrót) | Status | Realizacja / dowód |
|---|---|---|
| Weryfikacja sesji tylko po stronie serwera (V7.2.1) | T | sesje w bazie (`django_session`), w ciasteczku jest tylko losowy identyfikator; podrobiony `sessionid` kończy się przekierowaniem na logowanie (sprawdzone testem jednorazowym) |
| Identyfikator sesji losowy i generowany po stronie serwera (V7.2.2, V7.2.3) | T | sesje Django (db), 32-znakowy klucz z generatora losowego `secrets` |
| Nowa sesja po zalogowaniu (V7.2.4) | T | `test_W05_new_session_id_after_login` |
| Wylogowanie unieważnia sesję na serwerze (V7.4.1) | T | `test_W05_logout_invalidates_session_on_server` |
| Wygasanie sesji po bezczynności (V7.3.1) | T | `SESSION_COOKIE_AGE`=30 min odświeżane każdym żądaniem, `test_R11_idle_timeout_configured` |
| Bezwzględny maksymalny czas sesji (V7.3.2) | T | 8 h, `SecurityEventsMiddleware`, `test_R11_absolute_timeout_logs_out` |
| Ponowne uwierzytelnienie przy wrażliwych operacjach (V7.5.1) | T | zmiana hasła, e-maila, włączenie/wyłączenie MFA wymagają hasła; `test_R11_email_change_requires_password` |
| Ciasteczka Secure, HttpOnly, SameSite (V3.3.x) | T | `test_W04_session_cookie_flags` |
| Wyłączenie lub usunięcie konta kończy jego sesje (V7.4.2) | T | Django przy każdym żądaniu odczytuje użytkownika z bazy: po `is_active=False` lub usunięciu konta stara sesja przekierowuje na logowanie (sprawdzone testem jednorazowym). Aplikacja nie ma panelu admina, więc takie zmiany robi się tylko w bazie |
| Unieważnianie innych sesji po zmianie danych logowania (V7.4.3, L2) | C | po zmianie hasła Django samo unieważnia sesje innych urządzeń (odcisk hasła w sesji); zmiana e-maila i włączenie lub wyłączenie MFA nie kończą innych sesji |
| Użytkownik widzi i kończy własne aktywne sesje (V7.5.2, L2) | X | niezaimplementowane, ryzyko niskie przy 30 min timeoutu |

## V8 Autoryzacja

| Wymaganie (skrót) | Status | Realizacja / dowód |
|---|---|---|
| Dokumentacja zasad dostępu (V8.1.1) | T | tabela „Zasady dostępu” poniżej: kto może wykonać którą funkcję i na jakich danych |
| Kontrola dostępu egzekwowana po stronie serwera (V8.2.1) | T | `login_required`, `get_owned_or_403`, `test_W07_*` |
| Dostęp do konkretnych obiektów tylko dla właściciela, brak IDOR (V8.2.2, V8.3.1) | T | `test_W07_other_user_cannot_*` |
| Autor brany z sesji, nie z danych formularza | T | `test_W07_author_cannot_be_spoofed` |
| Zmiany stanu tylko metodą POST + CSRF | T | `test_W06_*` |
| Odmowa dostępu jest logowana | T | `SecurityEventsMiddleware`, `test_W30_access_denied_logged` |
| Role uprzywilejowane (admin, moderator) | N | aplikacja ich nie ma; brak panelu admina |
| Domyślna odmowa (deny by default) dla nowych widoków | C | zależy od dyscypliny: nowy widok wymaga ręcznie `@login_required`; brak globalnego middleware |
| Odczyt postów publiczny | T | decyzja projektowa: lista i szczegóły postów są publiczne (tylko do odczytu) |

## Zasady dostępu (V8.1.1)

Role: **gość** (niezalogowany) i **użytkownik** (zalogowany). Nie ma administratora ani moderatora.

| Funkcja | Gość | Użytkownik | Zasada danych |
|---|---|---|---|
| Lista i szczegóły postów, komentarze (odczyt) | tak | tak | publiczne, tylko odczyt |
| Rejestracja, logowanie | tak | tak | — |
| Dodanie posta lub komentarza | nie (przekierowanie na logowanie) | tak | autor jest brany z sesji, nie z formularza |
| Edycja i usunięcie posta lub komentarza | nie | tylko własnego | cudzy obiekt → 403 (`get_owned_or_403`), POST + CSRF |
| Konto: zmiana hasła, e-maila, włączenie lub wyłączenie MFA | nie | tylko własnego konta | wymaga podania obecnego hasła |

Każda odmowa jest zapisywana w logu zdarzeń bezpieczeństwa (`access_denied`, W-30).

## Wnioski

Największe luki: brak obowiązkowego MFA (V6.3.3), brak listy aktywnych sesji (V7.5.2), brak
globalnego „deny by default” dla widoków oraz komunikat przy złym kodzie MFA, który ujawnia
poprawność hasła (V6.3.8). Większość punktów T ma test w `tests/`, a pozostałe wskazują kod lub komendę. Wymagania L1 z V6, V7
i V8 zostały ocenione na podstawie oficjalnej listy ASVS 5.0.0; dla V6.2.6, V7.2.1 i V7.4.2
wykonano dodatkowo jednorazowe testy sprawdzające (nie zapisane w repozytorium).
