# Wie oft schätzen die LLMs bei Shetty et al. ohne Beispiele 3, 5 oder 8 Story Points, und wie
# oft vergibt das Team diese Werte auf denselben Tickets? (Entwurf 4.1c, Durchsicht 27.11.2026)
# Aufruf im geklonten Repo github.com/hil-se/LLM_Story_Point (Commit 37e73fa), lokal unter
# kontaminationstest/daten/shetty-repo/:
#   python3 -I ../../../privat/skripte/shetty_anteil_358.py
# Nutzt Story Points, Aufteilung und Dateimuster aus shetty_nachrechnung_signifikanz.py.
# "alle": alle Tickets mit gültiger Schätzung, "test": nur die Testtickets.
import contextlib, csv, glob, io, os, runpy

hier = os.path.dirname(os.path.abspath(__file__))
with contextlib.redirect_stdout(io.StringIO()):
    g = runpy.run_path(os.path.join(hier, 'shetty_nachrechnung_signifikanz.py'))
sp, split, Q = g['sp'], g['split'], g['QUELLEN']

for m in ('deepseek', 'kimi', 'gemini', 'openai'):
    muster, spalte, endung = Q[('ohne', m)]
    llm = {'alle': [], 'test': []}
    team = {'alle': [], 'test': []}
    for f in sorted(glob.glob(muster)):
        name = os.path.basename(f)
        if name.startswith('evaluate'):
            continue
        proj = name.split(endung)[0]
        for r in csv.DictReader(open(f, encoding='utf-8-sig', errors='ignore')):
            k = (proj, r['issuekey'])
            try:
                pv = float(r[spalte])
            except (TypeError, ValueError, KeyError):
                continue
            for teil in ('alle', 'test'):
                if teil == 'test' and split.get(k) != 'test':
                    continue
                llm[teil].append(pv in (3, 5, 8))
                if k in sp:
                    team[teil].append(sp[k] in (3, 5, 8))
    teile = [f"{t}: LLM {sum(llm[t]) / len(llm[t]):.1%} (n={len(llm[t])}), "
             f"Team {sum(team[t]) / len(team[t]):.1%} (n={len(team[t])})" for t in ('alle', 'test')]
    print(f"{m:9}" + ' | '.join(teile))
