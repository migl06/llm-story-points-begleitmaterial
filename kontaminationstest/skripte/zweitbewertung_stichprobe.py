# Erzeugt die Stichprobe für die Zweitbewertung von Test 1 (Wiedergabe) durch einen zweiten Bewerter.
# Grundlage: Bögen der Erstbewertung in handauswertung/50/t1_boegen.csv (bewertet vom KI-Agenten, Claude Opus 5.5)
# und die Liste der knappen Fälle in ergebnisse/zusammenfassung_50.md.
#   python3 -I zweitbewertung_stichprobe.py [--knapp 20] [--rest 20] [--seed 20261123] [--aus <ordner>]
# Gezogen wird nur aus den A-Bewertungen, weil nur dort ein Urteil nötig ist: 745 der 747 U sind
# „UNKNOWN“, die übrigen zwei sind Verweigerungen; W und S gibt es in der Erstbewertung nicht.
# Zwei Schichten: --knapp Fälle aus den 48 knappen Fällen, --rest Fälle aus den übrigen 405 A.
# Ausgabe: bogen_t1.md (ohne Modell, Stapel, ID, Erstbewertung, in zufälliger Reihenfolge) und
# schluessel.csv (Zuordnung zur Erstbewertung, erst nach der Zweitbewertung öffnen).
# Überschreibt nichts, was schon existiert (begonnene Bewertung schützen).
import csv, os, random, re, sys, textwrap

csv.field_size_limit(10**9)
HERE = os.path.dirname(os.path.abspath(__file__))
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


KOPF = """# Zweitbewertung Test 1: Stichprobe von {n} Wiedergaben

Erzeugt mit `skripte/zweitbewertung_stichprobe.py` (Zufallszahl {seed}). Zeilen über {breite} Zeichen sind nur für den Bogen umbrochen, die Fortsetzung beginnt mit ↳. Sonst steht der Text wortgleich da.

**Bitte vor und während der Bewertung nicht öffnen:** `schluessel.csv` in diesem Ordner, `handauswertung/50/`, `ergebnisse/` und die Notizen zum Test. Dort steht die Erstbewertung, und die Zweitbewertung soll unabhängig davon sein.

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
    n_knapp, n_rest, seed = int(arg('--knapp', 20)), int(arg('--rest', 20)), int(arg('--seed', 20261123))
    aus = arg('--aus', os.path.join(HERE, '..', 'handauswertung', 'zweitbewertung'))
    bogen_pfad, schluessel_pfad = os.path.join(aus, 'bogen_t1.md'), os.path.join(aus, 'schluessel.csv')
    if os.path.exists(bogen_pfad) or os.path.exists(schluessel_pfad):
        print(f'{aus} enthält schon einen Bogen, nichts überschrieben.'); return
    boegen = list(csv.DictReader(open(os.path.join(HERE, '..', 'handauswertung', '50', 't1_boegen.csv'), encoding='utf-8')))
    zuordnung = {r['nr']: r for r in csv.DictReader(open(os.path.join(HERE, '..', 'handauswertung', '50', 'zuordnung.csv'), encoding='utf-8'))}
    knapp = set(knappe_faelle(os.path.join(HERE, '..', 'ergebnisse', 'zusammenfassung_50.md')))
    a = [b for b in boegen if b['kategorie'] == 'A']
    a_knapp = sorted((b for b in a if b['nr'] in knapp), key=lambda b: int(b['nr']))
    a_rest = sorted((b for b in a if b['nr'] not in knapp), key=lambda b: int(b['nr']))
    if len(a_knapp) != len(knapp):
        print(f'Knappe Fälle: {len(knapp)} in der Liste, aber {len(a_knapp)} als A im Bogen. Abbruch.'); return
    zufall = random.Random(seed)
    auswahl = zufall.sample(a_knapp, n_knapp) + zufall.sample(a_rest, n_rest)
    zufall.shuffle(auswahl)

    teile = [KOPF.format(n=len(auswahl), seed=seed, breite=BREITE)]
    for i, b in enumerate(auswahl, 1):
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
        w.writerow(['fall', 'bogen_nr', 'modell', 'key', 'stapel', 'schicht', 'kategorie_erstbewertung', 'begruendung_erstbewertung'])
        for i, b in enumerate(auswahl, 1):
            z = zuordnung[b['nr']]
            w.writerow([i, b['nr'], z['modell'], z['key'], z['stapel'], 'knapp' if b['nr'] in knapp else 'rest',
                        b['kategorie'], b['begruendung']])
    print(f'{bogen_pfad}: {len(auswahl)} Fälle ({n_knapp} knapp, {n_rest} übrige A), Schlüssel in {schluessel_pfad}')


if __name__ == '__main__':
    main()
