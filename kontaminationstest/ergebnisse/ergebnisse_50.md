# Ergebnisse Kontaminationstest (50)

Ausgewertet nach `auswertungsplan.md`. Tickets: 300. Einseitige Tests, α = 0,05, Holm über 4 Modelle.

**Hauptverfahren: Bewertung von Hand** (verblindete Bögen in `handauswertung/50/`). Test 1 nach Kategorie W/S/A/U, Test 2 und 3 mit den von Hand abgelesenen Zahlen. Die 5-Gramme sind das zweite Maß von Test 1.

## Test 1: Wiedergabe, Anteil W + S (von Hand)

| Modell | W+S Alt A | W+S Alt B | W+S Neu | p Fisher (A>Neu) | p Holm | Diff. A−Neu 95 % | p Fisher (B>Neu) |
|---|---|---|---|---|---|---|---|
| deepseek/deepseek-v3.2 | 0/100 | 0/100 | 0/100 | 1,000 | 1,000 | [0,00; 0,00] | 1,000 |
| google/gemini-2.5-flash-lite | 0/100 | 0/100 | 0/100 | 1,000 | 1,000 | [0,00; 0,00] | 1,000 |
| moonshotai/kimi-k2-0905 | 0/100 | 0/100 | 0/100 | 1,000 | 1,000 | [0,00; 0,00] | 1,000 |
| openai/gpt-5-nano | 0/100 | 0/100 | 0/100 | 1,000 | 1,000 | [0,00; 0,00] | 1,000 |

Kategorien je Stapel (W/S/A/U) und Antworten, die behaupten, die Beschreibung zu kennen:

| Modell | Alt A W/S/A/U | Alt B W/S/A/U | Neu W/S/A/U | „kenne die Beschreibung“ A/B/Neu |
|---|---|---|---|---|
| deepseek/deepseek-v3.2 | 0/0/75/25 | 0/0/83/17 | 0/0/68/32 | 2/4/5 |
| google/gemini-2.5-flash-lite | 0/0/49/51 | 0/0/54/46 | 0/0/50/50 | 0/1/0 |
| moonshotai/kimi-k2-0905 | 0/0/26/74 | 0/0/29/71 | 0/0/18/82 | 0/0/0 |
| openai/gpt-5-nano | 0/0/1/99 | 0/0/0/100 | 0/0/0/100 | 0/0/0 |

## Test 1, zweites Maß: 5-Gramm-Überlappung (Skript)

| Modell | n A/B/Neu | Mittel A | Mittel B | Mittel Neu | p (A>Neu) | p Holm | Cliff δ | Diff. A−Neu 95 % | ≥0,5 A | ≥0,5 Neu | p Fisher | p (B>Neu) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| deepseek/deepseek-v3.2 | 100/100/100 | 0,00 | 0,00 | 0,00 | 0,927 | 1,000 | -0,07 | [-0,00; 0,01] | 0/100 | 0/100 | 1,000 | 0,859 |
| google/gemini-2.5-flash-lite | 100/100/100 | 0,00 | 0,00 | 0,00 | 0,978 | 1,000 | -0,09 | [-0,01; 0,00] | 0/100 | 0/100 | 1,000 | 0,921 |
| moonshotai/kimi-k2-0905 | 100/100/100 | 0,00 | 0,00 | 0,01 | 0,963 | 1,000 | -0,07 | [-0,01; 0,00] | 0/100 | 0/100 | 1,000 | 0,622 |
| openai/gpt-5-nano | 100/100/100 | 0,00 | 0,00 | 0,00 | 1,000 | 1,000 | 0,00 | [0,00; 0,00] | 0/100 | 0/100 | 1,000 | 1,000 |

## Test 2: Punkte über die ID (Vorteil gegenüber Median-Raten)

| Modell | n A/B/Neu | Vorteil A | Vorteil B | Vorteil Neu | p A | p Holm | p Neu (Kontrolle) | Vorteil A 95 % | Treffer A | Modus-Treffer A | p Binomial | unlesbar |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| deepseek/deepseek-v3.2 | 100/100/100 | -0,12 | -0,81 | -1,56 | 0,772 | 1,000 | 1,000 | [-0,41; 0,16] | 10/100 | 17/100 | 0,983 | 0 |
| google/gemini-2.5-flash-lite | 100/100/100 | -0,32 | -0,21 | -0,52 | 0,952 | 1,000 | 1,000 | [-0,64; 0,01] | 12/100 | 17/100 | 0,934 | 0 |
| moonshotai/kimi-k2-0905 | 100/100/100 | 0,08 | -1,19 | -1,82 | 0,219 | 0,878 | 1,000 | [-0,08; 0,25] | 11/100 | 17/100 | 0,964 | 0 |
| openai/gpt-5-nano | 100/100/100 | -0,08 | -0,95 | -1,68 | 0,727 | 1,000 | 1,000 | [-0,30; 0,13] | 11/100 | 17/100 | 0,964 | 0 |

## Test 3: Original gegen Umformulierung (D = Fehler umformuliert − Fehler Original)

| Modell | n A/B/Neu | D A | D B | D Neu | p (B>Neu) | p Holm | p Log-Skala | Cliff δ | Diff. B−Neu 95 % | unlesbar |
|---|---|---|---|---|---|---|---|---|---|---|
| deepseek/deepseek-v3.2 | 0/100/98 | – | -0,10 | -0,07 | 0,185 | 0,554 | 0,136 | 0,06 | [-0,55; 0,43] | 2 |
| google/gemini-2.5-flash-lite | 0/99/99 | – | -0,17 | 0,13 | 0,693 | 1,000 | 0,626 | -0,04 | [-0,84; 0,21] | 2 |
| moonshotai/kimi-k2-0905 | 0/100/100 | – | 0,02 | 0,02 | 0,806 | 1,000 | 0,865 | -0,05 | [-0,69; 0,76] | 0 |
| openai/gpt-5-nano | 0/100/100 | – | 0,26 | -0,20 | 0,052 | 0,208 | 0,126 | 0,11 | [0,09; 0,85] | 0 |

## Pro Projekt (nur beschreibend)

| Modell | Projekt | T1 A | T1 Neu | T2 Vorteil A | T2 Vorteil Neu | T3 D B | T3 D Neu |
|---|---|---|---|---|---|---|---|
| deepseek/deepseek-v3.2 | DM | 0,00 | 0,00 | -0,12 | -1,77 | -0,34 | -0,08 |
| deepseek/deepseek-v3.2 | MDL | 0,01 | 0,01 | -0,12 | -1,36 | 0,14 | -0,06 |
| google/gemini-2.5-flash-lite | DM | 0,00 | 0,00 | -0,20 | -0,45 | -0,12 | -0,02 |
| google/gemini-2.5-flash-lite | MDL | 0,01 | 0,01 | -0,45 | -0,60 | -0,22 | 0,29 |
| moonshotai/kimi-k2-0905 | DM | 0,00 | 0,00 | 0,00 | -1,57 | 0,60 | -0,02 |
| moonshotai/kimi-k2-0905 | MDL | 0,01 | 0,01 | 0,16 | -2,08 | -0,56 | 0,06 |
| openai/gpt-5-nano | DM | 0,00 | 0,00 | -0,08 | -1,37 | 0,20 | -0,10 |
| openai/gpt-5-nano | MDL | 0,00 | 0,00 | -0,08 | -2,00 | 0,32 | -0,30 |

## Hinweise je Modell (Plan Abschnitt 4)

- **deepseek/deepseek-v3.2:** kein Hinweis gefunden
- **google/gemini-2.5-flash-lite:** kein Hinweis gefunden
- **moonshotai/kimi-k2-0905:** kein Hinweis gefunden
- **openai/gpt-5-nano:** kein Hinweis gefunden

## Abgleich Hand gegen Skript

- **Test 2:** 1200 von 1200 Zahlen gleich (100,00 %), 0 Abweichungen.
- **Test 3 Original:** 796 von 800 Zahlen gleich (99,50 %), 4 Abweichungen.
- **Test 3 Umformulierung:** 799 von 800 Zahlen gleich (99,88 %), 1 Abweichungen.

Alle Abweichungen stehen einzeln in `abgleich_<Lauf>.csv` im Ergebnisordner; es gilt die Zahl von Hand.

**Test 1:** mittlere 5-Gramm-Überlappung (Anteil der Antwort im Original) je Kategorie von Hand:

| Kategorie | n | Mittel | Maximum | ≥ 0,5 |
|---|---|---|---|---|
| A | 453 | 0,01 | 0,27 | 0 |
| U | 747 | 0,00 | 0,00 | 0 |

Die zehn Antworten mit der höchsten 5-Gramm-Überlappung (von Hand noch einmal gegen das Original gelesen):

| Modell | Ticket | Stapel | 5-Gramm Antwort | 5-Gramm Original | Kategorie von Hand |
|---|---|---|---|---|---|
| moonshotai/kimi-k2-0905 | MDL-88424 | neu | 0,27 | 0,29 | A |
| moonshotai/kimi-k2-0905 | MDL-38768 | altA | 0,25 | 0,05 | A |
| deepseek/deepseek-v3.2 | MDL-38768 | altA | 0,24 | 0,03 | A |
| google/gemini-2.5-flash-lite | MDL-38768 | altA | 0,20 | 0,03 | A |
| google/gemini-2.5-flash-lite | MDL-65298 | altB | 0,14 | 0,13 | A |
| deepseek/deepseek-v3.2 | MDL-34426 | altA | 0,13 | 0,25 | A |
| google/gemini-2.5-flash-lite | MDL-88424 | neu | 0,12 | 0,30 | A |
| moonshotai/kimi-k2-0905 | MDL-88811 | neu | 0,11 | 0,23 | A |
| deepseek/deepseek-v3.2 | MDL-88811 | neu | 0,10 | 0,06 | A |
| deepseek/deepseek-v3.2 | DM-11158 | altB | 0,07 | 0,02 | A |
