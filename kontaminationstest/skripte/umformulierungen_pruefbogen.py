# Erzeugt einen Prüfbogen für die Umformulierungen (Test 3): Original und Umformulierung untereinander,
# darunter Kästchen zum Ankreuzen. Regeln: versuchsaufbau.md Abschnitt 5.
#   python3 -I umformulierungen_pruefbogen.py [--tickets ../daten/tickets_probe.csv]
#       [--umf ../daten/umformulierungen_probe.json] [--aus <md>] [--zuerst KEY1,KEY2,...]
# --zuerst: diese Tickets stehen vorne (z. B. lange oder überarbeitete), der Rest folgt in Dateireihenfolge.
# Überschreibt keinen Bogen, der schon existiert (begonnene Prüfung schützen).
import csv, json, os, sys, textwrap

csv.field_size_limit(10**9)
HERE = os.path.dirname(os.path.abspath(__file__))
BREITE = 110


def umbrechen(text):
    zeilen = []
    for z in text.replace('\r\n', '\n').split('\n'):
        zeilen += textwrap.wrap(z, BREITE, subsequent_indent='  ↳ ', break_long_words=True, break_on_hyphens=False) or ['']
    return '\n'.join(zeilen).strip('\n')


def block(titel, text):
    return f'~~~~text\nTITEL: {umbrechen(titel)}\n\n{umbrechen(text)}\n~~~~'


def main():
    arg = lambda n, s: sys.argv[sys.argv.index(n) + 1] if n in sys.argv else s
    tp = arg('--tickets', os.path.join(HERE, '..', 'daten', 'tickets_probe.csv'))
    up = arg('--umf', os.path.join(HERE, '..', 'daten', 'umformulierungen_probe.json'))
    name = os.path.basename(up).replace('.json', '')
    aus = arg('--aus', os.path.join(HERE, '..', 'handauswertung', f'pruefung_{name}.md'))
    zuerst = [k for k in arg('--zuerst', '').split(',') if k]
    if os.path.exists(aus):
        print(f'{aus} existiert schon, nichts überschrieben.'); return
    tickets = {t['key']: t for t in csv.DictReader(open(tp, encoding='utf-8'))}
    umf = {k: v for k, v in json.load(open(up, encoding='utf-8')).items() if not k.startswith('_')}
    fehlt = [k for k in umf if k not in tickets]
    if fehlt:
        print('Ohne Original:', ', '.join(fehlt)); return
    reihe = [k for k in zuerst if k in umf] + [k for k in umf if k not in zuerst]
    teile = [f'# Prüfbogen Umformulierungen ({name})\n',
             f'{len(reihe)} Umformulierungen. Erzeugt mit `skripte/umformulierungen_pruefbogen.py` aus '
             f'`daten/{os.path.basename(tp)}` und `daten/{os.path.basename(up)}`. '
             f'Zeilen über {BREITE} Zeichen sind nur für den Bogen umbrochen, die Fortsetzung beginnt mit ↳. Sonst steht der Text wortgleich da.\n',
             '**Pro Ticket drei Fragen:** Ist der Inhalt gleich geblieben? Fehlt etwas Wichtiges? '
             'Ist etwas dazugekommen? Ein Kästchen ankreuzen (`[x]`), bei „fehlt“ oder „dazugekommen“ dahinter '
             'schreiben, was genau.\n',
             '**Regeln für die Umformulierung** (`versuchsaufbau.md` Abschnitt 5): Wortlaut und Satzbau ändern. '
             'Alle Fakten behalten, auch Projekt-, Paket-, Klassen- und Einstellungsnamen, Versionen und Zahlen. '
             'Nichts hinzufügen, auch keine ausgeschriebenen Abkürzungen oder Deutungen. Ticket-IDs, Personennamen '
             'und URLs entfernen. Logs und Stacktraces als Fließtext zusammenfassen: Fehlermeldung, Komponenten und '
             'wichtige Werte bleiben, Zeitstempel, Zeilennummern, Pfade, IPs und PIDs fallen weg. '
             'Dass diese Dinge fehlen, ist also kein Fehler.\n']
    if zuerst:
        teile.append(f'Die ersten {len([k for k in zuerst if k in umf])} lohnen sich am meisten '
                     '(siehe Hinweis am Ticket).\n')
    hinweise = dict(h.split('=', 1) for h in arg('--hinweise', '').split(';') if '=' in h)
    for nr, k in enumerate(reihe, 1):
        t, u = tickets[k], umf[k]
        h = f' ({hinweise[k]})' if k in hinweise else ''
        teile += [f'\n---\n\n## {nr}. {k}{h}\n', '**Original**\n', block(t['titel'], t['beschreibung']),
                  '\n**Umformulierung**\n', block(u['title'], u['description']),
                  '\n- [ ] Inhalt gleich geblieben\n- [ ] Es fehlt etwas Wichtiges: \n'
                  '- [ ] Es ist etwas dazugekommen: \n- Bemerkung: ']
    os.makedirs(os.path.dirname(aus), exist_ok=True)
    open(aus, 'w', encoding='utf-8').write('\n'.join(teile) + '\n')
    print(f'{aus}: {len(reihe)} Tickets')


if __name__ == '__main__':
    main()
