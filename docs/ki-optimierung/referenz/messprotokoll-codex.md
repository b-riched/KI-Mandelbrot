# Referenzmessung Codex · KI-OPT-002

Gemessen am 15.12.2026 mit Codex CLI 0.177.4 unter Windows. Projektkontext war der separate Dokumentations-Checkout mit dem Stand von KI-OPT-001 und seiner unveränderten Projektanweisung. Pro Messfall wurden drei frische, flüchtige CLI-Sitzungen gestartet. Die CLI lief mit Nur-Lese-Sandbox, ohne Modellfreigaben während des Laufs und mit `--model gpt-6.2-sol`. Die Reasoning-Stufe blieb auf dem effektiven Standard und wurde nicht separat ausgegeben. Ein serverseitiges Modellrouting wurde nicht unabhängig geprüft.

## Reproduktion

```powershell
$kurz = 'Antworte ausschließlich mit OK.'
$zusatz = ('Die Farbpalette ordnet einem Abbruchwert einen Farbwert zu. ' * 100).Trim()
$lang = "$kurz Zusatztext: $zusatz"
```

Jeweils `codex -C <Checkout> --sandbox read-only --ask-for-approval never --model gpt-6.2-sol exec --ephemeral --json <Prompt>` aufrufen. Reihenfolge war G1, D1, G2, D2, G3, D3. G verwendete den 31 Zeichen langen Kurzprompt, D den 6.043 Zeichen langen Prompt. Der erste Startversuch scheiterte am lokalen App-Server-Zugriff. Nach Freigabe der Ausführung lieferte die CLI alle sechs Läufe. Es wurde kein Cache zurückgesetzt.

## Messwerte

| Lauf | Input, Tokens | Cache-Treffer, Tokens | Cache-Schreibtokens | Output, Tokens | Reasoning-Output, Tokens |
| --- | ---: | ---: | ---: | ---: | ---: |
| G1 | 18.600 | 13.184 | 0 | 5 | 0 |
| D1 | 20.003 | 13.184 | 0 | 5 | 0 |
| G2 | 18.600 | 13.184 | 0 | 5 | 0 |
| D2 | 20.003 | 13.184 | 0 | 5 | 0 |
| G3 | 18.600 | 13.184 | 0 | 5 | 0 |
| D3 | 20.003 | 13.184 | 0 | 5 | 0 |

Quelle ist jeweils `turn.completed.usage`. Alle Läufe endeten erfolgreich und meldeten als abgeschlossenes Element nur eine Agentenantwort. Die Telemetrie attestiert keine Anzahl interner Modellaufrufe. Median und Spannweite decken sich innerhalb jedes Falls.

- **Berechnung:** D−G ergibt **1.403 zusätzliche Eingabetokens** für den hinzugefügten Prompttext samt seiner Einbettung unter den Testbedingungen. Die Eingabe ohne Cache-Treffer beträgt 5.416 Tokens bei G und 6.819 bei D. Die Cache-Trefferanteile betragen 70,9 % bzw. 65,9 %.
- **Näherung:** 18.600 Tokens sind der beobachtete Eingabesockel der Kurzprobe. Darin stecken auch der Kurzprompt und das Anfrageformat. Eine reine permanente Grundlast ist daraus nicht exakt ableitbar.
- **Unbekannt:** Tokenanteile einzelner Komponenten, die genaue Anzahl der Modellaufrufe je Turn und die Werte für Classic und ChatGPT in der Codex-Oberfläche. Die Inventurschätzung von 8.000–12.000 Tokens hat einen anderen Bezugsrahmen als diese CLI-Turnmessung. Es wurde keine Optimierung gemessen.
