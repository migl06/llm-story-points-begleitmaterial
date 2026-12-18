# Nachrechnung: MAE von Shettys Zero-Shot-Vorhersagen vs. Median/Mittelwert-Baseline auf dem Test-Split.
# Aufruf im geklonten Repo github.com/hil-se/LLM_Story_Point (Stand 01.10.2026, Commit 37e73fa):
#   python3 -I shetty_nachrechnung_mae.py
# Baselines: Median bzw. Mittelwert der Story Points im train-Split je Projekt.
import csv,glob,os,statistics as st,sys
csv.field_size_limit(10**9)
from collections import defaultdict
def spearman(x,y):
    def rk(v):
        s=sorted(range(len(v)),key=lambda i:v[i]); r=[0]*len(v); i=0
        while i<len(s):
            j=i
            while j+1<len(s) and v[s[j+1]]==v[s[i]]: j+=1
            for k in range(i,j+1): r[s[k]]=(i+j)/2
            i=j+1
        return r
    a,b=rk(x),rk(y); ma,mb=st.mean(a),st.mean(b)
    num=sum((p-ma)*(q-mb) for p,q in zip(a,b)); den=(sum((p-ma)**2 for p in a)*sum((q-mb)**2 for q in b))**.5
    return num/den if den else float('nan')
pcol={'deepseek':'deepseek_sp','kimi':'predicted_storypoint','gemini':'zero_shot_predicted_gemini','openai':'zero_shot_predicted_openai'}
split={};sp={}
for f in glob.glob('data/test/*.csv'):
    p=os.path.basename(f)[:-4]
    for r in csv.DictReader(open(f,encoding='utf-8',errors='ignore')):
        try: v=float(r['storypoint'])
        except (TypeError,ValueError): continue
        split[(p,r['issuekey'])]=r['split_mark']; sp[(p,r['issuekey'])]=v
rows=[];miss=defaultdict(int)
for m,c in pcol.items():
    for f in sorted(glob.glob(f'results/RQ1_ZeroShot_Direct/{m}/*_ZeroShot*.csv')):
        if os.path.basename(f).startswith('evaluate'): continue
        proj=os.path.basename(f).split(f'_{m}')[0]
        R=list(csv.DictReader(open(f,encoding='utf-8',errors='ignore')))
        if not R or c not in R[0]: print('SKIP',f,list(R[0].keys())[:8] if R else None); continue
        tr=[v for (p,k),v in sp.items() if p==proj and split[(p,k)]=='train']
        y=[];pr=[]
        for r in R:
            k=(proj,r['issuekey'])
            if split.get(k)!='test': continue
            try: pv=float(r[c])
            except: miss[m]+=1; continue
            pr.append(pv); y.append(sp[k])
        if not y: print('NO TEST',f); continue
        med=st.median(tr); mean=st.mean(tr)
        rows.append((m,proj,len(y),st.mean(abs(a-b) for a,b in zip(pr,y)),st.mean(abs(med-a) for a in y),st.mean(abs(mean-a) for a in y),spearman(pr,y),st.median(pr),st.median(y)))
print(f"{'modell':9}{'projekt':22}{'n':>5}{'MAE_LLM':>9}{'MAE_Med':>9}{'MAE_Mean':>9}{'Spearm':>8}{'medP':>6}{'medY':>6}")
agg=defaultdict(list)
for r in rows:
    print(f"{r[0]:9}{r[1]:22}{r[2]:5d}{r[3]:9.2f}{r[4]:9.2f}{r[5]:9.2f}{r[6]:8.2f}{r[7]:6g}{r[8]:6g}"); agg[r[0]].append(r)
print('fehlende Vorhersagen:',dict(miss))
for m,rs in agg.items():
    better=sum(1 for r in rs if r[3]<r[4])
    print(f"{m:9} Projekte={len(rs)} | MAE LLM Ø {st.mean(r[3] for r in rs):.2f} | MAE Median Ø {st.mean(r[4] for r in rs):.2f} | MAE Mean Ø {st.mean(r[5] for r in rs):.2f} | LLM besser als Median in {better}/{len(rs)} | Spearman Ø {st.mean(r[6] for r in rs):.2f}")
