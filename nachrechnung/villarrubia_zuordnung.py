# Nachrechnung zu Villarrubia et al. (2026): Hängt das Ergebnis in Stunden an der Zuordnung T-Shirt-Größe -> Stunden?
# Daten: Zenodo, https://doi.org/10.5281/zenodo.20260923 (CC BY 4.0), Datei
# dataset-large_language_models_for_agile_effort_estimation.xls. Nicht im Repo, Pfad als Argument.
# Aufruf (braucht xlrd):  python3 -I villarrubia_zuordnung.py <pfad zur .xls>
#
# Vorgehen: Jede Schätzung wird über die Zuordnung in Stunden umgerechnet und mit dem tatsächlichen Aufwand jedes
# Umsetzers derselben Erfahrungsstufe für dieselbe User Story verglichen (Tabellenblatt „post-mortem effort in hours“).
# Mit der Zuordnung der Autoren (XS 1, S 2, M 3, L 5, XL 8; Tab. 7, S. 16) ergibt das genau ihre Werte der LLMs
# (4,13 bis 5,57, S. 18, Reihenfolge der drei besten wie im Paper). Den Wert der Entwickler (4,38) trifft weder diese
# noch eine andere naheliegende Paarung (alle Umsetzer, Mittel je Stufe, Mittel über alle, je Optimismus).
import sys, statistics as st
import xlrd

b = xlrd.open_workbook(sys.argv[1])
dev = b.sheet_by_name("developers' estimates")
llm = b.sheet_by_name("llms' estimates")
pm = b.sheet_by_name('post-mortem effort in hours')
hdr = [c.value for c in pm.row(0)]
IST = {int(pm.row(i)[0].value): {hdr[j]: pm.row(i)[j].value for j in range(1, pm.ncols) if pm.row(i)[j].value != ''}
       for i in range(1, pm.nrows)}
zeilen = lambda sh: [[c.value for c in sh.row(i)] for i in range(1, sh.nrows)]
R_dev, R_llm = zeilen(dev), zeilen(llm)
llm_namen = [c.value for c in llm.row(0)]

ZUORDNUNGEN = {
    'XS1 S2 M3 L5 XL8 (Paper)': dict(XS=1, S=2, M=3, L=5, XL=8),
    'XS1 S2 M3 L4 XL5': dict(XS=1, S=2, M=3, L=4, XL=5),
    'XS1 S2 M4 L8 XL16': dict(XS=1, S=2, M=4, L=8, XL=16),
    'XS1 S3 M5 L8 XL13': dict(XS=1, S=3, M=5, L=8, XL=13),
    'XS2 S4 M6 L10 XL16': dict(XS=2, S=4, M=6, L=10, XL=16),
}


def mae(rows, spalte, z):
    fehler = []
    for r in rows:
        groesse = str(r[spalte]).strip()
        if groesse in z:
            fehler += [abs(z[groesse] - a) for k, a in IST[int(r[0])].items() if k.startswith(r[2])]
    return st.mean(fehler)


ist = [a for v in IST.values() for a in v.values()]
print(f'Tatsächlicher Aufwand je User Story und Umsetzer: Median {st.median(ist)} h, Mittel {st.mean(ist):.2f} h, '
      f'{min(ist)} bis {max(ist)} h')
for name, z in ZUORDNUNGEN.items():
    res = {'Entwickler': mae(R_dev, 4, z)}
    res.update({llm_namen[j]: mae(R_llm, j, z) for j in range(4, len(llm_namen))})
    reihe = sorted(res, key=res.get)
    print(f'\n{name}: Entwickler auf Rang {reihe.index("Entwickler") + 1} von {len(reihe)}')
    for k in reihe:
        print(f'   {k:28}{res[k]:6.2f}')
