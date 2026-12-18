# Datenkontamination und Nachrechnung zur LLM-gestützten Story-Point-Schätzung

Begleitmaterial zur Seminararbeit „LLM-gestützte Aufwandsschätzung: Genauigkeit im Vergleich zu klassischen Verfahren“ (DHBW, Seminar Advanced Software Engineering, 2026). Es enthält die beiden eigenen Beiträge der Arbeit, mit allen Daten und Skripten:

1. **Kontaminationstest** (`kontaminationstest/`, Abschnitt 3.4 der Arbeit): Kennen die vier LLMs aus Shetty et al. (2026) die Tickets ihres Testdatensatzes schon aus dem Training?
2. **Nachrechnung** (`nachrechnung/`, Abschnitte 3.1, 3.2 und 4.1 der Arbeit): mittlerer absoluter Fehler (MAE) der veröffentlichten Schätzungen von Shetty et al. gegen die Median-Baseline, mit Signifikanztest je Projekt, dazu eine Nachrechnung zu Villarrubia et al. (2026).


## Ergebnis in Kürze

**Kontaminationstest** (300 Tickets aus Moodle und LSST Data Management, je 50 aus drei Gruppen: Alt A aus den Testdaten von Shetty et al., Alt B 2017–2022, Neu nach der Veröffentlichung aller vier Modelle; 4.000 Antworten):

| Modell | Test 1: wörtliche oder spezifische Wiedergaben Alt A / Neu | Test 2: Vorteil gegenüber dem Median in Alt A (p nach Holm) | Test 3: Mann-Whitney Alt B gegen Neu (p nach Holm) |
|---|---|---|---|
| DeepSeek V3.2 | 0 / 0 | −0,12 (1,000) | 0,554 |
| Gemini 2.5 Flash-Lite | 0 / 0 | −0,32 (1,000) | 1,000 |
| Kimi K2 | 0 / 0 | 0,08 (0,878) | 1,000 |
| GPT-5 nano | 0 / 0 | −0,08 (1,000) | 0,208 |

Bei keinem Modell gibt es einen Hinweis darauf, dass es die Tickets kennt. Das schließt eine Kontamination nicht aus (siehe „Grenzen“). Alle Tabellen: `kontaminationstest/ergebnisse/ergebnisse_50.md`, Einordnung und Grenzfälle: `kontaminationstest/ergebnisse/zusammenfassung_50.md`.

**Nachrechnung** (Testtickets der 16 Projekte, Median-Baseline aus den Trainingstickets je Projekt): MAE im Mittel der Projekte ohne Beispiele DeepSeek V3.2 2,86, Kimi K2 3,17, GPT-5 nano 3,36, Gemini 2.5 Flash-Lite 3,58, Median-Baseline 2,59 bis 2,62. Signifikant genauer als die Median-Baseline (Wilcoxon, Holm) ist ein LLM in höchstens drei Projekten. Ausgaben: `nachrechnung/ausgaben/`.

## Aufbau

| Ordner / Datei | Inhalt |
|---|---|
| `PRUEFUNG.md` | Was wie geprüft wurde, von wem, mit welchem Ergebnis |
| `kontaminationstest/` | Versuchsaufbau, vorab festgelegter Auswertungsplan mit datierten Nachträgen, Protokoll, Ticket-IDs, Prompts, Antworten, Bewertungen, Skripte, Ergebnisse. Die Tickettexte selbst sind nicht enthalten. Eigene Anleitung: `kontaminationstest/README.md` |
| `nachrechnung/` | Skripte zur Nachrechnung, die Ausgaben vom 27.11. und 16.12.2026 und eine Anleitung (`nachrechnung/README.md`) |

## Reproduzieren

- Python 3 mit `numpy` und `scipy` (geprüft mit Python 3.14, numpy 2.4, scipy 1.18). Sonst nur die Standardbibliothek, für `nachrechnung/villarrubia_zuordnung.py` zusätzlich `xlrd` (geprüft mit 2.0).
- **Auswertung des Tests** aus den gespeicherten Antworten und Bewertungen, ohne Kosten: `kontaminationstest/README.md`, Abschnitt „Ausführen“. Vorher lädt `skripte/texte_holen.py` die Tickettexte zu den IDs nach. Am 27.11.2026 mit den Texten vom 04.11. erneut gerechnet, die Ergebnisse sind identisch mit `ergebnisse/`.
- **Neue Anfragen an die Modelle** brauchen einen eigenen OpenRouter-Schlüssel und kosten Geld (voller Lauf 2026: 0,29 $). Die Modelle lassen sich über OpenRouter nicht auf eine feste Version festlegen, neue Läufe können deshalb andere Antworten liefern.
- **Nachrechnung:** braucht das Replikationspaket von Shetty et al. bzw. die Daten von Villarrubia et al. auf Zenodo, siehe `nachrechnung/README.md`.

## Datenquellen und Rechte

- **Alt A:** aus dem Replikationspaket von Shetty et al. (github.com/hil-se/LLM_Story_Point, MIT-Lizenz), das den Datensatz von Choetkiertikul et al. (2019) enthält.
- **Nachrechnung zu Villarrubia et al.:** veröffentlichte Daten auf Zenodo (https://doi.org/10.5281/zenodo.20260923, CC BY 4.0), nicht im Repository enthalten.
- **Alt B und Neu:** abgerufen am 04.11.2026 über die offizielle Jira-REST-API aus dem Moodle Tracker (moodle.atlassian.net) und dem Jira von Rubin Observatory/LSST (rubinobs.atlassian.net). Gespeichert sind nur Schlüssel, Titel, Beschreibung, Erstelldatum und Story Points, keine Kontonamen.
- **Die Tickettexte sind nicht enthalten.** Die Rechte liegen bei den jeweiligen Projekten und Autoren. Das Repository enthält je Ticket nur ID, Projekt, Gruppe, Erstelldatum und Story Points. Titel und Beschreibung lädt `kontaminationstest/skripte/texte_holen.py` aus dem Replikationspaket von Shetty et al. (Alt A) und über die Jira-REST-API (Alt B, Neu). Aus demselben Grund fehlen die Umformulierungen für Test 3 und die Bewertungsbögen mit den Originaltexten. Die Antworten der Modelle und die Bewertungen sind vollständig enthalten.
- Die Umformulierungen für Test 3 (nicht enthalten) und die Erstbewertung aller Antworten stammen vom KI-Agenten Claude Opus 5.5 (Anthropic), der keines der getesteten Modelle ist.

## Grenzen

- Der Test liefert nur Hinweise. Dass er keine Erinnerung findet, schließt eine Kontamination nicht aus.
- Zwei Projekte und 50 Tickets je Gruppe: Erkennbar sind nur mittlere bis große Effekte (Teststärke in `kontaminationstest/auswertungsplan.md`, Abschnitt 5).
- In Test 1 antwortet GPT-5 nano fast immer und Kimi K2 bei etwa drei Vierteln der Tickets mit „UNKNOWN“. Für diese beiden Modelle sagt Test 1 deshalb wenig.
- Alle Antworten hat der KI-Agent bewertet. Von Menschen nachbewertet ist eine Stichprobe von 40 Wiedergaben (`PRUEFUNG.md`).
- Test 3 nutzt ältere öffentliche Tickets derselben Projekte (Alt B), nicht die Tickets von Shetty et al. selbst.

## Lizenz

- **Skripte** (`*.py`): MIT-Lizenz, siehe `LICENSE`.
- **Texte und Ergebnisse** der Autoren (Dokumentation, Bewertungen, Auswertungen): [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.de).
- Nicht unter diese Lizenzen fallen die Daten Dritter: Ticket-IDs und Story Points aus dem Datensatz von Choetkiertikul et al. und aus den öffentlichen Jira-Instanzen (siehe „Datenquellen und Rechte“). Die Tickettexte sind nicht enthalten.
