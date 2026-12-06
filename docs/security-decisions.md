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
