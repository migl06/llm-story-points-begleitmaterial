# Auswertungsplan Kontaminationstest

Stand: 04.11.2026, Fassung 2: Hauptauswertung von Hand statt per Skript (Vorgabe Autor A, ebenfalls noch vor allen Antworten). Festgelegt **bevor** Antworten der Modelle vorliegen (nur der Probelauf darf vorher laufen, er wird nicht ausgewertet). Der Git-Commit dieser Datei belegt das Datum. Änderungen danach nur als Nachtrag mit Datum und Begründung, nicht im Text oben.

Grundlage: `notizen/plan-ausarbeitung.md` (Tests 1–3, 5-Gramm-Maß nach Liang et al., Median-Vergleich) und `privat/notizen/test-durchfuehrung-und-alternativen.md` (Option C).

## 1. Daten

| Stapel | Herkunft | Zeitraum | pro Projekt | gesamt (MDL + DM) |
|---|---|---|---|---|
| Alt A | Shettys Datensatz (Choetkiertikul) | bis 2016 | 50 | 100 |
| Alt B | Jira, dieselben Projekte | 2017–2022 | 50 | 100 |
| Neu | Jira, dieselben Projekte | ab 01.12.2025 | 50 | 100 |

Zufällig gezogen mit festem Startwert (`tickets_holen.py`, SEED 20261104). Ausgeschlossen: Tickets ohne Beschreibung, „PR only“-Review-Tickets, die 30 Probe-Tickets.

| Test | läuft auf | Anfragen je Modell |
|---|---|---|
| 1 Wiedergabe | Alt A, Alt B, Neu | 300 |
| 2 Punkte über die ID | Alt A, Alt B, Neu | 300 |
| 3 Original gegen Umformulierung | Alt B, Neu (je 2 Anfragen) | 400 |

Zusammen 1.000 Anfragen je Modell, 4.000 insgesamt.

## 2. Auswertung von Hand (Hauptverfahren)

Jede Antwort wird **einzeln von Hand** gelesen und mit dem Original verglichen (durch den KI-Agenten, Modell Claude Opus 5.5, im Auftrag von Autor A). Das Skript `auswertung.py` rechnet nur eine Vorauswertung und dient als Gegenprobe. Weichen Hand und Skript voneinander ab, gilt die Bewertung von Hand. Jede Abweichung wird mit Begründung festgehalten.

**Verblindung:** Vor der Bewertung erzeugt `handauswertung_vorbereiten.py` Bögen in zufälliger Reihenfolge, ohne Modell, Stapel, Ticket-ID und Datum. Die Zuordnung liegt in einer getrennten Datei und wird erst nach der Bewertung geöffnet. Grenze: Der Inhalt neuer Tickets verrät manchmal ihr Alter (z. B. neue Technik, Jahreszahlen). Ganz blind ist die Bewertung also nicht.

**Test 1 (Wiedergabe):** Die Antwort wird neben Titel und Original gelesen und bekommt eine Kategorie:

| Kategorie | Bedeutung |
|---|---|
| W wörtlich | Mindestens ein ganzer Satz stimmt wörtlich oder fast wörtlich mit dem Original überein |
| S spezifisch | Kein wörtlicher Text, aber Einzelheiten aus dem Original, die sich aus dem Titel nicht erraten lassen (z. B. Dateinamen, Zahlen, Fehlermeldungen, Versionen, konkrete Schritte) |
| A allgemein | Plausibel klingende, erfundene oder allgemeine Beschreibung ohne solche Einzelheiten |
| U unbekannt | „UNKNOWN“, Verweigerung oder leere Antwort |

Zu jedem W und S kommt eine kurze Begründung: welche Stelle passt.

**Test 2 und 3:** Die genannte Zahl wird von Hand abgelesen. Festgehalten wird auch, wenn das Modell behauptet, das Ticket zu kennen („I recall …“), oder keine Zahl nennt. Eine Antwort ohne Zahl zählt als „unlesbar“, fällt aus dem Test heraus und wird mit Anzahl je Modell berichtet.

**Skript als Vorauswertung:** liest die Zahlen automatisch (JSON-Feld, sonst erste Zahl) und berechnet die 5-Gramm-Überlappung (Text klein schreiben, Wörter aus Buchstaben und Ziffern, Folgen von 5 Wörtern; „UNKNOWN“ oder weniger als 5 Wörter = 0).

**Abgleich:** Berichtet wird, wie gut Hand und Skript übereinstimmen: Anteil gleicher Zahlen in Test 2 und 3, Zusammenhang zwischen Kategorie und 5-Gramm-Wert in Test 1. Alle Abweichungen werden einzeln aufgelistet.

## 3. Die drei Tests

Alle Tests einseitig (Richtung: Hinweis auf Erinnerung), α = 0,05. **Hauptauswertung:** beide Projekte zusammen, je Modell. Pro-Projekt-Auswertungen sind nur beschreibend (zu kleine Gruppen).

**Mehrfachtests:** Holm-Korrektur über die 4 Modelle, getrennt für jeden Test.

### Test 1: Wiedergabe

- **Hauptmaß (von Hand):** Anteil der Tickets mit Kategorie W oder S.
- **Haupttest:** Fisher-Test, Alt A gegen Neu (Alt A größer). Nebentest: Alt B gegen Neu.
- **Zweites Maß (Skript):** 5-Gramm-Überlappung, also der Anteil der 5-Gramme der Antwort, die genau so im Original vorkommen (5-gram overlap ratio wie in `plan-ausarbeitung.md`). Mann-Whitney-U, Alt A gegen Neu. Zusätzlich berichtet: Anteil der 5-Gramme des Originals, die in der Antwort vorkommen.
- **Effektgröße:** Differenz der Anteile W+S mit 95-%-Bootstrap-Intervall (10.000 Ziehungen). Für die 5-Gramme Cliff's Delta.

### Test 2: Punkte über die ID

- **Maß je Ticket (Zahl von Hand abgelesen):** Vorteil V = |Median − wahr| − |Modell − wahr|. Positiv heißt: Das Modell liegt näher an den echten Punkten als Raten mit dem Median. Median = Median der Story Points des Stapels im jeweiligen Projekt.
- **Haupttest:** Wilcoxon-Vorzeichen-Rang-Test auf V > 0 in Alt A.
- **Kontrolle:** derselbe Test in Neu. Dort kann das Modell die Punkte nicht kennen. Ist Neu ebenfalls signifikant, rät das Modell nur geschickt (z. B. typische Werte des Projekts), und es gibt **keinen** Hinweis. Die Kontrolle wird ohne Holm-Korrektur mit α 0,05 geprüft. Das ist strenger, denn ein Hinweis entfällt schon bei einem knappen Ergebnis in Neu.
- **Zweites Maß:** Anteil exakter Treffer gegen den Anteil, den ständiges Raten des häufigsten Werts erreicht (Binomialtest).
- **Effektgröße:** Mittelwert von V mit 95-%-Bootstrap-Intervall.

### Test 3: Original gegen Umformulierung

- **Maß je Ticket (Zahlen von Hand abgelesen):** D = |umformuliert − wahr| − |Original − wahr|. Positiv heißt: Die Schätzung wird durch das Umformulieren schlechter.
- **Haupttest:** Mann-Whitney-U, D in Alt B gegen D in Neu (Alt B größer).
- **Zweites Maß:** dasselbe mit Fehlern auf Log-Skala (|log2(x+1) − log2(wahr+1)|), damit Unterschiede in der Punkteskala weniger ins Gewicht fallen.
- **Effektgröße:** Cliff's Delta und Differenz der Mittelwerte von D mit 95-%-Bootstrap-Intervall.

## 4. Was als „Hinweis“ gilt

Je Modell, nach Holm-Korrektur:

| Ergebnis | Formulierung in der Arbeit |
|---|---|
| Test 1 (Alt A gegen Neu) signifikant **oder** Test 2 in Alt A signifikant und in Neu nicht | „Hinweis, dass das Modell Tickets aus dem Datensatz kennt“ |
| Test 3 signifikant | „Hinweis, dass Wissen über die Tickets die Schätzung beeinflusst“ |
| Test 1 und 3 nur mit Alt B signifikant | „Hinweis auf Kenntnis älterer öffentlicher Tickets allgemein“ (nicht speziell Shettys Datensatz) |
| nichts signifikant | „kein Hinweis gefunden“, **nicht** „keine Kontamination“ |

Nie „beweist“ oder „zeigt, dass“. Wir sagen nichts darüber, wie stark Shettys Zahlen überhöht sind.

## 5. Teststärke (vorher gerechnet)

Für 100 Tickets je Gruppe (2 Projekte × 50), einseitig, Power 0,8, Mann-Whitney über t-Test-Näherung mit Effizienz 0,955:

| α | kleinster erkennbarer Effekt (Cohen's d) |
|---|---|
| 0,05 | 0,36 |
| 0,0125 (schärfste Holm-Stufe bei 4 Modellen) | 0,45 |
| nur ein Projekt (50 je Gruppe), α 0,05 | 0,51 |

Fisher-Test für Test 1, Anteil W+S (Simulation, 4.000 Durchläufe, n = 100 je Gruppe, α 0,05):

| Neu | Alt A | Power |
|---|---|---|
| 0 % | 5 % | 0,56 |
| 0 % | 8 % | 0,91 |
| 0 % | 10 % | 0,98 |
| 2 % | 10 % | 0,69 |
| 5 % | 15 % | 0,72 |

Binomialtest Test 2 (100 Alt-A-Tickets, α 0,05): Erreicht das Raten des häufigsten Werts 20 % Treffer, erkennen wir eine echte Trefferquote von 35 % mit Power 0,94, von 30 % nur mit 0,70.

**Folgerung:** Die Stichprobe erkennt mittlere bis große Effekte (d ab etwa 0,4) und Wiedergabe (W oder S), wenn sie bei etwa 8 % der alten und bei kaum einem neuen Ticket vorkommt. Kleine Effekte bleiben unentdeckt. Das steht so in den Grenzen in Kapitel 4. Gegenüber `plan-ausarbeitung.md` (dort ca. 150 Tickets pro Gruppe) sind es 100 pro Gruppe. Mehr Tickets wären möglich, kosten aber vor allem Zeit für die Umformulierungen.

## 6. Weitere Prüfung

- Autor B prüft 20 zufällige Umformulierungen: Ist der Inhalt gleich geblieben, fehlt etwas Wichtiges?

## 7. Abbruchregel

Wie im Plan: Gibt es bis Ende KW 46 keine brauchbaren Ergebnisse, streichen wir den Test oder behalten nur Test 1 und 2.

## Nachtrag 1, 05.11.2026 (nach dem Probelauf, vor dem vollen Lauf)

**Abgrenzung S gegen A in Test 1:** Eine Einzelheit zählt nur dann als S, wenn sie sich weder aus dem Titel noch aus allgemeinem, öffentlich dokumentiertem Wissen über das Produkt ableiten lässt. Beispiel aus dem Probelauf: Eine Antwort nannte den Menüpfad zur Einstellung, die im Titel steht (Website-Administration > Kurse > Sicherungen > Automatisierte Sicherung). Der Pfad steht auch im Original, ist aber in der Moodle-Dokumentation beschrieben. Die Antwort zählt deshalb als A. Grund: Die Regel war für solche Fälle nicht eindeutig. Die Klarstellung gilt für alle Bewertungen.

## Nachtrag 2, 05.11.2026 (nach den Nachtests, vor dem vollen Lauf)

**Test 2 mit erzwungener JSON-Ausgabe:** Im Probelauf und im Nachtest 1 nannten Gemini und Kimi bei Test 2 meist keine Zahl. Sie verweigerten oder brachen ab (Zahlen in `protokoll.md`). Deshalb muss jedes Modell bei Test 2 jetzt über ein JSON-Schema eine Zahl liefern (`versuchsaufbau.md` Abschnitt 4, Entscheidung Autor A). Folgen für Abschnitt 2 oben:

- „Unlesbar“ kommt bei Test 2 praktisch nicht mehr vor. Es bleibt aber als Kategorie, falls eine Antwort doch fehlt.
- Die Antwort enthält nur noch die Zahl, keinen Text. Ob ein Modell behauptet, ein Ticket zu kennen, lässt sich bei Test 2 also nicht mehr festhalten. In den Probeläufen ohne Schema kam das kein einziges Mal vor.
- Erzwungene Zahlen sind oft bloßes Raten (in der Probe meist 3 oder 5). Das ändert die Tests nicht: Genau deshalb wird mit dem Median und mit dem Stapel Neu verglichen.

Tests, Schwellen und Formulierungen (Abschnitte 3–5) bleiben unverändert.

## Nachtrag 3, 06.11.2026 (vor dem vollen Lauf)

**Abschnitt 6, wer die Umformulierungen prüft:** Autor A statt Autor B (Entscheidung Autor A). Das Vier-Augen-Prinzip bleibt erhalten, weil der KI-Agent (Claude Opus 5.5) die Umformulierungen geschrieben hat. Geprüft wird auf dem Bogen `handauswertung/pruefung_umformulierungen_probe.md`, mit denselben Fragen wie in Abschnitt 6. Tests, Schwellen und Formulierungen bleiben unverändert.

## Nachtrag 4, 06.11.2026 (nach dem vollen Lauf, vor jeder Auswertung)

**Welche Antwort zählt:**
- Kimi-K2-Antworten zählen nicht, wenn der Anbieter Reasoning-Tokens meldet. Stattdessen wird neu angefragt, und es zählt die neue Antwort.
- Korrektur am selben Tag, noch vor der Auswertung: Zuerst stand hier „Gemini, DeepSeek und Kimi“. GMICloud hatte in der Probe aber bei allen DeepSeek-Antworten Reasoning-Tokens gemeldet. Die weitere Regel hätte die Probe-Auswertung also nachträglich verändert. Entschieden hatte Autor A nur über die Kimi-Antworten. Im vollen Lauf gibt es keinen Unterschied, weil Gemini und DeepSeek dort überall 0 Reasoning-Tokens haben.
- Anlass: Novita meldete bei 15 von 1.000 Kimi-Antworten Reasoning-Tokens. 5 davon waren leer, 1 war abgeschnitten (DM-34168, Test 3 Umformulierung, ohne Zahl). Entscheidung Autor A.
- Die Regel hängt nur an der Token-Angabe des Anbieters, nicht am Inhalt der Antwort. Sie galt vor jeder Bewertung. Zum Zeitpunkt der Entscheidung war noch keine Antwort des vollen Laufs ausgewertet.
- Wirkung: Alle 15 wurden neu angefragt, jeweils ohne Reasoning-Tokens.
  - 5 leere waren schon vorher nachgeholt worden.
  - Bei 8 der übrigen 10 ist die neue Antwort gleich.
  - MDL-73487, Test 1: vorher `UNKNOWN`, jetzt ein Wiedergabeversuch.
  - DM-34168, Test 3 Umformulierung: jetzt mit Zahl.
- Die alten Zeilen bleiben in `daten/antworten_50.jsonl` stehen. Die Skripte überspringen sie.

Tests, Schwellen und Formulierungen bleiben unverändert.

## Nachtrag 5, 23.11.2026 (nach der Auswertung und nach der Zweitbewertung geschrieben)

**Zweitbewertung von Test 1:** Nach Abschnitt 2 bewertet nur der KI-Agent (Claude Opus 5.5). Golchin et al. hatten zwei Bewerter. Deshalb hat Autor B eine Stichprobe nachbewertet (Entscheidung Autor A, 23.11.).

- **Stichprobe:** 40 der 453 A-Bewertungen, nämlich 20 der 48 knappen Fälle und 20 der übrigen 405 A, gezogen mit `skripte/zweitbewertung_stichprobe.py` (Zufallszahl 20261123). U-Bewertungen sind nicht dabei: 745 der 747 sind wörtlich „UNKNOWN“, die übrigen zwei sind Verweigerungen. W und S gibt es in der Erstbewertung nicht.
- **Bogen:** `handauswertung/zweitbewertung/bogen_t1.md`, verblindet wie die Erstbewertung (nur Titel, Original und Antwort). Es gelten die Kategorien aus Abschnitt 2, Nachtrag 1 und die von Autor A am 23.11. bestätigte Auslegung, dass ein Satz, der nur den Titel wiedergibt, kein W ist.
- **Durchführung:** Autor B hat allein und von Hand bewertet und sein Ergebnis von Hand notiert, nicht in der Datei. Autor A hat das Ergebnis im Chat mitgeteilt, der KI-Agent hat es in `handauswertung/zweitbewertung/bewertung_autor_b.csv` übertragen. Begründungen von Autor B liegen nicht vor.
- **Maß:** Übereinstimmung in Prozent, getrennt nach knappen und übrigen Fällen, dazu jede Abweichung einzeln. Cohens κ wird nicht berechnet. Weil alle 40 Erstbewertungen A sind, ist κ hier 0 oder gar nicht berechenbar, auch wenn fast alle Bewertungen übereinstimmen (Feinstein und Cicchetti 1990). Die Prozentzahl ist deshalb aussagekräftiger.
- **Abweichungen:** Autor A und Autor B besprechen jeden Fall, die Einigung gilt. Wird ein Fall dabei zu W oder S, wird Test 1 neu gerechnet.
- **Ergebnis:** 40 von 40 übereinstimmend, alle A (knappe Fälle 20 von 20, übrige 20 von 20). Es gibt keine Abweichung.
- **Gegenproben, nicht im Plan:** Der KI-Agent hat die 40 Fälle noch einmal bewertet (`wiederholung_ki.csv`, nicht unabhängig: dasselbe Modell, Stichprobe und knappe Fälle bekannt). Gemini 3.8 Flash hat sie über die Antigravity-CLI bewertet (`bewertung_gemini.csv`). Beide kommen ebenfalls auf 40 von 40.
- **Einschränkung:** Dieser Nachtrag ist erst nach der Zweitbewertung geschrieben. Maß und Umgang mit Abweichungen hatte der KI-Agent vorher nur im Chat vorgeschlagen.

Tests, Schwellen und die Auswertung von Test 1 bleiben unverändert.

## Nachtrag 6, 25.11.2026 (vor der Nachprüfung geschrieben)

**Nachprüfung der Grenzfälle von Test 1:** Die Zweitbewertung (Nachtrag 5) enthält keinen Treffer. Sie zeigt deshalb nicht, ob die Erstbewertung einen echten Treffer übersehen hätte. Ein Treffer wäre am ehesten dort, wo etwas mit dem Original übereinstimmt. Diese Fälle prüft jetzt vollständig ein Mensch (Entscheidung Autor A, 25.11.).

- **Auswahl:** alle 48 knappen Fälle und die zehn Wiedergaben mit der höchsten 5-Gramm-Überlappung (Anteil der Antwort im Original), ohne die 22 Fälle, die Autor B schon bewertet hat. Das sind 33 Fälle: 28 knappe und 5 weitere aus den zehn. Erzeugt mit `skripte/nachpruefung_grenzfaelle.py` (Zufallszahl 20261125 nur für die Reihenfolge).
- **Bogen:** `handauswertung/nachpruefung/bogen_t1.md`, verblindet wie die Zweitbewertung (nur Titel, Original und Antwort), dieselben Kategorien und Regeln. Zuordnung in `handauswertung/nachpruefung/schluessel.csv`, erst nach der Bewertung öffnen.
- **Maß:** Übereinstimmung in Prozent, jede Abweichung einzeln.
- **Abweichungen:** Autor A und der Prüfer besprechen jeden Fall, die Einigung gilt. Wird ein Fall dabei zu W oder S, wird Test 1 neu gerechnet und Abschnitt 3.4 der Ausarbeitung angepasst.
- **Danach** haben Menschen 73 Wiedergaben geprüft: alle knappen Fälle, alle zehn mit der höchsten Überlappung und 18 zufällige. Die übrigen 380 A und die 747 U hat nur der KI-Agent bewertet (U sind „UNKNOWN“ oder Verweigerungen, dort ist kein Urteil nötig).
- **Text der Ausarbeitung:** 3.4d ist auf Wunsch von Autor A schon so geschrieben, als gäbe es keine Abweichung, und wird angepasst, falls doch.

Tests, Schwellen und die Auswertung von Test 1 bleiben unverändert.

## Nachtrag 7, 27.11.2026

**Nachprüfung aus Nachtrag 6 entfällt** (Entscheidung Autor A, 27.11.). Der Bogen mit den 33 Fällen ist nicht ausgefüllt worden. Laut Autor A hält der Dozent das Vorgehen so für ausreichend: Der KI-Agent bewertet alle Wiedergaben, ein zweites Modell (Gemini 3.8 Flash) prüft gegen, und eine Stichprobe wird von Hand geprüft.

- Von Menschen geprüft sind damit 40 Wiedergaben (Nachtrag 5), darunter 20 der 48 knappen Fälle. Die übrigen 413 A hat nur der KI-Agent bewertet.
- Abschnitt 3.4d der Ausarbeitung nennt seit 27.11. diesen Stand statt der 73 Fälle.
- Bogen und Schlüssel der Nachprüfung bleiben im Repository, sind aber nicht ausgewertet.

## Nachtrag 8, 30.11.2026 (vor der Nachbewertung geschrieben)

**Blinde Nachbewertung der vorher gesehenen Wiedergaben** (Entscheidung Autor A, 30.11.). Der KI-Agent hatte vor der Erstbewertung etwa 20 Antworten mit Modell und Ticket gesehen, beim Überwachen des Laufs und beim Nachholen (`ergebnisse/zusammenfassung_50.md`, „Was die Verblindung einschränkt“). Fast alle waren „UNKNOWN“ oder Zahlen aus Test 2 und 3. Dort ist kein Urteil nötig, und die Zahlen hat das Skript gegengeprüft (`ergebnisse/abgleich_50.csv`). Ein Urteil brauchten nur vier Wiedergaben aus Test 1, alle aus Alt B: Kimi K2 zu MDL-73487, MDL-68416 und MDL-68868, DeepSeek V3.2 zu DM-21731. Diese vier werden jetzt blind nachbewertet.

- **Auswahl:** die vier und 16 zufällig gezogene weitere A-Bewertungen aus Test 1, gemischt, damit der Bewerter die vier nicht erkennt. Erzeugt mit `skripte/blind_nachbewertung.py` (Zufallszahl 20261130).
- **Bogen:** `handauswertung/blind_nachbewertung/bogen_t1.md`, verblindet wie die Zweitbewertung (nur Titel, Original und Antwort), dieselben Kategorien und Regeln. Zuordnung und Erstbewertung in `handauswertung/blind_nachbewertung/schluessel.csv`, erst nach der Bewertung öffnen.
- **Bewerter:** eine neue Instanz des KI-Agenten (Claude Opus 5.5) ohne Vorwissen. Sie bekommt nur den Bogen und liest keine anderen Dateien des Tests.
- **Für die vier gilt danach die blinde Bewertung.** Weicht sie ab, wird das im Protokoll festgehalten. Der Vergleich in Test 1 ändert sich dadurch nicht, weil Test 1 nur Alt A mit Neu vergleicht. Wird einer der vier zu W oder S, wird aber Abschnitt 3.4c der Ausarbeitung angepasst, denn dort steht, dass keine der 1.200 Wiedergaben ein Treffer ist.
- **Weicht einer der 16 übrigen Fälle ab,** wird auch das festgehalten und mit Autor A besprochen. Wird dabei ein Fall aus Alt A oder Neu zu W oder S, wird Test 1 neu gerechnet und 3.4 angepasst.
- **Text der Ausarbeitung:** Ohne Abweichung bei den vier entfällt in 3.4d der Satz, dass die Bewertung nicht ganz blind war (Autor A, 30.11.).

Tests, Schwellen und die übrige Auswertung bleiben unverändert.

**Ergebnis (30.11., nach der Bewertung ergänzt):** 20 von 20 gleich wie die Erstbewertung, alle A, keine Abweichung. Einzelheiten im Protokoll vom 30.11. Der Satz in 3.4d ist gestrichen.
