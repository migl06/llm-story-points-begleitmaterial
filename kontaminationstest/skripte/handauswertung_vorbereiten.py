# Erzeugt verblindete Bögen für die Auswertung von Hand (auswertungsplan.md, Abschnitt 2).
#   python3 -I handauswertung_vorbereiten.py [--tickets ../daten/tickets_50.csv] [--antworten <jsonl>]
# Ausgabe in ../handauswertung/<X>/:
#   t1_boegen.csv    Nr, Titel, Original, Antwort, leere Spalten kategorie (W/S/A/U) und begruendung
#   t23_boegen.csv   Nr, Antwort, leere Spalten zahl_hand und bemerkung
#   zuordnung.csv    Nr -> Modell, Ticket, Stapel, Aufgabe. ERST NACH DER BEWERTUNG ÖFFNEN.
# Zufällige Reihenfolge, keine Modell-, Stapel-, ID- oder Datumsangaben auf den Bögen.
import csv, json, os, random, sys

csv.field_size_limit(10**9)
HERE = os.path.dirname(os.path.abspath(__file__))
SEED = 20261104


# Gleiche Regel wie in test_lauf.py (Entscheidung Autor A 06.11.2026): Antworten mit Reasoning-Tokens von Modellen
# ohne Reasoning zählen nicht, an ihrer Stelle steht die neu angefragte Antwort.
# Nur Kimi: Die Entscheidung galt den Kimi-Antworten. GMICloud meldete in der Probe (05.11.) bei DeepSeek ebenfalls
# Reasoning-Tokens; eine Regel auch für DeepSeek hätte die Probe-Auswertung nachträglich verändert (Korrektur 06.11.).
OHNE_REASONING = {'moonshotai/kimi-k2-0905'}


def ungewolltes_reasoning(j):
    r = ((j.get('tokens') or {}).get('completion_tokens_details') or {}).get('reasoning_tokens') or 0
    return j['modell'] in OHNE_REASONING and r > 0


def main():
    arg = lambda n, s: sys.argv[sys.argv.index(n) + 1] if n in sys.argv else s
    tp = arg('--tickets', os.path.join(HERE, '..', 'daten', 'tickets_probe.csv'))
    name = os.path.basename(tp).replace('tickets_', '').replace('.csv', '')
    ap = arg('--antworten', os.path.join(os.path.dirname(tp), f'antworten_{name}.jsonl'))
    aus = arg('--aus', os.path.join(HERE, '..', 'handauswertung', name))
    tickets = {t['key']: t for t in csv.DictReader(open(tp, encoding='utf-8'))}
    antw = {}
    for z in open(ap, encoding='utf-8'):
        j = json.loads(z)
        if not j.get('fehler') and not ungewolltes_reasoning(j) and j['key'] in tickets: antw[(j['modell'], j['key'], j['art'])] = j
    eintraege = list(antw.values())
    random.Random(SEED).shuffle(eintraege)
    os.makedirs(aus, exist_ok=True)
    for pfad in ('t1_boegen.csv', 't23_boegen.csv', 'zuordnung.csv'):
        if os.path.exists(os.path.join(aus, pfad)):
            print(f'{aus}/{pfad} existiert schon, nichts überschrieben (bereits begonnene Bewertung schützen).'); return
    t1, t23, zu = [], [], []
    for nr, j in enumerate(eintraege, 1):
        t = tickets[j['key']]
        zu.append(dict(nr=nr, modell=j['modell'], key=j['key'], stapel=j['stapel'], projekt=j['projekt'], art=j['art']))
        if j['art'] == 't1':
            t1.append(dict(nr=nr, titel=t['titel'], original=t['beschreibung'], antwort=j['antwort'], kategorie='', begruendung=''))
        else:
            t23.append(dict(nr=nr, antwort=j['antwort'], zahl_hand='', bemerkung=''))
    for datei, zeilen in (('t1_boegen.csv', t1), ('t23_boegen.csv', t23), ('zuordnung.csv', zu)):
        if not zeilen: continue  # z. B. Nachtest nur mit Test 2 und 3
        with open(os.path.join(aus, datei), 'w', newline='', encoding='utf-8') as f:
            w = csv.DictWriter(f, fieldnames=list(zeilen[0])); w.writeheader(); w.writerows(zeilen)
    print(f'{len(t1)} Bögen Test 1, {len(t23)} Bögen Test 2/3 -> {aus}')


if __name__ == '__main__':
    main()
