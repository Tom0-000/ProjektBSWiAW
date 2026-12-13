# Decyzje bezpieczeństwa

| Decyzja | Dlaczego | Wymagania |
|---|---|---|
| Django zamiast mikroframeworka | Wbudowane CSRF, ORM, autoescape, rotacja sesji, walidatory haseł. Mniej własnego kodu to mniej błędów | W-05…W-10, W-14, W-15 |
| Argon2id jako jedyny hasher | Rekomendacja OWASP, odporny na ataki GPU | W-02 |
| Brak panelu `django.contrib.admin` | Brak domyślnego konta i mniejsza powierzchnia ataku | W-03 |
| Sesje w bazie danych (nie JWT) | Wylogowanie naprawdę unieważnia sesję po stronie serwera. Bez JWT nie dotyczy nas WC-03 | W-05, WC-03 |
| Brak WebSocketów, uploadu plików i API cross-origin | Świadome ograniczenie zakresu: nie dotyczą nas WC-01, WC-02, WC-04 | WC-01…04 |
| Wszystkie zmiany danych przez POST + `require_POST` | Ochrona CSRF działa tylko dla metod niebezpiecznych | W-06 |
| `get_owned_or_403()` w każdym widoku edycji i usuwania; autor brany z sesji, nie z formularza | Ochrona przed IDOR i podszyciem się pod autora | W-07 |
| Zakaz `|safe`, `mark_safe`, inline JS i CSS | Ochrona przed XSS i przygotowanie pod CSP bez `unsafe-inline` | W-08, R-04 |
| TLS kończony na reverse proxy (Caddy, później ALB) | Automatyczne certyfikaty. Aplikacja nie jest dostępna bezpośrednio z sieci | W-11, W-22 |
| Kontener jako użytkownik `app` (UID 10001), `.git` i `.env` w `.dockerignore` | Ograniczenie skutków RCE, brak wycieku kodu i sekretów | R-07, W-17, W-12 |
| Gitleaks w pre-commit i w CI | Sekret zatrzymany przed commitem. Repo jest publiczne, więc wyciek byłby natychmiastowy | W-12, W-28 |
| Dostęp do EC2 przez SSM Session Manager zamiast SSH | Port 22 zamknięty | W-31 |
| RDS bez publicznego IP, SG tylko z SG aplikacji | Baza nieosiągalna z internetu | W-19 |
| django-axes: blokada pary IP + login po 5 błędnych próbach na 15 min | Blokada samego IP uderzałaby w użytkowników za NAT, a samego loginu pozwalałaby wyłączyć cudze konto z dowolnego IP. Para ogranicza oba skutki | W-29 |
| Logger `security` (logowania, błędy, blokady, 403, zmiany MFA/e-maila) | Format: czas, zdarzenie, użytkownik, IP. Nie logujemy haseł ani kodów; znaki nowej linii w loginach są usuwane (log forging) | W-30 |
| Prawdziwe IP z `X-Forwarded-For` tylko przy `DJANGO_TRUSTED_PROXY_COUNT` > 0, bierzemy N-ty wpis od prawej | Lewe wpisy klient może sfałszować. Caddy=1, ALB=1, ALB+Caddy=2. Zła wartość = podszywanie się pod IP, więc domyślnie 0 | W-29, W-30 |
| Strony 403/404/500 bez szczegółów technicznych, `DEBUG=False` domyślnie, `/.git` zwraca 404 (WhiteNoise i Caddy nie serwują ukrytych plików) | Brak wycieków | W-17 |
| Logowanie przez POST, sesja w ciasteczku HttpOnly | Brak haseł i tokenów w URL | W-18 |
| Sesja: 30 min bezczynności, 8 h bezwzględnie | Skraca okno przejęcia sesji | R-11 |
| Zmiana hasła, e-maila i MFA wymaga podania hasła | Przejęta sesja nie wystarcza do przejęcia konta | R-11 |
| CSP: `default-src 'none'`, `script-src 'self'`, bez `unsafe-inline` | Ogranicza skutki XSS. Dlatego brak inline JS/CSS i QR jako `data:` obraz | R-04 |
| MFA TOTP opcjonalne, kod w tym samym formularzu logowania; kod nie może być użyty dwa razy, opóźnienie po błędnym kodzie | Prostota i anty-replay. Błędny kod liczy się do blokady axes | R-03 |
