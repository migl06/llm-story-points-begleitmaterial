# Nachrechnung zu Shetty et al. (E50, E51): MAE der LLMs ohne Beispiele (Zero-Shot) und mit
# Beispielen im Prompt (Few-Shot, Auswahl "Scale" und "Count") gegen die Median-Baseline,
# je Projekt mit Signifikanztest.
# Aufruf im geklonten Repo github.com/hil-se/LLM_Story_Point (Stand 01.10.2026, Commit 37e73fa),
# lokal unter kontaminationstest/daten/shetty-repo/:
#   python3 -I shetty_nachrechnung_signifikanz.py
#
# Vorgehen (wie shetty_nachrechnung_mae.py, dazu der Test):
# - Nur Testtickets (split_mark = test aus data/test/*.csv). Die fünf Beispiel-Tickets je Projekt
#   (data/few_shot_samples/) sind Trainingstickets und kommen in data/test/ nicht vor.
# - Median-Baseline: Median der Story Points der Trainingstickets des Projekts.
# - Je Projekt: absoluter Fehler von LLM und Median-Baseline auf denselben Tickets (nur Tickets
#   mit gültiger Vorhersage). Wilcoxon-Vorzeichen-Rang-Test für gepaarte Werte, zweiseitig,
#   Holm-Korrektur über die Projekte je LLM und Bedingung, Schwelle 0,05.
# - Cliff's delta = P(Fehler LLM > Fehler Median) - P(Fehler LLM < Fehler Median),
#   negativ heißt: das LLM liegt näher an den Story Points des Teams.
# - Kimi K2 hat für Few-Shot nur zusammengefasste Werte (evaluate_*.csv), keine Vorhersagen je
#   Ticket, und fällt dort heraus.
import csv, glob, os, statistics as st
from collections import defaultdict
import numpy as np
from scipy.stats import wilcoxon

csv.field_size_limit(10**9)
ALPHA = 0.05

split, sp = {}, {}
for f in glob.glob('data/test/*.csv'):
    p = os.path.basename(f)[:-4]
    for r in csv.DictReader(open(f, encoding='utf-8-sig', errors='ignore')):
        try:
            v = float(r['storypoint'])
        except (TypeError, ValueError):
            continue
        split[(p, r['issuekey'])] = r['split_mark']
        sp[(p, r['issuekey'])] = v

# (Bedingung, LLM) -> (Dateimuster, Spalte, Endung im Dateinamen)
QUELLEN = {
    ('ohne', 'deepseek'): ('results/RQ1_ZeroShot_Direct/deepseek/*_ZeroShot.csv', 'deepseek_sp', '_deepseek'),
    ('ohne', 'kimi'): ('results/RQ1_ZeroShot_Direct/kimi/*_ZeroShot*.csv', 'predicted_storypoint', '_kimi'),
    ('ohne', 'gemini'): ('results/RQ1_ZeroShot_Direct/gemini/*_ZeroShot.csv', 'zero_shot_predicted_gemini', '_gemini'),
    ('ohne', 'openai'): ('results/RQ1_ZeroShot_Direct/openai/*_ZeroShot.csv', 'zero_shot_predicted_openai', '_openai'),
}
for sel in ('Scale', 'Count'):
    QUELLEN[(sel, 'deepseek')] = (f'results/RQ2_FewShot_Direct/deepseek/{sel}/*.csv', 'deepseek_fewshot_sp', '_deepseek')
    QUELLEN[(sel, 'gemini')] = (f'results/RQ2_FewShot_Direct/gemini/{sel}/*.csv', 'few_shot_predicted_gemini', '_gemini')
    QUELLEN[(sel, 'openai')] = (f'results/RQ2_FewShot_Direct/openai/{sel}/*.csv', 'few_shot_predicted_openai', '_openai')


def cliffs_delta(x, y):
    x, y = np.asarray(x), np.asarray(y)
    gt = (x[:, None] > y[None, :]).sum()
    lt = (x[:, None] < y[None, :]).sum()
    return (gt - lt) / (len(x) * len(y))


def holm(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    adj, running = [0.0] * len(ps), 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (len(ps) - rank) * ps[i]))
        adj[i] = running
    return adj


rows = defaultdict(list)
fehlend = defaultdict(int)
for (bed, m), (muster, spalte, endung) in QUELLEN.items():
    for f in sorted(glob.glob(muster)):
        name = os.path.basename(f)
        if name.startswith('evaluate'):
            continue
        proj = name.split(endung)[0]
        R = list(csv.DictReader(open(f, encoding='utf-8-sig', errors='ignore')))
        if not R or spalte not in R[0]:
            print('SKIP', f)
            continue
        train = [v for (p, k), v in sp.items() if p == proj and split[(p, k)] == 'train']
        if not train:
            print('KEINE TESTMARKIERUNG', f)  # bei Kimi: jirasoftware statt jirasoftware_filtered
            continue
        med = st.median(train)
        y, pr = [], []
        for r in R:
            k = (proj, r['issuekey'])
            if split.get(k) != 'test':
                continue
            try:
                pv = float(r[spalte])
            except (TypeError, ValueError):
                fehlend[(bed, m)] += 1
                continue
            pr.append(pv)
            y.append(sp[k])
        if not y:
            print('KEINE TESTTICKETS', f)
            continue
        e_llm = np.abs(np.array(pr) - np.array(y))
        e_med = np.abs(med - np.array(y))
        diff = e_llm - e_med
        p = 1.0 if np.all(diff == 0) else wilcoxon(e_llm, e_med, alternative='two-sided').pvalue
        rows[(bed, m)].append(dict(proj=proj, n=len(y), mae=e_llm.mean(), mae_med=e_med.mean(),
                                   p=p, d=cliffs_delta(e_llm, e_med)))

print('fehlende Vorhersagen (Testtickets):', dict(fehlend))
print()
print(f"{'Bed.':6}{'LLM':9}{'Proj':>5}{'MAE LLM':>9}{'MAE Med':>9}{'besser':>8}{'sig.bess':>9}{'sig.schl':>9}{'delta Md':>9}"
      f"{'p 16 Proj':>10}")
for (bed, m), rs in sorted(rows.items(), key=lambda kv: (kv[0][1], kv[0][0])):
    padj = holm([r['p'] for r in rs])
    for r, pa in zip(rs, padj):
        r['padj'] = pa
    besser = sum(r['mae'] < r['mae_med'] for r in rs)
    sig_b = sum(r['padj'] < ALPHA and r['mae'] < r['mae_med'] for r in rs)
    sig_s = sum(r['padj'] < ALPHA and r['mae'] > r['mae_med'] for r in rs)
    # Zusätzlich: über alle Projekte hinweg, gepaart je Projekt (MAE LLM gegen MAE Median)
    p_all = wilcoxon([r['mae'] for r in rs], [r['mae_med'] for r in rs]).pvalue
    print(f"{bed:6}{m:9}{len(rs):5d}{st.mean(r['mae'] for r in rs):9.2f}{st.mean(r['mae_med'] for r in rs):9.2f}"
          f"{besser:>5}/{len(rs):<2}{sig_b:>9}{sig_s:>9}{st.median(r['d'] for r in rs):9.3f}{p_all:10.4f}")

print()
print('Je Projekt (MAE LLM / MAE Median, p nach Holm, delta):')
for (bed, m), rs in sorted(rows.items(), key=lambda kv: (kv[0][1], kv[0][0])):
    print(f'-- {m} {bed}')
    for r in rs:
        mark = '*' if r['padj'] < ALPHA else ' '
        print(f"   {r['proj']:22}{r['n']:5d}{r['mae']:7.2f}{r['mae_med']:7.2f}  p={r['padj']:.4f}{mark} d={r['d']:+.3f}")
