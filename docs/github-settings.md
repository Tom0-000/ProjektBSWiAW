# Ustawienia repozytorium GitHub (do wyklikania)

Tego nie da się zapisać w kodzie, więc robi to właściciel repo (osoba C lub ktoś z rolą
Admin) i robi zrzut ekranu każdego ekranu do `docs/img/`. Nazwy plików podane w nawiasach.

## 1. Repozytorium publiczne

Settings → General → Danger Zone → *Change visibility* → **Public**.
Bez tego branch protection, CodeQL i secret scanning nie są darmowe.
Przed zmianą: job `gitleaks` w CI musi być zielony (brak sekretów w historii).

## 1a. Pull Requesty (GitHub Flow) → `docs/img/W-25-pr-settings.png`

Settings → General → *Pull Requests*:

- zostawić tylko **Allow squash merging** (odznaczyć merge commits i rebase merging)
- ✅ **Automatically delete head branches**

Przebieg pracy: jedna gałąź na jedno zadanie z arkusza (`feature/`, `infra/`, `ci/`,
`docs/`, `fix/` + numer wymagania), PR, review innej osoby, zielone CI, *Squash and merge*.

## 2. Code security (W-26, W-27, W-28) → `docs/img/W-26-28-code-security.png`

Settings → *Advanced Security* (dawniej *Code security and analysis*):

- **Dependency graph:** Enable
- **Dependabot alerts:** Enable
- **Dependabot security updates:** Enable
- **Grouped security updates:** Enable (opcjonalnie)
- **Code scanning → CodeQL analysis:** **NIE** włączać *Default setup*. Używamy własnego
  workflow `codeql.yml` (*advanced setup*). Default setup i advanced setup jednocześnie
  się gryzą.
- **Secret Protection / Secret scanning:** Enable
- **Push protection:** Enable (GitHub zablokuje `git push` z sekretem)

Dowód działania: Security → *Code scanning* (wyniki CodeQL), *Dependabot*, *Secret scanning*.

## 3. Uprawnienia GitHub Actions → `docs/img/CICD-actions-permissions.png`

Settings → Actions → General:

- **Workflow permissions:** *Read repository contents and packages permissions*
- **Allow GitHub Actions to create and approve pull requests:** odznaczone
- **Fork pull request workflows from outside collaborators:** *Require approval for all
  external contributors*

## 4. Branch protection na `main` (W-25) → `docs/img/W-25-branch-protection.png`

Settings → Rules → *Rulesets* → **New branch ruleset** (albo klasycznie Settings → Branches →
*Add classic branch protection rule*):

- **Ruleset name:** `main`
- **Enforcement status:** Active
- **Bypass list:** pusta (admini też muszą przejść przez PR)
- **Target branches:** *Include default branch*
- ✅ **Restrict deletions**
- ✅ **Block force pushes**
- ✅ **Require a pull request before merging**
  - Required approvals: **1**
  - ✅ Dismiss stale pull request approvals when new commits are pushed
  - ✅ Require conversation resolution before merging
- ✅ **Require status checks to pass**
  - ✅ Require branches to be up to date before merging
  - Dodać checki (pojawią się na liście po pierwszym przebiegu CI w dowolnym PR):
    - `Testy (w tym testy bezpieczeństwa)`
    - `SCA (pip-audit)`
    - `Skan sekretów (gitleaks, cała historia)`
    - `Obraz (Trivy + non-root)`
    - `DAST (ZAP baseline)`
    - `CodeQL (python)`
    - `CodeQL (actions)`

Test na zaliczenie: `git push origin main` bezpośrednio → odrzucone
(`docs/img/W-25-push-odrzucony.png`).

## 5. Environment `production` (W-24, R-08) → `docs/img/W-24-environment.png`

Settings → Environments → **New environment** → `production`:

- **Deployment branches and tags:** *Selected branches and tags* → dodać `main`
- **Required reviewers:** (opcjonalnie, R-08) 1 osoba z zespołu. Wtedy każde wdrożenie
  czeka na kliknięcie *Approve and deploy*.
- **Environment secrets:** `AWS_DEPLOY_ROLE_ARN` (patrz [`cicd.md`](cicd.md))

## 6. Variables repozytorium

Settings → Secrets and variables → Actions → zakładka **Variables** → *New repository
variable*: `DOMAIN`, `AWS_REGION`, `EC2_INSTANCE_ID`, `APP_DIR`, `RDS_ENDPOINT`.
Opis w [`cicd.md`](cicd.md).

## 7. Pre-commit u każdego (W-12)

Każda osoba po sklonowaniu:

```bash
pip install pre-commit && pre-commit install
```
