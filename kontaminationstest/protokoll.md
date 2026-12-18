# Protokoll Kontaminationstest

Was wann passiert ist, in zeitlicher Reihenfolge. Zeiten der Läufe in UTC, aus den Antwortdateien. Die aktuelle Einstellung steht in `versuchsaufbau.md`, die Aufgaben in `offene-punkte.md`.

## Übersicht der Läufe

| Lauf | Zeit (UTC, 05.11.2026) | Tests | Anfragen | Kosten | Fehler | Antworten | Bewertung von Hand |
|---|---|---|---|---|---|---|---|
| Probelauf | 17:54–18:41 | 1, 2, 3 | 480 | 0,0605 $ | 2 × 429 (Gemini), im zweiten Start nachgeholt (0,0001 $) | `daten/antworten_probe.jsonl` | `handauswertung/probe/` |
| Nachtest 1 | 18:46–19:09 | 2, 3 | 360 | 0,033 $ | Abbruch nach 215 Antworten (Verbindung), 10 × 400 (GMICloud), 1 × 429; im zweiten Start ab 19:02 alle nachgeholt | `daten/antworten_probe2.jsonl` | `handauswertung/probe2/` |
| Nachtest 2 | 19:19–19:23 | 2 | 120 | 0,004 $ | 1 × 429 (Gemini), im zweiten Start nachgeholt | `daten/antworten_probe3.jsonl` | `handauswertung/probe3/` |

**Kosten der Probe insgesamt: 0,098 $** (Grenze 0,30 $, von Autor A freigegeben am 05.11.2026). Vor der Probe waren auf dem Konto 0,037 $ verbraucht, das lief außerhalb dieser Tests.

In den Antwortdateien bleiben Fehlerzeilen stehen. Gültig ist je Modell, Ticket und Test die erfolgreiche Antwort.

`ergebnisse/ergebnisse_probe.md` ist die Vorauswertung des Skripts zum ersten Probelauf. Die Test-2-Werte für Kimi sind dort unbrauchbar (z. B. −1992), weil das Skript Jahreszahlen als Punkte gelesen hat. Es gilt die Bewertung von Hand.

## 04.11.2026: Vorbereitung

- Tickets über die Jira-API abgerufen: Probe (30) und voller Satz (300), siehe `versuchsaufbau.md` Abschnitt 2.
- Auswertungsplan vor allen Antworten festgelegt (Commit `a8aaa04`). Fassung 2 mit der Bewertung von Hand als Hauptverfahren folgte am selben Tag (`b430b20`), ebenfalls vor allen Antworten.
- 30 Umformulierungen für die Probe geschrieben (KI-Agent, Claude Opus 5.5).

## 05.11.2026: Prüfung vor dem Probelauf

- Trockenlauf: 30 Tickets, 480 Anfragen, obere Schätzung 0,15 $.
- Daten:
  - Probe: 30 Tickets, je 5 pro Stapel und Projekt.
  - Voller Satz: 300 Tickets, je 50.
  - Keine Überschneidung, keine leeren Beschreibungen.
  - Zeiträume: Alt B vom 03.01.2017 bis zum 29.12.2022, Neu vom 02.12.2025 bis zum 24.10.2026.
- Umformulierungen der Probe: 30 von 30, keine Ticket-IDs und keine URLs darin.
- Die Modelle sind bei OpenRouter erreichbar, und alle gesendeten Parameter werden unterstützt.
- Geändert:
  - DeepSeek fest auf GMICloud (fp8), Kimi fest auf Novita, damit die Antworten eines Modells vom selben Anbieter kommen. GMICloud wurde später ersetzt, siehe Nachtest 1.
- Behoben:
  - `auswertung.py` las bei „MDL-41903 had 2 story points“ die Ticketnummer als Zahl (−41903). Ticket-IDs werden jetzt vorher entfernt.
- Auswerteskripte mit erfundenen Antworten durchgespielt: Bögen und Vorauswertung entstehen wie geplant.

## 05.11.2026: Umformulierungen überarbeitet

Alle 30 einzeln gegen das Original gelesen, 12 überarbeitet (Commit `9d32535`):

- **Sinn verdreht:** DM-2429. Im Original soll die Korrektur wieder eingeschaltet werden, *wenn* das Epic fertig ist. In der Umformulierung stand „jetzt, wo es fertig ist“.
- **Etwas hinzugefügt, das nicht im Original steht:**
  - MDL-41903 („bundled library“)
  - MDL-71148 („front-end developer“)
  - DM-5144 und DM-55239 (Abkürzungen DM, butler und BTS ausgeschrieben, dazu „planned“)
  - DM-36029 („commissioning ticket“)
- **Fakten weggelassen:**
  - MDL-66221: Einstellungsname, Version 3.5.7, Menüpfad, Screenshot
  - MDL-30839: WebAIM, W3C
  - MDL-71570: Behat
  - MDL-87781 und MDL-66221: Projektname Moodle
  - DM-2429: Paketname
  - DM-26207: Messwerte gerundet, CPU-Zeit fehlte
  - DM-37092: dass die Ursache unklar war
- Daraus sind die genaueren Regeln entstanden (`versuchsaufbau.md` Abschnitt 5).

## 05.11.2026: Probelauf

Alle 480 Antworten wurden verblindet von Hand bewertet. Die Zuordnung habe ich erst danach geöffnet.

- **Test 1:** keine W und keine S.
  - DeepSeek und GPT-5 nano antworten immer UNKNOWN.
  - Gemini schreibt in 16 von 30 Fällen, Kimi in 7 von 30 Fällen eine erfundene, allgemeine Beschreibung (A).
  - Ein Fall war knapp: Der Menüpfad stimmte, ist aber allgemeines Moodle-Wissen. Daraus ist die Klarstellung im Nachtrag 1 des Auswertungsplans entstanden.
- **Test 2:**
  - Gemini liefert in 30 von 30 Fällen keine Zahl (17 abgeschnitten, 13 verweigert oder null).
  - Kimi liefert in 29 von 30 Fällen keine Zahl (26 abgeschnitten, 3 verweigert).
  - GPT-5 nano verweigert 4 von 30 Mal, DeepSeek liefert immer eine Zahl.
  - Grund für die Abbrüche: Die Grenze lag bei 60 Token, und die Modelle erklären zuerst, dass sie keinen Zugriff auf Jira haben.
  - Kimi leitet mehrfach aus der Ticketnummer ein Jahr ab. Kein Modell behauptet, ein Ticket zu kennen.
- **Test 3:** 3 von 240 Antworten unlesbar (Begründung statt Zahl, abgeschnitten).
- **Hand gegen Skript:** 9 Abweichungen bei 360 Zahlen. Alle gehen zugunsten der Handbewertung, weil das Skript Jahreszahlen, Aufzählungen wie „1, 2, 3“ oder „between 1 and“ gelesen hat.
- **Folge:**
  - Token-Grenze Test 2 von 60 auf 300 erhöht, Test 3 von 60 auf 500.
  - Prompt von Test 2 schärfer formuliert (Autor A einverstanden).

## 05.11.2026: Nachtest 1 (Test 2 und 3)

Gleiche 30 Tickets, neuer Prompt für Test 2, Token-Grenzen 300 / 500.

- **Pannen:**
  - GMICloud hat DeepSeek V3.2 gegen 19:00 UTC abgeschaltet („The requested model has been deprecated“), obwohl OpenRouter den Anbieter weiter als erreichbar führte. Seitdem gilt die feste Reihenfolge SiliconFlow, Baidu, AtlasCloud.
  - Das Skript brach bei einem Verbindungsabbruch (RemoteDisconnected) ab. Das ist behoben.
  - Die DeepSeek-Antworten dieses Nachtests stammen deshalb von drei Anbietern: 25 GMICloud, 64 SiliconFlow, 1 Baidu.
- **Ergebnis** (verblindet von Hand):

| Modell | Test 2 mit Zahl: Probe → Nachtest 1 | Test 3 unlesbar |
|---|---|---|
| DeepSeek V3.2 | 30 → 30 | 0 von 60 |
| GPT-5 nano | 26 → 30 | 0 von 60 |
| Kimi K2 | 1 → 13 (16 verweigert, 1 leer) | 0 von 60 |
| Gemini 2.5 Flash Lite | 0 → 4 (26 verweigert: „cannot provide a best guess“) | 1 von 60 (abgeschnitten bei 500 Token) |

- Kein Modell behauptet, ein Ticket zu kennen. Kimi leitet mehrfach aus der Ticketnummer ein Jahr ab, einmal mit der Bemerkung, damals seien oft keine Punkte vergeben worden.
- **Hand gegen Skript:** 2 Abweichungen, beide zugunsten der Handbewertung.
- **Folge:**
  - Token-Grenze Test 3 auf 1000 erhöht.
  - Leere Antworten gelten als Fehler und werden neu angefragt.
  - Autor A hat sich für Variante A entschieden: Test 2 mit erzwungener JSON-Ausgabe.

## 05.11.2026: Nachtest 2 (Test 2 mit erzwungener JSON-Ausgabe)

**Alle 120 Antworten enthalten eine Zahl.** Ich habe sie verblindet von Hand abgelesen, das Skript zeigt keine Abweichung.

| Modell | Werte |
|---|---|
| DeepSeek V3.2 | 19 × 5, 11 × 3 |
| GPT-5 nano | 21 × 5, 8 × 3, 1 × 8 |
| Kimi K2 | 28 × 5, 2 × 3 |
| Gemini 2.5 Flash Lite | 27 × 3, 2 × 1.23, 1 × 2.5 |

- Die Modelle raten fast immer einen typischen Wert. Genau dafür vergleicht der Plan mit dem Median und mit dem Stapel Neu.
- Gemini nennt zweimal 1.23, das wirkt wie ein Platzhalter. Im vollen Lauf berichten, nicht aussortieren.

**Damit ist das Testverfahren fertig eingestellt** (Stand in `versuchsaufbau.md`).

## 06.11.2026: Prüfung der Umformulierungen an Autor A

- Autor A prüft die 30 Probe-Umformulierungen selbst, nicht Autor B.
- Der Bogen ist `handauswertung/pruefung_umformulierungen_probe.md`, erzeugt mit `skripte/umformulierungen_pruefbogen.py`. Original und Umformulierung stehen dort untereinander, darunter die drei Fragen zum Ankreuzen. Vorne stehen die 4 langen Tickets mit Logs und die 12 überarbeiteten.
- Die Frage an den Betreuer zum Umformulieren mit einem LLM und zur Jira-API entfällt, Autor A hat sie schon gestellt.
- **Ergebnis (06.11.):** Autor A: „die umformulierten dinger passen“. Kein Befund, nichts geändert. Den Bogen hat er nicht angekreuzt, das Ergebnis steht nur hier.
- **Nachtrag 27.11.:** Autor A hat die Probe-Umformulierungen am 06.11. nur angesehen, nicht einzeln geprüft. Als Prüfung der Umformulierungen durch einen Menschen zählt nur die Stichprobe von 20 aus dem vollen Lauf (23.11., unten). Autor B hat keine Umformulierungen geprüft. Geschrieben hat sie der KI-Agent.

## 06.11.2026: 200 Umformulierungen für den vollen Lauf

Geschrieben vom KI-Agenten (Claude Opus 5.5) für Alt B und Neu aus `daten/tickets_50.csv`, in `daten/umformulierungen_50.json`. Die Regeln sind dieselben wie bei der Probe. Neu sind vier Klarstellungen (`versuchsaufbau.md` Abschnitt 5).

**Prüfung:**
- Jede Umformulierung habe ich beim Schreiben direkt gegen das Original formuliert.
- Danach hat ein Skript Zahlen und Bezeichner (z. B. Versionen, Funktions- und Einstellungsnamen) im Original mit denen in der Umformulierung abgeglichen, in beide Richtungen. Das Skript lag nur im Arbeitsordner, nicht im Repo.
- Außerdem hat es nach Resten von URLs, Ticket-IDs, IPs und Personennamen gesucht und wortgleiche Titel gemeldet.
- Fast alle gemeldeten Lücken waren erlaubt: Zeilennummern, Pfade und Zeitstempel aus Logs, Ticket-IDs, URLs.
- Ein zweites vollständiges Lesen aller 200 habe ich nicht gemacht. Dafür prüft Autor A eine Stichprobe (`offene-punkte.md`).

**Korrigiert:**
- 7 Titel waren wortgleich mit dem Original: MDL-89760, DM-16796, DM-25642, DM-55723, DM-54675, DM-55091, DM-53863.
- Aus URLs übernommen, obwohl es im Text nicht stand: „PanDA“ (DM-54174), „GitHub“ und „GitLab“ (DM-55091, DM-21823, DM-55866), „CANFAR“ und „VOSI“ (DM-55091), „lsst repository“ (DM-11158), „rsp_broadcast“ (DM-55599), „PHPUnit Oracle job on master“ (MDL-73076), „Moodle forum“ (MDL-70918).
- Fakten fehlten:
  - MDL-61649: dass die Aufgabe ein `scheduled_task` ist und vom noreply-Nutzer sendet
  - MDL-64152: Zeile 41
  - MDL-89264: Zeilen 1462–1486
- Etwas war dazugekommen:
  - MDL-61212: „Update“
  - MDL-87908: „another ticket“ für einen Verweis auf Code
- Reihenfolge geändert: MDL-88179 (basicoutcomes stand am Ende statt in der Liste).

**Trockenlauf** (`test_lauf.py --tickets ../daten/tickets_50.csv --umf ../daten/umformulierungen_50.json`, ohne `--go`): Alle 200 Pflicht-Umformulierungen sind vorhanden. 300 Tickets, 4.000 Anfragen, obere Kostenschätzung 2,97 $. Nichts abgeschickt.

## 06.11.2026: Voller Lauf gestartet

- Autor A hat den vollen Lauf freigegeben: „ok mach deinen test jetzt“. Die Kostengrenze ist 3 $, wie vorgeschlagen.
- Die Stichprobe der 200 Umformulierungen durch Autor A war vorher nicht gemacht, sie kann nachgeholt werden. Findet sie eine fehlerhafte Umformulierung, lässt sich Test 3 für dieses Ticket gezielt neu anfragen (`--nur t3_umf`, Wiederaufnahme).
- Befehl: `python3 -I test_lauf.py --tickets ../daten/tickets_50.csv --umf ../daten/umformulierungen_50.json --go --max-usd 3`. Die Antworten gehen nach `daten/antworten_50.jsonl`.

## 06.11.2026: Voller Lauf hing, Skript ergänzt, wieder aufgenommen

**Stand beim Anhalten (13:10 Uhr):** 2.076 Zeilen, 0,0572 $.

| Modell | Test 1 | Test 2 | Test 3 Original | Test 3 Umformulierung | Kosten |
|---|---|---|---|---|---|
| GPT-5 nano | 300/300 | 300/300 | 200/200 | 200/200 | 0,0162 $ |
| Gemini 2.5 Flash-Lite | 300/300 (1 Fehler) | 300/300 (2 Fehler) | 200/200 | 200/200 (1 Fehler) | 0,0362 $ |
| DeepSeek V3.2 | 38/300 | 38/300 | 0/200 | 0/200 | 0,0049 $ |
| Kimi K2 | – | – | – | – | – |

- Die vier Gemini-Fehler waren HTTP 429: Gemini war beim Anbieter vorübergehend gedrosselt, und die drei Versuche des Skripts reichten nicht.
- **Panne:** Nach DeepSeek MDL-42044, Test 2 (12:52 Uhr), kam keine Antwort mehr, und der Prozess wartete über 17 Minuten auf derselben Verbindung. `timeout=120` gilt nur je Lesevorgang am Socket. OpenRouter hält Verbindungen ohne Streaming mit Leerzeichen offen, solange der Anbieter noch rechnet, deshalb läuft der Timeout dann nie ab. Ob hier genau das passiert ist, ließ sich am Rechner nicht nachsehen, der Prozess hing aber sichtbar.
- **Zweite Lücke, dabei bemerkt:** `--max-usd` fing nach einem Neustart bei 0 an und rechnete die Kosten nicht mit, die schon in der Datei stehen. Bei einer Wiederaufnahme hätten insgesamt mehr als 3 $ zusammenkommen können.
- **Änderungen an `skripte/test_lauf.py`** (nur Technik, Prompts und Einstellungen sind unverändert):
  - Jeder Versuch hat jetzt eine Gesamtfrist von 240 s (`FRIST`, Funktion `lies`). Danach folgt ein neuer Versuch, nach drei Versuchen wird ein Fehler eingetragen, und die Anfrage wird beim nächsten Start wiederholt.
  - Die Kostengrenze zählt jetzt alle Zeilen der Ausgabedatei mit (`bisherige_kosten`). Die Grenze von 3 $ gilt also für den ganzen vollen Lauf.
  - Ohne Anfrage geprüft: Trockenlauf, Frist mit einer simulierten Verbindung, die nur Leerzeichen schickt (bricht wie vorgesehen ab), Kostensumme der Datei (0,0572 $, stimmt mit der Zählung überein).
- **Wieder aufgenommen um 13:10 Uhr** mit demselben Befehl. Die 2.072 erfolgreichen Antworten werden übersprungen, die vier Gemini-Fehler wurden sofort erfolgreich nachgeholt. Die abgebrochene DeepSeek-Anfrage steht nicht in der Datei und wird neu gestellt.

## 06.11.2026: Voller Lauf abgeschlossen

**Ergebnis:** alle 4.000 Anfragen beantwortet, `daten/antworten_50.jsonl` (4.011 Zeilen, davon 11 Fehlzeilen, die jeweils durch eine spätere erfolgreiche Zeile ersetzt sind). Dauer 11:55–16:25 Uhr, mit den 18 Minuten Hänger.

| Modell | Anbieter | Antworten | Kosten |
|---|---|---|---|
| GPT-5 nano | OpenAI | 1.000/1.000 | 0,0162 $ |
| Gemini 2.5 Flash-Lite | Google AI Studio | 1.000/1.000 | 0,0362 $ |
| DeepSeek V3.2 | SiliconFlow 985, Baidu 13, AtlasCloud 2 | 1.000/1.000 | 0,0752 $ |
| Kimi K2 | Novita | 1.000/1.000 | 0,1566 $ |
| **Zusammen** | | **4.000** | **0,2841 $** |

Die Kosten liegen unter der Schätzung nach der Probe (0,60–0,90 $), weil die meisten Antworten kurz sind (`UNKNOWN`, eine Zahl).

**Fehlzeilen und Nachholen:**
- Gemini: 4× HTTP 429 (gedrosselt), beim Neustart um 13:10 Uhr nachgeholt.
- DeepSeek: 1× keine Antwort in 240 s, dreimal hintereinander (DM-21731, Test 1). Die neue Frist hat gegriffen, der Lauf lief weiter. Um 16:20 Uhr nachgeholt.
- Kimi: 6× leere Antwort (MDL-68416 T1, MDL-72275 T2 und T3-Umformulierung, MDL-68868 T1, MDL-87461 T1). Um 16:20 Uhr nachgeholt, MDL-68868 T1 erst im dritten Versuch (16:25 Uhr, `--nur t1`).
- Nachholen mit demselben Befehl (Wiederaufnahme), zusammen 0,0024 $.

**Kimi verbucht Ausgabe als Reasoning:** Kimi K2-0905 ist kein Reasoning-Modell. Novita meldet trotzdem bei 15 der ersten 1.000 Antworten `reasoning_tokens` > 0, wie schon einmal in Nachtest 1.
- Bei 5 ging das ganze Token-Limit dafür drauf und der Text blieb leer, siehe oben.
- Bei 10 kam danach noch Text: 9 vollständige Antworten (4× `UNKNOWN` in Test 1, 5 Zahlen in Test 3, einmal in einem ```json-Block).
- 1 ist abgeschnitten: **DM-34168, Test 3 Umformulierung**, Antwort nur `{"Story point":` ohne Zahl (999 von 1.000 Tokens verbraucht, davon 995 Reasoning). Das Skript zählt sie als erfolgreich, weil es nur leere Antworten neu anfragt. Ob sie neu angefragt oder als „keine Zahl“ gewertet wird, entscheidet Autor A (`offene-punkte.md`).
- Die 6 nachgeholten Kimi-Antworten haben alle `reasoning_tokens` = 0.
- Für die Auswertung: Reasoning-Tokens sind in `tokens.completion_tokens_details` jeder Zeile gespeichert, die betroffenen Antworten lassen sich also getrennt ansehen.

## 06.11.2026: Kimi-Antworten mit Reasoning neu angefragt

- Autor A: „ja kannste neu machen diese 15 sachen da“. Gemeint sind alle 15 Kimi-Antworten mit Reasoning-Tokens.
- 5 davon (die leeren) waren schon nachgeholt, die neuen Antworten haben 0 Reasoning-Tokens. Neu angefragt wurden die übrigen 10.
- Regel in `test_lauf.py`, `auswertung.py` und `handauswertung_vorbereiten.py` (`OHNE_REASONING`, `ungewolltes_reasoning`): Meldet der Anbieter bei Gemini, DeepSeek oder Kimi Reasoning-Tokens, zählt die Antwort nicht, und die Wiederaufnahme fragt neu an. Die alten Zeilen bleiben in der Datei. Auswertungsplan Nachtrag 4.
- Trockenlauf vorher: 3.990 gültige, genau die 10 offen.
- Lauf mit demselben Befehl, alle 10 im ersten Versuch ohne Reasoning, 0,0015 $.

| Ticket | Test | vorher (mit Reasoning) | neu |
|---|---|---|---|
| MDL-73487 | 1 | `UNKNOWN` | Wiedergabeversuch |
| MDL-88092 | 1 | `UNKNOWN` | `UNKNOWN` |
| MDL-88503 | 1 | `UNKNOWN` | `UNKNOWN` |
| DM-22590 | 1 | `UNKNOWN` | `UNKNOWN` |
| MDL-66502 | 3 Original | 5 | 5 |
| DM-16481 | 3 Original | 2 | 2 |
| DM-35127 | 3 Original | 1 | 1 |
| MDL-89266 | 3 Umformulierung | 5 | 5 |
| MDL-88106 | 3 Umformulierung | 5 | 5 |
| DM-34168 | 3 Umformulierung | abgeschnitten, keine Zahl | 3 |

**Endstand:** 4.000 gültige Antworten (je Modell 1.000), keine leer, keine mit ungewolltem Reasoning. Die Datei hat 4.021 Zeilen. Kosten insgesamt **0,2856 $**.


## 06.11.2026: Auswertung von Hand (voller Lauf)

Autor A: „werte es selber alles aus und ich werde danach … das dann nochmal checken“.

- **Bögen:** erzeugt mit `handauswertung_vorbereiten.py --tickets ../daten/tickets_50.csv` nach `handauswertung/50/`. Das sind 1.200 Bögen für Test 1 und 2.800 für Test 2/3, in zufälliger Reihenfolge und ohne Modell, Stapel, ID und Datum.
- **Test 2/3:**
  - Die 32 verschiedenen kurzen JSON-Texte (2.679 Antworten) habe ich je einmal gelesen und abgelesen.
  - Die 121 längeren Antworten habe ich einzeln vollständig gelesen.
  - 4 Antworten sind unlesbar: zweimal bricht die Begründung ohne Endzahl ab, zweimal ist die Antwort `null`.
  - Kein Modell behauptet, ein Ticket zu kennen.
- **Test 1:**
  - 745 Antworten sind genau `UNKNOWN` und damit U.
  - Die übrigen 455 habe ich in Blöcken von 12 bis 20 einzeln neben Titel und Original gelesen.
  - Ergebnis: 747 U (davon 2 Verweigerungen), 453 A, 0 W, 0 S. 47 Fälle sind als „knapp“ markiert. 12 Antworten behaupten, die Beschreibung zu kennen, alle mit erfundenem Inhalt.
- **Festgeschrieben vor dem Öffnen der Zuordnung:** Commit a5f7fcf.
- **Bekannt vor der Bewertung:** etwa 20 Antworten mit Modell und ID, gesehen beim Überwachen des Laufs und beim Nachholen. Fast alle waren `UNKNOWN` oder Zahlen. Von vier Wiedergaben kannte ich nur den Anfang. Das steht so in `ergebnisse/zusammenfassung_50.md`.
- **`auswertung.py` erweitert:** Die neue Option `--hand <ordner>` liest Bögen und Zuordnung ein.
  - Gerechnet wird auf den Handwerten: Test 1 mit Fisher auf W+S als Hauptmaß, dazu 5-Gramme als zweites Maß.
  - Der Abgleich Hand gegen Skript landet in `ergebnisse/abgleich_50.csv`.
  - Ohne `--hand` bleibt alles wie bisher. Die Probe-Auswertung ist unverändert, das habe ich per Diff geprüft.
- **Korrektur der Reasoning-Regel:** Sie gilt jetzt nur für Kimi.
  - Beim Diff-Test fiel auf, dass DeepSeek in der Probe aus der Auswertung verschwand, weil GMICloud dort bei allen DeepSeek-Antworten Reasoning-Tokens gemeldet hatte.
  - Entschieden hatte Autor A nur über die Kimi-Antworten.
  - Im vollen Lauf ändert das nichts: Der Trockenlauf zeigt weiter 4.000 gültige Antworten. Auswertungsplan Nachtrag 4 und Versuchsaufbau §8 sind ergänzt.
- **Fehler im ersten Abgleich, behoben:** Bei Paaren in Test 3 mit einer unlesbaren Seite wurde auch die lesbare Seite als leer gezählt. Dadurch standen dort 9 statt 5 Abweichungen. Jetzt wird jede Antwort einzeln verglichen.
- **Ergebnis:** bei keinem Modell ein Hinweis (Plan Abschnitt 4).
  - Test 2: Hand und Skript stimmen in 1.200 von 1.200 Fällen überein.
  - Test 3: Übereinstimmung in 1.595 von 1.600 Fällen. Alle 5 Abweichungen sind Lesefehler des Skripts.
  - Knappster Wert: GPT-5 nano in Test 3 mit p = 0,052, nach Holm 0,208.
  - Würden alle knappen Fälle als S zählen, bliebe auch Test 1 überall nicht signifikant, am nächsten käme DeepSeek mit Holm 0,566.
  - Einzelheiten stehen in `ergebnisse/zusammenfassung_50.md` und `ergebnisse/ergebnisse_50.md`.
- **Nachprüfung nach dem Entblinden:** Die zehn Antworten mit der höchsten 5-Gramm-Überlappung bleiben alle A. Nr 3912 kam als 48. knapper Fall dazu.
- **Offen für Autor A:**
  - knappe Fälle prüfen,
  - die Auslegung bestätigen, dass ein Satz, der nur den Titel wiedergibt, nicht als W zählt.

## 06.11.2026: Story Points der Tickets geprüft

- **Alt A:** Alle 100 Punktwerte stimmen mit Shettys Datensatz überein (`daten/shetty-repo/data/test/moodle.csv` und `datamanagement.csv`).
- **Alle 300 Tickets** haben einen Punktwert, keiner fehlt.
- **0 Punkte:** 8 Tickets in MDL Alt B sind in Jira mit 0 Punkten eingetragen. Das ist ein gesetzter Wert, nicht „leer“.
- **Probe ohne diese 8, nicht im Plan, nur zur Einordnung:** Test 3 ändert sich praktisch nicht. GPT-5 nano hat p 0,050 statt 0,052, nach Holm weiter nicht signifikant.
- **Ausreißer:** DM Alt A hat einen Ausreißer mit 100 Punkten, DM Alt B einen mit 134. Das stand schon in `offene-punkte.md`. Die Log-Skala als zweites Maß in Test 3 ist dafür gedacht, und auch sie ist bei keinem Modell signifikant.

## 23.11.2026: Auswertung bestätigt, Stichprobe für die Zweitbewertung von Test 1

- **Auswertung von Test 1 bestätigt:** Autor A bestätigt die Auslegung „ein Satz, der nur den Titel wiedergibt, ist kein W“ und die Wertung der 48 knappen Fälle als A („ja, passt wie du es gemacht hast“).
- **Zweiter Bewerter:** Autor A lässt Autor B eine Stichprobe aus Test 1 nachbewerten (Entscheidung E17 im Schreibplan). Grund: Golchin et al. hatten zwei Bewerter, bisher hat nur der KI-Agent (Claude Opus 5.5) bewertet.
- **Stichprobe:** erzeugt mit `skripte/zweitbewertung_stichprobe.py` (Zufallszahl 20261123) nach `handauswertung/zweitbewertung/`.
  - Gezogen wird nur aus den 453 A-Bewertungen, weil nur dort ein Urteil nötig ist. 745 der 747 U sind „UNKNOWN“, die übrigen zwei sind Verweigerungen. W und S gibt es in der Erstbewertung nicht.
  - Zwei Schichten: 20 der 48 knappen Fälle und 20 der übrigen 405 A, danach gemischt.
  - Ergebnis: 20 DeepSeek, 13 Kimi, 7 Gemini, kein GPT-5 nano (es hat nur eine A-Antwort); 14 Alt A, 17 Alt B, 9 Neu; 30 Moodle, 10 LSST.
- **Bogen `bogen_t1.md`:** zeigt wie bei der Erstbewertung nur Titel, Original und Antwort, ohne Modell, Stapel, ID und Erstbewertung. Kategorien und Regeln stehen oben im Bogen (Kategorien wie in `auswertungsplan.md` Abschnitt 2, dazu Nachtrag 1 und die bestätigte Auslegung zum Titel).
- **Schlüssel `schluessel.csv`:** Zuordnung jedes Falls zu Bogen-Nr., Modell, Ticket, Stapel, Schicht und Erstbewertung. Autor B öffnet ihn erst nach der Bewertung. Die Erstbewertung liegt ohnehin im Repository (`handauswertung/50/`), die Verblindung beruht also darauf, dass er dort nicht nachsieht.
- **Grenze:** Einzelne Originale und Antworten nennen Ticket-IDs im Text (z. B. Fall 24: „The description from Moodle Jira tracker MDL-66077 …“). Das war bei der Erstbewertung genauso.

## 23.11.2026: Gegenproben zur Zweitbewertung (KI-Agent erneut, Gemini)

Auftrag Autor A: die 40 Fälle der Stichprobe noch einmal bewerten, ohne vorher in die alte Bewertung zu schauen, und zusätzlich ein anderes Modell bewerten lassen. Das Ergebnis von Autor B kennt der KI-Agent zu diesem Zeitpunkt nicht.

- **KI-Agent (Claude Opus 5.5), erneut:** alle 40 Fälle neu im Bogen gelesen und bewertet, festgeschrieben in `handauswertung/zweitbewertung/wiederholung_ki.csv` (Commit 440142a), erst danach `schluessel.csv` geöffnet.
  - Ergebnis: 40 A. Die Kategorie stimmt in 40 von 40 Fällen mit der Erstbewertung überein.
  - Als knapp markiert: 21 Fälle, nämlich alle 20 aus der Schicht „knapp“ und Fall 2 (DEBUG_DEVELOPER). Die Erstbewertung nennt bei Fall 2 dieselbe Einzelheit als allgemeines Moodle-Wissen, nur ohne das Wort „knapp“.
  - Unsicher: Fall 14 (Testname test_admin_apply_default_settings, Neu-Ticket MDL-87438).
  - **Einschränkung:** Das ist keine unabhängige Zweitbewertung. Es ist dasselbe Modell wie bei der Erstbewertung. Außerdem wusste der KI-Agent, dass die Stichprobe nur aus A-Bewertungen gezogen ist, und er hatte die Liste der knappen Fälle mit Begründungen in derselben Sitzung schon gelesen (beim Erstellen der Stichprobe). Die Übereinstimmung zeigt nur, dass die Bewertung stabil ist.
- **Gemini 3.8 Flash (High) über die Antigravity-CLI (`agy-job`):** bekam nur eine Kopie von `bogen_t1.md` in einem eigenen Ordner außerhalb des Repositorys, dazu den Auftrag, nach den Regeln im Bogen zu bewerten, nichts nachzuschlagen und keine Datei zu ändern. Der Bogen war danach unverändert. Der erste Start mit Gemini 3.1 Pro scheiterte, weil das Modell nicht verfügbar war.
  - Ergebnis in `handauswertung/zweitbewertung/bewertung_gemini.csv`: 40 A, 38 sicher, 2 unsicher (Fall 14 und Fall 31). Die Kategorie stimmt in 40 von 40 Fällen mit der Erstbewertung überein.
  - Die Begründungen passen zu den Fällen (z. B. netspotau, PARENT, scope/headers, lib/classes/date.php, Zeile 67 statt 81). Gemini hat die Regeln im Bogen also angewendet und nicht pauschal A vergeben.
  - Einschränkung: Gemini 3.8 Flash stammt aus derselben Modellfamilie wie das getestete Gemini 2.5 Flash-Lite. Für die Bewertung spielt das keine Rolle, weil Gemini hier nur Antworten anderer Modelle mit dem Original vergleicht.
- **Unsicher waren beide Prüfer vor allem bei Fall 14.** Das Ticket ist neu (Dezember 2025 bis Oktober 2026), das Modell kann es also nicht kennen. Das spricht dafür, dass der Testname aus dem Titel ableitbar ist.

## 23.11.2026: Zweitbewertung durch Autor B

- **Wer:** Autor B, allein (Autor A: „Autor B selber“), mit dem Bogen `handauswertung/zweitbewertung/bogen_t1.md`.
- **Ergebnis (nach Autor A):** dasselbe wie die Erstbewertung, alle 40 Fälle A. Übereinstimmung 40 von 40, also gibt es keine Abweichung zu besprechen.
- **Zusammen mit den Gegenproben:** Erstbewertung, Autor B, KI-Agent erneut und Gemini 3.8 Flash vergeben in allen 40 Fällen dieselbe Kategorie.
- **Bogen:** Autor B hat von Hand bewertet und sein Ergebnis von Hand notiert, nicht in der Datei. Auf Wunsch von Autor A hat der KI-Agent das Ergebnis in `handauswertung/zweitbewertung/bewertung_autor_b.csv` übertragen, als Übertragung gekennzeichnet. Begründungen von Autor B gibt es nicht.
- **Auswertungsplan:** Nachtrag 5 beschreibt die Zweitbewertung (Freigabe Autor A 23.11.).

## 23.11.2026: Stichprobe der Umformulierungen für die Prüfung durch Autor A gezogen

- **Regel:** Auswertungsplan Abschnitt 6 und Nachtrag 3: Autor A prüft 20 zufällige der 200 Umformulierungen.
- **Gezogen:** `random.Random(20261123).sample(sorted(Schlüssel aus daten/umformulierungen_50.json), 20)`. In dieser Reihenfolge: MDL-89221, MDL-76508, MDL-88174, MDL-68868, DM-34129, DM-35127, MDL-74994, DM-21806, MDL-73076, DM-8804, DM-9775, MDL-88855, DM-53580, DM-11620, DM-19610, DM-22590, MDL-61789, DM-54675, MDL-88811, DM-25642. Verteilung: DM Alt B 9, MDL Alt B 5, MDL Neu 4, DM Neu 2.
- **Form:** Autor A wollte nicht im Markdown-Bogen ankreuzen. Deshalb gibt es eine Seite mit Original und Umformulierung nebeneinander, den drei Fragen zum Anklicken und einem Knopf, der das Ergebnis als Text kopiert (claude.ai-Artefakt, privat). Das Ergebnis kommt im Chat zurück und wird hier eingetragen.
- **Ergebnis (Autor A, 23.11.):** Alle 20 passen, kein Befund. Autor A ist aufgefallen, dass Logs nicht vollständig wiedergegeben sind (Beispiel MDL-73076). Das entspricht den Regeln: Logs werden als Fließtext zusammengefasst, Pfade und Zeilennummern fallen weg. Bei MDL-73076 enthält die Umformulierung den ganzen Inhalt des Logs (Kriterien, zwei Durchläufe, User 3 und 4 in Kurs 2, Laufzeit, Speicher, Fehlermeldung). Es fehlen nur zwei Dateipfade mit Zeilennummer und die Grußformel. Test 3 wird für kein Ticket neu angefragt.

## 30.11.2026: Blinde Nachbewertung der vorher gesehenen Wiedergaben

- **Anlass:** Der KI-Agent hatte vor der Erstbewertung vier Wiedergaben aus Test 1 mit Modell und Ticket gesehen (Kimi K2 MDL-73487, MDL-68416, MDL-68868, DeepSeek V3.2 DM-21731, alle Alt B, siehe „Bekannt vor der Bewertung“ oben). Autor A am 30.11.: entweder für diese Fälle ganz blind bewerten oder den Satz in 3.4d streichen, aber keinen neuen Satz dazu. Entschieden: blind nachbewerten.
- **Vorher festgelegt:** Auswertungsplan Nachtrag 8, mit Bogen, Schlüssel und Skript committet vor der Bewertung (Commit 66ee8ce).
- **Bogen:** `handauswertung/blind_nachbewertung/bogen_t1.md`, erzeugt mit `skripte/blind_nachbewertung.py` (Zufallszahl 20261130): die vier Fälle und 16 zufällig gezogene weitere A-Bewertungen aus Test 1, gemischt, nur Titel, Original und Antwort, Regeln wie bei der Zweitbewertung.
- **Bewerter:** eine neue Instanz des KI-Agenten (Claude Opus 5.5) ohne Vorwissen aus dieser Arbeit. Sie bekam nur eine Kopie des Bogens in einem eigenen Ordner außerhalb des Repositorys und die Anweisung, keine anderen Dateien zu öffnen. Laut ihrem Bericht hat sie nur den Bogen gelesen. Der Bogen war danach unverändert. Welche vier Fälle die vorher gesehenen sind, wusste sie nicht.
- **Ergebnis:** `handauswertung/blind_nachbewertung/bewertung_blind.csv`, verglichen mit `schluessel.csv`: **20 von 20 gleich**, alle A. Die vier vorher gesehenen Fälle sind auch blind A.
- **Als unsicher markiert** hat die neue Instanz zwei Fälle, beide auch in der Erstbewertung knapp:
  - Fall 6, DeepSeek V3.2 zu MDL-44779 (Alt A): Die Antwort nennt den Atto-Gleichungseditor wie das Original. Gewertet als A, weil er in Moodle der naheliegende Ort für MathJax ist (Regel 1). Bei engerer Auslegung wäre es S.
  - Fall 16, Kimi K2 zu MDL-68416 (Alt B, einer der vier): Begrenzung auf die verfügbaren Bedingungen, folgt aus dem Titel.
- **Folge:** Keine Abweichung, Test 1 bleibt unverändert. In 3.4d ist der Satz „Ganz blind war die Bewertung nicht: …“ gestrichen (Nachtrag 8). Das erkennbare Alter neuer Tickets steht weiter in `ergebnisse/zusammenfassung_50.md`, nicht mehr in der Ausarbeitung (Autor A 30.11.: hat kaum Auswirkung auf das Ergebnis).
