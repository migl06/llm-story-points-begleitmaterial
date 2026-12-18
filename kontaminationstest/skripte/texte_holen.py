# Ergänzt Titel und Beschreibung zu den Ticket-IDs in daten/tickets_*.csv. Die Tickettexte sind in
# diesem Repository nicht enthalten, nur IDs, Gruppen, Erstelldatum und Story Points.
# Aufruf:  python3 -I texte_holen.py [--tickets ../daten/tickets_50.csv] [--nur <anzahl>]
# Ausgabe: ../daten/tickets_50_mit_text.csv (bzw. passend zur Eingabe). auswertung.py dann mit
#          --tickets ../daten/tickets_50_mit_text.csv aufrufen.
#
# Alt A kommt aus dem Replikationspaket von Shetty et al. (github.com/hil-se/LLM_Story_Point,
# Commit 37e73fa) unter ../daten/shetty-repo/. Alt B und Neu kommen über die offizielle Jira-REST-API,
# mit 1,1 s Pause zwischen Anfragen, nur Titel und Beschreibung, keine Kontonamen.
# Die Texte in Jira können sich seit dem Abruf am 04.11.2026 geändert haben. Die 5-Gramm-Überlappung
# in Test 1 kann deshalb leicht abweichen. Alle übrigen Werte hängen nicht an den Texten.
import csv, json, os, sys, time, urllib.request

PAUSE = 1.1
HERE = os.path.dirname(os.path.abspath(__file__))
DATEN = os.path.join(HERE, '..', 'daten')
BASIS = {'MDL': 'https://moodle.atlassian.net', 'DM': 'https://rubinobs.atlassian.net'}
SHETTY = {'MDL': 'moodle.csv', 'DM': 'datamanagement.csv'}
csv.field_size_limit(10**9)


def adf_text(n):
    """Atlassian-Document-Format zu reinem Text (wie in tickets_holen.py)."""
    if n is None: return ''
    if isinstance(n, str): return n
    if n.get('type') == 'text': return n.get('text', '')
    inner = ''.join(adf_text(c) for c in n.get('content', []))
    return inner + ('\n' if n.get('type') in ('paragraph', 'heading', 'listItem', 'codeBlock') else '')


def jira(proj, key):
    time.sleep(PAUSE)
    url = f"{BASIS[proj]}/rest/api/3/issue/{key}?fields=summary,description"
    with urllib.request.urlopen(url, timeout=30) as r:
        f = json.load(r)['fields']
    return f['summary'], adf_text(f.get('description')).strip()


def arg(name, standard):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else standard


if __name__ == '__main__':
    ein = arg('--tickets', os.path.join(DATEN, 'tickets_50.csv'))
    nur = int(arg('--nur', 0))
    zeilen = list(csv.DictReader(open(ein, encoding='utf-8')))
    if nur:
        zeilen = zeilen[:nur]
    alt_a = {}
    for proj, datei in SHETTY.items():
        pfad = os.path.join(DATEN, 'shetty-repo', 'data', 'test', datei)
        if any(z['stapel'] == 'altA' and z['projekt'] == proj for z in zeilen):
            for r in csv.DictReader(open(pfad, encoding='utf-8', errors='ignore')):
                alt_a[r['issuekey']] = (r['title'], r['description'])
    for i, z in enumerate(zeilen, 1):
        z['titel'], z['beschreibung'] = alt_a[z['key']] if z['stapel'] == 'altA' else jira(z['projekt'], z['key'])
        if i % 25 == 0:
            print(i, 'von', len(zeilen), flush=True)
    ziel = ein.replace('.csv', '_mit_text.csv')
    felder = ['projekt', 'stapel', 'key', 'erstellt', 'titel', 'beschreibung', 'punkte']
    with open(ziel, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=felder); w.writeheader()
        w.writerows({k: z[k] for k in felder} for z in zeilen)
    print(len(zeilen), 'Tickets ->', ziel)
