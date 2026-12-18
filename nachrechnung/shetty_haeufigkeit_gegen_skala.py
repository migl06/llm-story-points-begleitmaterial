# Nachrechnung zu Shetty et al. (16.12.2026): Beispiele nach
# Häufigkeit (Count) direkt gegen Beispiele über die ganze Skala (Scale), nicht jede Auswahl
# einzeln gegen die Median-Baseline wie in shetty_nachrechnung_signifikanz.py.
# Für 3.2 und Tabelle 6, Zeile 4.
# Aufruf im geklonten Repo github.com/hil-se/LLM_Story_Point (Commit 37e73fa), lokal unter
# kontaminationstest/daten/shetty-repo/:
#   python3 -I ../../../privat/skripte/shetty_haeufigkeit_gegen_skala.py
#
# Vorgehen (Datenlogik wie shetty_nachrechnung_signifikanz.py):
# - Nur Testtickets (split_mark = test aus data/test/*.csv), nur Tickets mit gültiger Vorhersage
#   in beiden Auswahlen, damit beide auf denselben Tickets verglichen werden.
# - Je Projekt: absoluter Fehler mit Count und mit Scale auf denselben Tickets.
#   Wilcoxon-Vorzeichen-Rang-Test für gepaarte Werte, zweiseitig, Holm-Korrektur über die
#   Projekte je LLM, Schwelle 0,05.
# - Über die Projekte: Wilcoxon-Test auf den MAE je Projekt (Count gegen Scale, gepaart je Projekt).
# - Kimi K2 hat für Few-Shot keine Vorhersagen je Ticket und fällt heraus.
import csv, glob, os, statistics as st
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

# LLM -> (Ordner, Spalte, Endung im Dateinamen)
LLMS = {
    'deepseek': ('results/RQ2_FewShot_Direct/deepseek/{sel}/*.csv', 'deepseek_fewshot_sp', '_deepseek'),
    'gemini': ('results/RQ2_FewShot_Direct/gemini/{sel}/*.csv', 'few_shot_predicted_gemini', '_gemini'),
    'openai': ('results/RQ2_FewShot_Direct/openai/{sel}/*.csv', 'few_shot_predicted_openai', '_openai'),
}


def holm(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    adj, running = [0.0] * len(ps), 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (len(ps) - rank) * ps[i]))
        adj[i] = running
    return adj


def vorhersagen(muster, spalte, endung):
    """Projekt -> {Ticket: Vorhersage}, nur Testtickets mit gültiger Vorhersage."""
    out = {}
    for f in sorted(glob.glob(muster)):
        name = os.path.basename(f)
        if name.startswith('evaluate'):
            continue
        proj = name.split(endung)[0]
        d = {}
        for r in csv.DictReader(open(f, encoding='utf-8-sig', errors='ignore')):
            k = (proj, r['issuekey'])
            if split.get(k) != 'test':
                continue
            try:
                d[k] = float(r[spalte])
            except (TypeError, ValueError):
                continue
        if d:
            out[proj] = d
    return out


print(f"{'LLM':9}{'Proj':>5}{'MAE Count':>10}{'MAE Scale':>10}{'Count besser':>13}{'sig. Count':>11}{'sig. Scale':>11}"
      f"{'p 16 Proj':>10}")
details = {}
for m, (muster, spalte, endung) in LLMS.items():
    count = vorhersagen(muster.format(sel='Count'), spalte, endung)
    scale = vorhersagen(muster.format(sel='Scale'), spalte, endung)
    rs = []
    for proj in sorted(set(count) & set(scale)):
        keys = sorted(set(count[proj]) & set(scale[proj]))
        y = np.array([sp[k] for k in keys])
        e_c = np.abs(np.array([count[proj][k] for k in keys]) - y)
        e_s = np.abs(np.array([scale[proj][k] for k in keys]) - y)
        p = 1.0 if np.all(e_c == e_s) else wilcoxon(e_c, e_s, alternative='two-sided').pvalue
        rs.append(dict(proj=proj, n=len(keys), mae_c=e_c.mean(), mae_s=e_s.mean(), p=p))
    for r, pa in zip(rs, holm([r['p'] for r in rs])):
        r['padj'] = pa
    besser = sum(r['mae_c'] < r['mae_s'] for r in rs)
    sig_c = sum(r['padj'] < ALPHA and r['mae_c'] < r['mae_s'] for r in rs)
    sig_s = sum(r['padj'] < ALPHA and r['mae_s'] < r['mae_c'] for r in rs)
    p_all = wilcoxon([r['mae_c'] for r in rs], [r['mae_s'] for r in rs]).pvalue
    print(f"{m:9}{len(rs):5d}{st.mean(r['mae_c'] for r in rs):10.2f}{st.mean(r['mae_s'] for r in rs):10.2f}"
          f"{besser:>10}/{len(rs):<2}{sig_c:>11}{sig_s:>11}{p_all:10.4f}")
    details[m] = rs

print()
print('Je Projekt (Tickets, MAE Count / MAE Scale, p nach Holm):')
for m, rs in details.items():
    print(f'-- {m}')
    for r in rs:
        mark = '*' if r['padj'] < ALPHA else ' '
        print(f"   {r['proj']:22}{r['n']:5d}{r['mae_c']:7.2f}{r['mae_s']:7.2f}  p={r['padj']:.4f}{mark}")
