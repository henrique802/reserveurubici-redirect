#!/usr/bin/env python3
"""Cruza as fichas (dados/negocios) com o Guia pago: regrava o bloco FICHAS em guia/index.html.
Roda sozinho no fim do build2.py. Nunca edite o bloco à mão."""
import json,glob,os,re
R=os.environ.get("OUT","/home/claude/dicasurubici")
p=R+"/guia/index.html"; s=open(p,encoding="utf-8").read()
ok=lambda v: v and v not in ("?","")
L=[]
for f in sorted(glob.glob(R+"/dados/negocios/*.json")):
    d=json.load(open(f,encoding="utf-8"))
    if d.get("tipo") not in ("vinicola","restaurante"): continue
    b=d.get("basico",{}); fo=d.get("fontes",{})
    ent=d.get("entrada") or ""
    e={"n":d["nome"],"cat":"Sabor","r":0,"st":"v","cf":d.get("conferido",""),
       "p":d["cidade"]+(" · "+ent if ok(ent) else ""),"pv":None,"chuva":True,"loc":None,
       "d":d.get("detalhes","")}
    if ok(b.get("Horário")): e["hr"]=b["Horário"]
    if ok(b.get("Endereço")): e["ad"]=b["Endereço"]
    if ok(b.get("Telefone")): e["tel"]=b["Telefone"]
    if fo.get("instagram"): e["ig"]=fo["instagram"]
    if fo.get("site"): e["site"]=fo["site"]
    if fo.get("google_maps"): e["mp"]=fo["google_maps"]
    L.append(" "+json.dumps(e,ensure_ascii=False))
blk="/*FICHAS-INI*/\n"+",\n".join(L)+"\n/*FICHAS-FIM*/"
if "/*FICHAS-INI*/" in s:
    s=re.sub(r"/\*FICHAS-INI\*/[\s\S]*?/\*FICHAS-FIM\*/",lambda m:blk,s)
else:
    s=re.sub(r'\n \{n:"Avencal Chocolates"[\s\S]*?\}\n\];',"\n"+blk+"\n];",s,count=1)
    s=s.replace('Jardim Secreto Ville de France"','Jardim Secreto Ville de France"',1)
    s=s.replace('feito pelos proprietários."},\n/*FICHAS-INI*/','feito pelos proprietários."},\n/*FICHAS-INI*/')
open(p,"w",encoding="utf-8").write(s); print(len(L),"fichas no guia")

# ---- pousadas: PFICHAS (aba Ficar) ----
PF={}
for f in sorted(glob.glob(R+"/dados/negocios/pousada-*.json")):
    d=json.load(open(f,encoding="utf-8")); b=d.get("basico",{}); fo=d.get("fontes",{})
    e={"d":d.get("detalhes",""),"cf":d.get("conferido","")}
    if ok(b.get("Endereço")): e["ad"]=b["Endereço"]
    if ok(b.get("Telefone")): e["tel"]=b["Telefone"]
    if fo.get("instagram"): e["ig"]=fo["instagram"]
    if fo.get("site"): e["site"]=fo["site"]
    if fo.get("google_maps"): e["mp"]=fo["google_maps"]
    PF[d["gslug"]]=e
pblk="/*PFICHAS-INI*/var PFICHAS="+json.dumps(PF,ensure_ascii=False)+";/*PFICHAS-FIM*/"
s=open(p0:=R+"/guia/index.html",encoding="utf-8").read()
if "/*PFICHAS-INI*/" in s: s=re.sub(r"/\*PFICHAS-INI\*/[\s\S]*?/\*PFICHAS-FIM\*/",lambda m:pblk,s)
else: s=s.replace("\nvar BOOKING=","\n"+pblk+"\n\nvar BOOKING=",1)
open(p0,"w",encoding="utf-8").write(s); print(len(PF),"pousadas no guia")


# ---- aba Sem sinal: fragmento compartilhado com o portal (dados/sem-sinal.html) ----
_sh=open(R+"/dados/sem-sinal.html",encoding="utf-8").read().replace('<meta name=\"robots\" content=\"noindex\">\n','')
_sb="/*SINAL-INI*/var SINAL_HTML="+json.dumps(_sh,ensure_ascii=False).replace("</","<\\/")+";/*SINAL-FIM*/"
_g=open(R+"/guia/index.html",encoding="utf-8").read()
_uh=open(R+"/dados/utilidades.html",encoding="utf-8").read().replace('<meta name=\"robots\" content=\"noindex\">\n','')
_ub="/*UTIL-INI*/var UTIL_HTML="+json.dumps(_uh,ensure_ascii=False).replace("</","<\\/")+";/*UTIL-FIM*/"
_g=re.sub(r"/\*SINAL-INI\*/[\s\S]*?/\*SINAL-FIM\*/",lambda m:_sb,_g)
_g=re.sub(r"/\*UTIL-INI\*/[\s\S]*?/\*UTIL-FIM\*/",lambda m:_ub,_g)
open(R+"/guia/index.html","w",encoding="utf-8").write(_g)

# ---- uma pagina real por aba do Guia (guia/<aba>/index.html), para link direto e subdominio guia.dicasurubici.com ----
import shutil
GS={"agenda":"agenda","atrativos":"atrativos","rotas":"rotas","mapa":"mapa","chuva":"dia-de-chuva","roteiros":"roteiros","regiao":"regiao","levar":"o-que-levar","sinal":"sem-sinal","utilidades":"utilidades","ficar":"onde-ficar","cupons":"cupons","viagem":"minha-viagem","chat":"assistente"}
base=open(R+"/guia/index.html",encoding="utf-8").read()
for k,sl in GS.items():
    if os.path.isfile(R+"/guia/"+sl+"/index.html") and not os.path.exists(R+"/guia/"+sl+"/.aba"): print("CONFLITO",sl); continue
    os.makedirs(R+"/guia/"+sl,exist_ok=True); open(R+"/guia/"+sl+"/.aba","w").close()
    open(R+"/guia/"+sl+"/index.html","w",encoding="utf-8").write(base)
print(len(GS),"paginas de aba no guia")
