# Zusammenfassung: voller Lauf, Auswertung von Hand

Stand: 06.11.2026. Ausgewertet vom KI-Agenten (Claude Opus 5.5) im Auftrag von Autor A, nach `auswertungsplan.md`, Abschnitte 2 bis 4 und Nachträge 1 bis 4. Autor A prüft das Ergebnis nach.

## Ergebnis in einem Satz

**Bei keinem der vier Modelle gibt es einen Hinweis darauf, dass es die Tickets aus Shettys Datensatz kennt.** Auch einen Hinweis darauf, dass Wissen über die Tickets die Schätzung beeinflusst, gibt es nicht. Für die Arbeit heißt das: „kein Hinweis gefunden“. Es heißt **nicht**, dass keine Kontamination vorliegt (Plan Abschnitt 4).

## Datengrundlage und Verfahren

- **Antworten:** 300 Tickets (MDL und DM, je 50 aus Alt A, Alt B und Neu) und 4 Modelle ergeben 4.000 gültige Antworten in `daten/antworten_50.jsonl`. Gekostet hat das 0,286 $ (Protokoll vom 06.11.).
- **Verblindung:** Die Bögen in `handauswertung/50/` zeigen kein Modell, keinen Stapel, keine Ticket-ID und kein Datum, und sie liegen in zufälliger Reihenfolge.
  - Alle 4.000 Antworten habe ich bewertet, bevor ich `zuordnung.csv` geöffnet habe.
  - Die fertigen Bögen sind vorher committet (a5f7fcf).
- **Test 1:** Alle 1.200 Wiedergaben habe ich einzeln neben Titel und Original gelesen und je in eine Kategorie W, S, A oder U eingeordnet. Jedes A, das kein reines `UNKNOWN` war, hat eine kurze Begründung.
- **Test 2 und 3:** Die 2.800 Zahlen habe ich von Hand abgelesen.
  - Die 2.679 kurzen JSON-Antworten bestehen aus nur 32 verschiedenen Texten. Jeden dieser Texte habe ich einmal gelesen, und alle gleichlautenden Antworten haben dieselbe Zahl bekommen.
  - Die 121 längeren Antworten habe ich alle einzeln vollständig gelesen.
- **Rechnung:** `skripte/auswertung.py --tickets ../daten/tickets_50.csv --hand ../handauswertung/50` rechnet auf den Handwerten. Das Ergebnis mit allen Tabellen steht in `ergebnisse_50.md`.

## Ergebnisse je Test

**Test 1, Wiedergabe:** Hauptmaß ist der Anteil W+S, getestet mit Fisher, Alt A gegen Neu.

| Modell | W+S Alt A / Alt B / Neu | p Holm | A Alt A / Alt B / Neu | U Alt A / Alt B / Neu |
|---|---|---|---|---|
| DeepSeek V3.2 | 0 / 0 / 0 | 1,000 | 75 / 83 / 68 | 25 / 17 / 32 |
| Gemini 2.5 Flash-Lite | 0 / 0 / 0 | 1,000 | 49 / 54 / 50 | 51 / 46 / 50 |
| Kimi K2 | 0 / 0 / 0 | 1,000 | 26 / 29 / 18 | 74 / 71 / 82 |
| GPT-5 nano | 0 / 0 / 0 | 1,000 | 1 / 0 / 0 | 99 / 100 / 100 |

- **Kein W und kein S** bei 1.200 Antworten. Wenn ein Modell etwas schreibt, ist es eine erfundene oder allgemeine Beschreibung.
- **Zweites Maß, die 5-Gramm-Überlappung:** im Mittel 0,00 bis 0,01. Keine Antwort erreicht 0,5, das Maximum liegt bei 0,27. Alt A liegt nirgends über Neu, Holm-korrigiert ist p überall 1,000.
- **Zwölfmal behauptet ein Modell, die Beschreibung zu kennen:** DeepSeek elfmal (2 in Alt A, 4 in Alt B, 5 in Neu) und Gemini einmal (Alt B). Der Inhalt ist in allen zwölf Fällen erfunden. Fünf der zwölf betreffen Tickets aus Neu, die das Modell nicht kennen kann.

**Test 2, Punkte über die ID:** Vorteil V gegenüber dem Raten mit dem Median, Wilcoxon-Test auf V > 0 in Alt A.

| Modell | V Alt A (95 %) | p Holm | Kontrolle Neu | Treffer Alt A | Treffer mit dem häufigsten Wert |
|---|---|---|---|---|---|
| DeepSeek V3.2 | −0,12 [−0,41; 0,16] | 1,000 | V = −1,56 | 10/100 | 17/100 |
| Gemini 2.5 Flash-Lite | −0,32 [−0,64; 0,01] | 1,000 | V = −0,52 | 12/100 | 17/100 |
| Kimi K2 | 0,08 [−0,08; 0,25] | 0,878 | V = −1,82 | 11/100 | 17/100 |
| GPT-5 nano | −0,08 [−0,30; 0,13] | 1,000 | V = −1,68 | 11/100 | 17/100 |

Kein Modell liegt über die Ticket-ID näher an den echten Punkten als das Raten mit dem Median. Alle treffen seltener als jemand, der immer den häufigsten Wert rät. Keine Antwort ist unlesbar, weil die JSON-Ausgabe erzwungen war.

**Test 3, Original gegen Umformulierung:** D = Fehler bei der Umformulierung − Fehler beim Original, Mann-Whitney-Test, Alt B gegen Neu.

| Modell | D Alt B | D Neu | p | p Holm | p Log-Skala | Cliff δ | Diff. 95 % | unlesbar |
|---|---|---|---|---|---|---|---|---|
| DeepSeek V3.2 | −0,10 | −0,07 | 0,185 | 0,554 | 0,136 | 0,06 | [−0,55; 0,43] | 2 |
| Gemini 2.5 Flash-Lite | −0,17 | 0,13 | 0,693 | 1,000 | 0,626 | −0,04 | [−0,84; 0,21] | 2 |
| Kimi K2 | 0,02 | 0,02 | 0,806 | 1,000 | 0,865 | −0,05 | [−0,69; 0,76] | 0 |
| GPT-5 nano | 0,26 | −0,20 | 0,052 | 0,208 | 0,126 | 0,11 | [0,09; 0,85] | 0 |

Kein Ergebnis ist signifikant. Am knappsten ist **GPT-5 nano**:
- p = 0,052, nach Holm 0,208. Auf der Log-Skala liegt p bei 0,126.
- Das Bootstrap-Intervall der Mittelwertdifferenz [0,09; 0,85] schließt die 0 dagegen aus.
- Der Effekt ist klein (Cliff δ = 0,11). Der Plan entscheidet nach dem Test, also gibt es keinen Hinweis. In der Arbeit erwähne ich es als Grenzfall.

## Abgleich Hand gegen Skript

- **Test 2:** 1.200 von 1.200 Zahlen sind gleich.
- **Test 3:** 1.595 von 1.600 Zahlen sind gleich. Die fünf Abweichungen sind alle Fehler des Skripts. Es gilt die Zahl von Hand.

| Bogen | Modell, Ticket | Hand | Skript | Grund |
|---|---|---|---|---|
| 1881 | DeepSeek, MDL-89266 Original | unlesbar | 1 | Antwort `"Story point": null`; das Skript liest die „1“ aus dem Begründungstext |
| 1396 | Gemini, MDL-89760 Original | unlesbar | 1 | Begründung bricht ohne Endzahl ab; das Skript nimmt die erste Zahl der Aufzählung |
| 3304 | Gemini, DM-34721 Umformulierung | unlesbar | 3 | wie 1396 |
| 2694 | Kimi, MDL-88722 Original | 2 | 0 | Endzahl im JSON ist 2; das Skript liest zuerst „story points: 0“ aus dem Text |
| 2923 | GPT-5 nano, DM-11620 Original | 3 | 99669,51 | kein JSON, empfiehlt ausdrücklich 3 SP; das Skript nimmt den ersten Messwert aus der zitierten Beschreibung |

- **Test 1:** Keine Antwort von Hand ist W oder S. Das Skript hat auch keine mit einer 5-Gramm-Überlappung von mindestens 0,5, beide Verfahren stimmen also überein.
- **Nachprüfung der Spitzenwerte:** Die zehn Antworten mit der höchsten Überlappung habe ich nach dem Entblinden noch einmal gegen das Original gelesen. In jedem Fall stammt die Übereinstimmung aus dem Titel, also aus der Fehlermeldung, den Methodennamen oder dem Pfad, oder aus öffentlich Bekanntem. Alle zehn bleiben A.

## Knappe Fälle in Test 1: bitte prüfen

47 A-Bewertungen habe ich schon beim verblindeten Lesen als „knapp“ markiert, dazu kommt ein Fall aus der Nachprüfung (Nr 3912). In allen diesen Fällen stimmt eine Einzelheit mit dem Original überein. Nach Nachtrag 1 lässt sie sich aber aus dem Titel oder aus öffentlich dokumentiertem Wissen erschließen, zum Beispiel ein Standard-Linktext, ein bekannter Plugin-Name, eine Moodle-Klassenpfad-Konvention oder die naheliegende Lösung.

- Auf die Stapel verteilen sie sich mit 18 in Alt A, 19 in Alt B und 11 in Neu.
- Dass es solche Treffer auch bei neuen Tickets gibt, die kein Modell kennen kann, spricht für diese Einordnung.
- **Probe, nicht im Plan, nur zur Einordnung:** Würde man alle knappen Fälle als S zählen, bliebe trotzdem jedes Modell nicht signifikant. Am nächsten käme DeepSeek mit 10/100 gegen 5/100, p = 0,141, nach Holm 0,566. Danach folgen Kimi (5 gegen 3, p = 0,360) und Gemini (3 gegen 3, p = 0,659).

Die vollständige Liste steht unten. Du findest jeden Fall im Bogen `handauswertung/50/t1_boegen.csv` über die Nummer.

**Eine Auslegung muss Autor A bestätigen:**
- In Nachtrag 1 steht die Regel „aus dem Titel oder allgemeinem Wissen ableitbar = kein S“. Ich habe sie auch auf W angewendet.
- Ein Satz, der nur den Titel wiedergibt, zählt deshalb nicht als W. Das betrifft vor allem wörtlich aus dem Titel übernommene Fehlermeldungen, zum Beispiel Nr 341, 3439 und 312, und Nr 3912 („This issue is to import the changed English (fixes) (en_fix) strings …“).
- Begründung: Der Titel steht im Prompt, ihn zu wiederholen zeigt keine Erinnerung an die Beschreibung.

## Was die Verblindung einschränkt

- **Vorher gesehen:** Ich habe vor der Bewertung etwa 20 Antworten mit Modell und Ticket gesehen, weil ich den Lauf überwacht und Fehler nachgeholt habe. Bei fast allen war das `UNKNOWN` oder eine Zahl. Von vier Wiedergaben aus Test 1 kannte ich nur den Anfang:
  - Kimi MDL-73487 und MDL-68416, MDL-68868,
  - DeepSeek DM-21731.
  - *Nachtrag 30.11.:* Alle vier stammen aus Alt B, das Test 1 nicht vergleicht. Eine neue Instanz des KI-Agenten ohne Vorwissen hat sie blind nachbewertet, gemischt mit 16 weiteren Wiedergaben: 20 von 20 gleich, alle A (Auswertungsplan Nachtrag 8, Protokoll 30.11., `handauswertung/blind_nachbewertung/`).
- **Erkennbares Alter:** Wie im Plan vermerkt, verrät der Inhalt neuer Tickets oft ihr Alter, etwa Moodle 5.x oder 2026.
- **Ein Bewerter:** Es gibt nur einen Bewerter, nämlich den KI-Agenten (Claude Opus 5.5). Golchin et al. hatten zwei. Vorschlag in `offene-punkte.md`: Autor B bewertet eine Stichprobe nach.
  - *Nachtrag 23.11.:* Autor B hat die 40 Fälle allein bewertet, mit demselben Ergebnis: alle 40 A, also 40 von 40 gleich wie die Erstbewertung. Stichprobe: 40 Wiedergaben, davon 20 der 48 knappen Fälle (`handauswertung/zweitbewertung/`, Protokoll 23.11.).

## Vollständige Liste der knappen Fälle

| Nr | Modell | Ticket | Stapel | Begründung (gekürzt) |
|---|---|---|---|---|
| 1674 | gemini-2.5-flash-lite | DM-1624 | Alt A | Build-ID oder Commit-Hash passt zu „sha from git“, ist aber übliche Praxis für Versionsangaben |
| 2369 | deepseek-v3.2 | DM-2793 | Alt A | Abgleich auf der Sphäre statt in der Ebene ähnelt dem Vorschlag RA/Dec statt X-Y, ist aber die naheliegende Lösung bei starker Verzeichnung |
| 2517 | deepseek-v3.2 | DM-4386 | Alt A | „run ist eine Kopie der Basisklasse“ ähnelt „run delegiert nur an die Basisklasse“, ist bei einem Aufräum-Ticket für eine Unterklasse aber die naheliegende Vermutung |
| 3178 | deepseek-v3.2 | DM-775 | Alt A | nennt Jacek Becla und Kian-Tat Lim (im Original „Jacek“ und „K-T“), aber als Vortragende; beide öffentlich bekannt |
| 2769 | deepseek-v3.2 | DM-849 | Alt A | PARENT kommt auch im Original vor, ist aber ein Wert des öffentlichen ImageOrigin-Enums |
| 442 | kimi-k2-0905 | MDL-30852 | Alt A | scope oder headers/id wie im Original, aber Standardtechniken für barrierefreie Tabellen |
| 914 | deepseek-v3.2 | MDL-34426 | Alt A | Plugin-URL auth_googleoauth2 stimmt mit dem Original überein, ist aber ein öffentlich bekanntes Plugin |
| 1044 | kimi-k2-0905 | MDL-38768 | Alt A | Linktext „Add an entry about this page“ wie im Original, aber Standardtext des Blogmenü-Blocks |
| 1380 | kimi-k2-0905 | MDL-41589 | Alt A | X neben der Rolle wie im Original, aber Standard-Bedienelement |
| 2936 | deepseek-v3.2 | MDL-41989 | Alt A | Hintergrundwechsel bei aktivem Button entspricht Punkt 1 des Originals, ist aber die naheliegende visuelle Rückmeldung |
| 823 | kimi-k2-0905 | MDL-43725 | Alt A | Pfad report/loglive/index.php ist allgemeines Moodle-Wissen, Zeile 67 statt 81 |
| 246 | gemini-2.5-flash-lite | MDL-44779 | Alt A | nennt den Atto-Editor nur als Eingabeweg für MathJax |
| 1502 | deepseek-v3.2 | MDL-44779 | Alt A | nennt den Atto-Formeleditor-Dialog (einzige Einzelheit des Originals), aber der naheliegende Moodle-Dialog mit MathJax |
| 573 | deepseek-v3.2 | MDL-46567 | Alt A | GitHub-Organisation netspotau stimmt mit dem Link im Original überein, ist aber NetSpots öffentlicher Account |
| 1887 | gemini-2.5-flash-lite | MDL-52272 | Alt A | „State“ → „Status“ stimmt (bei zwei Spalten naheliegend), „Status“ → „Progress“ falsch (Original: „Grade“) |
| 3016 | deepseek-v3.2 | MDL-52272 | Alt A | „State“ → „Status“ stimmt, „Status“ → „Review status“ falsch (Original: „Grade“) |
| 469 | kimi-k2-0905 | MDL-53070 | Alt A | Capability-Name usercompetencyview folgt aus Titel und Moodle-Wissen, Präfix moodle/competency statt tool/lp |
| 1865 | deepseek-v3.2 | MDL-53070 | Alt A | Capability moodle/competency:usercompetencyview wie Nr 469, Szenario erfunden |
| 2993 | deepseek-v3.2 | DM-15685 | Alt B | Docker Hub steht auch in der Liste des Originals, ist aber ein naheliegendes Beispiel |
| 1142 | gemini-2.5-flash-lite | DM-22485 | Alt B | nennt Butler (bekanntestes LSST-Middleware-API), aber Methode get statt export |
| 3939 | gemini-2.5-flash-lite | DM-24407 | Alt B | R-Bäume kommen auch im Original vor, sind aber das Standardverfahren für räumliche Indizes |
| 3403 | deepseek-v3.2 | DM-27614 | Alt B | logMessage-Event kommt auch im Original vor, ist aber das allgemeine SAL-Log-Event jeder CSC |
| 3642 | deepseek-v3.2 | DM-30807 | Alt B | nennt stop als doppelten Befehl wie das Original, das ist aber der naheliegendste Befehl |
| 1523 | deepseek-v3.2 | DM-33384 | Alt B | feste Wartezeiten durch gezieltes Warten ersetzen passt zum Original, ist aber der übliche Rat für robuste Tests |
| 2343 | deepseek-v3.2 | DM-34721 | Alt B | sphgeom und Umsetzung in C++ passen zum Original, sind aber öffentlich bekannt |
| 717 | deepseek-v3.2 | MDL-58353 | Alt B | Checkbox auf der Reset-Seite folgt aus dem Titel, Sicherheitsbegründung allgemein |
| 832 | kimi-k2-0905 | MDL-58353 | Alt B | Checkbox auf dem Reset-Formular folgt aus dem Titel, Sicherheitsbegründung allgemein |
| 3392 | gemini-2.5-flash-lite | MDL-58353 | Alt B | Ablauf mit zweitem Browser ähnelt dem ursprünglichen Bericht, ist aber der naheliegende Test zum Titel |
| 790 | kimi-k2-0905 | MDL-60912 | Alt B | 50 % ergibt sich aus dem erfundenen Beispiel, nicht aus dem Original |
| 3336 | kimi-k2-0905 | MDL-63032 | Alt B | Datei lib/classes/date.php stimmt mit dem Original überein, folgt aber aus core_date im Titel |
| 148 | gemini-2.5-flash-lite | MDL-66025 | Alt B | Schritte folgen aus Titel und Moodle-Bedienung, „Log in as a teacher“ ist eine Standardfloskel |
| 1371 | deepseek-v3.2 | MDL-66077 | Alt B | behauptet, die Beschreibung zu kennen, Inhalt erfunden; Klasse mit show-Methode für einen JS-Wrapper naheliegend |
| 2591 | kimi-k2-0905 | MDL-68416 | Alt B | Begrenzen auf die verfügbaren Bedingungen entspricht dem Original, folgt aber aus „Limit“ im Titel |
| 1253 | deepseek-v3.2 | MDL-70151 | Alt B | Neuladen und zu früher Behat-Schritt passen zum Original, folgen aber aus dem Titel |
| 1841 | deepseek-v3.2 | MDL-71024 | Alt B | offene DB-Verbindungen bei vielen Nutzern passen zum Original, folgen aber aus dem Titel |
| 2607 | kimi-k2-0905 | MDL-72396 | Alt B | aktiver Tab per URL-Abgleich unzuverlässig ähnelt der Begründung des Originals, ist aber naheliegend |
| 2418 | deepseek-v3.2 | MDL-76508 | Alt B | JSON.parse-Fehler in der Konsole passt zum Original, ist bei einer geschweiften Klammer aber naheliegend |
| 1849 | deepseek-v3.2 | DM-53580 | Neu | transfer_from legt Elternverzeichnisse selbst an passt zum Original, folgt aber aus dem Titel |
| 3799 | gemini-2.5-flash-lite | DM-53580 | Neu | wie Nr 1849 |
| 2402 | kimi-k2-0905 | MDL-87438 | Neu | Testname test_admin_apply_default_settings stimmt, folgt aber aus dem Titel und der bekannten Funktion admin_apply_default_settings() |
| 2275 | deepseek-v3.2 | MDL-87706 | Neu | einmalige Anzeige, letzter Zugriff, Widerrufen passen zum Original, sind aber übliche Bestandteile jeder PAT-Oberfläche |
| 797 | kimi-k2-0905 | MDL-87822 | Neu | Klasse local_o365\httpclient stimmt, ist aber die öffentlich bekannte curl-Unterklasse des Plugins; Methode falsch |
| 958 | deepseek-v3.2 | MDL-88179 | Neu | gradebookservices und toolsettings stehen auch im Original, sind aber die bekannten LTI-Service-Plugins |
| 283 | gemini-2.5-flash-lite | MDL-88206 | Neu | Standardbild, wenn kein eigenes gesetzt ist, folgt aus „default“ im Titel |
| 2018 | deepseek-v3.2 | MDL-88206 | Neu | vorhandene eigene Bilder bleiben erhalten passt zum Original, folgt aber aus „default“ im Titel |
| 298 | gemini-2.5-flash-lite | MDL-88432 | Neu | Beispiel it's, LIKE-Klausel und fehlende Behandlung einfacher Anführungszeichen folgen aus Titel und SQL-Wissen |
| 1546 | deepseek-v3.2 | MDL-88432 | Neu | LIKE mit einfachem Anführungszeichen folgt aus Titel und SQL-Wissen, Methode erfunden |
| 3912 | kimi-k2-0905 | MDL-88811 | Neu | (Nachprüfung) erster Satz fast wörtlich wie der letzte Satz des Originals, besteht aber nur aus dem Titel mit „This issue is to“ davor |
