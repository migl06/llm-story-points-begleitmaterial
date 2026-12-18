# Hängt der Vorsprung der LLMs vor der Median-Baseline davon ab, wie weit die Story Points
# eines Projekts streuen? (Ausbauplan, Maßnahme M2, 26.11.2026)
# Aufruf im geklonten Repo github.com/hil-se/LLM_Story_Point (Commit 37e73fa), lokal unter
# kontaminationstest/daten/shetty-repo/:
#   python3 -I ../../../privat/skripte/shetty_streuung.py
# Nutzt die Werte je Projekt aus shetty_nachrechnung_signifikanz.py (gleiche Testtickets,
# gleiche Median-Baseline). Vorsprung = MAE Median-Baseline - MAE LLM (positiv: LLM genauer).
# Bis 26.11. stand hier MAE LLM - MAE Median-Baseline, die rho hatten deshalb das umgekehrte
# Vorzeichen (z. B. -0,84 statt +0,84). Umgedreht am 27.11., damit „Vorsprung“ im Text stimmt.
# Streuung = Standardabweichung der Story Points im Trainingsteil des Projekts.
# Rangkorrelation nach Spearman über die Projekte.
import contextlib, io, os, runpy, statistics as st
from scipy.stats import spearmanr

hier = os.path.dirname(os.path.abspath(__file__))
with contextlib.redirect_stdout(io.StringIO()):
    g = runpy.run_path(os.path.join(hier, 'shetty_nachrechnung_signifikanz.py'))
rows, sp, split = g['rows'], g['sp'], g['split']

train = {}
for (p, k), v in sp.items():
    if split[(p, k)] == 'train':
        train.setdefault(p, []).append(v)
info = {p: (st.median(v), st.pstdev(v), len(set(v))) for p, v in train.items()}

print('Spearman über die Projekte (Vorsprung gegen MAE der Median-Baseline bzw. Streuung):')
for key in sorted(rows, key=lambda k: (k[1], k[0])):
    rs = rows[key]
    d = [r['mae_med'] - r['mae'] for r in rs]
    rho1, p1 = spearmanr([r['mae_med'] for r in rs], d)
    rho2, p2 = spearmanr([info[r['proj']][1] for r in rs], d)
    print(f"  {key[1]:9}{key[0]:6} n={len(rs):2d}  gegen MAE Median: rho={rho1:+.2f} p={p1:.4f}"
          f"  gegen Streuung: rho={rho2:+.2f} p={p2:.4f}")

print('\nDeepSeek V3.2 ohne Beispiele je Projekt, sortiert nach MAE der Median-Baseline:')
for r in sorted(rows[('ohne', 'deepseek')], key=lambda r: r['mae_med']):
    m, s, n = info[r['proj']]
    print(f"  {r['proj']:22} Median {m:4g}  Std {s:5.2f}  Werte {n:2d} | MAE Median {r['mae_med']:5.2f}"
          f"  LLM {r['mae']:5.2f}  Vorsprung {r['mae_med'] - r['mae']:+5.2f}{'  *' if r['padj'] < 0.05 else ''}")
