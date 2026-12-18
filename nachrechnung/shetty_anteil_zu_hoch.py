# Anteil der Testtickets, bei denen ein LLM bei Shetty et al. über den Story Points des Teams liegt,
# ohne Beispiele und mit Beispielen nach Häufigkeit (Count) oder über die Skala (Scale).
# Für 4.1 (05.12.2026): DeepSeek V3.2 mit Scale 59,6 %, ohne Beispiele 47,3 %.
# Datenlogik wie shetty_nachrechnung_signifikanz.py (nur Testtickets, nur gültige Vorhersagen).
# Aufruf im geklonten Repo github.com/hil-se/LLM_Story_Point (Commit 37e73fa), lokal unter
# kontaminationstest/daten/shetty-repo/:
#   python3 -I shetty_anteil_zu_hoch.py
import csv, glob, os
csv.field_size_limit(10**9)
split, sp = {}, {}
for f in glob.glob('data/test/*.csv'):
    p = os.path.basename(f)[:-4]
    for r in csv.DictReader(open(f, encoding='utf-8-sig', errors='ignore')):
        try: v = float(r['storypoint'])
        except (TypeError, ValueError): continue
        split[(p, r['issuekey'])] = r['split_mark']; sp[(p, r['issuekey'])] = v
Q = {('ohne','deepseek'):('results/RQ1_ZeroShot_Direct/deepseek/*_ZeroShot.csv','deepseek_sp','_deepseek'),
     ('ohne','gemini'):('results/RQ1_ZeroShot_Direct/gemini/*_ZeroShot.csv','zero_shot_predicted_gemini','_gemini'),
     ('ohne','openai'):('results/RQ1_ZeroShot_Direct/openai/*_ZeroShot.csv','zero_shot_predicted_openai','_openai')}
for sel in ('Scale','Count'):
    Q[(sel,'deepseek')]=(f'results/RQ2_FewShot_Direct/deepseek/{sel}/*.csv','deepseek_fewshot_sp','_deepseek')
    Q[(sel,'gemini')]=(f'results/RQ2_FewShot_Direct/gemini/{sel}/*.csv','few_shot_predicted_gemini','_gemini')
    Q[(sel,'openai')]=(f'results/RQ2_FewShot_Direct/openai/{sel}/*.csv','few_shot_predicted_openai','_openai')
for (bed,m),(mu,sp_col,end) in sorted(Q.items(), key=lambda kv:(kv[0][1],kv[0][0])):
    hoch=n=0
    for f in sorted(glob.glob(mu)):
        name=os.path.basename(f)
        if name.startswith('evaluate'): continue
        proj=name.split(end)[0]
        for r in csv.DictReader(open(f, encoding='utf-8-sig', errors='ignore')):
            k=(proj,r['issuekey'])
            if split.get(k)!='test': continue
            try: pv=float(r[sp_col])
            except (TypeError, ValueError): continue
            n+=1; hoch+= pv>sp[k]
    print(f'{m:9}{bed:6} n={n:5d} zu hoch {100*hoch/n:5.1f} %')
