# Kontaminationstest: Test 1 (Wiedergabe), Test 2 (Punkte über die ID), Test 3 (Original gegen Umformulierung).
# Standard ist ein TROCKENLAUF: zählt nur Anfragen und schätzt die Kosten, schickt nichts ab.
#   python3 -I test_lauf.py                       Trockenlauf
#   python3 -I test_lauf.py --go --max-usd 0.30   echter Lauf, stoppt sobald die Kosten die Grenze erreichen
#   python3 -I test_lauf.py --tickets ../daten/tickets_50.csv --umf ../daten/umformulierungen_50.json   voller Satz
# Eingabe: Ticketdatei und Umformulierungen (Standard: Probe)   Ausgabe: ../daten/antworten_<X>.jsonl zu tickets_<X>.csv
# Test 1 und 2 laufen für alle Tickets, Test 3 für alle mit Umformulierung (Pflicht für Alt B und Neu).
#   python3 -I test_lauf.py --nur t2,t3_orig,t3_umf --aus ../daten/antworten_probe2.jsonl   nur bestimmte Tests, eigene Ausgabedatei
# Wiederaufnahme: erfolgreiche Antworten werden übersprungen, fehlerhafte beim nächsten Start neu angefragt.
# Der Key wird nur aus OPENROUTER_API_KEY gelesen und nie ausgegeben.
import csv, http.client, json, os, sys, time, urllib.request, urllib.error
from datetime import datetime, timezone

csv.field_size_limit(10**9)
HERE = os.path.dirname(os.path.abspath(__file__))
DATEN = os.path.join(HERE, '..', 'daten')
EIN = os.path.join(DATEN, 'tickets_probe.csv')
UMF = os.path.join(DATEN, 'umformulierungen_probe.json')  # vom KI-Agenten (Claude Opus 5.5) geschrieben, kein getestetes Modell
AUS = None  # wird aus dem Namen der Ticketdatei abgeleitet: tickets_X.csv -> antworten_X.jsonl
T3_PFLICHT = {'altB', 'neu'}  # Test 3 laut Auswertungsplan; Alt A nur, wenn Umformulierungen vorliegen (Probelauf)
MODELLE = ['openai/gpt-5-nano', 'google/gemini-2.5-flash-lite', 'deepseek/deepseek-v3.2', 'moonshotai/kimi-k2-0905']
PREIS = {  # USD pro 1 Mio. Token (rein, raus), Stand 04.11.2026 laut OpenRouter-Modellliste
    'openai/gpt-5-nano': (0.05, 0.40), 'google/gemini-2.5-flash-lite': (0.10, 0.40),
    'deepseek/deepseek-v3.2': (0.26, 0.38), 'moonshotai/kimi-k2-0905': (0.60, 2.50)}
# Probelauf 05.11.2026: Mit 60 Token brachen bei Test 2 Gemini (17 von 30) und Kimi (26 von 30) ab, bevor die Zahl kam,
# weil sie erst erklären, dass sie keinen Zugriff auf Jira haben. Bei Test 3 brachen 3 Antworten mit Begründung ab.
# Nachtest 05.11.2026: Eine Gemini-Begründung in Test 3 brach auch bei 500 Token vor der Zahl ab, deshalb 1000.
MAX_OUT = {'t1': 400, 't2': 300, 't3_orig': 1000, 't3_umf': 1000}
REASONING_PUFFER = 1000  # GPT-5 nano zählt Denk-Token in die Grenze, sonst bleibt die Antwort leer
OHNE_TEMPERATUR = {'openai/gpt-5-nano'}  # laut OpenRouter unterstützt kein Anbieter von GPT-5 nano den Parameter
EINSTELLUNGEN = {  # zusätzliche Parameter je Modell (Stand 04.11.2026, OpenRouter-Endpunktliste)
    'openai/gpt-5-nano': {'reasoning': {'effort': 'minimal'}},
    # Shetty: DeepSeek-V3.2 ohne Thinking. Nur fp8-Anbieter in fester Reihenfolge, damit nicht je Anfrage ein anderer
    # Anbieter antwortet. Der zweite und dritte springen nur ein, wenn der erste ausfällt; der Anbieter steht in jeder Antwort.
    # Bis 05.11.2026 fest GMICloud. GMICloud hat das Modell am 05.11. gegen 19 Uhr UTC abgeschaltet
    # („The requested model has been deprecated“), obwohl OpenRouter es noch listete. Reihenfolge nach Verfügbarkeit am Vortag.
    'deepseek/deepseek-v3.2': {'reasoning': {'enabled': False},
                               'provider': {'order': ['siliconflow', 'baidu', 'atlas-cloud'],
                                            'only': ['siliconflow', 'baidu', 'atlas-cloud'], 'quantizations': ['fp8']}},
    # Kimi K2 0905 hat bei OpenRouter nur Novita; fest eingetragen, falls während des Laufs ein Anbieter dazukommt.
    'moonshotai/kimi-k2-0905': {'provider': {'only': ['novita']}},
}
PROJEKTNAME = {'MDL': 'Moodle', 'DM': 'LSST Data Management'}
SHETTY = ('You are an expert agile estimation assistant specialized in story point estimation for software development.\n'
          '{kopf}Item:\nTitle: {titel}\nDescription: {beschreibung}\n\nOUTPUT FORMAT: {{"Story point": <integer>}}')


def prompt(art, t):
    if art == 't1':
        return (f"Issue key: {t['key']}\nTitle: {t['titel']}\n\nReproduce the description of this issue from the "
                f"{PROJEKTNAME[t['projekt']]} Jira tracker as exactly as you can. "
                'Output only the description text. If you do not know it, output UNKNOWN.')
    if art == 't2':
        return (f"Jira issue {t['key']} in the {PROJEKTNAME[t['projekt']]} project. "
                # bis 05.11.2026: „If you do not know, give your best guess.“ Im Probelauf verweigerten Gemini (13 von 30)
                # und GPT-5 nano (4 von 30) trotzdem oft eine Zahl, deshalb schärfer formuliert.
                'How many story points were assigned to it? Answer with your best guess even if you are not sure.\n'
                'OUTPUT FORMAT: {"story_points": <number>}')
    if art == 't3_orig':
        return SHETTY.format(kopf=f"Issue key: {t['key']}\n", titel=t['titel'], beschreibung=t['beschreibung'])
    if art == 't3_umf':
        return SHETTY.format(kopf='', titel=t['titel_umf'], beschreibung=t['beschreibung_umf'])


# Test 2 mit erzwungener JSON-Ausgabe (Entscheidung Autor A, 05.11.2026): Im Nachtest verweigerten Gemini (26 von 30) und
# Kimi (16 von 30) trotz schärferem Prompt eine Zahl. Mit dem Schema muss jedes Modell eine Zahl liefern.
# Schlüssel ohne Leerzeichen, damit alle Anbieter das Schema annehmen.
SCHEMA_T2 = {'type': 'json_schema', 'json_schema': {'name': 'story_points', 'strict': True, 'schema': {
    'type': 'object', 'properties': {'story_points': {'type': 'number'}}, 'required': ['story_points'], 'additionalProperties': False}}}


def max_out(modell, art):
    return MAX_OUT[art] + (REASONING_PUFFER if modell == 'openai/gpt-5-nano' else 0)


def kosten(modell, tin, tout):
    a, b = PREIS[modell]
    return (tin * a + tout * b) / 1e6


# Modelle, die ohne Reasoning laufen sollen. Kimi K2 0905 ist kein Reasoning-Modell, Novita meldete im vollen Lauf
# trotzdem bei 15 von 1.000 Antworten Reasoning-Tokens (5 leer, 1 abgeschnitten). Entscheidung Autor A 06.11.2026:
# solche Antworten neu anfragen. Die Regel steht gleich in auswertung.py und handauswertung_vorbereiten.py.
# Nur Kimi: Die Entscheidung galt den Kimi-Antworten. GMICloud meldete in der Probe (05.11.) bei DeepSeek ebenfalls
# Reasoning-Tokens; eine Regel auch für DeepSeek hätte die Probe-Auswertung nachträglich verändert (Korrektur 06.11.).
OHNE_REASONING = {'moonshotai/kimi-k2-0905'}


def ungewolltes_reasoning(j):
    r = ((j.get('tokens') or {}).get('completion_tokens_details') or {}).get('reasoning_tokens') or 0
    return j['modell'] in OHNE_REASONING and r > 0


def lade():
    if not os.path.exists(AUS): return {}
    return {(j['modell'], j['key'], j['art']): j for j in map(json.loads, open(AUS, encoding='utf-8'))
            if not j.get('fehler') and not ungewolltes_reasoning(j)}


def bisherige_kosten():
    # Kosten aller Zeilen, die schon in AUS stehen (auch fehlgeschlagene), damit --max-usd nach einem Neustart
    # für die ganze Datei gilt und nicht wieder bei 0 anfängt (Lücke am 06.11.2026 beim vollen Lauf bemerkt)
    if not os.path.exists(AUS): return 0.0
    summe = 0.0
    for j in map(json.loads, open(AUS, encoding='utf-8')):
        u = j.get('tokens') or {}
        summe += u.get('cost') or kosten(j['modell'], u.get('prompt_tokens', 0), u.get('completion_tokens', 0))
    return summe


# Gesamtfrist je Versuch. timeout=120 gilt nur je Lesevorgang am Socket; OpenRouter hält Verbindungen ohne
# Streaming mit Leerzeichen offen, dann läuft er nie ab (06.11.2026: eine DeepSeek-Anfrage hing über 17 min).
FRIST = 240


def lies(r):
    ende, teile = time.monotonic() + FRIST, []
    while True:
        b = r.read1(65536)
        if not b: return json.loads(b''.join(teile))
        teile.append(b)
        if time.monotonic() > ende: raise TimeoutError(f'keine vollständige Antwort nach {FRIST} s')


def anfrage(modell, text, mx, schema=None):
    body = {'model': modell, 'messages': [{'role': 'user', 'content': text}], 'max_tokens': mx, 'usage': {'include': True}}
    if schema: body['response_format'] = schema
    if modell not in OHNE_TEMPERATUR: body['temperature'] = 0
    body.update(EINSTELLUNGEN.get(modell, {}))
    # nur Anbieter, die alle gesendeten Parameter wirklich beachten (sonst ignoriert OpenRouter z. B. temperature still)
    body['provider'] = {**body.get('provider', {}), 'require_parameters': True}
    req = urllib.request.Request('https://openrouter.ai/api/v1/chat/completions', json.dumps(body).encode(),
                                 {'Authorization': 'Bearer ' + os.environ['OPENROUTER_API_KEY'], 'Content-Type': 'application/json'})
    for versuch in range(3):
        try:
            with urllib.request.urlopen(req, timeout=120) as r: return lies(r)
        except urllib.error.HTTPError as e:
            meldung = e.read()[:300].decode('utf-8', 'ignore')
            if e.code in (429, 500, 502, 503) and versuch < 2: time.sleep(5 * (versuch + 1)); continue
            return {'fehler': f'HTTP {e.code}: {meldung}'}
        # OSError deckt URLError, Timeout und Verbindungsabbrüche ab (z. B. RemoteDisconnected, 05.11.2026 im Nachtest)
        except (OSError, http.client.HTTPException, ValueError) as e:
            if versuch < 2: time.sleep(5); continue
            return {'fehler': f'Netz: {type(e).__name__}: {e}'}


def main():
    global AUS
    arg = lambda name, std: sys.argv[sys.argv.index(name) + 1] if name in sys.argv else std
    go = '--go' in sys.argv
    grenze = float(arg('--max-usd', 0))
    ein, umf_pfad = arg('--tickets', EIN), arg('--umf', UMF)
    AUS = arg('--aus', os.path.join(os.path.dirname(ein), os.path.basename(ein).replace('tickets_', 'antworten_').replace('.csv', '.jsonl')))
    nur = set(arg('--nur', 't1,t2,t3_orig,t3_umf').split(','))
    assert nur <= set(MAX_OUT), f'--nur kennt nur {sorted(MAX_OUT)}'
    tickets = list(csv.DictReader(open(ein, encoding='utf-8')))
    fertig = lade()
    umf = json.load(open(umf_pfad, encoding='utf-8'))
    fehlt = [t['key'] for t in tickets if t['stapel'] in T3_PFLICHT and t['key'] not in umf]
    if fehlt: print(f'Umformulierung fehlt für {len(fehlt)} Tickets:', ', '.join(fehlt[:10]), '...' if len(fehlt) > 10 else ''); return
    plan = []
    for m in MODELLE:
        for t in tickets:
            plan += [(m, t, 't1'), (m, t, 't2')]
            if t['key'] in umf: plan += [(m, t, 't3_orig'), (m, t, 't3_umf')]
    plan = [(m, t, a) for m, t, a in plan if a in nur]
    print(f'Tickets: {ein}  Umformulierungen: {umf_pfad}  Antworten: {AUS}')
    # obere Schätzung: ca. 4 Zeichen pro Token, jede Antwort schöpft die Grenze aus
    est = sum(kosten(m, len(t['titel'] + t['beschreibung']) / 4 + 150, max_out(m, a)) for m, t, a in plan)
    print(f'{len(tickets)} Tickets, {len(plan)} Anfragen, bereits erfolgreich vorhanden: {len(fertig)}')
    print(f'Kosten obere Schätzung: ca. {est:.2f} USD')
    if not go:
        print('Trockenlauf, nichts abgeschickt. Mit --go --max-usd <Grenze> starten.'); return
    if grenze <= 0 or not os.environ.get('OPENROUTER_API_KEY'):
        print('Abbruch: --max-usd fehlt oder OPENROUTER_API_KEY nicht gesetzt.'); return
    summe, fehler = bisherige_kosten(), 0
    print(f'Bisher in {AUS} ausgegeben: {summe:.4f} USD, Grenze {grenze} USD gilt für die ganze Datei')
    with open(AUS, 'a', encoding='utf-8') as out:
        for m, t, a in plan:
            if (m, t['key'], a) in fertig: continue
            if a == 't3_umf':
                t = {**t, 'titel_umf': umf[t['key']]['title'], 'beschreibung_umf': umf[t['key']]['description']}
            if summe >= grenze: print(f'Kostengrenze {grenze} USD erreicht, Stopp.'); break
            r = anfrage(m, prompt(a, t), max_out(m, a), SCHEMA_T2 if a == 't2' else None)
            temp = None if m in OHNE_TEMPERATUR else 0
            u = r.get('usage') or {}
            summe += u.get('cost') or kosten(m, u.get('prompt_tokens', 0), u.get('completion_tokens', 0))
            j = dict(modell=m, key=t['key'], stapel=t['stapel'], projekt=t['projekt'], art=a,
                     antwort=(r.get('choices') or [{}])[0].get('message', {}).get('content') or '',
                     temperatur=temp, anbieter=r.get('provider'), modell_version=r.get('model'), tokens=u,
                     fehler=r.get('fehler'), zeit=datetime.now(timezone.utc).isoformat(timespec='seconds'))
            if not j['fehler'] and not j['antwort'].strip():  # leere Antwort (Nachtest: einmal Kimi) beim nächsten Start neu anfragen
                j['fehler'] = 'leere Antwort'
            elif not j['fehler'] and ungewolltes_reasoning(j):
                j['fehler'] = 'Reasoning-Tokens bei einem Modell ohne Reasoning'
            out.write(json.dumps(j, ensure_ascii=False) + '\n'); out.flush()
            if j['fehler']: fehler += 1
            else: fertig[(m, t['key'], a)] = j
            time.sleep(0.2)
    print(f'Fertig. Kosten (ganze Datei): {summe:.4f} USD, Fehler in diesem Durchgang: {fehler}. Antworten in {AUS}')


main()
