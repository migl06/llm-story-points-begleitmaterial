# Schlagen die trainierten Modelle die Median-Baseline? (Durchsicht 27.11.2026, Autor A: „rechne
# selber die baseline aus“)
# Khan et al. (Tab. 3, S. 15) und Tawosi, Moussa, Sarro (Tab. II) berichten den MAE trainierter
# Modelle je Projekt. Khan, Shetty und GPT2SP nutzen dieselbe Aufteilung der Tickets wie Fu et al.
# (Khan S. 11 und S. 14, Shetty S. 3). Die Median-Baseline wird hier auf diesen Testtickets
# selbst berechnet und Projekt für Projekt mit den veröffentlichten Werten verglichen.
# Ein Signifikanztest geht nicht, weil Khan und Tawosi keine Schätzungen je Ticket in den Papern
# angeben.
# Aufruf im geklonten Repo github.com/hil-se/LLM_Story_Point (Commit 37e73fa), lokal unter
# kontaminationstest/daten/shetty-repo/:
#   python3 -I ../../../privat/skripte/trainierte_modelle_gegen_median.py
import contextlib, io, os, runpy, statistics as st

hier = os.path.dirname(os.path.abspath(__file__))
with contextlib.redirect_stdout(io.StringIO()):
    g = runpy.run_path(os.path.join(hier, 'shetty_nachrechnung_signifikanz.py'))
sp, split = g['sp'], g['split']

# Khan et al. 2025, Tab. 3, S. 15: MAE FastText-SVM, GPT2SP, SBERT-Regression (Mittel aus 20 Läufen)
KHAN = {
    'appceleratorstudio': (1.4443, 1.1288, 3.5821), 'aptanastudio': (3.4687, 2.2506, 5.8345),
    'bamboo': (0.8425, 0.6118, 0.8148), 'clover': (3.6959, 2.2477, 3.8337),
    'datamanagement': (5.8862, 3.8146, 7.0462), 'duracloud': (0.7085, 0.5697, 0.8064),
    'jirasoftware': (1.7541, 1.3050, 2.3916), 'mesos': (1.1013, 0.8894, 1.5414),
    'moodle': (7.2921, 5.3546, 5.9245), 'mule': (2.4483, 1.7313, 3.3713),
    'mulestudio': (3.6092, 1.5632, 5.6180), 'springxd': (1.6833, 1.2182, 2.0790),
    'talenddataquality': (3.3422, 1.7789, 2.3418), 'talendesb': (0.8134, 0.4507, 0.9979),
    'titanium': (2.2120, 2.0910, 3.8560), 'usergrid': (1.1840, 0.4911, 1.6888),
}
# Tawosi, Moussa, Sarro 2024, Tab. II (within-project): MAE GPT2SP (korrigiert), Deep-SE, Mean, Median;
# Tab. III: GPT2SP im Original (fehlerhafte Formel)
TAWOSI = {
    'mesos': (1.21, 1.12, 1.41, 1.22, 0.66), 'usergrid': (1.19, 1.18, 1.19, 1.15, 0.68),
    'appceleratorstudio': (1.53, 1.42, 1.91, 1.30, 0.84), 'aptanastudio': (3.52, 4.14, 3.59, 3.61, 1.93),
    'titanium': (2.35, 2.09, 3.02, 2.04, 1.36), 'bamboo': (0.77, 0.81, 1.22, 0.75, 0.44),
    'clover': (3.76, 3.39, 4.57, 3.71, 1.98), 'jirasoftware': (1.57, 1.70, 2.40, 2.31, 0.92),
    'duracloud': (0.80, 0.82, 1.00, 0.82, 0.48), 'datamanagement': (5.39, 5.86, 8.66, 6.19, 3.10),
    'moodle': (8.38, 7.89, 12.63, 6.59, 4.09), 'mule': (2.61, 2.59, 2.60, 2.47, 1.43),
    'mulestudio': (3.70, 3.67, 3.74, 3.66, None), 'springxd': (1.78, 1.70, 2.05, 1.71, None),
    'talenddataquality': (3.65, 3.61, 4.56, 3.31, None), 'talendesb': (0.86, 0.90, 1.04, 0.92, 0.50),
}

def median_mae(proj, basis):
    tr = [v for (p, k), v in sp.items() if p == proj and split[(p, k)] in basis]
    te = [v for (p, k), v in sp.items() if p == proj and split[(p, k)] == 'test']
    m = st.median(tr)
    return m, sum(abs(m - y) for y in te) / len(te), len(te)

print(f"{'Projekt':20}{'Med(tr)':>8}{'MAE':>7}{'Med(tr+val)':>12}{'MAE':>7}{'Tawosi Med':>11}"
      f" | {'FastText':>8}{'GPT2SP':>8}{'SBERT':>8} (Khan) | {'GPT2SP':>7}{'Deep-SE':>8} (Tawosi)")
rows = []
for proj in sorted(KHAN):
    pd = 'jirasoftware_filtered' if proj == 'jirasoftware' else proj
    m1, b1, n = median_mae(pd, ('train',))
    m2, b2, _ = median_mae(pd, ('train', 'val'))
    k, t = KHAN[proj], TAWOSI[proj]
    rows.append((proj, b1, b2, k, t))
    print(f"{proj:20}{m1:8g}{b1:7.2f}{m2:12g}{b2:7.2f}{t[3]:11.2f} | {k[0]:8.2f}{k[1]:8.2f}{k[2]:8.2f}"
          f"        | {t[0]:7.2f}{t[1]:8.2f}")

mean = lambda xs: sum(xs) / len(xs)
print('\nMittel über 16 Projekte:')
print(f"  Median-Baseline selbst berechnet: Training {mean([r[1] for r in rows]):.2f},"
      f" Training+Validierung {mean([r[2] for r in rows]):.2f}; Median bei Tawosi {mean([r[4][3] for r in rows]):.2f}")
for i, name in enumerate(('FastText-SVM (Khan)', 'GPT2SP (Khan)', 'SBERT-Regression (Khan)')):
    besser = sum(1 for r in rows if r[3][i] < r[1])
    print(f"  {name:28} MAE {mean([r[3][i] for r in rows]):.2f}, genauer als die Median-Baseline (Training) in {besser} von 16")
for i, name in enumerate(('GPT2SP korrigiert (Tawosi)', 'Deep-SE (Tawosi)')):
    besser = sum(1 for r in rows if r[4][i] < r[4][3])
    print(f"  {name:28} MAE {mean([r[4][i] for r in rows]):.2f}, genauer als Tawosis Median-Baseline in {besser} von 16")
# Khans Repository (github.com/hil-se/EfficientSPEComparativeLearning, Commit b7790ad vom 01.07.2026,
# Results/Within-project results (Regression).csv): neuere Werte der SBERT-Regression als im Paper
# (Version 3 vom 16.03.2026, der neuesten auf arXiv). GPT2SP und FastText-SVM sind dort unverändert.
SBERT_REPO = {
    'appceleratorstudio': 1.9556, 'aptanastudio': 3.5327, 'bamboo': 1.1162, 'clover': 3.8498,
    'datamanagement': 6.1550, 'duracloud': 0.8297, 'jirasoftware': 1.6456, 'mesos': 1.2379,
    'moodle': 7.5738, 'mule': 2.7160, 'mulestudio': 4.0388, 'springxd': 1.6968,
    'talenddataquality': 3.6867, 'talendesb': 1.0657, 'titanium': 2.4294, 'usergrid': 1.2046,
}
besser = sum(1 for r in rows if SBERT_REPO[r[0]] < r[1])
print(f"  {'SBERT-Regression (Repo 07/2026)':28} MAE {mean(list(SBERT_REPO.values())):.2f}, genauer als die Median-Baseline (Training) in {besser} von 16")
tiefer = sum(1 for r in rows if r[3][1] < r[4][0])
print(f"  GPT2SP bei Khan niedriger als korrigiert bei Tawosi in {tiefer} von 16; Verhältnis Khan/Tawosi "
      f"{min(r[3][1] / r[4][0] for r in rows):.2f} bis {max(r[3][1] / r[4][0] for r in rows):.2f}")
q = [r[4][4] / r[4][0] for r in rows if r[4][4] is not None]
print(f"  Original/korrigiert bei Tawosi: {min(q):.2f} bis {max(q):.2f} (Fehlerformel im Code ergibt etwa 1/1,8 = 0,56)")
orig = [r[4][4] for r in rows if r[4][4] is not None]
print(f"  GPT2SP im Original laut Tawosi Tab. III (nur {len(orig)} Projekte lesbar): {mean(orig):.2f}")
