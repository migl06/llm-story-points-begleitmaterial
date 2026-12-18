# Holt Tickets für den Kontaminationstest (Stapel Alt A, Alt B, Neu) für Moodle (MDL) und LSST DM.
# Aufruf:  python3 -I tickets_holen.py [Anzahl pro Projekt und Stapel, Standard 5]
# Ausgabe: ../daten/tickets_probe.csv (bei Anzahl 5) bzw. tickets_<n>.csv
#
# Regeln (siehe notizen/machbarkeit): nur die offizielle REST-API, mindestens 1,1 s Pause
# zwischen Anfragen, nur nötige Felder, keine Kontonamen. Feste Zufallszahl (SEED) für Nachvollziehbarkeit.
# Alt A = Tickets aus Shettys Replikationspaket (bis 2016), Alt B = 2017-2022, Neu = ab 2025-12-01.
import csv, json, os, random, sys, time, urllib.parse, urllib.request
from datetime import date, timedelta

SEED = 20261104
PAUSE = 1.1
HERE = os.path.dirname(os.path.abspath(__file__))
DATEN = os.path.join(HERE, '..', 'daten')
PROJEKTE = {
    'MDL': dict(base='https://moodle.atlassian.net', feld='customfield_10043', shetty='moodle.csv'),
    'DM':  dict(base='https://rubinobs.atlassian.net', feld='customfield_10034', shetty='datamanagement.csv'),
}
ZEITRAEUME = {'altB': (date(2017, 1, 1), date(2022, 12, 31)), 'neu': (date(2025, 12, 1), date(2026, 10, 31))}
csv.field_size_limit(10**9)
AUSSCHLUSS = set()


def adf_text(n):
    """Atlassian-Document-Format zu reinem Text."""
    if n is None: return ''
    if isinstance(n, str): return n
    if n.get('type') == 'text': return n.get('text', '')
    inner = ''.join(adf_text(c) for c in n.get('content', []))
    return inner + ('\n' if n.get('type') in ('paragraph', 'heading', 'listItem', 'codeBlock') else '')


def suche(proj, jql, n=10):
    p = PROJEKTE[proj]
    q = urllib.parse.urlencode({'jql': jql, 'maxResults': n, 'fields': f"summary,description,created,{p['feld']}"})
    time.sleep(PAUSE)
    with urllib.request.urlopen(f"{p['base']}/rest/api/3/search/jql?{q}", timeout=30) as r:
        return json.load(r)['issues']


def stapel_jira(proj, name, n, rng):
    von, bis = ZEITRAEUME[name]
    feld = PROJEKTE[proj]['feld']
    out, gesehen, versuche = [], set(), 0
    while len(out) < n and versuche < n * 20:
        versuche += 1
        start = von + timedelta(days=rng.randrange((bis - von).days))
        jql = (f"project={proj} AND created>={start} AND created<{start + timedelta(days=14)} "
               f"AND cf[{feld.split('_')[1]}] is not EMPTY ORDER BY created ASC")
        for i in suche(proj, jql):
            f = i['fields']; desc = adf_text(f.get('description')).strip()
            if i['key'] in gesehen or i['key'] in AUSSCHLUSS or not desc or f.get(feld) is None: continue
            if f['summary'].strip().lower().startswith('pr only'): continue  # reine Review-Tickets, Punkte = Review-Aufwand
            gesehen.add(i['key'])
            out.append(dict(projekt=proj, stapel=name, key=i['key'], erstellt=f['created'][:10],
                            titel=f['summary'], beschreibung=desc, punkte=f[feld]))
            break
    return out


def stapel_alt_a(proj, n, rng):
    pfad = os.path.join(DATEN, 'shetty-repo', 'data', 'test', PROJEKTE[proj]['shetty'])
    zeilen = [r for r in csv.DictReader(open(pfad, encoding='utf-8', errors='ignore'))
              if r['description'].strip() and r['issuekey'] not in AUSSCHLUSS]
    return [dict(projekt=proj, stapel='altA', key=r['issuekey'], erstellt='', titel=r['title'],
                 beschreibung=r['description'], punkte=r['storypoint']) for r in rng.sample(zeilen, n)]


if __name__ == '__main__':
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    rng = random.Random(SEED)
    probe = os.path.join(DATEN, 'tickets_probe.csv')
    if n != 5 and os.path.exists(probe):  # Probe-Tickets dienen zum Ausprobieren der Prompts, nicht zur Auswertung
        AUSSCHLUSS.update(r['key'] for r in csv.DictReader(open(probe, encoding='utf-8')))
        print(len(AUSSCHLUSS), 'Probe-Tickets ausgeschlossen')
    alle = []
    for proj in PROJEKTE:
        alle += stapel_alt_a(proj, n, rng)
        for name in ZEITRAEUME:
            alle += stapel_jira(proj, name, n, rng)
            print(proj, name, 'fertig', flush=True)
    os.makedirs(DATEN, exist_ok=True)
    ziel = os.path.join(DATEN, 'tickets_probe.csv' if n == 5 else f'tickets_{n}.csv')
    with open(ziel, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(alle[0])); w.writeheader(); w.writerows(alle)
    print(len(alle), 'Tickets ->', ziel)
