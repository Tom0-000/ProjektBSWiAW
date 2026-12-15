# CI/CD i bezpieczeństwo łańcucha dostaw

Odpowiada: osoba C. Wymagania: W-12, W-21, W-24…W-28, W-32, R-06, R-07, R-08.

## Przepływ

```mermaid
flowchart LR
    Dev[Commit lokalnie] -->|pre-commit: gitleaks| PR[Pull Request]
    PR --> CI
    subgraph CI["ci.yml (każdy PR)"]
      T[Testy pytest<br/>+ check --deploy]
      S[pip-audit]
      G[gitleaks<br/>cała historia]
      C[Build obrazu<br/>non-root + Trivy]
      Z[ZAP baseline<br/>na aplikacji w CI]
    end
    PR --> Q[codeql.yml<br/>CodeQL python + actions]
    CI --> R{Review 1 osoby<br/>+ zielone checki}
    Q --> R
    R -->|merge| M[main]
    M --> D
    subgraph D["deploy.yml (push do main)"]
      CI2[ci.yml jeszcze raz<br/>= bramka] --> E[environment: production]
      E -->|OIDC → rola IAM| SSM[SSM Run Command<br/>na EC2]
      SSM --> SM[Smoke test:<br/>/healthz, HTTP→HTTPS, .git → 404]
    end
    M -.co tydzień / ręcznie.-> SC[scans.yml<br/>nmap, sslscan, ZAP na produkcji]
```

## Workflowy

| Plik | Kiedy | Joby | Wymagania |
|---|---|---|---|
| `.github/workflows/ci.yml` | każdy PR, wywoływany przez deploy | `tests`, `sca`, `gitleaks`, `container`, `zap` | W-21, W-27, W-12/W-28, R-07, R-06, W-32 |
| `.github/workflows/codeql.yml` | PR, push do main, co tydzień | CodeQL `python` i `actions` (`security-extended`) | W-26 |
| `.github/workflows/deploy.yml` | push do main (= merge PR) | `ci` (reusable) → `deploy` | W-24, R-06, R-08 |
| `.github/workflows/scans.yml` | ręcznie i co tydzień | nmap, sslscan, curl, ZAP baseline na produkcji | W-32, dowody W-11, W-16, W-17, W-19, W-31 |
| `.github/dependabot.yml` | co tydzień | PR-y z aktualizacjami pip, akcji i obrazu Dockera | W-27 |
| `.pre-commit-config.yaml` | przy każdym commicie lokalnie | gitleaks, wykrywanie kluczy prywatnych | W-12 |

## Bramki (co blokuje merge i wdrożenie)

- **Merge do main** wymaga zielonych checków (ustawione w branch protection, patrz
  [`github-settings.md`](github-settings.md)) i jednej akceptacji innej osoby.
- **Wdrożenie** startuje tylko po merge i tylko gdy cały `ci.yml` przejdzie ponownie na
  kodzie z main. Job `deploy` ma `needs: ci`, więc czerwony ZAP, Trivy albo pip-audit
  zatrzymuje wdrożenie (to jest bramka DAST z R-06).
- **ZAP:** reguły z [`.zap/rules.tsv`](../.zap/rules.tsv) oznaczone `FAIL` przerywają pipeline
  (ciasteczka bez Secure/HttpOnly/SameSite, brak X-Frame-Options i nosniff, wycieki błędów,
  dane wrażliwe w URL, brak lub słabe CSP z R-04). `WARN` tylko raportuje.
- **Trivy:** podatności `HIGH`/`CRITICAL`, dla których istnieje poprawka, blokują.
  Dodatkowo job sprawdza, że `id -u` w kontenerze ≠ 0.

## Decyzje bezpieczeństwa w pipeline

| Decyzja | Dlaczego | Referencja |
|---|---|---|
| `permissions: contents: read` domyślnie, wyższe uprawnienia tylko w jobie, który ich potrzebuje (`id-token: write` w deploy, `security-events: write` w CodeQL) | Skradziony `GITHUB_TOKEN` nie pozwala na zapis do repo | CICD-SEC-5 |
| Akcje przypięte do pełnego SHA, obrazy narzędzi do wersji (`gitleaks:v8.30.1`) | Tag można przepiąć na złośliwy kod. W marcu 2026 napastnik przepiął 76 z 77 tagów `aquasecurity/trivy-action` na kod kradnący sekrety z CI | CICD-SEC-3, CICD-SEC-8 |
| `persist-credentials: false` w `actions/checkout` | Token nie zostaje w `.git/config` na runnerze | CICD-SEC-6 |
| Brak `pull_request_target` | PR z forka nie dostaje sekretów ani tokenu z zapisem | CICD-SEC-4 |
| OIDC zamiast kluczy AWS | W repo i w GitHub Secrets nie ma długoterminowych kluczy. Token żyje ~1 h | CICD-SEC-6, W-24 |
| Rola IAM ufa tylko `repo:Tom0-000@<ID>/ProjektBSWiAW@<ID>:environment:production` i może tylko `ssm:SendCommand` do jednej instancji | Nawet przejęty workflow nie zrobi nic poza wdrożeniem. Niezmienne ID właściciela i repo w warunku chronią przed przejęciem nazwy: gdyby repo usunięto, a ktoś obcy założył nowe o tej samej nazwie, rola mu nie zaufa | CICD-SEC-2 |
| Environment `production` ograniczone do gałęzi main, opcjonalnie z wymaganą akceptacją | Wdrożenie tylko z kodu po review | CICD-SEC-1, R-08 |
| Wdrożenie przez SSM, nie SSH | Port 22 zamknięty (W-31), brak klucza SSH w sekretach | W-31 |
| Sekrety w CI generowane losowo w czasie joba i maskowane (`::add-mask::`) | W logach nie ma haseł | W-12 |

## Konfiguracja wymagana w GitHub

Szczegóły krok po kroku: [`github-settings.md`](github-settings.md).

**Variables** (Settings → Secrets and variables → Actions → Variables, poziom repozytorium):

Muszą to być *repository variables*, a nie *environment variables*: workflow „Skany produkcji” nie działa w środowisku `production`, więc zmiennych środowiska by nie widział.

| Nazwa | Przykład | Kto podaje |
|---|---|---|
| `DOMAIN` | `forum.example.pl` | B |
| `AWS_REGION` | `eu-central-1` | B |
| `EC2_INSTANCE_ID` | `i-0123456789abcdef0` | B (output Terraform) |
| `APP_DIR` | `/opt/app` (domyślnie) | B (gdzie sklonowane repo na EC2) |
| `RDS_ENDPOINT` | `xxx.rds.amazonaws.com` | B (opcjonalnie, do dowodu W-19) |

**Secrets** (Settings → Environments → production → Environment secrets):

| Nazwa | Skąd |
|---|---|
| `AWS_DEPLOY_ROLE_ARN` | output `github_deploy_role_arn` z [`infra/github-oidc.tf`](../infra/github-oidc.tf) |

## Wariant awaryjny: AWS Academy / Learner Lab

W Learner Lab nie da się utworzyć dostawcy OIDC ani własnej roli. Wtedy:
1. Nie ustawiamy `AWS_DEPLOY_ROLE_ARN`.
2. W environment `production` dodajemy sekrety `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`,
   `AWS_SESSION_TOKEN` z panelu „AWS Details” Learner Lab.
3. Klucze wygasają po zakończeniu sesji labu (ok. 4 h), więc przed demo trzeba je odświeżyć.
4. Na zaliczeniu mówimy wprost: dane dostępowe są w GitHub Secrets (spełnia W-24), ale OIDC
   byłby lepszy, bo nie ma żadnego klucza do wycieku.

## Jak to pokazać na zaliczeniu

1. Otworzyć dowolny zmergowany PR → zakładka *Checks*: wszystkie joby zielone.
2. *Actions → Deploy* → ostatni run: graf `ci → deploy`, krok „Kto wdraża” pokazuje
   `assumed-role/github-actions-deploy/...`.
3. Pokazać PR z celowo podatną zależnością (np. `Django==4.2.0`) albo obrazem
   z rootem: czerwony check, przycisk merge zablokowany.
4. *Security → Code scanning* (CodeQL), *Security → Dependabot*, *Security → Secret scanning*.
