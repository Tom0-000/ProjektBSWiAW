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
