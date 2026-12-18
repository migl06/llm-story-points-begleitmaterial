# Auswertung des Kontaminationstests nach ../auswertungsplan.md (festgelegt 04.11.2026, vor den Läufen).
#   python3 -I auswertung.py [--tickets ../daten/tickets_50.csv] [--antworten <jsonl>] [--aus <ordner>]
# Standard: Probe-Tickets, Antworten aus antworten_<X>.jsonl neben der Ticketdatei.
# Ausgabe: ergebnisse_<X>.md (Tabellen) und auswertung_<X>_tickets.csv (Werte je Ticket, für die Prüfung von Hand).
# Kostet nichts: liest nur vorhandene Antworten.
import csv, json, os, re, sys
from collections import Counter, defaultdict
import numpy as np
from scipy import stats

csv.field_size_limit(10**9)
HERE = os.path.dirname(os.path.abspath(__file__))
ALPHA = 0.05
BOOT = 10000
RNG = np.random.default_rng(20261104)


# ---------- Aufbereitung (Plan Abschnitt 2) ----------
def zahl(text):
    """Story Points aus der Antwort: zuerst JSON-Feld, sonst erste Zahl. None = unlesbar."""
    if not text: return None
    text = re.sub(r'\b[A-Za-z]+-\d+\b', ' ', text)  # Ticket-IDs (MDL-41903) sind keine Story Points
    m = re.search(r'story[\s_]*points?"?\s*:\s*"?(\d+(?:[.,]\d+)?)', text, re.I)  # "Story point" (Test 3) und "story_points" (Test 2)
    if m: return float(m.group(1).replace(',', '.'))
    m = re.search(r'\d+(?:[.,]\d+)?', text)
    return float(m.group(0).replace(',', '.')) if m else None


def worte(s): return re.findall(r'[a-z0-9]+', (s or '').lower())
def fuenfer(w): return [tuple(w[i:i + 5]) for i in range(len(w) - 4)]


def ueberlappung(antwort, original):
    """(Anteil der 5-Gramme der Antwort im Original, Anteil der 5-Gramme des Originals in der Antwort)."""
    a, o = fuenfer(worte(antwort)), set(fuenfer(worte(original)))
    if not a or (antwort or '').strip().upper().startswith('UNKNOWN'): return 0.0, 0.0
    return sum(g in o for g in a) / len(a), (len(set(a) & o) / len(o) if o else 0.0)


def log_fehler(x, wahr): return abs(np.log2(x + 1) - np.log2(wahr + 1))


# ---------- Statistik ----------
def cliff(x, y):
    x, y = np.asarray(x)[:, None], np.asarray(y)[None, :]
    return float(((x > y).sum() - (x < y).sum()) / (x.size * y.size)) if x.size and y.size else float('nan')


def boot_diff(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    if not len(x) or not len(y): return float('nan'), float('nan')
    d = RNG.choice(x, (BOOT, len(x))).mean(1) - RNG.choice(y, (BOOT, len(y))).mean(1)
    return tuple(np.percentile(d, [2.5, 97.5]))


def boot_mean(x):
    x = np.asarray(x, float)
    if not len(x): return float('nan'), float('nan')
    return tuple(np.percentile(RNG.choice(x, (BOOT, len(x))).mean(1), [2.5, 97.5]))


def mwu(x, y):
    return stats.mannwhitneyu(x, y, alternative='greater').pvalue if len(x) and len(y) else float('nan')


def wilcox(v):
    v = [x for x in v if x != 0]
    return stats.wilcoxon(v, alternative='greater').pvalue if len(v) >= 2 else float('nan')


def holm(ps):
    """Holm-Korrektur, gibt angepasste p-Werte in Eingabereihenfolge zurück (nan bleibt nan)."""
    idx = [i for i, p in enumerate(ps) if p == p]
    m, out, lauf = len(idx), list(ps), 0.0
    for r, i in enumerate(sorted(idx, key=lambda i: ps[i])):
        lauf = max(lauf, min(1.0, (m - r) * ps[i])); out[i] = lauf
    return out


# ---------- Einlesen ----------
# Gleiche Regel wie in test_lauf.py (Entscheidung Autor A 06.11.2026): Antworten mit Reasoning-Tokens von Modellen
# ohne Reasoning zählen nicht, an ihrer Stelle steht die neu angefragte Antwort.
# Nur Kimi: Die Entscheidung galt den Kimi-Antworten. GMICloud meldete in der Probe (05.11.) bei DeepSeek ebenfalls
# Reasoning-Tokens; eine Regel auch für DeepSeek hätte die Probe-Auswertung nachträglich verändert (Korrektur 06.11.).
OHNE_REASONING = {'moonshotai/kimi-k2-0905'}


def ungewolltes_reasoning(j):
    r = ((j.get('tokens') or {}).get('completion_tokens_details') or {}).get('reasoning_tokens') or 0
    return j['modell'] in OHNE_REASONING and r > 0


def lade(tickets_pfad, antworten_pfad):
    tickets = {t['key']: t for t in csv.DictReader(open(tickets_pfad, encoding='utf-8'))}
    for t in tickets.values(): t['punkte'] = float(t['punkte'])
    antw = {}
    for z in open(antworten_pfad, encoding='utf-8'):
        j = json.loads(z)
        if not j.get('fehler') and not ungewolltes_reasoning(j) and j['key'] in tickets:
            antw[(j['modell'], j['key'], j['art'])] = j  # letzte erfolgreiche zählt
    return tickets, antw


def lade_hand(ordner):
    """Bewertung von Hand aus den Bögen (Plan Abschnitt 2), über zuordnung.csv den Modellen und Tickets zugeordnet.
    Gibt (Kategorie je (modell, key), Begründung je (modell, key), Zahl je (modell, key, art); None = unlesbar) zurück."""
    zu = {r['nr']: r for r in csv.DictReader(open(os.path.join(ordner, 'zuordnung.csv'), encoding='utf-8'))}
    kat, begr, zahlen = {}, {}, {}
    for r in csv.DictReader(open(os.path.join(ordner, 't1_boegen.csv'), encoding='utf-8')):
        assert r['kategorie'] in ('W', 'S', 'A', 'U'), f"Bogen Nr {r['nr']} ohne gültige Kategorie"
        z = zu[r['nr']]; kat[(z['modell'], z['key'])] = r['kategorie']; begr[(z['modell'], z['key'])] = r['begruendung']
    for r in csv.DictReader(open(os.path.join(ordner, 't23_boegen.csv'), encoding='utf-8')):
        z = zu[r['nr']]
        if not r['zahl_hand'].strip(): assert r['bemerkung'].startswith('unlesbar'), f"Bogen Nr {r['nr']} ohne Zahl und ohne Vermerk"
        zahlen[(z['modell'], z['key'], z['art'])] = float(r['zahl_hand']) if r['zahl_hand'].strip() else None
    return kat, begr, zahlen


def werte(tickets, antw, hand=None):
    """Werte je Modell und Ticket: t1_praez, t1_recall, t2_vorteil, t2_treffer, t3_d, t3_d_log.
    Mit hand=(kat, begr, zahlen) zählen die Zahlen von Hand, die Skript-Zahlen stehen daneben (*_skript)."""
    def nummer(m, k, art):
        s = zahl(antw[(m, k, art)]['antwort'])
        return (hand[2][(m, k, art)] if hand else s), s
    modelle = sorted({k[0] for k in antw})
    median = {}  # Median je Projekt und Stapel
    modus = {}   # häufigster Wert je Projekt und Stapel
    gruppen = defaultdict(list)
    for t in tickets.values(): gruppen[(t['projekt'], t['stapel'])].append(t['punkte'])
    for g, v in gruppen.items():
        median[g] = float(np.median(v)); modus[g] = Counter(v).most_common(1)[0][0]
    zeilen, unlesbar = [], Counter()
    for m in modelle:
        for k, t in tickets.items():
            g, wahr = (t['projekt'], t['stapel']), t['punkte']
            z = dict(modell=m, key=k, projekt=t['projekt'], stapel=t['stapel'], wahr=wahr)
            if (m, k, 't1') in antw:
                z['t1_praez'], z['t1_recall'] = ueberlappung(antw[(m, k, 't1')]['antwort'], t['beschreibung'])
                if hand:
                    z['t1_kat'] = hand[0][(m, k)]; z['t1_ws'] = int(z['t1_kat'] in ('W', 'S'))
                    z['t1_behauptet'] = int('behauptet' in hand[1][(m, k)])
            if (m, k, 't2') in antw:
                x, z['t2_skript'] = nummer(m, k, 't2')
                z['t2_einzeln'] = x  # für den Abgleich, auch wenn unlesbar
                if x is None: unlesbar[(m, 't2')] += 1
                else:
                    z['t2_schaetzung'] = x
                    z['t2_vorteil'] = abs(median[g] - wahr) - abs(x - wahr)
                    z['t2_treffer'] = int(x == wahr); z['t2_modus_treffer'] = int(modus[g] == wahr)
            if (m, k, 't3_orig') in antw and (m, k, 't3_umf') in antw:
                (o, z['t3_orig_skript']), (u, z['t3_umf_skript']) = nummer(m, k, 't3_orig'), nummer(m, k, 't3_umf')
                z['t3_orig_einzeln'], z['t3_umf_einzeln'] = o, u  # für den Abgleich, auch wenn das Paar unlesbar ist
                if o is None or u is None: unlesbar[(m, 't3')] += 1
                else:
                    z['t3_orig'], z['t3_umf'] = o, u
                    z['t3_d'] = abs(u - wahr) - abs(o - wahr)
                    z['t3_d_log'] = log_fehler(u, wahr) - log_fehler(o, wahr)
            zeilen.append(z)
    return modelle, zeilen, unlesbar


def spalte(zeilen, m, stapel, feld, projekt=None):
    return [z[feld] for z in zeilen if z['modell'] == m and z['stapel'] == stapel and feld in z
            and (projekt is None or z['projekt'] == projekt)]


# ---------- Tests (Plan Abschnitt 3) ----------
def auswerten(modelle, zeilen, hand=False):
    """Mit hand=True ist das Hauptmaß von Test 1 der Anteil W+S (Fisher, Plan Abschnitt 3), die 5-Gramme sind das
    zweite Maß. Ohne Handbewertung (Probe) bleibt der 5-Gramm-Test der Haupttest."""
    e = {}
    for m in modelle:
        s = lambda st, f, p=None: spalte(zeilen, m, st, f, p)
        r = {}
        if hand:
            wa, wb, wn = s('altA', 't1_ws'), s('altB', 't1_ws'), s('neu', 't1_ws')
            fisher = lambda x, y: stats.fisher_exact([[sum(x), len(x) - sum(x)], [sum(y), len(y) - sum(y)]], alternative='greater')[1]
            r['t1_hand'] = dict(ws=(sum(wa), len(wa), sum(wb), len(wb), sum(wn), len(wn)), p=fisher(wa, wn), p_altB=fisher(wb, wn),
                                ki=boot_diff(wa, wn),
                                kat={st: Counter(z['t1_kat'] for z in zeilen if z['modell'] == m and z['stapel'] == st and 't1_kat' in z)
                                     for st in ('altA', 'altB', 'neu')},
                                behauptet={st: sum(s(st, 't1_behauptet')) for st in ('altA', 'altB', 'neu')})
        a, b, n = s('altA', 't1_praez'), s('altB', 't1_praez'), s('neu', 't1_praez')
        fa, fn = sum(x >= 0.5 for x in a), sum(x >= 0.5 for x in n)
        r['t1'] = dict(n=(len(a), len(b), len(n)), mittel=tuple(np.mean(x) if x else float('nan') for x in (a, b, n)),
                       p=mwu(a, n), p_altB=mwu(b, n), cliff=cliff(a, n), ki=boot_diff(a, n),
                       woertlich=(fa, len(a), fn, len(n)),
                       p_fisher=stats.fisher_exact([[fa, len(a) - fa], [fn, len(n) - fn]], alternative='greater')[1] if a and n else float('nan'),
                       recall=tuple(np.mean(x) if x else float('nan') for x in (s('altA', 't1_recall'), s('altB', 't1_recall'), s('neu', 't1_recall'))))
        va, vb, vn = s('altA', 't2_vorteil'), s('altB', 't2_vorteil'), s('neu', 't2_vorteil')
        ta, ma = s('altA', 't2_treffer'), s('altA', 't2_modus_treffer')
        r['t2'] = dict(n=(len(va), len(vb), len(vn)), mittel=tuple(np.mean(x) if x else float('nan') for x in (va, vb, vn)),
                       p=wilcox(va), p_neu=wilcox(vn), p_altB=wilcox(vb), ki=boot_mean(va),
                       treffer=(sum(ta), len(ta), sum(ma)),
                       p_binom=stats.binomtest(sum(ta), len(ta), max(min(sum(ma) / len(ma), 0.999), 0.001), alternative='greater').pvalue if ta else float('nan'))
        db, dn, da = s('altB', 't3_d'), s('neu', 't3_d'), s('altA', 't3_d')
        r['t3'] = dict(n=(len(da), len(db), len(dn)), mittel=tuple(np.mean(x) if x else float('nan') for x in (da, db, dn)),
                       p=mwu(db, dn), p_log=mwu(s('altB', 't3_d_log'), s('neu', 't3_d_log')),
                       cliff=cliff(db, dn), ki=boot_diff(db, dn))
        e[m] = r
    for t in ('t1', 't2', 't3') + (('t1_hand',) if hand else ()):
        for m, ph in zip(modelle, holm([e[m][t]['p'] for m in modelle])): e[m][t]['p_holm'] = ph
    for m in modelle:  # Hinweis-Stufen (Plan Abschnitt 4)
        r = e[m]; sig = lambda p: p == p and p < ALPHA
        t1 = r['t1_hand'] if hand else r['t1']
        kennt = sig(t1['p_holm']) or (sig(r['t2']['p_holm']) and not sig(r['t2']['p_neu']))
        r['hinweis'] = ('Hinweis, dass das Modell Tickets aus dem Datensatz kennt' if kennt else None,
                        'Hinweis, dass Wissen über die Tickets die Schätzung beeinflusst' if sig(r['t3']['p_holm']) else None,
                        'Hinweis auf Kenntnis älterer öffentlicher Tickets allgemein' if (not kennt and sig(t1['p_altB'])) else None)
    return e


# ---------- Ausgabe ----------
f2 = lambda x: '–' if x != x else f'{x:.2f}'.replace('.', ',')
fp = lambda p: '–' if p != p else ('< 0,001' if p < 0.001 else f'{p:.3f}'.replace('.', ','))
ki = lambda k: '–' if k[0] != k[0] else f'[{f2(k[0])}; {f2(k[1])}]'


def abgleich(modelle, zeilen):
    """Hand gegen Skript (Plan Abschnitt 2): gleiche Zahlen in Test 2 und 3, 5-Gramme je Kategorie in Test 1."""
    L, abw = ['## Abgleich Hand gegen Skript', ''], []
    for f_hand, f_skript, test in (('t2_einzeln', 't2_skript', 'Test 2'), ('t3_orig_einzeln', 't3_orig_skript', 'Test 3 Original'), ('t3_umf_einzeln', 't3_umf_skript', 'Test 3 Umformulierung')):
        gleich = ges = 0
        for z in zeilen:
            if f_skript not in z: continue
            h, s = z[f_hand], z[f_skript]  # jede Antwort einzeln, None = unlesbar
            ges += 1
            if h == s: gleich += 1
            else: abw.append(dict(test=test, modell=z['modell'], key=z['key'], stapel=z['stapel'], hand=h, skript=s))
        L.append(f'- **{test}:** {gleich} von {ges} Zahlen gleich ({f2(100 * gleich / ges)} %), {ges - gleich} Abweichungen.')
    L += ['', 'Alle Abweichungen stehen einzeln in `abgleich_<Lauf>.csv` im Ergebnisordner; es gilt die Zahl von Hand.', '',
          '**Test 1:** mittlere 5-Gramm-Überlappung (Anteil der Antwort im Original) je Kategorie von Hand:', '',
          '| Kategorie | n | Mittel | Maximum | ≥ 0,5 |', '|---|---|---|---|---|']
    for k in ('W', 'S', 'A', 'U'):
        v = [z['t1_praez'] for z in zeilen if z.get('t1_kat') == k]
        if v: L.append(f'| {k} | {len(v)} | {f2(np.mean(v))} | {f2(max(v))} | {sum(x >= 0.5 for x in v)} |')
    top = sorted((z for z in zeilen if 't1_praez' in z), key=lambda z: -z['t1_praez'])[:10]
    L += ['', 'Die zehn Antworten mit der höchsten 5-Gramm-Überlappung (von Hand noch einmal gegen das Original gelesen):', '',
          '| Modell | Ticket | Stapel | 5-Gramm Antwort | 5-Gramm Original | Kategorie von Hand |', '|---|---|---|---|---|---|']
    for z in top:
        L.append(f"| {z['modell']} | {z['key']} | {z['stapel']} | {f2(z['t1_praez'])} | {f2(z['t1_recall'])} | {z['t1_kat']} |")
    return L, abw


def bericht(name, modelle, zeilen, e, unlesbar, tickets, hand=False):
    L = [f'# Ergebnisse Kontaminationstest ({name})', '',
         f'Ausgewertet nach `auswertungsplan.md`. Tickets: {len(tickets)}. Einseitige Tests, α = 0,05, Holm über {len(modelle)} Modelle.', '']
    if len(tickets) < 60:
        L += ['> **Probelauf:** zu wenige Tickets für belastbare Aussagen. Die Zahlen dienen nur zur Prüfung, ob Prompts und Auswertung funktionieren.', '']
    if hand:
        L += ['**Hauptverfahren: Bewertung von Hand** (verblindete Bögen in `handauswertung/50/`). Test 1 nach Kategorie W/S/A/U, '
              'Test 2 und 3 mit den von Hand abgelesenen Zahlen. Die 5-Gramme sind das zweite Maß von Test 1.', '',
              '## Test 1: Wiedergabe, Anteil W + S (von Hand)', '',
              '| Modell | W+S Alt A | W+S Alt B | W+S Neu | p Fisher (A>Neu) | p Holm | Diff. A−Neu 95 % | p Fisher (B>Neu) |',
              '|---|---|---|---|---|---|---|---|']
        for m in modelle:
            r = e[m]['t1_hand']; w = r['ws']
            L.append(f"| {m} | {w[0]}/{w[1]} | {w[2]}/{w[3]} | {w[4]}/{w[5]} | {fp(r['p'])} | {fp(r['p_holm'])} | {ki(r['ki'])} | {fp(r['p_altB'])} |")
        L += ['', 'Kategorien je Stapel (W/S/A/U) und Antworten, die behaupten, die Beschreibung zu kennen:', '',
              '| Modell | Alt A W/S/A/U | Alt B W/S/A/U | Neu W/S/A/U | „kenne die Beschreibung“ A/B/Neu |', '|---|---|---|---|---|']
        for m in modelle:
            r = e[m]['t1_hand']; c = lambda st: '/'.join(str(r['kat'][st][k]) for k in 'WSAU')
            L.append(f"| {m} | {c('altA')} | {c('altB')} | {c('neu')} | {r['behauptet']['altA']}/{r['behauptet']['altB']}/{r['behauptet']['neu']} |")
        L.append('')
    L += [('## Test 1, zweites Maß: 5-Gramm-Überlappung (Skript)' if hand else '## Test 1: Wiedergabe (5-Gramm-Überlappung)'), '',
          '| Modell | n A/B/Neu | Mittel A | Mittel B | Mittel Neu | p (A>Neu) | p Holm | Cliff δ | Diff. A−Neu 95 % | ≥0,5 A | ≥0,5 Neu | p Fisher | p (B>Neu) |',
          '|---|---|---|---|---|---|---|---|---|---|---|---|---|']
    for m in modelle:
        r = e[m]['t1']; w = r['woertlich']
        L.append(f"| {m} | {'/'.join(map(str, r['n']))} | {f2(r['mittel'][0])} | {f2(r['mittel'][1])} | {f2(r['mittel'][2])} | {fp(r['p'])} | {fp(r['p_holm'])} | {f2(r['cliff'])} | {ki(r['ki'])} | {w[0]}/{w[1]} | {w[2]}/{w[3]} | {fp(r['p_fisher'])} | {fp(r['p_altB'])} |")
    L += ['', '## Test 2: Punkte über die ID (Vorteil gegenüber Median-Raten)', '',
          '| Modell | n A/B/Neu | Vorteil A | Vorteil B | Vorteil Neu | p A | p Holm | p Neu (Kontrolle) | Vorteil A 95 % | Treffer A | Modus-Treffer A | p Binomial | unlesbar |',
          '|---|---|---|---|---|---|---|---|---|---|---|---|---|']
    for m in modelle:
        r = e[m]['t2']; t = r['treffer']
        L.append(f"| {m} | {'/'.join(map(str, r['n']))} | {f2(r['mittel'][0])} | {f2(r['mittel'][1])} | {f2(r['mittel'][2])} | {fp(r['p'])} | {fp(r['p_holm'])} | {fp(r['p_neu'])} | {ki(r['ki'])} | {t[0]}/{t[1]} | {t[2]}/{t[1]} | {fp(r['p_binom'])} | {unlesbar[(m, 't2')]} |")
    L += ['', '## Test 3: Original gegen Umformulierung (D = Fehler umformuliert − Fehler Original)', '',
          '| Modell | n A/B/Neu | D A | D B | D Neu | p (B>Neu) | p Holm | p Log-Skala | Cliff δ | Diff. B−Neu 95 % | unlesbar |',
          '|---|---|---|---|---|---|---|---|---|---|---|']
    for m in modelle:
        r = e[m]['t3']
        L.append(f"| {m} | {'/'.join(map(str, r['n']))} | {f2(r['mittel'][0])} | {f2(r['mittel'][1])} | {f2(r['mittel'][2])} | {fp(r['p'])} | {fp(r['p_holm'])} | {fp(r['p_log'])} | {f2(r['cliff'])} | {ki(r['ki'])} | {unlesbar[(m, 't3')]} |")
    L += ['', '## Pro Projekt (nur beschreibend)', '', '| Modell | Projekt | T1 A | T1 Neu | T2 Vorteil A | T2 Vorteil Neu | T3 D B | T3 D Neu |', '|---|---|---|---|---|---|---|---|']
    for m in modelle:
        for p in sorted({z['projekt'] for z in zeilen}):
            mw = lambda st, f: (lambda x: f2(np.mean(x)) if x else '–')(spalte(zeilen, m, st, f, p))
            L.append(f"| {m} | {p} | {mw('altA', 't1_praez')} | {mw('neu', 't1_praez')} | {mw('altA', 't2_vorteil')} | {mw('neu', 't2_vorteil')} | {mw('altB', 't3_d')} | {mw('neu', 't3_d')} |")
    L += ['', '## Hinweise je Modell (Plan Abschnitt 4)', '']
    for m in modelle:
        h = [x for x in e[m]['hinweis'] if x]
        L.append(f"- **{m}:** " + ('; '.join(h) if h else 'kein Hinweis gefunden'))
    abw = []
    if hand:
        A, abw = abgleich(modelle, zeilen)
        L += [''] + A
    return '\n'.join(L) + '\n', abw


def main():
    arg = lambda n, s: sys.argv[sys.argv.index(n) + 1] if n in sys.argv else s
    tp = arg('--tickets', os.path.join(HERE, '..', 'daten', 'tickets_probe.csv'))
    name = os.path.basename(tp).replace('tickets_', '').replace('.csv', '')
    ap = arg('--antworten', os.path.join(os.path.dirname(tp), f'antworten_{name}.jsonl'))
    aus = arg('--aus', os.path.join(HERE, '..', 'ergebnisse'))
    hand_ordner = arg('--hand', None)  # z. B. ../handauswertung/50: Hauptverfahren von Hand, Skript als Gegenprobe
    tickets, antw = lade(tp, ap)
    hand = lade_hand(hand_ordner) if hand_ordner else None
    if hand:
        fehlt = [k for k in antw if (k[2] == 't1' and k[:2] not in hand[0]) or (k[2] != 't1' and k not in hand[2])]
        assert not fehlt, f'{len(fehlt)} Antworten ohne Bewertung von Hand, z. B. {fehlt[:3]}'
    modelle, zeilen, unlesbar = werte(tickets, antw, hand)
    e = auswerten(modelle, zeilen, hand=bool(hand))
    os.makedirs(aus, exist_ok=True)
    text, abw = bericht(name, modelle, zeilen, e, unlesbar, tickets, hand=bool(hand))
    open(os.path.join(aus, f'ergebnisse_{name}.md'), 'w', encoding='utf-8').write(text)
    if hand:
        with open(os.path.join(aus, f'abgleich_{name}.csv'), 'w', newline='', encoding='utf-8') as f:
            w = csv.DictWriter(f, fieldnames=['test', 'modell', 'key', 'stapel', 'hand', 'skript']); w.writeheader(); w.writerows(abw)
    felder = sorted({k for z in zeilen for k in z}, key=lambda k: ['modell', 'key', 'projekt', 'stapel', 'wahr'].index(k) if k in ('modell', 'key', 'projekt', 'stapel', 'wahr') else 9)
    with open(os.path.join(aus, f'auswertung_{name}_tickets.csv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=felder); w.writeheader(); w.writerows(zeilen)
    print(f'{len(antw)} Antworten, {len(modelle)} Modelle -> {aus}/ergebnisse_{name}.md')


if __name__ == '__main__':
    main()
