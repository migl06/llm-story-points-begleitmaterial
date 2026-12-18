# Erzeugt den Bogen für die blinde Nachbewertung der vier Wiedergaben aus Test 1, die der KI-Agent vor der
# Erstbewertung mit Modell und Ticket gesehen hatte (auswertungsplan.md, Nachtrag 8; Entscheidung Autor A 30.11.2026).
#   python3 -I blind_nachbewertung.py [--extra 16] [--seed 20261130] [--aus <ordner>]
# Die vier Fälle stehen in ergebnisse/zusammenfassung_50.md unter „Was die Verblindung einschränkt“:
# Kimi K2 MDL-73487 (Bogen 1696), MDL-68416 (2591), MDL-68868 (571), DeepSeek V3.2 DM-21731 (518), alle Alt B.
# Damit der Bewerter sie nicht erkennt, kommen --extra weitere A-Bewertungen aus Test 1 dazu, zufällig gezogen
# und gemischt. Bogen und Regeln wie bei der Zweitbewertung (zweitbewertung_stichprobe.py), nur Titel, Original
# und Antwort. Ausgabe: bogen_t1.md und schluessel.csv (erst nach der Bewertung öffnen).
# Überschreibt nichts, was schon existiert.
import csv, importlib.util, os, random, sys

csv.field_size_limit(10**9)
HERE = os.path.dirname(os.path.abspath(__file__))
VORHER_GESEHEN = ['518', '571', '1696', '2591']

spec = importlib.util.spec_from_file_location('zweit', os.path.join(HERE, 'zweitbewertung_stichprobe.py'))
zweit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(zweit)

TITEL_ALT = '# Zweitbewertung Test 1: Stichprobe von {n} Wiedergaben\n\nErzeugt mit `skripte/zweitbewertung_stichprobe.py`'
TITEL_NEU = '# Nachbewertung Test 1: {n} Wiedergaben\n\nErzeugt mit `skripte/blind_nachbewertung.py`'
assert TITEL_ALT in zweit.KOPF
KOPF = zweit.KOPF.replace(TITEL_ALT, TITEL_NEU).replace('die Zweitbewertung soll unabhängig davon sein',
                                                        'die Nachbewertung soll unabhängig davon sein')


def main():
    arg = lambda n, s: sys.argv[sys.argv.index(n) + 1] if n in sys.argv else s
    n_extra, seed = int(arg('--extra', 16)), int(arg('--seed', 20261130))
    aus = arg('--aus', os.path.join(HERE, '..', 'handauswertung', 'blind_nachbewertung'))
    bogen_pfad, schluessel_pfad = os.path.join(aus, 'bogen_t1.md'), os.path.join(aus, 'schluessel.csv')
    if os.path.exists(bogen_pfad) or os.path.exists(schluessel_pfad):
        print(f'{aus} enthält schon einen Bogen, nichts überschrieben.'); return
    boegen = {b['nr']: b for b in csv.DictReader(open(os.path.join(HERE, '..', 'handauswertung', '50', 't1_boegen.csv'), encoding='utf-8'))}
    zuordnung = {r['nr']: r for r in csv.DictReader(open(os.path.join(HERE, '..', 'handauswertung', '50', 'zuordnung.csv'), encoding='utf-8'))}
    knapp = set(zweit.knappe_faelle(os.path.join(HERE, '..', 'ergebnisse', 'zusammenfassung_50.md')))
    for nr in VORHER_GESEHEN:
        z = zuordnung[nr]
        if z['art'] != 't1' or z['stapel'] != 'altB':
            print(f'Bogen {nr}: erwartet Test 1, Alt B, gefunden {z["art"]}, {z["stapel"]}. Abbruch.'); return
    zufall = random.Random(seed)
    andere = sorted((b for n, b in boegen.items() if b['kategorie'] == 'A' and n not in VORHER_GESEHEN), key=lambda b: int(b['nr']))
    auswahl = [boegen[n] for n in VORHER_GESEHEN] + zufall.sample(andere, n_extra)
    zufall.shuffle(auswahl)

    teile = [KOPF.format(n=len(auswahl), seed=seed, breite=zweit.BREITE)]
    for i, b in enumerate(auswahl, 1):
        teile += [f'\n---\n\n## Fall {i}\n',
                  f'**Titel:** {b["titel"].strip()}\n',
                  '**Original**\n', f'~~~~text\n{zweit.umbrechen(b["original"])}\n~~~~\n',
                  '**Antwort des Modells**\n', f'~~~~text\n{zweit.umbrechen(b["antwort"])}\n~~~~\n',
                  '**Kategorie:** [ ] W  [ ] S  [ ] A  [ ] U\n',
                  '**Begründung:** \n',
                  '**Sicher?** ']
    os.makedirs(aus, exist_ok=True)
    open(bogen_pfad, 'w', encoding='utf-8').write('\n'.join(teile) + '\n')

    with open(schluessel_pfad, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['fall', 'bogen_nr', 'modell', 'key', 'stapel', 'vorher_gesehen', 'knapp', 'kategorie_erstbewertung', 'begruendung_erstbewertung'])
        for i, b in enumerate(auswahl, 1):
            z = zuordnung[b['nr']]
            w.writerow([i, b['nr'], z['modell'], z['key'], z['stapel'], 'ja' if b['nr'] in VORHER_GESEHEN else 'nein',
                        'ja' if b['nr'] in knapp else 'nein', b['kategorie'], b['begruendung']])
    print(f'{bogen_pfad}: {len(auswahl)} Fälle (4 vorher gesehen, {n_extra} weitere A), Schlüssel in {schluessel_pfad}')


if __name__ == '__main__':
    main()
