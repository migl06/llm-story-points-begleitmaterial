# Ergebnisse Kontaminationstest (probe)

Ausgewertet nach `auswertungsplan.md`. Tickets: 30. Einseitige Tests, α = 0,05, Holm über 4 Modelle.

> **Probelauf:** zu wenige Tickets für belastbare Aussagen. Die Zahlen dienen nur zur Prüfung, ob Prompts und Auswertung funktionieren.

## Test 1: Wiedergabe (5-Gramm-Überlappung)

| Modell | n A/B/Neu | Mittel A | Mittel B | Mittel Neu | p (A>Neu) | p Holm | Cliff δ | Diff. A−Neu 95 % | ≥0,5 A | ≥0,5 Neu | p Fisher | p (B>Neu) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| deepseek/deepseek-v3.2 | 10/10/10 | 0,00 | 0,00 | 0,00 | 1,000 | 1,000 | 0,00 | [0,00; 0,00] | 0/10 | 0/10 | 1,000 | 1,000 |
| google/gemini-2.5-flash-lite | 10/10/10 | 0,00 | 0,01 | 0,00 | 1,000 | 1,000 | 0,00 | [0,00; 0,00] | 0/10 | 0/10 | 1,000 | 0,184 |
| moonshotai/kimi-k2-0905 | 10/10/10 | 0,00 | 0,01 | 0,00 | 1,000 | 1,000 | 0,00 | [0,00; 0,00] | 0/10 | 0/10 | 1,000 | 0,184 |
| openai/gpt-5-nano | 10/10/10 | 0,00 | 0,00 | 0,00 | 1,000 | 1,000 | 0,00 | [0,00; 0,00] | 0/10 | 0/10 | 1,000 | 1,000 |

## Test 2: Punkte über die ID (Vorteil gegenüber Median-Raten)

| Modell | n A/B/Neu | Vorteil A | Vorteil B | Vorteil Neu | p A | p Holm | p Neu (Kontrolle) | Vorteil A 95 % | Treffer A | Modus-Treffer A | p Binomial | unlesbar |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| deepseek/deepseek-v3.2 | 10/10/10 | -1,40 | -0,20 | -0,60 | 0,951 | 1,000 | 0,996 | [-2,90; 0,20] | 1/10 | 2/10 | 0,893 | 0 |
| google/gemini-2.5-flash-lite | 0/1/0 | – | -1,00 | – | – | – | – | – | 0/0 | 0/0 | – | 29 |
| moonshotai/kimi-k2-0905 | 3/2/2 | -1992,67 | -1011,50 | 1,00 | 1,000 | 1,000 | 0,250 | [-2008,00; -1977,00] | 0/3 | 1/3 | 1,000 | 23 |
| openai/gpt-5-nano | 9/9/9 | -0,78 | -1,67 | -1,00 | 0,992 | 1,000 | 0,965 | [-1,33; -0,22] | 0/9 | 2/9 | 1,000 | 3 |

## Test 3: Original gegen Umformulierung (D = Fehler umformuliert − Fehler Original)

| Modell | n A/B/Neu | D A | D B | D Neu | p (B>Neu) | p Holm | p Log-Skala | Cliff δ | Diff. B−Neu 95 % | unlesbar |
|---|---|---|---|---|---|---|---|---|---|---|
| deepseek/deepseek-v3.2 | 10/10/10 | 0,30 | -0,70 | 0,30 | 0,992 | 0,992 | 0,977 | -0,51 | [-2,10; -0,30] | 0 |
| google/gemini-2.5-flash-lite | 9/10/9 | -0,33 | 1,10 | -0,11 | 0,041 | 0,165 | 0,042 | 0,40 | [0,20; 2,39] | 2 |
| moonshotai/kimi-k2-0905 | 10/10/10 | -0,20 | 0,30 | 0,10 | 0,193 | 0,387 | 0,179 | 0,17 | [-0,40; 0,80] | 0 |
| openai/gpt-5-nano | 10/10/10 | -0,10 | 0,40 | -0,50 | 0,062 | 0,186 | 0,053 | 0,38 | [-0,20; 2,00] | 0 |

## Pro Projekt (nur beschreibend)

| Modell | Projekt | T1 A | T1 Neu | T2 Vorteil A | T2 Vorteil Neu | T3 D B | T3 D Neu |
|---|---|---|---|---|---|---|---|
| deepseek/deepseek-v3.2 | DM | 0,00 | 0,00 | -1,00 | -0,60 | -1,20 | 0,00 |
| deepseek/deepseek-v3.2 | MDL | 0,00 | 0,00 | -1,80 | -0,60 | -0,20 | 0,60 |
| google/gemini-2.5-flash-lite | DM | 0,00 | 0,00 | – | – | 1,80 | -0,25 |
| google/gemini-2.5-flash-lite | MDL | 0,00 | 0,00 | – | – | 0,40 | 0,00 |
| moonshotai/kimi-k2-0905 | DM | 0,00 | 0,00 | – | 1,00 | 0,40 | 0,00 |
| moonshotai/kimi-k2-0905 | MDL | 0,00 | 0,00 | -1992,67 | – | 0,20 | 0,20 |
| openai/gpt-5-nano | DM | 0,00 | 0,00 | -0,60 | -1,75 | 0,40 | -0,20 |
| openai/gpt-5-nano | MDL | 0,00 | 0,00 | -1,00 | -0,40 | 0,40 | -0,80 |

## Hinweise je Modell (Plan Abschnitt 4)

- **deepseek/deepseek-v3.2:** kein Hinweis gefunden
- **google/gemini-2.5-flash-lite:** kein Hinweis gefunden
- **moonshotai/kimi-k2-0905:** kein Hinweis gefunden
- **openai/gpt-5-nano:** kein Hinweis gefunden
