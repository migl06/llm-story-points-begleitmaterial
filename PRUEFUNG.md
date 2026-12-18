# Was geprüft wurde

Stand: 16.12.2026. „KI-Agent“ ist Claude Opus 5.5 (Anthropic). Er hat den Test mit aufgebaut, die Umformulierungen geschrieben, die Antworten bewertet und die Auswertung gerechnet. Die Prüfungen unten zeigen, was davon Menschen oder ein zweites Modell nachgeprüft haben. Autor A und Autor B sind die beiden Verfasser der Arbeit. Commit-Angaben beziehen sich auf ihr Arbeitsrepository, das nicht öffentlich ist.

## Kontaminationstest

| Nr. | Was | Wer | Wann | Ergebnis | Beleg |
|---|---|---|---|---|---|
| 1 | Auswertungsplan vor dem vollen Lauf festgelegt: Maße, Tests, Schwellen, Formulierung der Ergebnisse, Teststärke | Autor A mit dem KI-Agenten | 04.11.2026, voller Lauf am 06.11. | Änderungen danach nur als Nachträge 1 bis 7 mit Datum und Grund | `kontaminationstest/auswertungsplan.md` (Commit a8aaa04, 04.11. 15:00) |
| 2 | Story Points der Tickets | KI-Agent | 06.11. | Alle 100 Werte in Alt A stimmen mit den Daten von Shetty et al. überein, alle 300 Tickets haben einen Wert | `kontaminationstest/protokoll.md`, 06.11. |
| 3 | Umformulierungen des vollen Laufs (200): Zahlen und Bezeichner maschinell gegen das Original abgeglichen | KI-Agent mit Skript | 06.11. | 7 wortgleiche Titel korrigiert, übrige Meldungen erlaubte Lücken (Logs, IDs, URLs). Das Skript liegt nicht im Repository | `protokoll.md`, 06.11. |
| 4 | Stichprobe von 20 der 200 Umformulierungen, zufällig gezogen, neben dem Original angesehen | Autor A | 23.11. | kein Befund. Weitere Umformulierungen hat kein Mensch geprüft | `protokoll.md`, 23.11. |
| 5 | Bewertung aller 4.000 Antworten von Hand, verblindet (ohne Modell, Gruppe, Ticket-ID, Datum, zufällige Reihenfolge) | KI-Agent | 06.11. | Test 1: 0 wörtlich, 0 spezifisch, 453 allgemein, 747 unbekannt | `kontaminationstest/handauswertung/50/` (Commit a5f7fcf, vor der Auswertung) |
| 6 | Gegenprobe Skript gegen Bewertung von Hand | `skripte/auswertung.py` | 06.11. | Test 2: 1.200 von 1.200 Zahlen gleich. Test 3: 1.595 von 1.600, die 5 Abweichungen sind Lesefehler des Skripts | `ergebnisse/abgleich_50.csv`, `ergebnisse/zusammenfassung_50.md` |
| 7 | Die zehn Wiedergaben mit der höchsten 5-Gramm-Überlappung nach dem Entblinden erneut gelesen | KI-Agent | 06.11. | Übereinstimmung jeweils aus dem Titel oder öffentlich Bekanntem, alle bleiben „allgemein“ | `ergebnisse/zusammenfassung_50.md` |
| 8 | Auslegung „ein Satz, der nur den Titel wiedergibt, ist keine wörtliche Wiedergabe“ und die Wertung aller 48 Grenzfälle anhand der Liste mit Begründungen (nicht verblindet) | Autor A | 23.11. | bestätigt | `protokoll.md`, 23.11., Liste in `ergebnisse/zusammenfassung_50.md` |
| 9 | Zweitbewertung einer Stichprobe von 40 Wiedergaben (20 der 48 Grenzfälle, 20 übrige), verblindet, ohne Kenntnis der Erstbewertung | Autor B | 23.11. | 40 von 40 gleich | `handauswertung/zweitbewertung/bewertung_autor_b.csv` (vom KI-Agenten übertragen, Auswertungsplan Nachtrag 5) |
| 10 | Dieselben 40 Fälle, nur mit dem Bogen, ohne weiteren Kontext | Gemini 3.8 Flash (Google) | 23.11. | 40 von 40 gleich | `handauswertung/zweitbewertung/bewertung_gemini.csv` |
| 11 | Dieselben 40 Fälle erneut, nicht unabhängig (dasselbe Modell, kannte die Auswahl) | KI-Agent | 23.11. | 40 von 40 gleich | `handauswertung/zweitbewertung/wiederholung_ki.csv` |
| 12 | Auswertung aus den gespeicherten Antworten und Bewertungen neu gerechnet | KI-Agent | 27.11. | alle Ergebnisdateien inhaltlich identisch | – |
| 13 | `skripte/texte_holen.py` an drei Tickets (Alt A, Alt B, Neu) gegen die Texte vom 04.11. | KI-Agent | 27.11. | Titel und Beschreibung identisch | – |
| 14 | Die vier Wiedergaben, die der KI-Agent vor der Erstbewertung gesehen hatte (alle Alt B), blind nachbewertet, gemischt mit 16 weiteren, verblindet, ohne Kenntnis der Erstbewertung | neue Instanz des KI-Agenten ohne Vorwissen | 30.11. | 20 von 20 gleich | `handauswertung/blind_nachbewertung/bewertung_blind.csv` (Auswertungsplan Nachtrag 8, vor der Bewertung festgelegt). Der Bogen fehlt, weil er die Tickettexte enthält |

**Nicht gemacht:** Die in Nachtrag 6 geplante Nachprüfung der übrigen 33 Grenzfälle entfällt (Nachtrag 7). Der Schlüssel liegt unausgewertet in `handauswertung/nachpruefung/`, der Bogen fehlt, weil er die Tickettexte enthält.

**Was die Zweitbewertung nicht zeigt:** Alle 40 Fälle der Stichprobe hatte die Erstbewertung als „allgemein“ eingestuft. Die Übereinstimmung zeigt deshalb, dass die Bewertung beständig ist, nicht, dass ein echter Treffer erkannt worden wäre.

## Nachrechnung

| Nr. | Was | Wer | Wann | Ergebnis | Beleg |
|---|---|---|---|---|---|
| 1 | Alle Skripte auf dem Replikationspaket von Shetty et al. (Commit 37e73fa) erneut ausgeführt | KI-Agent | 27.11. | Werte wie in der Arbeit (Tabelle 2, Abbildung 1, Abschnitt 3.1) | `nachrechnung/ausgaben/` |
| 2 | Testtickets: Die Beispiel-Tickets der Few-Shot-Läufe sind Trainingstickets und kommen unter den Testtickets nicht vor | KI-Agent | 26.11. | bestätigt | Kommentar in `nachrechnung/shetty_nachrechnung_signifikanz.py` |
| 3 | Median-Baseline gegen den Wert aus Tawosi et al. (2024) | KI-Agent | 27.11. | 2,59 gegen 2,61 im Mittel der Projekte | `nachrechnung/ausgaben/trainierte_modelle_gegen_median.txt` |
| 4 | Die drei neuen Skripte (`shetty_haeufigkeit_gegen_skala.py`, `shetty_anteil_zu_hoch.py`, `villarrubia_zuordnung.py`) ausgeführt | KI-Agent | 16.12. | Werte wie in der Arbeit (Abschnitte 3.2 und 4.1, Tabelle 6) | `nachrechnung/ausgaben/` |
