## Co zmienia ten PR

## Które wymagania z checklisty (W-xx / R-xx)?

## Checklista bezpieczeństwa
- [ ] Brak sekretów w kodzie i w commitach (gitleaks zielony)
- [ ] Operacje zmieniające dane tylko przez POST + `{% csrf_token %}`
- [ ] Widoki edycji/usuwania sprawdzają właściciela (`get_owned_or_403`)
- [ ] Brak `|safe`, `mark_safe`, surowego SQL (`raw`, `extra`, `cursor`)
- [ ] Brak inline `<script>`, `onclick=`, `style=` (CSP)
- [ ] Dodany test dla nowej funkcji / poprawki
- [ ] Zaktualizowany `docs/evidence.md`, jeśli PR zamyka wymaganie
