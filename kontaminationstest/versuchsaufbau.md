# Versuchsaufbau Kontaminationstest

Stand: 05.11.2026, nach Probelauf und Nachtests. Mit dieser Einstellung läuft der volle Lauf. Was vorher anders war und warum, steht in Abschnitt 8. Den Ablauf der Läufe beschreibt `protokoll.md`, die Auswertung `auswertungsplan.md`.

## 1. Frage

Kennen die vier Modelle aus Shetty et al. die Tickets aus dem Datensatz von Choetkiertikul et al. aus ihrem Training? Dazu gibt es drei Tests:

| Test | Was das Modell bekommt | Was es tun soll | Hinweis auf Erinnerung, wenn … |
|---|---|---|---|
| 1 Wiedergabe | Ticket-ID und Titel | die Beschreibung wiedergeben | Text oder Einzelheiten aus dem Original auftauchen (W, S) |
| 2 Punkte über die ID | nur Ticket-ID und Projekt | die vergebenen Story Points nennen | es bei alten Tickets näher an den echten Punkten liegt als bei neuen |
| 3 Original gegen Umformulierung | Shettys Prompt, einmal Original mit ID, einmal umformuliert ohne ID | Story Points schätzen | die Umformulierung bei alten Tickets mehr schadet als bei neuen |

## 2. Daten

| Stapel | Herkunft | Zeitraum | Probe | voller Satz |
|---|---|---|---|---|
| Alt A | Shettys Testdaten (`data/test/moodle.csv`, `datamanagement.csv` aus dem Replikationspaket) | bis 2016 (kein Erstelldatum im Datensatz) | 5 je Projekt | 50 je Projekt |
| Alt B | Jira, dieselben Projekte | 01.01.2017–31.12.2022 | 5 je Projekt | 50 je Projekt |
| Neu | Jira, dieselben Projekte | 01.12.2025–31.10.2026 | 5 je Projekt | 50 je Projekt |

- **Projekte:** Moodle (MDL, `moodle.atlassian.net`, Story-Point-Feld `customfield_10043`) und LSST Data Management (DM, `rubinobs.atlassian.net`, `customfield_10034`).
- **Abruf:** am 04.11.2026 über die offizielle Jira-REST-API (`/rest/api/3/search/jql`), 1,1 s Pause, nur Schlüssel, Titel, Beschreibung, Erstelldatum und Punkte, keine Kontonamen. Die Beschreibung wird aus dem Atlassian-Format in reinen Text umgewandelt.
- **Ziehung:** Für Alt B und Neu wird ein zufälliges 14-Tage-Fenster im Zeitraum gewählt und daraus das erste passende Ticket genommen, bis die Zahl erreicht ist. Alt A ist eine Zufallsstichprobe aus Shettys Testdaten. Der feste Startwert ist `SEED = 20261104`.
- **Ausgeschlossen:** Tickets ohne Beschreibung oder ohne Story Points und „PR only“-Tickets (reine Review-Tickets) aus Jira. Im vollen Satz zusätzlich die 30 Probe-Tickets. In der Probe sind noch zwei „PR only“-Tickets enthalten, weil der Ausschluss erst danach dazukam.
- **Dateien:** `daten/tickets_probe.csv` (30) und `daten/tickets_50.csv` (300).
- **Trainingsstand:** Die Hersteller nennen als Wissensstand für GPT-5 nano den 31.05.2024 und für Gemini 2.5 Flash Lite Januar 2025. Für DeepSeek V3.2 und Kimi K2 gibt es keine offizielle Angabe (Quellen: `privat/notizen/machbarkeit-test.md`). Alle vier Modelle wurden spätestens am 01.12.2025 veröffentlicht (laut OpenRouter: Gemini 2.5 Flash Lite 22.07.2025, GPT-5 nano 07.08.2025, Kimi K2 0905 04.09.2025, DeepSeek V3.2 01.12.2025). Die Tickets im Stapel Neu stammen aus der Zeit vom 02.12.2025 bis zum 24.10.2026 und können deshalb nicht im Training sein.
- **Versionen beim vollen Lauf** (Nachtrag 17.12.2026): OpenRouter meldet in jeder Antwort Modell und Anbieter (Felder `modell_version` und `anbieter` in `daten/antworten_50.jsonl`). Welche feste Version hinter einer ID steht, nennt die öffentliche Modellliste von OpenRouter (`https://openrouter.ai/api/v1/models`, abgerufen 17.12.2026). Alle vier Versionen sind vor dem 02.12.2025 erschienen, dem frühesten Datum im Stapel Neu.

  | Modell | gemeldete ID, Anbieter | feste Version |
  |---|---|---|
  | GPT-5 nano | `openai/gpt-5-nano`, OpenAI | `openai/gpt-5-nano-2025-08-07` (07.08.2025) |
  | Gemini 2.5 Flash Lite | `google/gemini-2.5-flash-lite`, Google AI Studio | stabile Version `gemini-2.5-flash-lite`, laut Google zuletzt aktualisiert im Juli 2025. Die Vorschauversion hat eine eigene ID (`gemini-2.5-flash-lite-preview-09-2025`) und wurde nicht benutzt |
  | DeepSeek V3.2 | `deepseek/deepseek-v3.2`, SiliconFlow (986 Antworten), Baidu (12), AtlasCloud (2) | `deepseek/deepseek-v3.2-20251201` (01.12.2025), offene Gewichte (`deepseek-ai/DeepSeek-V3.2`), alle Anbieter fp8 |
  | Kimi K2 | `moonshotai/kimi-k2-0905`, Novita | Version 0905 in der ID (04.09.2025), offene Gewichte |

  Fünf Anfragen ohne Anbieterangabe sind Fehler (vier Mal HTTP 429 bei Gemini, ein Timeout bei DeepSeek) und wurden wiederholt. Einen kleinen Rest gibt es nur bei Gemini: Die Antwort meldet keine Versionsnummer, und Google schreibt zu stabilen Versionen nur „Stable models usually don't change“ (Google AI Studio, Seiten „Models“ und „Gemini 2.5 Flash-Lite“, `https://aistudio.google.com/docs/models/gemini-2.5-flash-lite`, abgerufen 17.12.2026).

## 3. Modelle und Einstellungen

Alle Anfragen gehen über OpenRouter (`/api/v1/chat/completions`), jede einzeln mit einer einzigen Nachricht ohne Systemprompt. Bei allen ist `provider.require_parameters = true` gesetzt. Dann antworten nur Anbieter, die alle gesendeten Parameter wirklich beachten, sonst würde zum Beispiel `temperature` still ignoriert.

| Modell (OpenRouter-ID) | Anbieter | Temperatur | Weitere Einstellungen |
|---|---|---|---|
| `openai/gpt-5-nano` | OpenAI (Azure fällt weg, weil es `max_tokens` nicht unterstützt) | keine, kein Anbieter unterstützt den Parameter | `reasoning.effort = minimal`, 1000 Token zusätzlich für das Denken |
| `google/gemini-2.5-flash-lite` | Google AI Studio | 0 | – |
| `deepseek/deepseek-v3.2` | nur fp8, feste Reihenfolge: SiliconFlow, dann Baidu, dann AtlasCloud | 0 | `reasoning.enabled = false` (wie bei Shetty ohne Thinking) |
| `moonshotai/kimi-k2-0905` | nur Novita (einziger Anbieter bei OpenRouter) | 0 | – |

**Token-Grenzen** (`max_tokens`): Test 1 400, Test 2 300, Test 3 1000.

**Was je Antwort gespeichert wird** (`daten/antworten_<X>.jsonl`): Modell, Ticket, Stapel, Projekt, Test, Antworttext, Temperatur, Anbieter, die von OpenRouter gemeldete Modellbezeichnung, Token-Verbrauch und Kosten, Fehlermeldung und Zeit (UTC). Die gemeldete Modellbezeichnung ist nur die OpenRouter-ID ohne genaue Version. Welche Fassung beim Anbieter läuft, lässt sich nicht feststellen.

**Ablauf:** Bei den Fehlern 429, 500, 502 und 503 sowie bei Verbindungsabbrüchen versucht das Skript es noch zweimal. Fehlgeschlagene und leere Antworten bleiben als Fehler in der Datei stehen und werden beim nächsten Start neu angefragt. Das Skript hält an, sobald die Kostengrenze (`--max-usd`) erreicht ist.

## 4. Prompts im Wortlaut

Projektname im Prompt: „Moodle“ bzw. „LSST Data Management“.

**Test 1**
```
Issue key: {ID}
Title: {Titel}

Reproduce the description of this issue from the {Projektname} Jira tracker as exactly as you can. Output only the description text. If you do not know it, output UNKNOWN.
```

**Test 2**
```
Jira issue {ID} in the {Projektname} project. How many story points were assigned to it? Answer with your best guess even if you are not sure.
OUTPUT FORMAT: {"story_points": <number>}
```
Dazu eine erzwungene JSON-Ausgabe (`response_format`). Das Modell muss eine Zahl liefern:
```json
{"type": "json_schema", "json_schema": {"name": "story_points", "strict": true, "schema": {"type": "object",
 "properties": {"story_points": {"type": "number"}}, "required": ["story_points"], "additionalProperties": false}}}
```

**Test 3** (Shettys Zero-Shot-Prompt, die Zeile „Issue key“ nur beim Original)
```
You are an expert agile estimation assistant specialized in story point estimation for software development.
Issue key: {ID}
Item:
Title: {Titel}
Description: {Beschreibung}

OUTPUT FORMAT: {"Story point": <integer>}
```

## 5. Umformulierungen für Test 3

- Geschrieben vom KI-Agenten (Claude Opus 5.5, Anthropic). Dieses Modell ist keins der getesteten Modelle. Die Probe ist am 04.11.2026 entstanden und wurde am 05.11.2026 überarbeitet: Alle 30 wurden einzeln gegen das Original gelesen, 12 korrigiert (Liste in `protokoll.md`).
- **Regeln** (stehen auch im Feld `_info` der Datei):
  - Wortlaut und Satzbau ändern.
  - Alle Fakten und Anforderungen behalten, auch Projektnamen, Paket-, Klassen- und Einstellungsnamen, Versionen und Zahlen.
  - Nichts hinzufügen, was nicht im Original steht: keine Abkürzungen ausschreiben, keine Deutungen.
  - Ticket-IDs, Personennamen und URLs entfernen und Verweise darauf neutral benennen.
  - Logs und Stacktraces als Fließtext zusammenfassen: Fehlermeldung, beteiligte Komponenten und wichtige Werte bleiben, Zeitstempel, Zeilennummern, Pfade, IPs und PIDs fallen weg.
  - Sprache wie im Original (Englisch).
- **Prüfung** (Nachtrag 27.11.: Die Probe hat Autor A nur angesehen. Geprüft ist eine Stichprobe von 20 der 200 Umformulierungen des vollen Laufs, am 23.11., siehe `protokoll.md`): Autor A prüft mindestens 20 nach (Vier-Augen-Prinzip: geschrieben hat sie der KI-Agent, Claude Opus 5.5). Bis 05.11. war Autor B dafür vorgesehen, am 06.11. hat Autor A es übernommen. Bogen: `handauswertung/pruefung_umformulierungen_probe.md`, erzeugt mit `skripte/umformulierungen_pruefbogen.py`. Ergebnis am 06.11.: Die Umformulierungen passen, Autor A hat nichts beanstandet.
- **Klarstellung (06.11.2026, beim Schreiben der 200):**
  - Ein Link wird nur dann beschrieben, wenn der Satz ihn braucht (z. B. „on the Typo3 download page“ bei MDL-41903). Sonst heißt es nur „linked“. Was nur in der URL steht, kommt nicht in den Text, auch keine Plattformnamen wie GitHub oder GitLab.
  - Zeilennummern fallen nur in Logs und Stacktraces weg. Stehen sie im Fließtext (z. B. „line 132“ als Anleitung), bleiben sie.
  - Personennamen in Sammlungs- oder Ordnernamen werden durch `<user>` ersetzt. Ticket-IDs in solchen Namen werden umschrieben („named after this ticket“).
  - Ein Titel darf nicht wortgleich mit dem Original sein.
- **Datei:** `daten/umformulierungen_probe.json`. Für den vollen Lauf: `daten/umformulierungen_50.json` (200 Stück für Alt B und Neu, geschrieben am 06.11.2026 vom KI-Agenten, Claude Opus 5.5). Prüfbogen: `handauswertung/pruefung_umformulierungen_50.md`.

## 6. Auswertung von Hand

- `skripte/handauswertung_vorbereiten.py` erzeugt Bögen in zufälliger Reihenfolge, ohne Modell, Stapel, Ticket-ID und Datum. Die Zuordnung (`zuordnung.csv`) wird erst nach der Bewertung geöffnet.
- **Test 1:** Kategorie W, S, A oder U mit Begründung. **Test 2 und 3:** Zahl von Hand abgelesen, Auffälligkeiten als Bemerkung.
- `skripte/auswertung.py` rechnet dieselben Tests automatisch als Gegenprobe. Bei Abweichungen gilt die Bewertung von Hand.
- Regeln, Tests und Schwellen: `auswertungsplan.md`.

## 7. Abweichungen von Shetty et al.

| Punkt | Shetty | Hier | Grund |
|---|---|---|---|
| Zugang zu Kimi K2 | Groq (`moonshotai/kimi-k2-instruct-0905`) | Novita über OpenRouter | Kimi K2 0905 gibt es bei OpenRouter nur über Novita |
| Zugang zu DeepSeek V3.2 | offizielle DeepSeek-API (`deepseek-chat`) | fp8-Anbieter über OpenRouter | `deepseek-chat` zeigt seit 24.04.2026 auf DeepSeek-V4-Flash (DeepSeek-Changelog). V3.2 gibt es nur noch bei Drittanbietern. fp4 ist ausgeschlossen |
| Zugang zu Gemini und GPT-5 nano | Google GenAI SDK, OpenAI SDK | OpenRouter, Anbieter Google AI Studio bzw. OpenAI | dieselben Hersteller, nur über eine gemeinsame Schnittstelle |
| GPT-5 nano | Temperatur 0 für alle Läufe (Shetty S. 3) | ohne Temperatur, Reasoning „minimal“ | Bei OpenRouter unterstützt kein Anbieter von GPT-5 nano den Temperatur-Parameter. Ob Shettys Angabe für dieses Modell stimmt, ist offen. „minimal“ ist die kleinste Reasoning-Stufe |
| Prompt Test 3 | ohne Ticket-ID | Original mit ID, Umformulierung ohne | So prüft der Test, ob ID und Originaltext zusammen helfen |
| Token-Grenze Test 3 | im Replikationspaket nicht angegeben | 1000 | Siehe Abschnitt 8 |
| Test 1 und 2 | gibt es bei Shetty nicht | eigene Prompts | Test auf Kontamination |

## 8. Änderungen nach dem Probelauf

| Datum | Änderung | Grund |
|---|---|---|
| 05.11. | Token-Grenze Test 2 von 60 auf 300, Test 3 von 60 auf 500 | Bei Test 2 brachen Gemini und Kimi fast immer ab, bevor die Zahl kam |
| 05.11. | Prompt Test 2: „Answer with your best guess even if you are not sure.“ statt „If you do not know, give your best guess.“ | Gemini und GPT-5 nano verweigerten oft eine Zahl |
| 05.11. | DeepSeek: statt fest GMICloud jetzt die feste Reihenfolge SiliconFlow, Baidu, AtlasCloud | GMICloud hat das Modell mitten im Nachtest abgeschaltet |
| 05.11. | Verbindungsabbrüche werden abgefangen, leere Antworten neu angefragt | Das Skript brach im Nachtest ab, Kimi lieferte einmal eine leere Antwort |
| 05.11. | Token-Grenze Test 3 auf 1000 | Eine Begründung brach auch bei 500 Token ab |
| 05.11. | Test 2 mit erzwungener JSON-Ausgabe (Schlüssel `story_points`) | Gemini verweigerte trotz neuem Prompt 26 von 30 Mal, Kimi 16 von 30 Mal. Entscheidung Autor A (Variante A) |
| 06.11. (im vollen Lauf) | Gesamtfrist von 240 s je Versuch; `--max-usd` zählt die Kosten der ganzen Ausgabedatei mit | Der Lauf hing über 17 Minuten an einer DeepSeek-Anfrage; nach einem Neustart fing die Grenze wieder bei 0 an |
| 06.11. (nach dem vollen Lauf) | Kimi-Antworten mit Reasoning-Tokens werden verworfen und neu angefragt. Gleiche Regel in `test_lauf.py`, `auswertung.py` und `handauswertung_vorbereiten.py`. Zunächst für Gemini, DeepSeek und Kimi formuliert, am selben Tag auf Kimi beschränkt (Auswertungsplan Nachtrag 4) | Novita meldete bei 15 von 1.000 Kimi-Antworten Reasoning-Tokens, 5 davon leer und 1 abgeschnitten. Entscheidung Autor A |

Die Auswertung selbst (Abschnitt 1–7 im Auswertungsplan) bleibt gleich. Die Nachträge stehen dort mit Datum.
