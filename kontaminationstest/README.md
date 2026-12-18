# Kontaminationstest

Prüft, ob die vier LLMs aus Shetty et al. (2026), DeepSeek V3.2, Gemini 2.5 Flash-Lite, Kimi K2 und GPT-5 nano, Tickets aus dem Datensatz von Choetkiertikul et al. aus ihrem Training kennen. Geprüft an zwei der 16 Projekte, Moodle (MDL) und LSST Data Management (DM).

| Test | Was das Modell bekommt | Was es tun soll | Hinweis auf Erinnerung, wenn … |
|---|---|---|---|
| 1 Wiedergabe | Ticket-ID und Titel | die Beschreibung wiedergeben | Text oder Einzelheiten aus dem Original auftauchen, in Alt A häufiger als in Neu |
| 2 Punkte über die ID | nur Ticket-ID und Projekt | die Story Points nennen | es in Alt A näher an den echten Punkten liegt als das Raten des Medians, in Neu aber nicht |
| 3 Original gegen Umformulierung | den Prompt von Shetty et al., einmal mit Originaltext und ID, einmal umformuliert ohne ID | Story Points schätzen | die Umformulierung bei alten Tickets (Alt B) mehr schadet als bei neuen |

Gruppen je Projekt, je 50 Tickets: **Alt A** aus den Testdaten von Shetty et al. (bis 2016), **Alt B** 2017 bis 2022, **Neu** 02.12.2025 bis 24.10.2026, also nach der Veröffentlichung aller vier Modelle (Kontrollgruppe).

## Wo steht was

| Datei | Inhalt |
|---|---|
| `versuchsaufbau.md` | Daten, Modelle, Anbieter, Parameter, Prompts im Wortlaut, Regeln für die Umformulierungen, Abweichungen von Shetty et al., Änderungen nach dem Probelauf |
| `auswertungsplan.md` | Maße, Tests, Schwellen und Teststärke, festgelegt am 04.11.2026 vor dem vollen Lauf. Änderungen danach nur als Nachträge mit Datum |
| `protokoll.md` | Was wann passiert ist: Läufe, Kosten, Pannen, Prüfungen |
| `daten/tickets_probe.csv`, `daten/tickets_50.csv` | Tickets der Probe (30) und des vollen Laufs (300): ID, Projekt, Gruppe, Erstelldatum, Story Points. Ohne Titel und Beschreibung, die lädt `skripte/texte_holen.py` nach |
| `daten/antworten_*.jsonl` | Alle Antworten der Modelle: Probe, zwei Nachtests, voller Lauf (4.000 gültige Antworten). Fehlgeschlagene Anfragen bleiben als Zeilen mit `fehler` stehen |
| `handauswertung/50/` | Verblindete Bögen mit der Bewertung von Hand (`t1_boegen.csv` ohne Titel und Original, `t23_boegen.csv`) und die Zuordnung (`zuordnung.csv`) |
| `handauswertung/zweitbewertung/` | Stichprobe von 40 Wiedergaben aus Test 1, nachbewertet von Autor B und Gemini 3.8 Flash, dazu die Wiederholung durch den KI-Agenten |
| `handauswertung/nachpruefung/` | Schlüssel der geplanten Nachprüfung von 33 weiteren Grenzfällen, nicht durchgeführt (Auswertungsplan Nachtrag 7) |
| `handauswertung/probe*/` | Bewertungen der Probeläufe |
| `ergebnisse/` | `zusammenfassung_50.md`: Ergebnis mit Einordnung und allen Grenzfällen. `ergebnisse_50.md`: alle Tabellen. `abgleich_50.csv`: Abweichungen Hand gegen Skript. `auswertung_50_tickets.csv`: Werte je Modell und Ticket |
| `skripte/` | Abruf der Tickets und ihrer Texte, Anfragen an die Modelle, Erzeugen der Bögen, Stichproben, Auswertung |

**Nicht enthalten** sind die Tickettexte (Titel und Beschreibung), die Umformulierungen für Test 3 (`daten/umformulierungen_*.json`), die Bögen mit den Originaltexten (`handauswertung/zweitbewertung/bogen_t1.md`, `handauswertung/nachpruefung/bogen_t1.md`) und die Prüfbögen der Umformulierungen. Die Rechte an den Texten liegen bei den Projekten. Die Dokumente nennen diese Dateien trotzdem, weil sie das Vorgehen beschreiben.

Verweise in diesen Dateien auf `notizen/`, `privat/` oder `offene-punkte.md` beziehen sich auf das Arbeitsrepository der Autoren und sind hier nicht enthalten. Autor A und Autor B sind die beiden Verfasser der Arbeit.

## Ausführen

```
cd kontaminationstest/skripte

# Tickettexte zu den IDs nachladen (Alt A braucht das Replikationspaket von Shetty et al. unter daten/shetty-repo/)
python3 -I texte_holen.py --tickets ../daten/tickets_50.csv

# Auswertung aus den gespeicherten Antworten und Bewertungen (kostet nichts)
python3 -I auswertung.py --tickets ../daten/tickets_50_mit_text.csv --antworten ../daten/antworten_50.jsonl --hand ../handauswertung/50 --aus <ordner>

# Tickets neu holen (Alt A braucht das Replikationspaket von Shetty et al. unter daten/shetty-repo/)
python3 -I tickets_holen.py 50

# Neue Anfragen an die Modelle: kostet Geld, braucht OPENROUTER_API_KEY in der Umgebung und für Test 3
# eigene Umformulierungen nach den Regeln in versuchsaufbau.md, Abschnitt 5
python3 -I test_lauf.py --tickets ../daten/tickets_50_mit_text.csv --umf <umformulierungen.json>            # Trockenlauf mit Kostenschätzung
```

Ohne `--aus` überschreibt `auswertung.py` die Dateien in `ergebnisse/`. Der Name der Ausgabedateien folgt dem Namen der Ticketdatei (`ergebnisse_50_mit_text.md` usw.).

## Regeln beim Abruf der Tickets

Nur die offizielle Jira-REST-API, mindestens 1,1 s Pause zwischen Anfragen, nur die nötigen Felder (Schlüssel, Titel, Beschreibung, Story Points, Erstelldatum), keine Kontonamen.
