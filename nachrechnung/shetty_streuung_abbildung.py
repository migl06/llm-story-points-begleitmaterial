# Koordinaten für Abbildung 1 in 3.1d (E73, 27.11.2026): je Projekt und LLM ohne Beispiele
# die Streuung der Story Points im Trainingsteil (Standardabweichung) und der Vorsprung des LLM
# vor der Median-Baseline (MAE Median-Baseline - MAE LLM, positiv: LLM genauer).
# Gleiche Rechnung wie shetty_streuung.py. Ausgabe als pgfplots-Koordinaten.
# Aufruf im geklonten Repo github.com/hil-se/LLM_Story_Point (Commit 37e73fa), lokal unter
# kontaminationstest/daten/shetty-repo/:
#   python3 -I ../../../privat/skripte/shetty_streuung_abbildung.py
import contextlib, io, os, runpy, statistics as st

hier = os.path.dirname(os.path.abspath(__file__))
with contextlib.redirect_stdout(io.StringIO()):
    g = runpy.run_path(os.path.join(hier, 'shetty_nachrechnung_signifikanz.py'))
rows, sp, split = g['rows'], g['sp'], g['split']

train = {}
for (p, k), v in sp.items():
    if split[(p, k)] == 'train':
        train.setdefault(p, []).append(v)
std = {p: st.pstdev(v) for p, v in train.items()}

for m in ('deepseek', 'kimi', 'gemini', 'openai'):
    rs = sorted(rows[('ohne', m)], key=lambda r: std[r['proj']])
    print(f'% {m} ohne Beispiele, {len(rs)} Projekte')
    print('coordinates {' + ' '.join(f"({std[r['proj']]:.2f},{r['mae_med'] - r['mae']:.2f})"
                                     for r in rs) + '};')
