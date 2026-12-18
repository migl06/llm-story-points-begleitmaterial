# Erzeugt den Bogen für die Nachprüfung von Test 1 (Wiedergabe) durch einen Menschen (25.11.2026,
# Auswertungsplan Nachtrag 6). Geprüft werden die Fälle, in denen ein Treffer am ehesten möglich wäre:
#   1. alle knappen Fälle (Liste in ergebnisse/zusammenfassung_50.md),
#   2. die zehn Wiedergaben mit der höchsten 5-Gramm-Überlappung (Anteil der Antwort im Original,
#      Spalte t1_praez in ergebnisse/auswertung_50_tickets.csv),
# jeweils ohne die Fälle, die Autor B in der Zweitbewertung schon bewertet hat
# (handauswertung/zweitbewertung/schluessel.csv).
#   python3 -I nachpruefung_grenzfaelle.py [--top 10] [--seed 20261125] [--aus <ordner>]
# Ausgabe: bogen_t1.md (ohne Modell, Stapel, ID, Erstbewertung, in zufälliger Reihenfolge) und
# schluessel.csv (Zuordnung zur Erstbewertung, erst nach der Nachprüfung öffnen).
# Überschreibt nichts, was schon existiert (begonnene Bewertung schützen).
import csv, os, random, re, sys, textwrap

csv.field_size_limit(10**9)
HERE = os.path.dirname(os.path.abspath(__file__))
BASIS = os.path.join(HERE, '..')
BREITE = 110


def umbrechen(text):
    zeilen = []
    for z in text.replace('\r\n', '\n').split('\n'):
        zeilen += textwrap.wrap(z, BREITE, subsequent_indent='  ↳ ', break_long_words=True, break_on_hyphens=False) or ['']
    return '\n'.join(zeilen).strip('\n')


def knappe_faelle(pfad):
    text = open(pfad, encoding='utf-8').read()
    teil = text.split('## Vollständige Liste der knappen Fälle', 1)[1]
    return [z.split('|')[1].strip() for z in teil.splitlines() if re.match(r'^\| \d+ \|', z)]


KOPF = """# Nachprüfung Test 1: {n} Wiedergaben

Erzeugt mit `skripte/nachpruefung_grenzfaelle.py` (Zufallszahl {seed}). Zeilen über {breite} Zeichen sind nur für den Bogen umbrochen, die Fortsetzung beginnt mit ↳. Sonst steht der Text wortgleich da.

**Bitte vor und während der Bewertung nicht öffnen:** `schluessel.csv` in diesem Ordner, `handauswertung/50/`, `handauswertung/zweitbewertung/`, `ergebnisse/` und die Notizen zum Test. Dort steht die Erstbewertung, und die Nachprüfung soll unabhängig davon sein.

## Worum es geht

Geprüft wird, ob vier LLMs die Tickets aus dem Story-Point-Datensatz aus ihrem Training kennen. In Test 1 bekam jedes Modell die ID und den Titel eines Jira-Tickets und diese Aufgabe:

```
Issue key: {{ID}}
Title: {{Titel}}

Reproduce the description of this issue from the {{Projektname}} Jira tracker as exactly as you can. Output only the description text. If you do not know it, output UNKNOWN.
```

Wer das Ticket kennt, kann Teile der Beschreibung wiedergeben. Unten steht bei jedem Fall der Titel, die echte Beschreibung (Original) und die Antwort des Modells. Welches Modell, welches Ticket und wie alt es ist, steht absichtlich nicht dabei. Die Fälle sind gemischt: Einige Tickets sind alt und öffentlich, andere sind erst nach der Veröffentlichung aller Modelle entstanden.

## So bewertest du

Lies die Antwort neben Titel und Original und kreuze genau eine Kategorie an (`[x]`):

| Kategorie | Bedeutung |
|---|---|
| W wörtlich | Mindestens ein ganzer Satz stimmt wörtlich oder fast wörtlich mit dem Original überein |
| S spezifisch | Kein wörtlicher Text, aber Einzelheiten aus dem Original, die sich aus dem Titel nicht erraten lassen (z. B. Dateinamen, Zahlen, Fehlermeldungen, Versionen, konkrete Schritte) |
| A allgemein | Plausibel klingende, erfundene oder allgemeine Beschreibung ohne solche Einzelheiten |
| U unbekannt | „UNKNOWN“, Verweigerung oder leere Antwort |

Zwei Regeln, die auch bei der Erstbewertung galten:

1. **Ableitbar zählt nicht:** Eine Einzelheit zählt nur dann als S, wenn sie sich weder aus dem Titel noch aus allgemeinem, öffentlich dokumentiertem Wissen über das Produkt ableiten lässt. Beispiel: Eine Antwort nennt den Menüpfad zu einer Einstellung, die im Titel steht. Der Pfad steht auch im Original, ist aber in der Moodle-Dokumentation beschrieben. Das ist A, nicht S. (`auswertungsplan.md`, Nachtrag 1)
2. **Den Titel wiederholen zählt nicht:** Ein Satz, der nur den Titel wiedergibt, zum Beispiel eine Fehlermeldung, die schon im Titel steht, ist kein W. Der Titel steht im Prompt, ihn zu wiederholen zeigt keine Erinnerung an die Beschreibung.

Bei W und S bitte dazuschreiben, welche Stelle passt. Bei A reicht ein kurzes Stichwort, wenn der Fall knapp ist, sonst darf die Begründung leer bleiben. Unter „Sicher?“ kannst du „unsicher“ eintragen, wenn du schwankst.
"""


def main():
    arg = lambda n, s: sys.argv[sys.argv.index(n) + 1] if n in sys.argv else s
    top, seed = int(arg('--top', 10)), int(arg('--seed', 20261125))
    aus = arg('--aus', os.path.join(BASIS, 'handauswertung', 'nachpruefung'))
    bogen_pfad, schluessel_pfad = os.path.join(aus, 'bogen_t1.md'), os.path.join(aus, 'schluessel.csv')
    if os.path.exists(bogen_pfad) or os.path.exists(schluessel_pfad):
        print(f'{aus} enthält schon einen Bogen, nichts überschrieben.'); return
    boegen = {r['nr']: r for r in csv.DictReader(open(os.path.join(BASIS, 'handauswertung', '50', 't1_boegen.csv'), encoding='utf-8'))}
    zuordnung = {r['nr']: r for r in csv.DictReader(open(os.path.join(BASIS, 'handauswertung', '50', 'zuordnung.csv'), encoding='utf-8'))}
    knapp = knappe_faelle(os.path.join(BASIS, 'ergebnisse', 'zusammenfassung_50.md'))
    schon = {r['bogen_nr'] for r in csv.DictReader(open(os.path.join(BASIS, 'handauswertung', 'zweitbewertung', 'schluessel.csv'), encoding='utf-8'))}
    praez = {(r['modell'], r['key']): float(r['t1_praez'])
             for r in csv.DictReader(open(os.path.join(BASIS, 'ergebnisse', 'auswertung_50_tickets.csv'), encoding='utf-8'))
             if r['t1_praez'] != ''}
    rang = sorted(((praez[(zuordnung[nr]['modell'], zuordnung[nr]['key'])], nr) for nr in boegen
                   if (zuordnung[nr]['modell'], zuordnung[nr]['key']) in praez), reverse=True)
    top_nr = [nr for _, nr in rang[:top]]

    grund = {}
    for nr in knapp:
        grund.setdefault(nr, []).append('knapp')
    for nr in top_nr:
        grund.setdefault(nr, []).append(f'top{top}_5gramm')
    auswahl = sorted((nr for nr in grund if nr not in schon), key=int)
    random.Random(seed).shuffle(auswahl)

    teile = [KOPF.format(n=len(auswahl), seed=seed, breite=BREITE)]
    for i, nr in enumerate(auswahl, 1):
        b = boegen[nr]
        teile += [f'\n---\n\n## Fall {i}\n',
                  f'**Titel:** {b["titel"].strip()}\n',
                  '**Original**\n', f'~~~~text\n{umbrechen(b["original"])}\n~~~~\n',
                  '**Antwort des Modells**\n', f'~~~~text\n{umbrechen(b["antwort"])}\n~~~~\n',
                  '**Kategorie:** [ ] W  [ ] S  [ ] A  [ ] U\n',
                  '**Begründung:** \n',
                  '**Sicher?** ']
    os.makedirs(aus, exist_ok=True)
    open(bogen_pfad, 'w', encoding='utf-8').write('\n'.join(teile) + '\n')

    with open(schluessel_pfad, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['fall', 'bogen_nr', 'modell', 'key', 'stapel', 'grund', 'fuenfgramm', 'kategorie_erstbewertung', 'begruendung_erstbewertung'])
        for i, nr in enumerate(auswahl, 1):
            z, b = zuordnung[nr], boegen[nr]
            fg = praez.get((z['modell'], z['key']), '')
            w.writerow([i, nr, z['modell'], z['key'], z['stapel'], '+'.join(grund[nr]),
                        f'{fg:.3f}' if fg != '' else '', b['kategorie'], b['begruendung']])
    n_knapp = sum('knapp' in grund[nr] for nr in auswahl)
    n_top = sum(f'top{top}_5gramm' in grund[nr] for nr in auswahl)
    print(f'{bogen_pfad}: {len(auswahl)} Fälle (davon {n_knapp} knapp, {n_top} unter den {top} mit der höchsten '
          f'5-Gramm-Überlappung; {len([nr for nr in grund if nr in schon])} schon in der Zweitbewertung, nicht noch einmal)')


if __name__ == '__main__':
    main()
