#!/usr/bin/env python3
"""Ferramenta das fichas vivas (dados/negocios/<slug>.json).
  python3 _tools/fichas.py lista                      -> slug, conferido, fontes
  python3 _tools/fichas.py conferir <slug> [dd/mm/aaaa] -> marca como conferido (nada mudou)
  python3 _tools/fichas.py mudanca <slug> "texto" [dd/mm/aaaa] -> registra o que mudou (só depois de aprovado)
"""
import json,sys,glob,os,datetime
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","dados","negocios")
hoje=datetime.date.today().strftime("%d/%m/%Y")
def ld(s): return json.load(open(f"{D}/{s}.json",encoding="utf-8"))
def sv(d): json.dump(d,open(f"{D}/{d['slug']}.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
a=sys.argv[1:]
if a and a[0]=="lista":
    for f in sorted(glob.glob(D+"/*.json")):
        d=json.load(open(f,encoding="utf-8")); fo=d["fontes"]
        print(d["slug"],d["conferido"],fo.get("site",""),fo.get("instagram",""),fo.get("google_meu_negocio",""),sep=" | ")
elif a and a[0]=="conferir":
    d=ld(a[1]); d["conferido"]=a[2] if len(a)>2 else hoje; sv(d)
elif a and a[0]=="mudanca":
    d=ld(a[1]); dt=a[3] if len(a)>3 else hoje
    d["mudancas"]=[{"data":dt,"texto":a[2]}]+d.get("mudancas",[])[:9]; d["conferido"]=dt; sv(d)
else: print(__doc__)
