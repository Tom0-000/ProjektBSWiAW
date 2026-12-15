# Wyniki skanów (W-32)

Pliki w tym katalogu pochodzą z workflow **Skany produkcji**
([`scans.yml`](../../.github/workflows/scans.yml)): *Actions → Skany produkcji →
Run workflow*, potem pobrać artefakt `scan-results` i wrzucić pliki tutaj przez PR.

| Plik | Co pokazuje | Wymaganie |
|---|---|---|
| `W-11-https-sslscan.txt` | przekierowanie HTTP→HTTPS, protokoły TLS, szyfry, certyfikat | W-11 |
| `W-16-W-17-headers-git.txt` | nagłówki bezpieczeństwa, `/.git/config` → 404, `/.env` → 403 (blokuje WAF, R-01), strona 404 bez stack trace | W-16, W-17, R-01 |
| `W-31-nmap-top1000.txt`, `W-31-nmap-wybrane.txt` | z internetu otwarte tylko 80/443 | W-31 |
| `W-19-rds-niedostepna.txt` | port 5432 bazy nieosiągalny z internetu | W-19 |
| `W-32-zap-baseline.html` / `.json` / `.md` | raport ZAP baseline z produkcji | W-32 |

Do tego zrzut z [SSL Labs](https://www.ssllabs.com/ssltest/) i
[securityheaders.com](https://securityheaders.com) w `../img/`.

## Ręcznie (gdyby Actions nie działało)

```bash
D=twoja-domena.pl
curl -sI http://$D/                     # 301/308 -> https
sslscan --no-colour $D
curl -sI https://$D/                    # nagłówki
curl -s -o /dev/null -w '%{http_code}\n' https://$D/.git/config   # 404
nmap -Pn -sS -sV --top-ports 1000 $D
docker run --rm -v "$PWD:/zap/wrk:rw" ghcr.io/zaproxy/zaproxy:stable \
  zap-baseline.py -t https://$D -r W-32-zap-baseline.html
```

Skanujemy tylko własną domenę.

## Wyniki z 15.12.2026 (workflow „Skany produkcji”, po wdrożeniu WAF)

| Skan | Wynik | Ocena |
|---|---|---|
| `curl -sI http://` | `301` → `https://forumprojekt2026.com:443/` (ALB) | ✅ W-11 |
| sslscan | tylko TLS 1.2 i 1.3, szyfry AEAD/ECDHE, brak kompresji i renegocjacji, certyfikat Amazon RSA 2048 ważny do 29.06.2027 | ✅ W-11 |
| nagłówki `https://` | HSTS (1 rok), CSP bez `unsafe-inline`, `X-Frame-Options: DENY`, `nosniff`, `Referrer-Policy`, COOP | ✅ W-16, R-04 |
| `/.git/config` | `404` z aplikacji | ✅ W-17 |
| `/.env` | `403`, blokada WAF (reguła `block-scanner-paths`) | ✅ R-01 |
| strona 404 | własna strona „Nie znaleziono (404)”, bez stack trace | ✅ W-17 |
| nmap top 1000 | otwarte tylko 80 i 443 (AWS ELB), reszta filtrowana | ✅ W-31 |
| nmap 22, 3306, 5432, 8000, 8080 | wszystkie `filtered` (SSH wyłączone, port aplikacji tylko z ALB) | ✅ W-31 |
| `nc` do RDS:5432 | endpoint wskazuje prywatny adres `10.0.11.58`, połączenie z internetu: timeout | ✅ W-19 |
| ZAP baseline | PASS 59, WARN 8, FAIL 1 (analiza niżej) | ✅ W-32 |

### Analiza znalezisk ZAP

| Alert | Gdzie | Analiza | Decyzja |
|---|---|---|---|
| **FAIL** 10038 brak CSP | `/robots.txt` (403) | Odpowiedź generuje AWS WAF przy blokadzie (nagłówek `Server: awselb/2.0`, brak HSTS i innych nagłówków aplikacji), żądanie nie dociera do Django. Wszystkie odpowiedzi aplikacji mają CSP. Strona blokady nie zawiera treści ani skryptów | Ryzyko zaakceptowane (niskie). Możliwa poprawka: `custom_response` z nagłówkami w regule WAF |
| 10035 brak HSTS | `/robots.txt`, `/sitemap.xml` (403) | Ta sama przyczyna: strona blokady WAF. Odpowiedzi aplikacji mają HSTS | jak wyżej |
| 10036 `Server: awselb/2.0` | odpowiedzi ALB | Ujawnia tylko, że to AWS ELB, bez wersji oprogramowania; nagłówka ALB nie da się wyłączyć | zaakceptowane |
| 10098 `Access-Control-Allow-Origin: *` | `/static/css/app.css`, `/static/js/app.js` | WhiteNoise udostępnia publiczne pliki statyczne innym domenom; nie zawierają danych użytkownika | zaakceptowane |
| 90004 brak COEP/CORP, 10063 brak Permissions-Policy | strony aplikacji | Nagłówki dodatkowe, nie wymagane w W-16; aplikacja nie korzysta z kamery, mikrofonu ani zasobów z innych domen | do rozważenia (A) |
| 10049, 10015, 10031 | — | Informacyjne (cache, atrybuty formularzy); 10031 to formularz logowania, Django escapuje wartości (W-08) | brak działań |
