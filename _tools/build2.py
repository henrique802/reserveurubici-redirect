import os,html,json,re,datetime,urllib.parse
SRC=open(""+os.path.join(os.path.dirname(os.path.abspath(__file__)),"build.py")+"").read().split("\n")
def grab(a,b): return "\n".join(SRC[a-1:b])
g={}
def idx(pref,start=0):
    for i in range(start,len(SRC)):
        if SRC[i].startswith(pref): return i+1
    raise SystemExit("não achei "+pref)
_a=idx("A=[");_a2=idx("]",_a)
exec(grab(_a,_a2),g)      # A
_t=idx("TK={");_t2=idx("for s,n,pr",_t)-1
exec(grab(_t,_t2),g)     # TK
_r=idx("R=[");exec(grab(_r,idx("GAD=",_r)),g)     # R, GAD
_s=idx("SEG=[");exec(grab(_s,idx("CAD=",_s)),g)     # SEG, CAD
_e=idx("EV=[");exec(grab(_e,idx("EXT=",_e)),g)    # EV, EXT
A,TK,R,GAD,SEG,CAD,EV,EXT=[g[k] for k in "A TK R GAD SEG CAD EV EXT".split()]

OUT=os.environ.get("OUT","/home/claude/dicasurubici")
SITE="https://dicasurubici.com"
NOINDEX=False  # aberto ao Google em 30/11/2026 (ordem do Henrique). NÃO voltar a True.
CONF="20/11/2026"
e=html.escape
import re
GR=[("Região do Morro da Igreja e Corvo Branco",["morro-da-igreja","cascata-veu-de-noiva","gruta-nossa-senhora-de-lourdes","serra-do-corvo-branco","altos-do-corvo-branco"]),("Região do Avencal, Papuã e Campestre",["guardiao-do-avencal","cascata-do-avencal-parque-mundo-novo","eco-parque-cachoeira-papua","morro-do-campestre","mirante-de-urubici"]),("Rota própria",["abrigo-1500-cachoeira-rio-dos-bugres","canion-espraiado","pedra-da-aguia"]),("Região de Águas Brancas",["caverna-rio-dos-bugres"]),("Atividades turísticas (UTV, quadriciclo, tirolesa, pêndulo)",["rancho-da-montanha","utv-offroad-urubici","urubici-adventure","tirolesa-morro-da-igreja","salto-de-pendulo","jardim-secreto-ville-de-france"]),("No centro e perto da cidade",["museu-brunken","morro-do-parapente","igreja-matriz","rio-sete-quedas","cachoeira-da-neve"])]
CH=[("Florianópolis","174 km","2h49","Pela BR-101 e BR-282, passando por Santo Amaro da Imperatriz, Rancho Queimado e Alfredo Wagner."),("Lages","112 km","1h42","Rota mais curta para quem vem do planalto ou do interior de SC."),("Porto Alegre","434 km","6h03","Rota mais rápida começa pela BR-101."),("Curitiba","455 km","6h24","Rota mais rápida pelo litoral e depois sobe a serra.")]

# ---------- GEO/SEO: autor, datas, schema, FAQ ----------
AUTOR_NOME="Equipe Dicas Urubici"
AUTOR={"@type":"Organization","name":AUTOR_NOME,"url":SITE}
ORG_ID=SITE+"/#org"; WEB_ID=SITE+"/#website"
def iso(d): return f"{d[6:10]}-{d[3:5]}-{d[0:2]}"   # dd/mm/aaaa -> aaaa-mm-dd
def _mx(ds): return max(ds,key=iso)
FIXOS={"eventos/":"21/12/2026","gastronomia/":"13/12/2026","observatorio/":"30/11/2026","como-chegar/":"29/11/2026","sem-sinal/":"01/12/2026","utilidades/":"02/12/2026","privacidade/":"05/12/2026","pre-venda/":"01/12/2026","com-quem-ir/":"14/12/2026"}
def lm(path):
    """Data da última conferência/atualização do conteúdo da página (a mesma que aparece escrita nela)."""
    p=path.replace("index.html","")
    parts=p.strip("/").split("/") if p else []
    if len(parts)==2 and parts[0] in ("atrativos","atividades"): return CONF_S.get(parts[1],CONF)
    if p in FIXOS: return FIXOS[p]
    if p=="vinicolas/": return _mx([d.get("conferido",CONF) for d in VINS])
    if p=="onde-ficar/": return _mx([d.get("conferido",CONF) for d in POUS])
    if p in ("","noticias/"): return _mx([n[0] for n in NEWS])
    return _mx([CONF_S.get(a[0],CONF) for a in A])   # índices de atrativos/atividades/o-que-fazer
SECN={"atrativos":"Atrativos","atividades":"Atividades","gastronomia":"Onde comer","vinicolas":"Vinícolas","onde-ficar":"Onde ficar","observatorio":"Observatório","eventos":"Agenda","noticias":"Notícias","como-chegar":"Como chegar","sem-sinal":"Sem sinal","utilidades":"Utilidades","pre-venda":"Guia","privacidade":"Privacidade","com-quem-ir":"Com quem ir","o-que-fazer-em-urubici":"O que fazer"}
def crumbs(path,title):
    parts=path.replace("index.html","").strip("/").split("/")
    it=[("Início",SITE+"/")]
    it.append((SECN.get(parts[0],parts[0]),f"{SITE}/{parts[0]}/"))
    if len(parts)==2: it.append((title.split(": ")[0],f"{SITE}/{parts[0]}/{parts[1]}/"))
    return {"@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":i+1,"name":n,"item":u} for i,(n,u) in enumerate(it)]}
def faq(items):
    """items: [(pergunta, resposta em texto simples)]. Devolve (html visível, nó FAQPage espelhando o mesmo texto)."""
    items=[(q,a) for q,a in items if a]
    if not items: return "",None
    h='<section class="faq"><h2>Perguntas frequentes</h2>'+"".join(f"<h3>{e(q)}</h3><p>{e(a)}</p>" for q,a in items)+'</section>'
    return h,{"@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in items]}
def dot(x):
    x=(x or "").strip()
    return x if not x or x[-1] in ".!?" else x+"."
def _sent(txt,pat):
    ss=[t.strip() for t in re.split(r"(?<=[.!?])\s+",txt or "") if re.search(pat,t,re.I)]
    return " ".join(dot(t) for t in ss)
def srclinks(s,fonte):
    """Fonte como texto -> links clicáveis quando há endereço conhecido."""
    F=FONTES.get(s,{}); out=[]
    for t in [x.strip() for x in re.split(r",| e ",fonte) if x.strip()]:
        u=None; tl=t.lower()
        if t.startswith("@"): u=f"https://www.instagram.com/{t[1:]}/"
        elif tl.startswith("instagram.com/"): u="https://www."+t
        elif tl.startswith("prefeitura"): u=F.get("prefeitura")
        elif tl.startswith("facebook"): u=F.get("facebook")
        elif t=="agendamento": u=F.get("site")
        elif t=="gov.br/icmbio": u="https://www.gov.br/icmbio/"
        elif " " not in t and "." in t:
            u="https://"+t
            ps=PH.get(s,{}).get("site","")
            if ps and ps.split("/")[2].endswith(t): u=ps
        out.append(f'<a rel="noopener" target="_blank" href="{e(u)}">{e(t)}</a>' if u else e(t))
    return ", ".join(out)
def exc(s):
    """Frase 'Exceção: ...' já presente nos dados do atrativo (ex.: dia com horário reduzido); vazia se não houver."""
    m=re.search(r"Exceção:[^.]*\.",BASIC.get(s,{}).get("Agendamento","")+" "+DET.get(s,""))
    return m.group(0) if m else ""
def faq_atrativo(s,n,pr,fonte,coord,conf):
    B=BASIC.get(s,{}); F=FK.get(s,{}); det=DET.get(s,"")
    todo=" ".join(dot(x) for x in (B.get("Horário",""),F.get("Cuidados",""),det))
    hor=B.get("Horário","")
    hor="" if hor.lower().startswith("em análise") else dot(hor)
    p0=pr.strip().rstrip(".")
    gratis=pr.strip().lower().startswith("grátis")
    preco=("Entrada gratuita." if gratis else f"O valor ainda não está confirmado (verificado em {conf})."+(f" {re.sub('^valor não confirmado[:.]?\\s*','',p0,flags=re.I)}." if re.sub('^valor não confirmado[:.]?\\s*','',p0,flags=re.I) not in ("",p0) else "")+" Confirme com o atrativo antes de ir." if re.search("não confirmado|em análise",pr,re.I)
           else f"Entrada: {p0}. Confirme o valor atual na fonte oficial antes de ir.")
    pet=_sent(todo,r"\bpets?\b"); agend=_sent(todo,r"agend|reserv")
    if s=="morro-da-igreja":
        pet="Não pode levar pets nem drones."
        agend="Sim. A reserva é obrigatória e só pelo site do ICMBio: um formulário por veículo, uma data e um turno (manhã ou tarde). Telefone e WhatsApp não reservam."
    if s=="serra-do-corvo-branco":
        agend="Não. É rodovia estadual (SC-370): é só passar, respeitando a restrição a veículos com mais de 10 m, acima de 16 t e, segundo a PMRv, mais de 4 m de altura."
        pet=""
    q=[(f"Quanto custa entrar em {n}?",preco),
       (f"Qual o horário de {n}?","Sem horário: é estrada aberta nos dois sentidos. Perto das 12h a luz entra na fenda; depois das 15h ela fica na sombra." if s=="serra-do-corvo-branco" else " ".join(x for x in (hor,exc(s)) if x)),
       (f"Como chegar a {n}?",f"{n} fica em Urubici, SC. Use o botão Ver no Google Maps desta página para traçar a rota." if coord else ""),
       (f"Precisa agendar ou reservar para visitar {n}?",agend),
       (f"Pode levar pet em {n}?",pet)]
    return faq(q)

# ---------- fotos (Wikimedia Commons, licencas livres; credito obrigatorio) ----------
def C(f,autor,lic): return {"f":f,"a":autor,"l":lic}
PH={
"hero":C("Entre o céu e a terra de Urubici.jpg","Sharlene Melanie","CC BY-SA 4.0"),
"morro-da-igreja":C("Pedra Furada Urubici.JPG","Daniel Delli","CC BY-SA 3.0"),
"cascata-veu-de-noiva":{"d":"11iEMv9khmF9QDjwnu4VPW6kYjsh59w3y","a":"Jonathan / Agência Somah","l":""},
"gruta-nossa-senhora-de-lourdes":C("Gruta Nossa Senhora de Lourdes Urubici.jpg","Rachmaninoff","CC BY-SA 4.0"),
"serra-do-corvo-branco":{"u":"/img/serra-do-corvo-branco.jpg","a":"Thiago Kaue / SecomGOVSC (divulgação), dez/2026","l":"","site":"https://noticias.sc.gov.br/com-expectativa-de-grande-publico-inauguracao-da-pavimentacao-da-serra-do-corvo-branco-muda-para-espaco-mais-amplo-no-pe-da-serra/"},
"igreja-matriz":C("Urubici Igreja.jpg","Lionel Baur","CC BY-SA 3.0"),
"altos-do-corvo-branco":{"u":"https://altoscorvobranco.com.br/wp-content/uploads/2025/05/IMG_9190-e1747617217340.jpg","a":"Altos do Corvo Branco (divulgação)","l":"","site":"https://altoscorvobranco.com.br/"},
"cascata-do-avencal-parque-mundo-novo":C("Cachoeira do Avencal (15958653334).jpg","Otávio Nogueira","CC BY 2.0"),
"morro-do-campestre":C("Morro do Campestre Urubici.jpg","Rachmaninoff","CC BY-SA 4.0"),
"abrigo-1500-cachoeira-rio-dos-bugres":{"u":"https://turismo.urubici.sc.gov.br/uploads/sites/507/2022/11/3120475-843x675.jpg","a":"Abrigo 1500 (turismo.urubici.sc.gov.br)","l":"","site":"https://turismo.urubici.sc.gov.br/post-20244/"},
"guardiao-do-avencal":{"u":"https://www.urubici.sc.gov.br/imagens_turismo/18388/maior_48963802_768957773464546_1379426204213313536_n.jpg","a":"Guardião do Avencal (urubici.sc.gov.br)","l":"","site":"https://www.urubici.sc.gov.br/turismo/41/inscricoes-rupestres"},
"salto-de-pendulo":{"u":"https://static.wixstatic.com/media/134943_acd0fde46ae64708a4c375b68480ba72~mv2.jpg/v1/fill/w_1400,h_789,al_c/134943_acd0fde46ae64708a4c375b68480ba72~mv2.jpg","a":"Natural Extremo / Salto de Pêndulo (divulgação)","l":"","site":"https://www.saltodependulo.com.br/"},
"eco-parque-cachoeira-papua":{"u":"https://cachoeirapapua.com.br/images/og-share.jpg","a":"Eco Parque Cachoeira do Papuã (divulgação)","l":"","site":"https://cachoeirapapua.com.br/"},
"tirolesa-morro-da-igreja":{"u":"https://serrabela.com.br/media/cache/e9/1d/e91dd56a40b2ce70aa06d5a758f49f5b.jpg","a":"Serra Bela Eco Pousada (acervo)","l":"","site":"https://serrabela.com.br/"},
"pedra-da-aguia":{"u":"https://serrabela.com.br/media/cache/61/ad/61adf8894633c50ce45ed6a14682d608.jpg","a":"Serra Bela Eco Pousada (acervo)","l":"","site":"https://serrabela.com.br/"},
"cachoeira-da-neve":{"u":"https://serrabela.com.br/media/cache/60/29/6029b63371d3a92b9fdeda56130041e9.jpg","a":"Serra Bela Eco Pousada (acervo)","l":"","site":"https://serrabela.com.br/"},
"rio-sete-quedas":{"u":"https://serrabela.com.br/media/cache/d3/60/d36052b9ce4b2d1fb56a1c3d10da0a12.jpg","a":"Serra Bela Eco Pousada (acervo)","l":"","site":"https://serrabela.com.br/"},
"rancho-da-montanha":{"u":"https://serrabela.com.br/media/cache/84/6f/846fed163799d1bdec9eb2288e971400.jpg","a":"Serra Bela Eco Pousada (acervo)","l":"","site":"https://serrabela.com.br/"},
"canion-espraiado":{"u":"https://serrabela.com.br/media/cache/28/d0/28d00e130b19ec59cdf0cf2c144e22f3.jpg","a":"Serra Bela Eco Pousada (acervo)","l":"","site":"https://serrabela.com.br/"},
"morro-do-parapente":{"u":"https://serrabela.com.br/media/cache/7c/9f/7c9f74c544cee0e3f59afe8c9b7d7391.jpg","a":"Serra Bela Eco Pousada (acervo)","l":"","site":"https://serrabela.com.br/"},
"museu-brunken":{"u":"https://serrabela.com.br/media/cache/79/7a/797a96df11f9672558a95354623acd43.jpg","a":"Serra Bela Eco Pousada (acervo)","l":"","site":"https://serrabela.com.br/"},
"jardim-secreto-ville-de-france":{"u":"https://serrabela.com.br/media/cache/69/e4/69e40d03deaf8233f0be77d60d96bbb0.jpg","a":"Serra Bela Eco Pousada (acervo)","l":"","site":"https://serrabela.com.br/"},
"caverna-rio-dos-bugres":{"u":"https://serrabela.com.br/media/cache/02/44/0244ecb8aa72fce07f9b6cb7c53f92f1.jpg","a":"Serra Bela Eco Pousada (acervo)","l":"","site":"https://serrabela.com.br/"},
"mirante-de-urubici":{"u":"https://serrabela.com.br/media/cache/f2/7e/f27e4b630873ab6a44daea51dce669a0.jpg","a":"Serra Bela Eco Pousada (acervo)","l":"","site":"https://serrabela.com.br/"},
"nascer-do-sol":{"d":"1Eb8FSOBWrR1gSXoyKuNq_aFOhAagIFWH","a":"Jonathan / Agência Somah","l":""},
"noite":C("Anoitecendo em Urubici.jpg","Scarlet silva","CC BY-SA 4.0"),
}
def pu(k,w=900):
    if "d" in PH[k]: return f"https://lh3.googleusercontent.com/d/{PH[k]['d']}=w{w}"
    if "u" in PH[k]: return PH[k]["u"]
    return "https://commons.wikimedia.org/wiki/Special:FilePath/"+urllib.parse.quote(PH[k]["f"].replace(" ","_"))+f"?width={w}"
def pdesc(k): return "" if "d" in PH[k] else "https://commons.wikimedia.org/wiki/File:"+urllib.parse.quote(PH[k]["f"].replace(" ","_"),safe="()_.,-")
FK={"morro-da-igreja":{"Melhor horário":"Manhã, no horário agendado","Cuidados":"Agendar no ICMBio antes. Sem pets e sem drones","Esforço":"Leve a moderado"},
"cascata-veu-de-noiva":{"Melhor horário":"Cedo, antes do almoço","Cuidados":"Compre online: sai R$ 10 mais barato","Esforço":"Leve: a 1ª queda fica a 150 m, com escadas um pouco íngremes"},
"gruta-nossa-senhora-de-lourdes":{"Melhor horário":"Qualquer hora, das 8h às 17h30","Cuidados":"Não é mais gratuita","Esforço":"Leve"},
"serra-do-corvo-branco":{"Melhor horário":"Perto das 12h, quando a luz entra na fenda","Cuidados":"Confira o andamento da obra. Com chuva forte, evite: há risco de deslizamento","Esforço":"Leve (de carro)"},
"cascata-do-avencal-parque-mundo-novo":{"Esforço":"Fácil: cerca de 500 m"},
"morro-do-campestre":{"Esforço":"Leve, com 127 degraus","Melhor horário":"Fim da tarde"},
"abrigo-1500-cachoeira-rio-dos-bugres":{"Cuidados":"Prefira 4x4, principalmente com chuva (carro comum consegue). Reserve pelo WhatsApp. Fechado em 24 e 25/12","Esforço":"Trilha curta, cerca de 1,9 km"}}
BASIC={
"guardiao-do-avencal":{"Horário":"Confirme horário e valor com o parque","Instagram":"guardiaodoavencal"},
"salto-de-pendulo":{"Horário":"Agende. Quarta 11h às 17h; quinta a domingo 9h às 12h e 13h às 17h; fechado segunda e terça (Google Maps, confirme)","Telefone":"(48) 99151-1234","Instagram":"saltodependulo"},
"morro-da-igreja":{"Horário":"Mirante das 8h às 18h","Onde retirar o ingresso":"Sede do Parque Nacional, Av. Pedro Bernardo Warmling, 1542 (o mirante fica em outro local)","Telefone":"(49) 3278-4994 (Parque Nacional São Joaquim)"},
"cascata-veu-de-noiva":{"Horário":"Todos os dias, das 8h30 às 18h","Telefone":"(49) 99135-2121","Instagram":"cascataveudenoiva"},
"gruta-nossa-senhora-de-lourdes":{"Horário":"Todos os dias, das 8h às 17h30","Instagram":"grutanossasenhoradelourdes_"},
"serra-do-corvo-branco":{"Horário":"Rodovia estadual (SC-370): sem horário de funcionamento. Obra em andamento"},
"cascata-do-avencal-parque-mundo-novo":{"Horário":"Todos os dias, das 8h às 17h30","Telefone":"(49) 99129-9991","Instagram":"parquemundonovo"},
"eco-parque-cachoeira-papua":{"Horário":"Site oficial: 9h às 17h (topo) e 8h30 às 17h30 (FAQ). Confirme","Telefone":"(49) 99183-1334","Instagram":"cachoeirapapua"},
"morro-do-campestre":{"Horário":"Todos os dias, das 9h às 18h (Google Maps)","Instagram":"morro.docampestre"},
"abrigo-1500-cachoeira-rio-dos-bugres":{"Horário":"Reserve antes pelo WhatsApp. Fechado em 24 e 25/12","Veículo":"Prefira 4x4, principalmente com chuva. Carro comum também consegue chegar","Telefone":"(49) 99180-9621","Instagram":"abrigo1500"},
}
SITEL={"cascata-veu-de-noiva":"https://urubiciveudenoiva.com.br/","gruta-nossa-senhora-de-lourdes":"https://www.instagram.com/grutanossasenhoradelourdes_/","cascata-do-avencal-parque-mundo-novo":"https://parquemundonovooficial.com.br/","eco-parque-cachoeira-papua":"https://cachoeirapapua.com.br/","morro-do-campestre":"https://ingressos.parquemorrodocampestre.com.br/","abrigo-1500-cachoeira-rio-dos-bugres":"https://www.instagram.com/abrigo1500/","guardiao-do-avencal":"https://www.instagram.com/guardiaodoavencal/","salto-de-pendulo":"https://www.saltodependulo.com.br/","morro-da-igreja":"https://www.gov.br/icmbio/pt-br/assuntos/unidade-de-conservacao/unidades-de-biomas/mata-atlantica/lista-de-ucs/parna-de-sao-joaquim/agendamento/agendamento-de-visitas"}
# Fichas vivas: dados/negocios/<slug>.json sobrescrevem os dados fixos
import glob as _glob
CONF_S={}; MUD={}; FONTES={}
VINS=[];RESTD={};POUS=[]
for _f in sorted(_glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","dados","negocios","*.json"))):
    _d=json.load(open(_f,encoding="utf-8")); _s=_d["slug"]
    if _d.get("tipo")=="vinicola": VINS.append(_d); continue
    if _d.get("tipo")=="restaurante": RESTD[_d["nome"]]=_d; continue
    if _d.get("tipo")=="pousada": POUS.append(_d); continue
    A=[(_s,_d["nome"],_d["entrada"],_d["detalhes"],_d["fonte"],_d["coord"],_d["resumo"]) if a[0]==_s else a for a in A]
    BASIC[_s]=_d.get("basico",{}); FK[_s]=_d.get("ficha",{})
    CONF_S[_s]=_d.get("conferido",CONF); MUD[_s]=_d.get("mudancas",[]); FONTES[_s]=_d.get("fontes",{})
def MUDBOX(s):
    # Historico de mudancas fica so no JSON (registro interno), nao aparece para o visitante.
    return ""
def basic(s):
    d=BASIC.get(s,{});o=""
    for k,v in d.items():
        if k=="Instagram": o+=f'<dt>Instagram</dt><dd><a rel="noopener" target="_blank" href="https://www.instagram.com/{v}/">@{e(v)}</a></dd>'
        else: o+=f"<dt>{k}</dt><dd>{e(v)}</dd>"
    return o
def gmaps(n): return "https://www.google.com/maps/search/?api=1&query="+urllib.parse.quote(n+" Urubici SC")
def ficha(s,pr,rota):
    d=FK.get(s,{})
    def c(k,v,t=False): return f'<div class="fc{" tbc" if t else ""}"><span>{k}</span><b>{e(v) if v else "a confirmar"}</b></div>'
    rr=f"Rota {rota}" if rota else "Rota própria"
    return '<div class="ficha">'+c("Quanto custa",pr)+c("Rota",rr)+c("Melhor horário",d.get("Melhor horário"),"Melhor horário" not in d)+c("Esforço",d.get("Esforço"),"Esforço" not in d)+c("Cuidados",d.get("Cuidados"),"Cuidados" not in d)+c("Se chover","a confirmar",True)+'</div>'
def LOCK(s,n):
    return '<div class="lock"><span class="tag">GUIA · EM BREVE</span><h2>As dicas de '+e(n)+' ficam no Guia</h2><p>Aqui no portal você vê o básico: entrada, horário, contato e mapa. As dicas ficam no Guia:</p><ul><li>Qual visitar primeiro e quais juntar no mesmo dia</li><li>Regras, quem paga menos e como chegar</li><li>Roteiros prontos por dia</li><li>Plano B para dia de chuva</li></ul><a class="btn" href="/pre-venda/">Ver como fica no Guia</a><a class="btn sec" href="/pre-venda/">Conhecer o Guia</a></div>'
def credit(k):
    if "d" in PH[k]: return "Foto: "+e(PH[k]["a"])
    if "u" in PH[k]: return f'Foto: <a rel="noopener" target="_blank" href="{PH[k]["site"]}">{e(PH[k]["a"])}</a>'
    return f'Foto: {e(PH[k]["a"])} / <a rel="noopener" target="_blank" href="{pdesc(k)}">Wikimedia Commons</a>, {PH[k]["l"]}'
def fig(k,alt,w=1200,cls="",eager=False):
    return f'<figure class="fig {cls}"><img {"fetchpriority=high" if eager else "loading=lazy"} alt="{e(alt)}" src="{pu(k,w)}"><figcaption>{credit(k)}</figcaption></figure>'
def thumb(k,alt,w=700):
    return f'<img loading="lazy" alt="{e(alt)}" src="{pu(k,w)}">'

GAL={"eco-parque-cachoeira-papua":[("https://cachoeirapapua.com.br/storage/38/6aa414ea1df47.webp","Ponte suspensa entre araucárias no Eco Parque Cachoeira do Papuã"),("https://cachoeirapapua.com.br/storage/45/6aa41d6ccb15c.webp","Arvorismo kids no Eco Parque Cachoeira do Papuã")]}
def gal(s):
    if s not in GAL: return ""
    return '<div class="two" style="margin:18px 0">'+"".join(f'<figure class="fig"><img loading="lazy" alt="{e(a)}" src="{u}"><figcaption>Foto: <a rel="noopener" target="_blank" href="https://cachoeirapapua.com.br/">Eco Parque Cachoeira do Papuã (divulgação)</a></figcaption></figure>' for u,a in GAL[s])+'</div>'
NOMES={a[0]:a[1] for a in A}
PRECO={a[0]:a[2] for a in A}
DET={a[0]:a[3] for a in A}

CSS="""
.pgrid{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin:18px 0}.pgrid .box{margin:0;padding:12px;font-size:.88rem}.pgrid .box h2{font-size:1.05rem}.pgrid .fig{margin:0 0 8px}.art .pgrid .fig img{width:100%;aspect-ratio:4/3;object-fit:cover;display:block}.pgrid .box{display:flex;flex-direction:column}.pgrid .box h2{min-height:2.6em;margin:0 0 8px;line-height:1.25}.pgrid dl{font-size:.8rem;display:block;margin:10px 0;padding:8px 0}.pgrid dt{margin:8px 0 2px;font-size:.68rem}.pgrid dd{margin:0;overflow-wrap:anywhere}.pgrid .btn{display:block;text-align:center;margin:8px 0 4px}.pgrid .box>p:has(.btn){margin:auto 0 6px}.pgrid .mini{font-size:.72rem;line-height:1.4}.pgrid .box>p.mini:last-child{min-height:5.6em;margin-bottom:0}@media(max-width:900px){.pgrid{grid-template-columns:repeat(2,1fr)}}@media(max-width:560px){.pgrid{grid-template-columns:1fr}}
:root{--ink:#1c2a22;--paper:#fdfbf6;--soft:#f3efe3;--line:#e3ddd0;--g:#123d2c;--gl:#e8f0ea;--mut:#5a6b60;--y:#f5c542}
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:Inter,system-ui,sans-serif;background:var(--paper);color:var(--ink);line-height:1.6;-webkit-font-smoothing:antialiased}
a{color:inherit}.wrap{max-width:1100px;margin:0 auto;padding:0 20px}
h1,h2,h3,.serif{font-family:"Playfair Display",Georgia,serif;line-height:1.15;font-weight:800}
.topbar{border-bottom:1px solid var(--line);font-size:12px;color:var(--mut);padding:7px 0}
.topbar .wrap{display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap}.topbar a{text-decoration:none;margin-left:14px}.topbar a:hover{text-decoration:underline}
.mast{text-align:center;padding:22px 0 14px}.mast a{text-decoration:none}
.mast .logo{font-family:"Playfair Display",Georgia,serif;font-weight:900;font-size:clamp(38px,8vw,72px);letter-spacing:-1px;line-height:1}
.mast .logo i{font-style:normal;color:var(--g)}
.mast p{font-size:11px;letter-spacing:.28em;text-transform:uppercase;color:var(--mut);margin-top:8px}
nav.main{border-top:3px solid var(--ink);border-bottom:1px solid var(--ink);position:sticky;top:0;background:var(--paper);z-index:5}
nav.main .wrap{display:flex;justify-content:center;gap:4px 26px;flex-wrap:wrap;padding-top:10px;padding-bottom:10px}
nav.main a{font-size:13px;font-weight:700;text-transform:uppercase;letter-spacing:.06em;text-decoration:none}nav.main a:hover{color:var(--g)}
main{padding:28px 0 56px}
.kick{font-size:11px;font-weight:800;letter-spacing:.14em;text-transform:uppercase;color:var(--g)}
.fig{margin:0}.fig img{display:block;width:100%;height:auto;aspect-ratio:3/2;object-fit:cover;background:var(--soft)}
.fig figcaption{font-size:11px;color:var(--mut);padding-top:5px}.fig figcaption a{color:var(--mut)}
.lead-grid{display:grid;grid-template-columns:2fr 1fr;gap:34px;padding-bottom:30px;border-bottom:1px solid var(--line)}
.lead h1{font-size:clamp(30px,4.6vw,48px);margin:8px 0 10px}.lead .deck{font-size:19px;color:#333;margin-bottom:12px}
.lead .fig img{aspect-ratio:16/9}.more{font-size:13px;font-weight:700;color:var(--g);text-decoration:none}.more:hover{text-decoration:underline}
.side h2,.sec-h h2{font-size:13px;font-family:Inter,sans-serif;text-transform:uppercase;letter-spacing:.14em;font-weight:800}
.side h2{border-top:3px solid var(--ink);padding-top:8px;margin-bottom:6px}
.ag{list-style:none}.ag li{border-bottom:1px solid var(--line);padding:11px 0;display:grid;grid-template-columns:54px 1fr;gap:12px}
.ag .d{background:var(--ink);color:#fff;text-align:center;padding:5px 0;font-weight:800;line-height:1.1}.ag .d b{display:block;font-size:20px}.ag .d span{font-size:10px;letter-spacing:.1em;text-transform:uppercase}
.ag a{text-decoration:none;font-weight:700;font-size:15px;line-height:1.3;display:block}.ag a:hover{color:var(--g)}.ag small{color:var(--mut);font-size:12px}
.sec{margin-top:34px}.sec-h{display:flex;justify-content:space-between;align-items:baseline;border-top:3px solid var(--ink);padding:8px 0 14px}
.row3{display:grid;grid-template-columns:repeat(3,1fr);gap:26px}
.story h3{font-size:21px;margin:8px 0 6px}.story h3 a{text-decoration:none}.story h3 a:hover{color:var(--g)}.story p{font-size:14px;color:#444}
.story .fig img{aspect-ratio:3/2}
.cards{display:grid;grid-template-columns:repeat(4,1fr);gap:22px 20px}
.card a{text-decoration:none;display:block}.card .ph{display:block;aspect-ratio:4/3;overflow:hidden;background:var(--soft)}.card img{width:100%;height:100%;object-fit:cover;display:block;transition:transform .3s}.card a:hover img{transform:scale(1.04)}
.card .ph.nophoto{display:flex;align-items:center;justify-content:center;background:var(--gl);color:var(--g);font-family:"Playfair Display",serif;font-weight:900;font-size:44px}
.card b{display:block;font-family:"Playfair Display",Georgia,serif;font-size:18px;line-height:1.2;margin:8px 0 3px}.card span.p{font-size:13px;color:var(--mut)}
.nums{display:grid;grid-template-columns:repeat(4,1fr);border:1px solid var(--line);background:var(--soft)}
.nums div{padding:18px;border-right:1px solid var(--line)}.nums div:last-child{border:0}.nums .v{font-family:"Playfair Display",serif;font-weight:900;font-size:32px;color:var(--g)}.nums .k{font-size:12px;color:var(--mut)}
.band{background:var(--gl);border-left:5px solid var(--g);padding:20px 22px}.band h3{font-size:24px;margin-bottom:6px}.band p{max-width:720px}
.two{display:grid;grid-template-columns:1fr 1fr;gap:26px}
.art h1{font-size:clamp(32px,5vw,52px);margin:8px 0 10px}.art .lead2{font-size:20px;color:#333;margin-bottom:6px}.by{font-size:12px;color:var(--mut);padding:10px 0;border-top:1px solid var(--line);border-bottom:1px solid var(--line);margin:14px 0 20px}
.art{max-width:820px;margin:0 auto}.art .fig img{aspect-ratio:16/9}
.art h2{font-size:26px;margin:28px 0 8px}.art p{margin:10px 0}.art ul{margin:10px 0 10px 22px}
dl{display:grid;grid-template-columns:150px 1fr;align-items:baseline;gap:10px 16px;margin:22px 0;border-top:3px solid var(--ink);border-bottom:1px solid var(--line);padding:16px 0}dt{margin:0;line-height:1.4;color:var(--mut);font-size:13px;font-weight:700;text-transform:uppercase;letter-spacing:.06em}
.box{background:var(--soft);border-left:5px solid var(--g);padding:16px 20px;margin:22px 0}.box h2{margin:0 0 6px!important;font-size:22px!important}
.btn{display:inline-block;background:var(--ink);color:#fff;padding:10px 18px;font-weight:700;font-size:14px;text-decoration:none;margin:6px 8px 0 0}.btn:hover{background:var(--g)}
.gbar{background:#123d2c;color:#fff;border-bottom:4px solid #f5c542}.gw{max-width:1100px;margin:0 auto;padding:12px 18px;display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap}.gbrand{font:800 24px "Playfair Display",serif;color:#fff;text-decoration:none}.gbrand i{font-style:normal;color:#f5c542}.gbrand span{font:800 10px Inter,sans-serif;letter-spacing:.1em;background:#f5c542;color:#111;padding:3px 7px;margin-left:10px;vertical-align:middle}.gback{color:#fff;font:600 14px Inter,sans-serif;text-decoration:none;border:1px solid rgba(255,255,255,.5);padding:7px 12px}.gback:hover{background:#f5c542;color:#111}.lock{border:2px solid #123d2c;background:#fbf6e9;padding:16px 18px;margin:18px 0}.lock h2{margin:0 0 6px;font-size:20px}.lock ul{margin:8px 0 12px 18px}.lock li{color:#777;filter:blur(3.5px);user-select:none}.lock .tag,.gr .tag{display:inline-block;background:#f5c542;color:#111;font:800 11px Inter;letter-spacing:.08em;padding:3px 8px;margin-bottom:8px}.gr{background:#123d2c;color:#fff;text-align:center;padding:10px;font:700 13px Inter;letter-spacing:.04em}.gr a{color:#f5c542}.two{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin:18px 0}@media(max-width:700px){.two{grid-template-columns:1fr}}.two>div{border:1px solid #ccc;padding:14px 16px}.two .g{border:2px solid #123d2c}
.btn.sec{background:transparent;color:var(--ink);border:2px solid var(--ink)}.btn.sec:hover{background:var(--ink);color:#fff}
.mini{color:var(--mut);font-size:13px}.lead{font-size:19px;color:#333}
h1.pg{font-size:clamp(32px,5vw,50px);margin:6px 0 10px}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:0;margin:18px 0;border:1px solid var(--line)}.kpi{padding:16px;border-right:1px solid var(--line);background:var(--soft)}
.kpi .k{color:var(--mut);font-size:12px}.kpi .v{font-family:"Playfair Display",serif;font-size:32px;font-weight:900;color:var(--g);margin:2px 0}.kpi .s{color:var(--mut);font-size:12px}
.bars{display:grid;gap:10px;margin:14px 0}.br .t{display:flex;justify-content:space-between;font-size:14px}.bar{height:9px;margin-top:4px;background:var(--g)}
.ev{display:grid;grid-template-columns:260px 1fr;gap:22px;padding:22px 0;border-bottom:1px solid var(--line)}.ev img{width:100%;aspect-ratio:3/2;object-fit:cover;display:block;background:var(--soft)}
.ev h2{font-size:26px;margin:4px 0 6px}
footer{background:var(--ink);color:#bbb;padding:30px 0;font-size:12.5px;line-height:1.7;margin-top:30px}footer a{color:#ddd}footer h4{color:#fff;font-size:13px;text-transform:uppercase;letter-spacing:.12em;margin-bottom:8px}
@media(max-width:900px){.lead-grid{grid-template-columns:1fr}.cards{grid-template-columns:repeat(2,1fr)}.row3{grid-template-columns:1fr}.nums{grid-template-columns:repeat(2,1fr)}.two{grid-template-columns:1fr}.ev{grid-template-columns:1fr}}
@media(max-width:560px){dl{grid-template-columns:1fr}.nums div{border-bottom:1px solid var(--line)}}
/* identidade Dicas Urubici: preto e amarelo, fundo claro */
:root{--ink:#1c2a22;--paper:#fdfbf6;--soft:#f3efe3;--line:#e3ddd0;--g:#123d2c;--gl:#e8f0ea;--mut:#5a6b60;--y:#f5c542}
body{background:#fff}
nav.main{background:#fff;border-top-color:#111;border-bottom:3px solid #f5c542}
.btn{background:#f5c542;color:#111}.btn:hover{background:#123d2c;color:#f5c542}
.btn.sec{background:transparent;color:#111;border-color:#111}.btn.sec:hover{background:#123d2c;color:#fff}
.ag .d{background:#123d2c;color:#f5c542}
footer{background:#123d2c;color:#cfe0d5}footer a{color:#ddd}footer h4{color:#f5c542}
.lead,.lead .deck,.art .lead2{color:#222}.story p{color:#444}
.fig img{background:#f7f5ef}
.ficha{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:10px;margin:18px 0}
.fc{border:1px solid var(--line);padding:11px 14px}.fc span{display:block;font-size:11px;font-weight:800;letter-spacing:.12em;text-transform:uppercase;color:var(--g)}.fc b{display:block;font-size:15px;line-height:1.4;margin-top:3px;font-weight:700}.fc.tbc b{color:var(--mut);font-weight:500;font-style:italic}
.tbl{display:block;overflow-x:auto;width:100%;border-collapse:collapse;margin:14px 0;font-size:14px}.tbl th,.tbl td{text-align:left;padding:9px 12px;border-bottom:1px solid var(--line);vertical-align:top}.tbl th{font-size:11px;letter-spacing:.1em;text-transform:uppercase;color:var(--g)}
.lock li{color:#333}.lock h3,.lock p{color:#111}.lock .btn.sec{color:#111;border-color:#111}
.sos{background:rgba(198,40,40,.14);border-left:5px solid #e53935;color:var(--ink);padding:14px 18px;margin:18px 0;font-size:16px}
.two2{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin:14px 0}.two2 .box{margin:0}.two2 .box h3{margin:0 0 6px}@media(max-width:640px){.two2{grid-template-columns:1fr}}
.art ol{margin:10px 0 10px 22px}.art li{margin:6px 0}.art h3{font-size:18px;margin:16px 0 4px}
/* a11y e celular (auditoria 05/12) */
.skip{position:absolute;left:-9999px;top:0;background:#f5c542;color:#000;padding:10px 14px;font-weight:700;z-index:99999}.skip:focus{left:8px;top:8px}
nav.main a{display:inline-block;padding:8px 2px}
a:focus-visible,button:focus-visible,input:focus-visible,select:focus-visible,textarea:focus-visible{outline:3px solid #f5c542;outline-offset:2px}
@media(max-width:700px){nav.main{position:static}nav.main .wrap{flex-wrap:nowrap;overflow-x:auto;justify-content:flex-start;gap:0 18px;padding-left:16px;padding-right:16px;scrollbar-width:none}nav.main a{white-space:nowrap;padding:12px 2px}}
/* menu agrupado, aviso do guia e botoes do heroi (10/12) */
nav.main .dd{position:relative;display:inline-block}
nav.main .dd>a::after{content:"";display:inline-block;margin-left:6px;border:4px solid transparent;border-top-color:currentColor;border-bottom:0;vertical-align:middle}
nav.main .dm{display:none;position:absolute;left:0;top:100%;min-width:190px;background:var(--paper);border:1px solid var(--line);border-top:3px solid #f5c542;padding:6px 0;z-index:10;box-shadow:0 8px 20px rgba(0,0,0,.35)}
nav.main .dd:hover .dm,nav.main .dd:focus-within .dm{display:block}
nav.main .dm a{display:block;padding:9px 16px;white-space:nowrap}
nav.main a.navg{font-size:12px;font-weight:500;text-transform:none;letter-spacing:0;font-style:italic;color:var(--mut)}
.hero-cta{margin:14px 0 8px}
.btn.big{background:#f5c542;color:#111;font-size:18px;padding:16px 30px;margin:6px 12px 6px 0}.btn.big:hover{background:#123d2c;color:#f5c542}
.btn.sec.big{background:transparent;color:var(--ink);border:2px solid var(--ink);font-size:16px;padding:14px 26px}.btn.sec.big:hover{background:var(--ink);color:var(--paper)}
@media(max-width:700px){nav.main .dd,nav.main .dm,nav.main .dd:hover .dm,nav.main .dd:focus-within .dm{display:contents}nav.main .dd>a::after{content:none}nav.main .dm a{padding:12px 2px}nav.main .dm a.dup{display:none}}
/* preto e amarelo: destaques */
.mast .logo i{background:#f5c542;padding:0 .12em}
.kick{background:#f5c542;color:#111;padding:2px 8px;display:inline-block}
.card .ph.nophoto{background:#fff3b0;color:#111}
.band,.box{border-left-color:#f5c542}
.nums .v,.kpi .v{color:#111}
.bar{background:#f5c542}
/* acabamento (auditoria reel 20/12): scroll suave, transicoes, toque, menu, footer grande */
html{scroll-behavior:smooth}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}.btn,.btn.sec,.btn.big,.btn.sec.big{transition:none}}
.btn,.btn.sec,.btn.big,.btn.sec.big{transition:background-color .2s,color .2s,border-color .2s,transform .1s}
.btn:active,.btn.sec:active,.btn.big:active,.btn.sec.big:active{transform:scale(.97)}
nav.main a{transition:background-color .2s,color .2s}
nav.main a:hover{background:#f5c542;color:#111}
nav.main .dm a:hover{background:#f5c542;color:#111}
footer .fbrand{font-family:"Playfair Display",Georgia,serif;font-weight:900;font-size:clamp(40px,7vw,72px);line-height:1;letter-spacing:-1px;color:#fff;margin-bottom:14px}
footer .fbrand i{font-style:normal;background:#f5c542;color:#111;padding:0 .12em}
/* rodada 3: animacao leve de entrada, sem pesar no celular */
@keyframes fadeUp{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}
main .sec,main .lead-grid,main .art>*{animation:fadeUp .45s ease both}
.lead .fig{overflow:hidden}.lead .fig img{animation:heroZoom 14s ease-in-out infinite alternate}
@keyframes heroZoom{from{transform:scale(1)}to{transform:scale(1.05)}}
@media(prefers-reduced-motion:reduce){main .sec,main .lead-grid,main .art>*,.lead .fig img{animation:none}}
"""

DIAS=["segunda-feira","terça-feira","quarta-feira","quinta-feira","sexta-feira","sábado","domingo"]
MESES=["janeiro","fevereiro","março","abril","maio","junho","julho","agosto","setembro","outubro","novembro","dezembro"]
hoje=datetime.date.today()
DATA=f"{DIAS[hoje.weekday()]}, {hoje.day} de {MESES[hoje.month-1]} de {hoje.year}"

GBAR='''<div class="gbar"><div class="gw"><a class="gbrand" href="/guia/">Guia <i>Dicas Urubici</i><span>ACESSO PAGO</span></a><a class="gback" href="/">← Voltar ao portal (grátis)</a></div></div>'''
PIXEL=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"pixel.html")).read()
def page(path,title,desc,body,schema=None,og=None):
    robots='<meta name="robots" content="noindex">' if (NOINDEX or path.startswith("guia/")) else ''
    HEAD=f'<header aria-label="Cabeçalho do site">{GBAR}</header>' if path.startswith("guia/") else f'''<header aria-label="Cabeçalho do site"><div class="topbar"><div class="wrap"><span>{DATA} · Urubici, Serra Catarinense (SC)</span><span><a href="/pre-venda/">Guia Dicas Urubici: em breve</a><a href="/gastronomia/">Cupom de desconto</a></span></div></div>
<div class="mast"><a href="/"><div class="logo">Dicas <i>Urubici</i></div></a><p>Turismo e serviço na Serra Catarinense</p></div></header>
<nav class="main" aria-label="Menu principal"><div class="wrap"><a href="/">Início</a><div class="dd"><a href="/noticias/">Notícias e agenda</a><div class="dm"><a class="dup" href="/noticias/">Notícias</a><a href="/eventos/">Agenda</a></div></div><div class="dd"><a href="/o-que-fazer-em-urubici/">O que fazer</a><div class="dm"><a href="/atrativos/">Atrativos</a><a href="/atividades/">Atividades</a><a href="/vinicolas/">Vinícolas</a><a href="/gastronomia/">Onde comer</a><a href="/com-quem-ir/">Com quem ir</a></div></div><div class="dd"><a href="/#planeje">Planejar</a><div class="dm"><a href="/onde-ficar/">Onde ficar</a><a href="/como-chegar/">Como chegar</a><a href="/utilidades/">Utilidades</a></div></div><a href="/observatorio/">Observatório</a><a class="navg" href="/pre-venda/">Guia: em breve</a></div></nav>'''
    canon=SITE+"/"+path.replace("index.html","")
    og=og or pu("hero",1200)
    ld=""
    if not path.startswith("guia/"):
        extra=[] if schema is None else (schema if isinstance(schema,list) else [schema])
        main=next((x["@id"] for x in extra if x.get("@type") in ("TouristAttraction","Article")),None)
        wp={"@type":"WebPage","@id":canon+"#webpage","url":canon,"name":title,"description":desc,"inLanguage":"pt-BR","dateModified":iso(lm(path)),"author":AUTOR,"isPartOf":{"@id":WEB_ID},**({"mainEntity":{"@id":main}} if main else {})}
        nodes=[wp]
        if path=="index.html":
            nodes+=[{"@type":"WebSite","@id":WEB_ID,"url":SITE+"/","name":"Dicas Urubici","inLanguage":"pt-BR","publisher":{"@id":ORG_ID}},
                    {"@type":"Organization","@id":ORG_ID,"name":"Dicas Urubici","url":SITE+"/","logo":SITE+"/img/logo.png","email":"dicasurubici@gmail.com","sameAs":["https://www.instagram.com/dicas.urubici/"]}]
        else: nodes.append(crumbs(path,title))
        ld='<script type="application/ld+json">'+json.dumps({"@context":"https://schema.org","@graph":nodes+extra},ensure_ascii=False)+'</script>'
    ftr=f'<p style="margin-top:8px">Por {AUTOR_NOME} · Atualizado em <time datetime="{iso(lm(path))}">{lm(path)}</time>. Fontes oficiais usadas: <a rel="noopener" target="_blank" href="https://www.urubici.sc.gov.br/">Prefeitura de Urubici</a>, <a rel="noopener" target="_blank" href="https://noticias.sc.gov.br/">Governo de SC</a> e <a rel="noopener" target="_blank" href="https://www.gov.br/icmbio/">ICMBio</a>.</p>' if not path.startswith("guia/") else ""
    if og.startswith("/"): og=SITE+og
    ogd='<meta property="og:image:width" content="1400"><meta property="og:image:height" content="1400">' if og.endswith("/img/serra-do-corvo-branco.jpg") else ''
    ogi=f'<meta property="og:image" content="{og}">{ogd}<meta property="og:type" content="website"><meta property="og:site_name" content="Dicas Urubici"><meta property="og:locale" content="pt_BR"><meta property="og:url" content="{canon}"><meta name="twitter:card" content="summary_large_image">'
    t=f'''<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}">{robots}<link rel="canonical" href="{canon}"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">{ogi}
<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700;800;900&family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet"><link rel="icon" href="/img/avatar.jpg"><link rel="apple-touch-icon" href="/img/avatar.jpg"><link rel="stylesheet" href="/portal.css?v=20261227a">{ld}{PIXEL}</head><body><a class="skip" href="#conteudo">Pular para o conteúdo</a>
{HEAD}
<main id="conteudo"><div class="wrap">{body}</div></main>
<footer aria-label="Rodapé do site"><div class="wrap"><p class="fbrand">Dicas <i>Urubici</i></p><p>Feito pelo Henrique e pela Camila, que moram em Urubici e contam o que vale a pena aqui.</p><p><a href="/privacidade/">Privacidade e cookies</a></p><p>Valores, horários e regras conferidos nas fontes oficiais, com a data da conferência em cada página, e sujeitos a mudança: confirme antes de ir. A Serra Bela Eco Pousada pertence ao criador do Dicas.</p><p style="margin-top:8px">Fotos de atrativos: Wikimedia Commons, licenças CC BY e CC BY-SA, com autoria em cada legenda. Fotos de eventos: divulgação dos organizadores e do portal urubici.com.br.</p>{ftr}</div></footer><script src="/t.js"></script></body></html>'''
    full=os.path.join(OUT,path);os.makedirs(os.path.dirname(full),exist_ok=True);open(full,"w").write(t)

os.makedirs(OUT,exist_ok=True);open(os.path.join(OUT,"portal.css"),"w").write(CSS)
urls=["","guia/","atrativos/","atividades/","gastronomia/","vinicolas/","onde-ficar/","observatorio/","eventos/"]


P="https://www.urubici.sc.gov.br"
NEWS=[
("27/12/2026","Turismo","Morro da Igreja no Ano Novo: reservas abrem segunda, 28/12, após as 8h30","Para o feriadão de Ano Novo, as reservas do Morro da Igreja (01, 02 e 03/01/2027, manhã ou tarde) só já estão abertas (abriram na segunda, 28/12, após as 8h30), no sistema de agendamento do ICMBio. A visita é gratuita, com um formulário por veículo. Reserve só um dia e um turno: vale a primeira reserva e a segunda é cancelada automaticamente. Depois de reservar, o ingresso físico é retirado na sede do Parque Nacional, na Av. Pedro Bernardo Warmling, 1542, em Urubici. Telefone e WhatsApp não reservam. Na nossa página do Morro da Igreja explicamos como funciona e deixamos o link oficial do ICMBio.","ICMBio (agendamento oficial), conferido em 27/12/2026","https://dicasurubici.com/atrativos/morro-da-igreja/","/img/morro-da-igreja-pedra-furada.jpg","Daniel Delli, Wikimedia Commons (CC BY-SA 3.0)"),
("22/12/2026","Região","Urubici inaugura balança rodoviária digital na SC-370","Segundo a Prefeitura, a balança fica no Posto Baldessar, na SC-370 (rodovia de acesso ao Corvo Branco), pesa até 100 t, funciona 24 horas e é gratuita. Foi feita com R$ 259 mil de recursos federais e atende agricultores e transportadores de carga.","Prefeitura de Urubici",P+"/noticias/857-urubici-inaugura-balanca-rodoviaria-digital-com-funcionamento-em-tempo-integral","https://www.urubici.sc.gov.br/source/noticia/imagem/img-0449-20261222144035-3d54e6.webp"),
("21/12/2026","Obras","Corvo Branco inaugurada: números da obra e o que há para o visitante","Segundo a Prefeitura e o Governo de SC, a cerimônia de domingo (20/12) reuniu mais de 10 mil pessoas. A obra custou mais de R$ 56 milhões em 9,4 km: 2,6 km de concreto na serra e 6,8 km de asfalto nas ligações da SC-370. A serra sobe 470 m em 2,6 km. Há nova sinalização, barreiras de proteção, estacionamentos, mirantes e trechos de ciclovia. Restrição permanente: veículos com mais de 10 m e/ou 16 t de PBT não passam.","Prefeitura de Urubici (com SecomGOVSC)",P+"/noticias/856-inauguracao-da-serra-do-corvo-branco-marca-momento-historico-para-urubici-e-grao-para","https://www.urubici.sc.gov.br/source/noticia/imagem/55719421301-0f09809fe4-o-20261221173826-829f0d.webp"),
("21/12/2026","Turismo","Natal em Urubici: reservas do Morro da Igreja abertas e o que muda no feriadão","As reservas do Morro da Igreja para 25, 26 e 27/12 abriram nesta segunda, 21/12, após as 8h30, na página oficial do ICMBio: grátis, um formulário por veículo, uma data e um turno só (reservar dois cancela a segunda), com retirada do ingresso físico na sede do parque em Urubici. No feriadão: a Cascata Véu de Noiva fecha no dia 25/12; o elevador panorâmico do Parque Mundo Novo (Avencal) está em manutenção desde 14/12, sem promessa de volta no Natal; a Serra do Corvo Branco está aberta e pavimentada nos dois sentidos, sem veículos acima de 10 m e/ou 16 t. A previsão (weather.com, 21/12) é de calor com pancadas à tarde, mais fortes no domingo 27: prefira os passeios de manhã e leve capa de chuva. Funcionamento de parques e restaurantes no dia 25 não confirmado: confirme antes de ir.","ICMBio (agendamento oficial), conferido em 21/12/2026","https://www.gov.br/icmbio/pt-br/assuntos/unidade-de-conservacao/unidades-de-biomas/mata-atlantica/lista-de-ucs/parna-de-sao-joaquim/agendamento/agendamento-de-visitas","/img/morro-da-igreja-pedra-furada.jpg","Daniel Delli, Wikimedia Commons (CC BY-SA 3.0)"),
("20/12/2026","Obras","Serra do Corvo Branco inaugurada: trânsito liberado nos dois sentidos","A pavimentação da Serra do Corvo Branco foi inaugurada na manhã de domingo, 20/12, no pé da serra, em Grão-Pará. A partir das 16h de domingo, o trânsito está liberado nos dois sentidos entre Urubici e Grão-Pará, mantida a restrição permanente a veículos com mais de 10 m de comprimento e/ou acima de 16 t de PBT (Governo de SC, 19/12/2026).","Governo de SC (Notícias SC), 19/12/2026","https://noticias.sc.gov.br/inauguracao-da-serra-do-corvo-branco-e-adiada-para-o-domingo-dia-20/","/img/serra-do-corvo-branco.jpg"),
("19/12/2026","Obras","Corvo Branco: inauguração adiada para domingo, 20/12, às 10h","O Governo de SC adiou a inauguração da Serra do Corvo Branco de sábado (19/12, 18h) para domingo, 20/12, a partir das 10h, por previsão de chuva intensa na tarde e na noite de sábado. O show de Sérgio Reis com a Camerata Florianópolis também passou para a manhã de domingo, no pé da serra, em Grão-Pará. Trânsito no domingo: das 6h às 10h, sentido único Urubici → Grão-Pará; evento às 10h; ao término, por volta das 13h, sentido único Grão-Pará → Urubici até as 16h; a partir das 16h, trânsito normal nos dois sentidos. Não vale mais a abertura às 7h de domingo.","Governo de SC (Notícias SC), 19/12/2026","https://noticias.sc.gov.br/inauguracao-da-serra-do-corvo-branco-e-adiada-para-o-domingo-dia-20/","/img/serra-do-corvo-branco.jpg"),
("18/12/2026","Obras","Corvo Branco: horários de abertura e bloqueio no sábado da inauguração","Segundo o Governo de SC, no sábado, 19/12, a Serra fica aberta só no sentido Urubici das 13h às 18h e totalmente bloqueada das 18h até o fim do evento. Depois, até a meia-noite, abre só no sentido do evento para Urubici, para quem veio por esse lado. Da meia-noite às 7h de domingo fica bloqueada; a partir das 7h abre nos dois sentidos. A nota lembra que o trecho tem 9,4 km e que a obra encerra a espera de mais de 45 anos pela pavimentação.","Governo de SC (Notícias SC)","https://noticias.sc.gov.br/serra-do-corvo-branco-10-curiosidades-para-ler-antes-da-inauguracao-da-pavimentacao-de-um-dos-principais-cartoes-postais-de-sc/","/img/serra-do-corvo-branco.jpg"),
("16/12/2026","Obras","Corvo Branco: últimos retoques e regras para o dia da inauguração","Segundo o Governo de SC, a pista recebe pintura e placas, e o trecho ganhou postes e refletores. Sábado, 19/12, haverá cinco áreas de estacionamento nos dois lados da Serra, sem estacionar na rodovia, sem ambulantes e sem garrafas de vidro no evento. Quem chegar por Urubici volta por Urubici e quem chegar por Grão-Pará volta por Grão-Pará: não há cruzamento de rotas. Depois da inauguração, veículos com mais de 10 m ou 16 t ficam proibidos na Serra.","Governo de SC (Notícias SC)","https://noticias.sc.gov.br/serra-do-corvo-branco-entra-na-reta-final-de-preparativos-para-inauguracao-confira-as-orientacoes-para-o-evento/","/img/serra-do-corvo-branco.jpg"),
("12/12/2026","Turismo","Elevador panorâmico do Avencal entra em manutenção na segunda, 14/12","O elevador da Cascata do Avencal, no Parque Mundo Novo, funciona só até domingo, 13/12. A partir de segunda, 14/12, entra em manutenção e as vendas do elevador e do combo ficam suspensas. O parque continua aberto normalmente.","Parque Mundo Novo (site oficial)","https://dicasurubici.com/noticias/elevador-avencal-manutencao/","/img/cascata-do-avencal.jpg","Otávio Nogueira, Wikimedia Commons (CC BY 2.0)"),
("08/12/2026","Eventos","Show da reabertura do Corvo Branco será no pé da Serra, em Grão-Pará","A cerimônia de inauguração da pavimentação da Serra do Corvo Branco mudou para um espaço mais amplo no pé da Serra, às margens da SC-370, em Grão-Pará, a menos de 10 minutos do topo. A festa continua no sábado, 19 de dezembro, às 18h, com entrada gratuita. O show nacional de Sérgio Reis com a Camerata Florianópolis terá ainda os vencedores do Festival Santa Catarina Canta. A ideia do show dentro da fenda foi descartada por segurança: milhares de pessoas com uma saída só. O comunicado do Governo de SC de 10/12 detalha o trânsito: a estrutura (estacionamento, alimentação e banheiros) abre às 13h; a descida Urubici → Grão-Pará é em mão única das 13h às 18h, só para carros, motos e vans (sem ônibus nem micro-ônibus); a Serra fica interditada a partir das 18h, durante a cerimônia e os shows; o retorno Grão-Pará → Urubici só após cerca de 21h30. É proibido estacionar em toda a Serra no dia 19/12, com as vagas da fenda bloqueadas: vá direto aos estacionamentos oficiais no pé da serra. A obra, de 9,4 km e mais de R$ 56 milhões, era aguardada há décadas.","Governo de SC (Notícias SC), 08/12 e comunicado de 10/12/2026","https://noticias.sc.gov.br/com-expectativa-de-grande-publico-inauguracao-da-pavimentacao-da-serra-do-corvo-branco-muda-para-espaco-mais-amplo-no-pe-da-serra/","/img/serra-do-corvo-branco.jpg"),
("07/12/2026","Região","Urubici passa de mil castrações de cães e gatos em dois anos","Segundo a Prefeitura, o quarto mutirão da Gebea bateu o recorde de procedimentos em um único dia no município.","Prefeitura de Urubici",P+"/noticia/855/urubici-ultrapassa-mil-castracoes-de-caes-e-gatos-em-dois-anos",P+"/imagens_noticia/1796674548742.jpg"),
("25/11/2026","Obras","CASAN atualiza cronograma das obras de esgoto em Urubici","As obras de rede coletora seguem no Centro e nos bairros Nossa Senhora de Fátima e Baiano. A repavimentação de duas ruas está prevista para 18 de dezembro. Pode haver mudança temporária no trânsito: respeite a sinalização.","Notícias SC (Casan)","https://noticias.sc.gov.br/casan-atualiza-cronograma-das-obras-de-esgoto-em-urubici/","/img/urubici-centro.jpg"),
("20/11/2026","Obras","Serra do Corvo Branco passa de 90% da pavimentação","Segundo o Governo do Estado, faltam cerca de 150 metros de concretagem; depois vêm muros, barreiras e sinalização. O tráfego deve reabrir nas próximas semanas e a inauguração está marcada para 19 de dezembro, com show de Sérgio Reis e Camerata de Florianópolis.","Governo de SC (Notícias SC)","https://noticias.sc.gov.br/pavimentacao-da-serra-do-corvo-branco-ultrapassa-90-de-conclusao-e-ja-tem-data-para-inauguracao/","/img/serra-do-corvo-branco.jpg"),
("18/11/2026","Região","Urubici recebe encontro regional do Avança SC","Reunião promovida pela Amures ouviu setores da sociedade para definir propostas de desenvolvimento da Serra Catarinense.","Prefeitura de Urubici",P+"/noticia/853/urubici-recebe-encontro-regional-do-avanca-sc",P+"/imagens_noticia/1795020073343.jpeg"),
("16/11/2026","Turismo","Urubici apresenta atrativos a operadores no Festuris","O município levou seus atrativos a operadores de vários estados e participou de rodadas de negócios em uma das principais feiras de turismo do país.","Prefeitura de Urubici",P+"/noticia/852/urubici-abre-portas-para-novos-negocios-no-turismo-durante-o-festuris",P+"/imagens_noticia/1794859660753.jpg"),
("10/11/2026","Turismo","Urubici entre os principais destinos turísticos do Brasil","Segundo a Prefeitura, Urubici foi a cidade mais procurada para hospedagem na Serra Catarinense no inverno de 2026, com 54% das escolhas registradas.","Prefeitura de Urubici",P+"/noticia/849/muito-alem-do-frio:-urubici-conquista-espaco-entre-os-principais-destinos-turisticos-do-brasil",P+"/imagens_noticia/1794340352412.png"),
("09/11/2026","Eventos","Natal Iluminado 2026 começa com desfile natalino","O lançamento teve chegada do Papai Noel e acendimento das luzes de Natal.","Prefeitura de Urubici",P+"/noticia/848/urubici-celebra-natal-iluminado-2026-com-primeiro-desfile-natalino",P+"/imagens_noticia/1794254117806.png"),
("22/10/2026","Obras","Primeira rua do pacote de pavimentação recebe asfalto","A Rua Boanerges Pereira de Medeiros, onde fica o Hospital São José, abre o programa Urubici no Capricho, o maior de pavimentação da história do município.","Prefeitura de Urubici",P+"/noticia/846/primeira-rua-do-pacote-de-pavimentacao-recebe-asfalto-em-urubici",P+"/imagens_noticia/1792675142939.jpeg"),
("19/10/2026","Turismo","Urubici participa da FITPAR, no Paraguai","A participação na maior feira de turismo do Paraguai amplia parcerias com o trade internacional.","Prefeitura de Urubici",P+"/noticia/845/urubici-participa-da-fitpar-e-fortalece-lacos-com-o-turismo-paraguaio",P+"/imagens_noticia/1792433548725.png"),
("03/09/2026","Cultura","Fenatruta chega à 10ª edição","O Festival Nacional da Truta aconteceu de 4 a 6 de setembro, com música, gastronomia e Feira da Cidade.","Prefeitura de Urubici",P+"/noticia/839/fenatruta-chega-a-10%C2%AA-edicao-e-destaca-sabores-e-cultura-em-urubici",P+"/imagens_noticia/1788464772863.jpg"),
]
# Regra do Henrique (27/12/2026): noticia nunca sai sem foto.
_sem_foto=[n[2] for n in NEWS if not n[6]]
if _sem_foto: raise SystemExit("ERRO: noticia sem foto: "+", ".join(_sem_foto))
def ncard(n,big=False):
    d,cat,t,res,fonte,u,img=n[:7]; cred=n[7] if len(n)>7 else f"divulgação, {fonte}"
    im=f'<figure class="fig"><img loading="lazy" alt="{e(t)}" src="{img}"><figcaption>Foto: {e(cred)}</figcaption></figure>' if img else ''
    return f'<div class="story">{im}<span class="kick">{e(cat)} · {d}</span><h3><a rel="noopener" target="_blank" href="{u}">{e(t)}</a></h3><p>{e(res)}</p><p class="mini">Fonte: {e(fonte)}</p></div>'

# ---------- eventos ----------
def ev_img(u):
    return next((v for k,v in EXT.items() if u.endswith(k)),None)
def dia(d): return d[8:10].lstrip("0") or d[8:10], MESES[int(d[5:7])-1][:3].upper()

# ---------- paginas de atrativos ----------
cards="";cards_at=""
ATIV=["rancho-da-montanha","tirolesa-morro-da-igreja","salto-de-pendulo","utv-offroad-urubici","urubici-adventure","jardim-secreto-ville-de-france"]
for s,n,pr,det,fonte,coord,res in A:
    BASE="atividades" if s in ATIV else "atrativos";BNOME="Atividades turísticas" if s in ATIV else "Atrativos"
    lat,lon=coord.split(",") if coord else ("","")
    has=s in PH
    ticket=(f'<a class="btn" target="_blank" rel="noopener" href="{TK[s][0]}">Comprar ingresso online ({TK[s][1]})</a> ') if s in TK else ''
    if s in SITEL: ticket+=f'<a class="btn sec" target="_blank" rel="noopener" href="{SITEL[s]}">{"Agendar no site oficial do ICMBio" if s=="morro-da-igreja" else "Ver preço atual no site oficial"}</a> '
    canon_a=f"{SITE}/{BASE}/{s}/"; conf_a=CONF_S.get(s,CONF)
    faq_h,faq_n=faq_atrativo(s,n,pr,fonte,coord,conf_a)
    rel=next((g for _t,g in GR if s in g),[]); rel=[x for x in rel if x!=s][:4]
    rel_h=('<div class="box"><h2>Veja também</h2><ul>'+"".join(f'<li><a href="/{"atividades" if x in ATIV else "atrativos"}/{x}/">{e(NOMES[x])}</a></li>' for x in rel)+'</ul></div>') if rel else ''

    morro_h=""
    if s=="morro-da-igreja":
        morro_h=('<div class="box"><h2>Como funciona a visita</h2>'
        '<p><b>Ano Novo:</b> as reservas para 01, 02 e 03/01/2027 já estão abertas (abriram na segunda, 28/12/2026, após as 8h30), no site do ICMBio.</p>'
        '<p>A visita ao Morro da Igreja é <b>gratuita</b>, mas a <b>reserva é obrigatória</b> e só pelo sistema de agendamento do ICMBio. É <b>um formulário por veículo</b>. Reserve só um dia e um turno (manhã ou tarde): vale a primeira reserva e a segunda é cancelada automaticamente.</p>'
        '<p>Depois de reservar, retire o <b>ingresso físico</b> na sede do Parque Nacional, na Av. Pedro Bernardo Warmling, 1542, em Urubici, antes de subir. Telefone e WhatsApp não fazem reserva.</p>'
        '<p><a class="btn" target="_blank" rel="noopener" href="https://www.gov.br/icmbio/pt-br/assuntos/unidade-de-conservacao/unidades-de-biomas/mata-atlantica/lista-de-ucs/parna-de-sao-joaquim/agendamento/agendamento-de-visitas">Agendar no site oficial do ICMBio</a> <a class="btn sec" target="_blank" rel="noopener" href="https://maps.app.goo.gl/sKshf6C6FZsxydgd6?g_st=ic">Ver no Google Maps</a></p>'
        '<p class="mini">Fonte: ICMBio, página oficial de agendamento.</p></div>')
    gratis=pr.strip().lower().startswith("grátis")
    by_a=f"Por {AUTOR_NOME} · Fonte: {srclinks(s,fonte)}" if gratis else f"Por {AUTOR_NOME} · Informações conferidas em {conf_a} · Fonte: {srclinks(s,fonte)}"
    conf_dl=""
    mini_a=""
    body=f'''<article class="art"><p class="kick"><a href="/{BASE}/" style="text-decoration:none">{BNOME}</a></p><h1>{e(n)}</h1><p class="lead2">{e(res)}</p>
<div class="by">{by_a}</div>
{morro_h}
{fig(s,n,1400,eager=True) if has else ''}{gal(s)}
<dl><dt>Entrada</dt><dd>{e(pr)}</dd>{basic(s)}<dt>Fonte oficial</dt><dd>{srclinks(s,fonte)}</dd>{conf_dl}</dl>{MUDBOX(s)}
<p>{ticket}<a class="btn sec" target="_blank" rel="noopener" href="{(FONTES.get(s) or {}).get('google_maps') if s=='morro-da-igreja' and (FONTES.get(s) or {}).get('google_maps') else gmaps(n)}">Ver no Google Maps</a></p>
{faq_h}
{LOCK(s,n)}
{rel_h}
<div class="box"><h2>Onde dormir perto</h2><p>Pousadas de Urubici com preço e datas disponíveis.</p><a class="more" href="/pre-venda/">Ver pousadas →</a></div>
<div class="box"><h2>Monte seu roteiro</h2><p>Quer isso encaixado nos dias que você tem?</p><a class="more" href="/pre-venda/">Ver roteiro personalizado →</a></div>
{mini_a}</article>'''
    hor=dot(BASIC.get(s,{}).get("Horário",""))
    hor="" if hor.lower().startswith("em análise") else hor
    sa=[u for u in (FONTES.get(s,{}).get("site"),FONTES.get(s,{}).get("instagram")) if u]
    ta={"@type":"TouristAttraction","@id":canon_a+"#attraction","name":n,"url":canon_a,"description":" ".join(x for x in (dot(res),f"Entrada: {dot(pr.strip().rstrip('.'))}",f"Horário: {hor}" if hor else "",exc(s)) if x),
        **({"geo":{"@type":"GeoCoordinates","latitude":lat,"longitude":lon}} if lat else {}),
        "address":{"@type":"PostalAddress","addressLocality":"Urubici","addressRegion":"SC","addressCountry":"BR"},
        **({"isAccessibleForFree":True} if pr.lower().startswith("grátis") else {}),
        **({"image":pu(s,1200)} if has else {}),**({"sameAs":sa} if sa else {})}
    sch=[ta]+([faq_n] if faq_n else [])
    page(f"{BASE}/{s}/index.html",f"{n}: visita gratuita e horário | Dicas Urubici" if gratis else f"{n}: preço e horário | Dicas Urubici",f"{n} em Urubici: visita gratuita. Veja como funciona, regras e horário." if gratis else f"{n} em Urubici: entrada {pr}. Regras e horários conferidos em {CONF_S.get(s,CONF)}.",body,sch,pu(s,1200) if has else None)
    urls.append(f"{BASE}/{s}/")
    rota={"morro-da-igreja":1,"cascata-veu-de-noiva":1,"gruta-nossa-senhora-de-lourdes":1,"serra-do-corvo-branco":1,"altos-do-corvo-branco":1,"cascata-do-avencal-parque-mundo-novo":2,"eco-parque-cachoeira-papua":2,"guardiao-do-avencal":2,"salto-de-pendulo":2,"morro-do-campestre":2,"abrigo-1500-cachoeira-rio-dos-bugres":3}.get(s)
    rtxt={1:"Rota 1 do Guia: Morro da Igreja, Véu de Noiva, Gruta Nossa Senhora de Lourdes, Serra do Corvo Branco e Altos do Corvo Branco.",2:"Rota 2 do Guia: Guardião do Avencal, Parque Mundo Novo (Avencal), Eco Parque Cachoeira do Papuã e Morro do Campestre.",3:"Rota 3 do Guia: Abrigo 1500 (Cachoeira Rio dos Bugres), em rota própria.",None:""}[rota]
    gb=f'''<div class="gr">ÁREA DO GUIA · EXEMPLO DE COMO FICA PARA QUEM ASSINA · <a href="/pre-venda/">Conhecer o Guia</a></div>
<article class="art"><p class="kick"><span class="tag" style="background:#f5c542;color:#111;padding:3px 8px;font-size:11px">GUIA · EM BREVE</span></p><h1>{e(n)}: dicas do Guia</h1><p class="lead2">{e(res)}</p>
<div class="by">{"Fonte: "+e(fonte) if gratis else f"Dados conferidos em {CONF} · Fonte: {e(fonte)}"}</div>
{fig(s,n,1400,eager=True) if has else ''}{gal(s)}
{ficha(s,pr,rota)}
<h2>Regras e horários</h2><p>{e(det)}</p>
<h2>Encaixe no roteiro</h2><p>{e(rtxt)}</p>
<p>{ticket}<a class="btn sec" target="_blank" rel="noopener" href="https://www.google.com/maps?q={lat},{lon}">Ver no mapa</a><a class="btn sec" href="/{BASE}/{s}/">Voltar à página do portal</a></p>
<p class="mini">Exemplo de página do Guia.{" Visita gratuita." if gratis else f" Preços mudam: confirme na fonte oficial ({e(fonte)})."}</p></article>'''
    page(f"guia/{s}/index.html",f"{n}: dicas do Guia | Dicas Urubici",f"{n} em Urubici: exemplo da ficha do Guia Dicas Urubici, com regras, horário e encaixe no roteiro. Fonte: {fonte}.",gb)
    urls.append(f"guia/{s}/")
    ph=f'<span class="ph">{thumb(s,n)}</span>' if has else f'<span class="ph nophoto">{e(n[0])}</span>'
    _c=f'<div class="card"><a href="/{BASE}/{s}/">{ph}<b>{e(n)}</b><span class="p">Entrada: {e(pr)}</span></a></div>'
    if s in ATIV: cards_at+=_c
    else: cards+=_c

_gr=[a[1] for a in A if a[2].lower().startswith("grátis")]
fa_h,fa_n=faq([("Quais atrativos de Urubici têm entrada grátis?","Segundo as fontes conferidas, têm entrada grátis: "+", ".join(_gr)+". Confirme na página de cada um antes de ir." if _gr else ""),
 ("Como são conferidos o preço e o horário dos atrativos?","Cada página traz a fonte (site ou Instagram oficial do atrativo, Prefeitura, ICMBio ou Governo de SC) e a data da conferência. Preços mudam: confirme na fonte antes de ir.")])
page("atrativos/index.html","Atrativos de Urubici: preços, horários e regras | Dicas Urubici","Os principais atrativos de Urubici com preço de entrada, horário e regras, conferidos nas fontes oficiais.",
f'<p class="kick">Guia</p><h1 class="pg">Atrativos de Urubici</h1><p class="lead">Preço, horário e regras de cada atrativo, conferidos nas fontes oficiais, com a data em cada página.</p><div class="sec"><div class="cards">{cards}</div></div><div class="sec"><div class="art">{fa_h}</div></div>',fa_n)

page("atividades/index.html","Atividades em Urubici: UTV, quadriciclo e tirolesa | Dicas Urubici","Passeios e atividades pagas em Urubici: UTV, quadriciclo, tirolesa, Salto de Pêndulo e Jardim Secreto, com preço, regras e contato.",
f'<p class="kick">Guia</p><h1 class="pg">Atividades turísticas em Urubici</h1><p class="lead">Passeios e experiências com operador: UTV, quadriciclo, tirolesa, pêndulo e jardim. Preço e regras conferidos em {CONF}; o que não foi confirmado aparece como tal.</p><div class="sec"><div class="cards">{cards_at}</div></div>')
urls.append("atividades/")

# ---------- gastronomia ----------
def _rli(n,t):
    ALIAS={"Restaurante Bodegão":"Bodegão da Serra – Restaurante • Adega • Empório","Sinhá":"Sinhá Catarina","Velho Oeste Steak Burguer":"Velho Oeste Steakburguer"}
    d=RESTD.get(ALIAS.get(n,n))
    if not d: return f"<li><b>{e(n)}</b> <span class='mini'>({e(t)})</span></li>"
    b=d.get("basico",{}); f=d.get("fontes",{})
    ok=lambda v: v and v not in ("?","")
    rows=[]
    if ok(b.get("Horário")): rows.append("Horário: "+e(b["Horário"]))
    if ok(b.get("Endereço")): rows.append("Endereço: "+e(b["Endereço"]))
    if ok(b.get("Telefone")): rows.append("Telefone: "+e(b["Telefone"]))
    lk=" · ".join(f'<a rel="noopener" target="_blank" href="{e(u)}">{k}</a>' for k,u in (("Site",f.get("site")),("Instagram",f.get("instagram")),("Facebook",f.get("facebook")),("Google Maps",f.get("google_maps"))) if u)
    return f"<li style='margin-bottom:12px'><b>{e(n)}</b> <span class='mini'>({e(t)})</span><br>{e(d['detalhes'])}<br><span class='mini'>{' · '.join(rows+([lk] if lk else []))}</span></li>"
lis="".join(_rli(n,t) for n,t in R)
gb=f'''<article class="art"><p class="kick">Onde comer</p><h1>Onde comer em Urubici com desconto</h1><p class="lead2">A gente mora aqui e come nessas casas. São {len(R)} restaurantes e cafés de Urubici no Passaporte Catarinense do Gastronomia a Dois: você pede um prato e ganha outro, ou tem 50% no prato para duas pessoas, conforme a oferta de cada casa. Abaixo, o que cada uma serve, com horário e endereço conferidos.</p>
<div class="box"><h2>Cupom exclusivo do Dicas Urubici</h2><p class="mini">#publi · somos embaixadores do Gastronomia a Dois</p><p>Use o cupom <b>dicasurubici</b> na compra do passaporte e ganhe <b>10% de desconto</b>.</p><p class="mini">Passaporte válido por 1 ano, em toda Santa Catarina. Compra pelo site do Gastronomia a Dois, uso no app.</p><a class="btn" rel="sponsored noopener" target="_blank" href="{GAD}">Comprar o passaporte</a></div>
<h2>Restaurantes de Urubici no passaporte</h2><ul>{lis}</ul>
<p class="mini">Lista conferida no site do Gastronomia a Dois em 29/11/2026. Horários e endereços conferidos em 01/12/2026 nos canais de cada casa (sites, Instagram, Facebook e TripAdvisor). Onde não aparece horário ou telefone, não achamos fonte confiável. As ofertas de cada casa mudam: veja no app antes de ir.</p>
<div class="box"><h2>Monte seu roteiro com os restaurantes</h2><p>No roteiro personalizado, encaixamos almoço e jantar nos dias do passeio.</p><a class="more" href="/pre-venda/">Ver roteiro personalizado →</a></div></article>'''
fg_h,fg_n=faq([("Como funciona o Passaporte Gastronomia a Dois em Urubici?",f"Em {len(R)} restaurantes e cafés de Urubici, você pede um prato e ganha outro, ou tem 50% em prato para duas pessoas, conforme a oferta de cada casa."),("Existe cupom de desconto para o passaporte?","Sim: o cupom dicasurubici dá 10% de desconto na compra do passaporte. O passaporte vale por 1 ano, em toda Santa Catarina, com compra no site do Gastronomia a Dois e uso no app.")])
gb=gb.replace("</article>",fg_h+"</article>")
page("gastronomia/index.html","Onde comer em Urubici: restaurantes do Passaporte Gastronomia a Dois | Dicas Urubici","Restaurantes de Urubici no Passaporte Catarinense do Gastronomia a Dois. Cupom dicasurubici com 10% de desconto.",gb,fg_n)

# ---------- vinicolas ----------
_SJ=[]
def _vcard(d):
    f=d.get("fontes",{}); bs=d.get("basico",{})
    def _q(v):
        v=(v or "").strip()
        return "Não informado" if v in ("","?") else v
    rows="".join(f"<dt>{e(k)}</dt><dd>{e(_q(v))}</dd>" for k,v in bs.items())
    ent=(d["entrada"] or "").strip()
    if ent.startswith("?"):
        r=ent.lstrip("?").strip().strip("()").strip()
        ent="Não divulgada"+(f" ({r})" if r else "")
    lk=" · ".join(f'<a rel="noopener" target="_blank" href="{e(u)}">{n}</a>' for n,u in (("Site",f.get("site")),("Instagram",f.get("instagram")),("Google Maps",f.get("google_maps"))) if u)
    return f'<section class="box"><h2>{e(d["nome"])} <span class="mini">({e(d.get("cidade",""))})</span></h2><p><b>Entrada:</b> {e(ent)}</p><p>{e(d["detalhes"])}</p><dl>{rows}</dl><p class="mini">Fonte: {e(d["fonte"])} · Conferido em {d.get("conferido","")}. {lk}</p></section>'
def _cid(c): return "".join(_vcard(d) for d in VINS if d.get("cidade")==c)
_sj="".join(f"<li><b>{e(n)}</b> <span class='mini'>({e(a)})</span></li>" for n,a in _SJ)
vb=f'''<article class="art"><p class="kick">Enoturismo</p><h1>Vinícolas perto de Urubici: Urubici, São Joaquim e Bom Retiro</h1><p class="lead2">Vinhos de altitude da Serra Catarinense. Preços, horários e regras conferidos nos sites e Instagrams das próprias vinícolas. Reserve antes: várias só recebem com agendamento.</p>
<h2>Em Urubici</h2>{_cid("Urubici")}
<h2>Em Bom Retiro</h2>{_cid("Bom Retiro")}
<h2>Em São Joaquim</h2>{_cid("São Joaquim")}
<p class="mini">Também consultamos a lista da Setur de São Joaquim (turismosaojoaquim.com.br/enoturismo) e a associação Vinhos de Altitude (vinhosdealtitude.com.br).</p>
<div class="box"><h2>Dia de chuva ou 60+?</h2><p>Vinícola com salão coberto é bom plano B. Para o público 60+, prefira as de visita livre, pouca escada e piso plano, e confirme o acesso antes.</p><a class="more" href="/pre-venda/">Ver roteiros do guia →</a></div></article>'''
page("vinicolas/index.html","Vinícolas em Urubici, São Joaquim e Bom Retiro: preços e horários | Dicas Urubici","Vinícolas da Serra Catarinense com preço, horário, reserva e como chegar: Serra do Sol, Casa Cervantes, Villaggio Santo Antônio, Pericó, Thera e mais.",vb)


# ---------- onde ficar ----------
BKSLUG={"condado-de-urubici":"condado-de-urubici","estancia-nazari":"estancia-nazari","morada-prospera":"casa-com-vista-para-a-montanha-morada-prospera","parque-nacional-eco-resort":"parque-nacional-ecoresort","pousada-abraco-serrano":"pousada-abraco-serrano","pousada-pinha-pinhao":"pousada-pinha-pinhao-exclusive-urubici","pousada-sentiero":"paulo-lagoa","cabana-quinta-das-lavandas":"quinta-das-lavandas","quinta-do-rio-do-bispo-hospedagem":"quinta-do-rio-do-bispo","refugio-serra-e-flor":"refugio-serra-e-flor","sentiero-cabanas-boutique":"cabanas-urubici","serra-bela-eco-pousada":"serra-bela-hospedaria-rural","toca-da-coruja-hospedagem":"toca-da-coruja-hospedagem"}
AFIL="https://www.dpbolvw.net/click-101945646-17293138?url="
_SB="https://www.serrabela.com.br/media/cache/f6/c5/f6c524c84dab158dd82f99e07c781995.jpg"
PFOTO={
"cabana-la-bella-vista":("https://lh3.googleusercontent.com/d/1WNsEG6vBSNi29kpGsNMpAc4n8ixACn49=w800","Foto de cabana la bella vista em Urubici","Divulgação da pousada (cadastro no Núcleo de Pousadas da ACIUR)","https://urubicipousadas.com.br/hospedagem/cabana-la-bella-vista/"),
"the-hill-farm":("https://lh3.googleusercontent.com/d/1QpgN3vY1ehh2gk6oGAapOkIaEitf1Hjp=w800","Foto de the hill farm em Urubici","Divulgação da pousada (cadastro no Núcleo de Pousadas da ACIUR)","https://urubicipousadas.com.br/hospedagem/the-hill-farm/"),
"parque-nacional-eco-resort":("/img/pousadas/parque-nacional-eco-resort.webp","Foto de parque nacional eco resort em Urubici","Núcleo de Pousadas da ACIUR (urubicipousadas.com.br)","https://urubicipousadas.com.br/hospedagem/parque-nacional-eco-resort/"),
"pousada-sentiero":("https://lh3.googleusercontent.com/d/14hnTjjfY0Q-sfS7YHTj-KtX4HkwpCtet=w800","Foto de pousada sentiero em Urubici","Divulgação da pousada (cadastro no Núcleo de Pousadas da ACIUR)","https://urubicipousadas.com.br/hospedagem/pousada-sentiero/"),
"refugio-serra-e-flor":("https://lh3.googleusercontent.com/d/1kGAzX2GbMSdXT8RPhp_EURDYqmDdK6l8=w800","Foto de refugio serra e flor em Urubici","Divulgação da pousada (cadastro no Núcleo de Pousadas da ACIUR)","https://urubicipousadas.com.br/hospedagem/refugio-serra-e-flor/"),
"cabana-quinta-das-lavandas":("https://lh3.googleusercontent.com/d/1BTAX4UqbI4USTi-1o_wF6xzzIvxYI1SL=w800","Foto de cabana quinta das lavandas em Urubici","Divulgação da pousada (cadastro no Núcleo de Pousadas da ACIUR)","https://urubicipousadas.com.br/hospedagem/cabana-quinta-das-lavandas/"),
"estancia-nazari":("https://lh3.googleusercontent.com/d/1-ky76GZvnYLEgWxDi0mAiK1pElJUjukg=w800","Foto de estancia nazari em Urubici","Divulgação da pousada (cadastro no Núcleo de Pousadas da ACIUR)","https://urubicipousadas.com.br/hospedagem/estancia-nazari/"),
"sentiero-cabanas-boutique":("https://lh3.googleusercontent.com/d/1MekbfwZXSeCCY7LCLkmX4QRjvl6ezU-h=w800","Foto de sentiero cabanas boutique em Urubici","Divulgação da pousada (cadastro no Núcleo de Pousadas da ACIUR)","https://urubicipousadas.com.br/hospedagem/sentiero-cabanas-boutique/"),
"quinta-do-rio-do-bispo-hospedagem":("https://lh3.googleusercontent.com/d/1rinRBAE9zts66eYuA5-GXS1QPKNNsLbZ=w800","Foto de quinta do rio do bispo hospedagem em Urubici","Divulgação da pousada (cadastro no Núcleo de Pousadas da ACIUR)","https://urubicipousadas.com.br/hospedagem/quinta-do-rio-do-bispo-hospedagem/"),
"estancia-vo-ana":("/img/pousadas/estancia-vo-ana.webp","Foto de estancia vo ana em Urubici","Núcleo de Pousadas da ACIUR (urubicipousadas.com.br)","https://urubicipousadas.com.br/hospedagem/estancia-vo-ana/"),
"toca-da-coruja-hospedagem":("https://lh3.googleusercontent.com/d/1nmvWpfsix7gshXipgp0zueZUQfOy8HsT=w800","Foto de toca da coruja hospedagem em Urubici","Divulgação da pousada (cadastro no Núcleo de Pousadas da ACIUR)","https://urubicipousadas.com.br/hospedagem/toca-da-coruja-hospedagem/"),
"pousada-abraco-serrano":("/img/pousadas/pousada-abraco-serrano.webp","Foto de pousada abraco serrano em Urubici","Núcleo de Pousadas da ACIUR (urubicipousadas.com.br)","https://urubicipousadas.com.br/hospedagem/pousada-abraco-serrano/"),
"pousada-pinha-pinhao":("https://lh3.googleusercontent.com/d/1ImW1iA8VGVyof-1vq2byecKSmgQWXsUN=w800","Foto de pousada pinha pinhao em Urubici","Divulgação da pousada (cadastro no Núcleo de Pousadas da ACIUR)","https://urubicipousadas.com.br/hospedagem/pousada-pinha-pinhao/"),
"serra-bela-eco-pousada":("/fotos/serra-bela-drone-2026.jpg","Vista aérea ampla da Serra Bela Eco Pousada, com lago, quadra e chalés","Serra Bela Eco Pousada (acervo)","https://serrabela.com.br/"),
"morada-prospera":("https://lh3.googleusercontent.com/d/1_HJbBp4bhtxlChneJjceIQ-QKkPJM0TS=w800","Foto de morada prospera em Urubici","Divulgação da pousada (cadastro no Núcleo de Pousadas da ACIUR)","https://urubicipousadas.com.br/hospedagem/morada-prospera/"),
"condado-de-urubici":("https://lh3.googleusercontent.com/d/1AetvmE2cU7rHCU4ijSG58HIxXrk40Ui2=w800","Foto de condado de urubici em Urubici","Divulgação da pousada (cadastro no Núcleo de Pousadas da ACIUR)","https://urubicipousadas.com.br/hospedagem/condado-de-urubici/"),
"urutau-pousada":("https://lh3.googleusercontent.com/d/1dCIAzy6TdWx-YagUWIOIfxF-a4PsVS5m=w800","Foto de urutau pousada em Urubici","Divulgação da pousada (cadastro no Núcleo de Pousadas da ACIUR)","https://urubicipousadas.com.br/hospedagem/urutau-pousada/"),
}
def _pcard(d):
    f=d.get("fontes",{}); bs=d.get("basico",{}); g=d.get("gslug","")
    ok=lambda v: v and v not in ("?","")
    rows="".join(f"<dt>{e(k)}</dt><dd>{e(v)}</dd>" for k,v in bs.items() if ok(v) and k!="Instagram")
    lk=" · ".join(f'<a rel="noopener" target="_blank" href="{e(u)}">{n}</a>' for n,u in (("Site",f.get("site")),("Instagram",f.get("instagram")),("Google Maps",f.get("google_maps"))) if u)
    ph=""
    if g in PFOTO:
        u,alt,au,src=PFOTO[g]
        ph=f'<figure class="fig"><img loading="lazy" alt="{e(alt)}" src="{u}"><figcaption>Foto: <a rel="noopener" target="_blank" href="{src}">{e(au)}</a></figcaption></figure>'
    bk=""
    if g in BKSLUG:
        import urllib.parse as _up
        link=AFIL+_up.quote("https://www.booking.com/hotel/br/"+BKSLUG[g]+".pt-br.html",safe="")
        bk=f'<p><a class="btn" rel="noopener sponsored" target="_blank" href="{link}">Ver no Booking</a></p>'
    det=d["detalhes"].lower(); tags=[]
    if "pet" in det: tags.append("aceita pet")
    if "casal" in det or "romântic" in det or "hidromassagem" in det or "ofurô" in det: tags.append("para casal")
    if "centro" in det: tags.append("perto do centro")
    if "grupo" in det or "família" in det or "familiar" in det: tags.append("para família/grupo")
    if "café da manhã" in det: tags.append("com café da manhã")
    cur=f'<p class="mini"><b>Para quem:</b> {", ".join(tags[:3])}.</p>' if tags else ""
    return f'<section class="box"><h2>{e(d["nome"])}</h2>{ph}{cur}<p>{e(d["detalhes"])}</p><dl>{rows}</dl>{bk}<p class="mini">Fonte: {e(d["fonte"])}{(" · "+lk) if lk else ""}</p></section>'
_pl="".join(_pcard(d) for d in sorted(POUS,key=lambda x:x["nome"]))
ob=f'''<article class="art"><p class="kick">Hospedagem</p><h1>Onde ficar em Urubici: pousadas, cabanas e chalés</h1><p class="lead2">A gente mora em Urubici e conhece essas pousadas de perto. São as {len(POUS)} do Núcleo de Pousadas da ACIUR, em ordem aleatória a cada visita para ninguém ficar sempre por último, cada uma com uma linha de para quem ela serve. Preço e disponibilidade mudam com a data: consulte cada uma. A Serra Bela Eco Pousada é do Henrique, criador do Dicas.</p><p class="mini">Descrições e contatos conferidos nos sites e Instagrams das próprias pousadas, última conferência em {_mx([d.get("conferido",CONF) for d in POUS])}.</p><div class="pgrid" id="pgrid">{_pl}</div>
<script>(function(){{try{{var g=document.getElementById("pgrid"),a=[].slice.call(g.children);for(var i=a.length-1;i>0;i--){{var j=Math.floor(Math.random()*(i+1)),t=a[i];a[i]=a[j];a[j]=t}}a.forEach(function(c){{g.appendChild(c)}})}}catch(e){{}}}})()</script>
<div class="box"><h2>Como escolher</h2><p>Casal: cabanas com hidromassagem e lareira. Família com crianças e pets: confirme a política da pousada. Grupo: veja a Estância Vó Ana. No inverno, pergunte sobre aquecimento no quarto.</p><a class="more" href="/pre-venda/">Ver roteiros do guia →</a></div></article>'''
page("onde-ficar/index.html","Onde ficar em Urubici: pousadas, cabanas e chalés | Dicas Urubici","Pousadas, cabanas e chalés de Urubici com endereço, telefone e links: Condado, Pinha Pinhão, Serra Bela, Refúgio Serra e Flor, The Hill Farm e mais.",ob)

# ---------- observatorio ----------
def kpi(k,v,sub): return f'<div class="kpi"><div class="k">{k}</div><div class="v">{v}</div><div class="s">{sub}</div></div>'
def bars(rows):
    m=max(v for _,v in rows);return '<div class="bars">'+"".join(f'<div class="br"><div class="t"><span>{e(n)}</span><b>{v}</b></div><div class="bar" style="width:{max(2,v/m*100):.1f}%"></div></div>' for n,v in rows)+'</div>'
ob=f'''<article class="art"><p class="kick">Observatório</p><h1>Observatório do Turismo de Urubici</h1><p class="lead2">Números públicos sobre população, empresas, prestadores cadastrados e hospedagem de temporada. Cada dado traz a fonte e a data. Atualizado em 30/11/2026.</p>
<p style="margin:16px 0">Urubici tem <b>560</b> empresas com atividade principal em turismo, <b>23,4%</b> das <b>2.397</b> do município. Só a hospedagem soma <b>324</b>.</p>
<div class="kpis">{kpi("População (Censo 2022)","10.834","Estimativa 2025: 11.064. Fonte: IBGE")}{kpi("PIB municipal 2023","R$ 471,8 mi","+21,2% sobre 2022, valores correntes. Fonte: IBGE")}{kpi("Empresas de turismo","560","23,4% de todas as empresas. Fonte: Receita Federal (CNPJ), lida em 28/11/2026")}{kpi("Empresas de hospedagem","324","29,3 por mil habitantes. Fonte: Receita Federal (CNPJ)")}</div>
<h2>Empresas de turismo por segmento</h2>{bars(SEG)}
<p class="mini">Fonte: base de CNPJ da Receita Federal, lida na Casa dos Dados em 28/11/2026. Só a atividade principal (CNAE) conta. O agrupamento em segmentos é nosso, não oficial. CNPJ não é leito nem estabelecimento.</p>
<h2>Prestadores cadastrados no Cadastur</h2><p>São <b>160</b> registros de atividade em Urubici (146 prestadores distintos). A hospedagem lidera, com <b>65</b>.</p>{bars(CAD)}
<p class="mini">Fonte: consulta pública do Cadastur (Ministério do Turismo), lida em 30/11/2026. Leitura automática, pode errar por poucos registros. Só quem se cadastrou aparece, por isso é bem menos que as empresas do CNPJ.</p>
<h2>Hospedagem de temporada em números</h2>
<div class="kpis">{kpi("Ocupação média","35%","Airbtics: 34%")}{kpi("Diária média","R$ 475","AirDNA: US$ 101")}{kpi("Anúncios ativos","1.495","Só Airbnb (Airbtics): 1.227")}{kpi("Receita anual por anúncio","R$ 61 mil","AirDNA: US$ 11,6 mil")}</div>
<p class="mini">Fontes: AirDNA (página pública grátis, atualizada em 24/11/2026, dados até out/2026, em dólar) e Airbtics (página pública grátis, atualizada em 16/10/2026, só Airbnb, em reais). São estimativas de mercado, não dados oficiais. As contagens de anúncios divergem porque os métodos são diferentes: não some nem compare direto.</p>
<h2>O que ainda falta</h2><ul><li>Anúncios por bairro e tipo (só em planos pagos).</li><li>Ocupação e diária reais, só com dados das pousadas ou da ACIUR.</li><li>Fluxo de visitantes: prefeitura e Parque Nacional de São Joaquim.</li><li>Série histórica de CNPJs.</li></ul>
<div class="box"><h2>Vai visitar Urubici?</h2><p>Veja onde dormir, o que levar e monte seu roteiro.</p><a class="more" href="/pre-venda/">Onde ficar →</a> &nbsp; <a class="more" href="/atrativos/">Atrativos →</a> &nbsp; <a class="more" href="/gastronomia/">Onde comer →</a></div></article>'''
page("observatorio/index.html","Observatório do Turismo de Urubici: empresas, hospedagem e ocupação | Dicas Urubici","Números públicos do turismo de Urubici: empresas, Cadastur, ocupação e diária de temporada, com fonte e data.",ob)

# ---------- eventos ----------
evl=""
for d,dt,t,tp,loc,ds,f,u in EV:
    x=ev_img(u)
    img=f'<img loading="lazy" alt="{e(t)}" src="{x[0]}">' if x else '<div style="aspect-ratio:3/2;background:var(--gl)"></div>'
    btn=f'<p><a class="btn sec" target="_blank" rel="noopener" href="{x[1]}">{e(x[2])}</a></p>' if x and x[1] else ''
    evl+=f'<div class="ev">{img}<div><span class="kick">{e(tp)}</span><h2>{e(t)}</h2><p><b>{e(dt)}</b> · {e(loc)}</p><p>{e(ds)}</p><p class="mini">Fonte: <a rel="noopener" target="_blank" href="{u}">{e(f)}</a>, lida em {"18/12/2026" if "Chamamento" in f else "16/12/2026" if "Galopaço" in ds else "19/12/2026" if "Serra do Corvo Branco" in t else "01/01/2027"}.</p>{btn}</div></div>'
eb=f'''<p class="kick">Agenda</p><h1 class="pg">Eventos em Urubici</h1><p class="lead">Próximos eventos da cidade, com fonte e data da leitura. Datas e horários podem mudar: confirme com a organização antes de ir.</p>{evl}
<div class="box"><h2>Ano Novo: Morro da Igreja</h2><p>As reservas do <a href="/atrativos/morro-da-igreja/">Morro da Igreja</a> para 01, 02 e 03/01/2027 já estão abertas (abriram na segunda, 28/12/2026, após as 8h30), no agendamento oficial do ICMBio (grátis, um formulário por veículo, uma data e um turno só, ingresso físico retirado na sede do parque). Na página do Morro explicamos como funciona e deixamos o link oficial.</p></div>
<div class="box"><h2>Vai em um desses eventos?</h2><p>Reserve a hospedagem cedo: datas de evento lotam.</p><a class="more" href="/pre-venda/">Onde ficar →</a></div>'''
# Event com hora e local confirmados no Governo de SC (08/12/2026); a ficha do atrativo em Urubici não muda
EVX={"10ª Feira da Cidade: Feira de Natal e Banda Galopaço":{"startDate":"2026-12-20T12:00:00-03:00","endDate":"2026-12-20T22:30:00-03:00","location":{"@type":"Place","name":"Urubici (tenda principal; local não nomeado no edital)","address":{"@type":"PostalAddress","addressLocality":"Urubici","addressRegion":"SC","addressCountry":"BR"}}}}
ev_n=[{"@type":"Event","name":t,"startDate":EVX.get(t,{}).get("startDate",d),**({"endDate":EVX[t]["endDate"]} if t in EVX and "endDate" in EVX[t] else {}),"description":ds,"url":u,"eventStatus":"https://schema.org/EventScheduled","location":EVX.get(t,{}).get("location") or {"@type":"Place","name":loc,"address":{"@type":"PostalAddress","addressLocality":"Urubici","addressRegion":"SC","addressCountry":"BR"}},"organizer":{"@type":"Organization","name":f}} for d,dt,t,tp,loc,ds,f,u in EV]
page("eventos/index.html","Eventos em Urubici: agenda de 2027 | Dicas Urubici","Agenda de eventos de Urubici: Corvo Branco Moto Festival, Mons Ultra Trail e mais, com fonte e data.",eb,ev_n)

# ---------- home (portal) ----------
cb=[a for a in A if a[0]=="serra-do-corvo-branco"][0]
agenda="".join(f'<li><div class="d"><b>{dia(d)[0]}</b><span>{dia(d)[1]}</span></div><div><a href="/eventos/">{e(t)}</a><small>{e(loc)}</small></div></li>' for d,dt,t,tp,loc,ds,f,u in EV[:6])
def story(i,txt):
    d,dt,t,tp,loc,ds,f,u=EV[i];x=ev_img(u)
    im=f'<figure class="fig"><img loading="lazy" alt="{e(t)}" src="{x[0]}"></figure>' if x else ''
    return f'<div class="story">{im}<span class="kick">{e(tp)} · {e(dt)}</span><h3><a href="/eventos/">{e(t)}</a></h3><p>{e(txt)}</p></div>'
stories=story(0,EV[0][5])+story(1,EV[1][5])+story(2,EV[2][5])
# Aviso datado da home: nasce com data de saida e some sozinho no build apos o vencimento.
AVISO_HOME=("2027-01-03",'<section class="sec"><div class="box"><h2 style="margin-top:0">Ano Novo no Morro da Igreja</h2><p>As reservas para 01, 02 e 03/01/2027 já estão abertas (abriram na segunda, 28/12, após as 8h30), no site do ICMBio. A visita é gratuita, com um formulário por veículo. <a class="more" href="/atrativos/morro-da-igreja/">Veja como funciona e reserve →</a></p></div></section>')
aviso_home=AVISO_HOME[1] if hoje.isoformat()<=AVISO_HOME[0] else ""
home=f'''<div class="lead-grid"><div class="lead"><span class="kick">Estrada · Inaugurada em 20 de dezembro</span>
<h1><a style="text-decoration:none" href="/atrativos/serra-do-corvo-branco/">Serra do Corvo Branco inaugurada e aberta nos dois sentidos</a></h1>
<p class="deck">A gente esperou anos por essa estrada pavimentada e acompanhou a inauguração de perto, no domingo, 20 de dezembro, no pé da serra, em Grão-Pará. Agora dá para subir e descer nos dois sentidos, com restrição a veículos com mais de 10 m, acima de 16 t e, segundo a PMRv, mais de 4 m de altura. Na prática: o caminho entre Urubici e o litoral ficou outro.</p>
<p class="hero-cta"><a class="btn big" href="#planeje">Planejar minha viagem</a><a class="btn sec big" href="/onde-ficar/">Onde ficar</a></p>
{fig("serra-do-corvo-branco","Serra do Corvo Branco, entre Urubici e Grão-Pará",1400,eager=True)}
<p style="margin-top:10px"><a class="more" href="/atrativos/serra-do-corvo-branco/">Veja como visitar →</a></p></div>
<aside class="side"><h2>Agenda</h2><ul class="ag">{agenda}</ul><p style="margin-top:10px"><a class="more" href="/eventos/">Agenda completa →</a></p><div style="border:2px solid var(--y);border-radius:14px;padding:16px;margin-top:22px;background:var(--soft)"><p class="kick" style="margin:0">Publicidade</p><h3 style="margin:6px 0">Vai comer em Urubici?</h3><p style="margin:0 0 10px">Com o Passaporte de Férias do Gastronomia a Dois, nos restaurantes parceiros o segundo prato do cupom sai em dobro: 2x1 ou 50% no prato do cupom. São 30 dias por <b>R$ 49,41</b> com o cupom <b>DICASURUBICI30</b>.</p><a class="btn" target="_blank" rel="noopener sponsored" href="https://gastronomiaadois.com.br/passaporte-catarinense/comprar">Quero o Passaporte</a></div><div style="border-radius:14px;padding:16px;margin-top:14px;background:#123d2c;color:#fdfbf6"><p class="kick" style="margin:0;color:#f5c542">Em breve</p><h3 style="margin:6px 0;color:#fdfbf6">Guia Dicas Urubici</h3><p style="margin:0 0 10px">Os roteiros completos de quem mora aqui: o que fazer, onde comer e onde ficar, dia a dia, sem perder tempo.</p><a class="btn" href="/pre-venda/">Entrar na lista</a></div></aside></div>
<section class="sec"><div class="box"><h2 style="margin-top:0">A gente mora em Urubici</h2><div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:12px;margin:0 0 12px"><figure class="fig" style="margin:0"><img loading="lazy" style="width:100%;aspect-ratio:4/3;object-fit:cover;display:block" alt="Henrique e Camila no Morro do Campestre, com o vale de Urubici ao fundo" src="/img/henrique-camila-morro-do-campestre.jpg"><figcaption>No Morro do Campestre</figcaption></figure><figure class="fig" style="margin:0"><img loading="lazy" style="width:100%;aspect-ratio:4/3;object-fit:cover;display:block" alt="Henrique e Camila no mirante de vidro do Altos Corvo Branco, sobre o vale da Serra do Corvo Branco, em Urubici" src="/img/henrique-camila-mirante-corvo-branco.jpg"><figcaption>No mirante de vidro do Altos Corvo Branco</figcaption></figure><figure class="fig" style="margin:0"><img loading="lazy" style="width:100%;aspect-ratio:4/3;object-fit:cover;display:block" alt="Henrique e Camila sentados na borda do Cânion Espraiado, olhando os paredões" src="/img/henrique-camila-canion-espraiado.jpg"><figcaption>Na borda do Cânion Espraiado</figcaption></figure></div><p class="mini" style="margin-top:-6px">Fotos: Dicas Urubici</p><p>Somos o Henrique e a Camila. A gente conta aqui o que vale a pena na cidade onde mora: notícia com fonte, agenda, preço e horário dos atrativos, sem enrolação. O básico fica aberto para todo mundo; as dicas de quem conhece, os roteiros e os cupons ficam no Guia.</p></div></section>
<section class="sec"><div class="box" style="background:#123d2c;color:#fdfbf6"><h2 style="margin-top:0;color:#fdfbf6">Receba o Guia de Missões grátis</h2><p>Deixe seu e-mail e a gente manda o Guia de Missões Urubici, com os desafios para conhecer a cidade, e avisa quando o Guia completo sair. Sem spam.</p><form id="nl" style="display:flex;gap:10px;flex-wrap:wrap;margin:14px 0 6px"><input name="nome" placeholder="Seu nome" autocomplete="name" style="flex:1 1 160px;padding:12px;border:0;border-radius:8px;font:inherit"><input name="email" type="email" required placeholder="Seu e-mail" autocomplete="email" style="flex:2 1 220px;padding:12px;border:0;border-radius:8px;font:inherit"><button class="btn" type="submit" style="border:0;cursor:pointer">Quero receber</button><p id="nlmsg" role="status" style="flex-basis:100%;margin:4px 0 0"></p></form><script>(function(){{var EP="https://script.google.com/macros/s/AKfycbw6-71ZkyGItdKNVuq3rVs4nf24Y6J7tEdhSyxeYXvaV4pBXK_mAkz_YMPQzoCV2P7qIg/exec";var f=document.getElementById("nl"),m=document.getElementById("nlmsg");f.addEventListener("submit",function(ev){{ev.preventDefault();var d={{origem:"home"}};new FormData(f).forEach(function(v,k){{d[k]=v}});m.textContent="Enviando...";fetch(EP,{{method:"POST",headers:{{"Content-Type":"text/plain"}},body:JSON.stringify(d)}}).then(function(r){{return r.json()}}).then(function(r){{if(!r.ok)throw 0;f.reset();m.textContent=r.duplicado?"Você já está na lista. O Guia de Missões já foi para o seu e-mail.":"Pronto! Confira seu e-mail: o Guia de Missões está a caminho.";if(window.fbq)fbq("track","Lead")}}).catch(function(){{m.textContent="Não foi possível enviar agora. Tente de novo em instantes."}})}})}})();</script></div></section>
<section class="sec"><div class="sec-h"><h2>Em destaque na agenda</h2><a class="more" href="/eventos/">Todos os eventos →</a></div><div class="row3">{stories}</div></section>
{aviso_home}
<section class="sec"><div class="sec-h"><h2>Últimas notícias</h2><a class="more" href="/noticias/">Todas as notícias →</a></div><div class="row3">{"".join(ncard(n) for n in NEWS[:3])}</div></section>
<section class="sec"><div class="sec-h"><h2>Portal e Guia: o que é cada um</h2></div><div class="two"><div><span class="tag" style="background:#123d2c;color:#fff">PORTAL · GRÁTIS</span><h3>Notícias e informação básica</h3><p>Notícias, agenda de eventos, preço e horário dos atrativos, como chegar e dados do turismo. Livre para todos.</p></div><div class="g"><span class="tag">GUIA · EM BREVE</span><h3>Dicas, roteiros e cupons</h3><p>Dicas de cada atrativo, roteiros prontos, onde ficar, o que levar e cupons de desconto dos parceiros.</p><a class="btn" href="/pre-venda/">Conhecer o Guia</a></div></div></section>
<section class="sec"><div class="sec-h"><h2>Atrativos de Urubici</h2><a class="more" href="/atrativos/">Ver todos →</a></div><div class="cards">{cards}</div></section>
<section class="sec"><div class="sec-h"><h2>Observatório do turismo</h2><a class="more" href="/observatorio/">Ver os dados →</a></div>
<div class="nums"><div><div class="v">10.834</div><div class="k">habitantes (Censo 2022, IBGE)</div></div><div><div class="v">560</div><div class="k">empresas de turismo (Receita Federal)</div></div><div><div class="v">35%</div><div class="k">ocupação média das hospedagens de temporada (AirDNA, Airbtics)</div></div><div><div class="v">R$ 475</div><div class="k">diária média de temporada, estimativa de mercado</div></div></div><p class="mini" style="margin-top:8px">Cidade pequena, turismo grande: é por isso que fim de semana de evento lota. Fontes e datas no Observatório.</p></section>
<section class="sec two"><div class="band"><span class="kick">Onde comer</span><h3>{len(R)} restaurantes de Urubici no Passaporte Gastronomia a Dois</h3><p>Peça um prato e ganhe outro. Com o cupom <b>dicasurubici</b> o passaporte sai com 10% de desconto.</p><p style="margin-top:8px"><a class="more" href="/gastronomia/">Ver restaurantes →</a></p></div>
<div class="band" id="planeje" style="background:var(--soft);border-color:var(--ink)"><span class="kick">Planeje a viagem</span><h3>Onde ficar, o que levar e roteiro</h3><p>Pousadas da cidade, lista do que levar para o frio da serra e um roteiro montado para os seus dias.</p><p style="margin-top:8px"><a class="more" href="/pre-venda/">Onde ficar →</a> &nbsp; <a class="more" href="/pre-venda/">Roteiro →</a></p></div></section>'''
fh_h,fh_n=faq([("O que é o Dicas Urubici?","É o portal do Henrique e da Camila, que moram em Urubici: notícia, agenda, preço e horário dos atrativos, sempre com a fonte. O básico é grátis; dicas e roteiros ficam no Guia."),
 ("Quais atrativos de Urubici têm entrada grátis?","Segundo as fontes conferidas: "+", ".join(a[1] for a in A if a[2].lower().startswith("grátis"))+". Confirme na página de cada um."),
 ("Como chegar a Urubici?","De carro, pela rota mais rápida: "+"; ".join(f"de {a}, {b} e {c}" for a,b,c,d in CH)+". Veja a página Como chegar.")])
home+=f'<section class="sec"><div class="art">{fh_h}</div></section>'
page("index.html","Dicas Urubici: atrativos, agenda e turismo na Serra Catarinense","Preços, horários e regras dos atrativos de Urubici, agenda de eventos e dados do turismo, conferidos nas fontes oficiais.",home,fh_n,pu("serra-do-corvo-branco",1200))


page("noticias/index.html","Notícias de Urubici: turismo, obras e eventos | Dicas Urubici","Últimas notícias de Urubici com fonte e data: turismo, obras, estrada e eventos.",
f'<p class="kick">Notícias</p><h1 class="pg">Notícias de Urubici</h1><p class="lead">Resumos do que importa para quem vai visitar, com link para a fonte original. Por {AUTOR_NOME} · Atualizado em {lm("noticias/")}.</p>'
f'<div class="box"><h2>Serra do Corvo Branco</h2><p>A pavimentação da SC-370 foi inaugurada no domingo, 20 de dezembro de 2026, e a serra está aberta nos dois sentidos desde as 16h de domingo, com restrição a veículos com mais de 10 m, acima de 16 t e, segundo a PMRv, mais de 4 m de altura.</p><a class="more" href="/atrativos/serra-do-corvo-branco/">Veja como visitar →</a></div>'
f'<div class="sec"><div class="row3">{"".join(ncard(n) for n in NEWS)}</div></div>',
[{"@type":"Article","@id":SITE+"/noticias/#n"+str(i),"headline":n[2],"description":n[3],"datePublished":iso(n[0]),"dateModified":iso("14/12/2026" if n[2].startswith("Show da reabertura") else n[0]),"inLanguage":"pt-BR","author":AUTOR,"publisher":{"@id":ORG_ID},"isBasedOn":n[5],**({"image":n[6]} if n[6] else {})} for i,n in enumerate(NEWS)])
urls.append("noticias/")


rows="".join(f"<tr><td><b>{a}</b></td><td>{b}</td><td>{c}</td><td>{e(d)}</td></tr>" for a,b,c,d in CH)
fc_h,fc_n=faq([(f"Quantos km e quanto tempo de {a} até Urubici?",f"São {b} e cerca de {c} de carro, pela rota mais rápida (calculado em 29/11/2026). {d} Com trânsito, chuva ou neblina na serra, o tempo muda.") for a,b,c,d in CH])
cb=f'''<article class="art"><p class="kick">Planeje</p><h1>Como chegar a Urubici</h1><p class="lead2">Urubici fica na Serra Catarinense. A maioria dos visitantes vem de carro, saindo de Florianópolis ou de Lages.</p>
<div class="by">Distâncias e tempos pela rota de carro mais rápida, calculados em 29/11/2026. Com trânsito, chuva ou neblina na serra, o tempo muda.</div>
{fig("nascer-do-sol","Nascer do sol com neblina sobre Urubici, visto de drone",1400,eager=True)}
<h2>Distância de carro</h2>
<table class="tbl" style="width:100%;border-collapse:collapse;margin:10px 0"><tr><th style="text-align:left">De</th><th style="text-align:left">Distância</th><th style="text-align:left">Tempo</th><th style="text-align:left">Caminho</th></tr>{rows}</table>
<p class="mini">Fonte: rotas calculadas em mapa online em 29/11/2026. O caminho citado para Florianópolis vem do guia Hotéis e Pousadas Brasil; confira no GPS antes de sair.</p>
<h2>De avião</h2><p>O aeroporto de Florianópolis (FLN) é o que tem mais voos para quem vem de longe. De lá são cerca de 3 horas de carro até Urubici, com aluguel de carro no aeroporto.</p>
<h2>Dicas de estrada</h2><ul><li>Na serra há curvas, neblina e chuva: saia com tempo e abasteça antes de subir.</li><li>A Serra do Corvo Branco (SC-370) foi inaugurada em 20/12/2026 e está aberta nos dois sentidos, com restrição a veículos com mais de 10 m, acima de 16 t e, segundo a PMRv, mais de 4 m de altura: <a href="/atrativos/serra-do-corvo-branco/">veja a situação</a>.</li><li>O sinal de celular falha em trechos: baixe o mapa offline e <a href="/sem-sinal/">ative o Vivo Satélite</a> antes de sair.</li></ul>
<div class="box"><h2>Já sabe quando vem?</h2><p>Veja onde ficar e monte o roteiro.</p><a class="more" href="/pre-venda/">Onde ficar →</a> &nbsp; <a class="more" href="/pre-venda/">Roteiro →</a></div>{fc_h}</article>'''
page("como-chegar/index.html","Como chegar a Urubici: distância e tempo de carro | Dicas Urubici","Distância e tempo de carro de Florianópolis, Lages, Porto Alegre e Curitiba até Urubici, com dicas de estrada.",cb,fc_n)
urls.append("como-chegar/")

_ss=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","dados","sem-sinal.html"),encoding="utf-8").read().replace('<meta name=\"robots\" content=\"noindex\">\n','')
sb=f'''<article class="art"><p class="kick">Utilidade</p><h1>Sem sinal em Urubici? Ative o Vivo Satélite</h1><p class="lead2">Na zona rural o celular perde sinal. Desde 26/10/2026 a Vivo oferece conexão por satélite (Starlink) para mensagem, localização e mapa. Veja como ativar antes de sair.</p>
<div class="by">Conferido em 01/12/2026 em fontes oficiais e na imprensa. Planos e regras mudam: confira no App Vivo.</div>
{fig("nascer-do-sol","Nascer do sol com neblina sobre Urubici, visto de drone",1400,eager=True)}
{_ss}</article>'''
page("sem-sinal/index.html","Sem sinal em Urubici: como ativar o Vivo Satélite (Starlink) | Dicas Urubici","Como ativar o Vivo Satélite com Starlink no celular, o que funciona (WhatsApp, SMS, mapas), o que não funciona (emergência) e por que ativar antes de visitar a área rural de Urubici.",sb)
urls.append("sem-sinal/")

_ut=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","dados","utilidades.html"),encoding="utf-8").read().replace('<meta name=\"robots\" content=\"noindex\">\n','')
ub=f'''<article class="art"><p class="kick">Utilidades</p><h1>Utilidades em Urubici: telefones, saúde, dinheiro e sinal</h1><p class="lead2">O que você precisa saber antes de chegar: números de emergência, unidades de saúde, onde sacar dinheiro e abastecer, e como ficar conectado na área rural.</p>
<div class="by">Conferido em 02/12/2026 em sites oficiais. O que não tem fonte oficial está marcado.</div>
{fig("nascer-do-sol","Nascer do sol com neblina sobre Urubici, visto de drone",1400,eager=True)}
{_ut}</article>'''
page("utilidades/index.html","Utilidades em Urubici: telefones, saúde, dinheiro e sinal | Dicas Urubici","Telefones de emergência, polícia, bombeiros, unidades de saúde, prefeitura, onde sacar dinheiro e abastecer, e como ficar conectado em Urubici.",ub)
urls.append("utilidades/")

_gf=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","dados","guia-form.html"),encoding="utf-8").read().replace('<meta name=\"robots\" content=\"noindex\">\n','')
gb2=f'''<article class="art"><p class="kick">Em breve</p><h1>Guia Dicas Urubici: o que você vai encontrar</h1><p class="lead2">O Portal continua grátis. O Guia é a versão completa para quem quer planejar a viagem sem perder tempo: cada passeio com preço, horário e regra, mais roteiros prontos.</p>
{fig("nascer-do-sol","Nascer do sol com neblina sobre Urubici, visto de drone",1400,eager=True)}
<h2>O que vem no Guia</h2>
<div class="two2"><div class="box"><h3>Atrativos conferidos</h3><p>Ficha de cada passeio com preço, horário, regras e a data em que conferimos. Sem chute: o que não está confirmado aparece marcado.</p></div><div class="box"><h3>Roteiros prontos</h3><p>Ordem das visitas, o que juntar no mesmo dia e o que fazer em dia de chuva.</p></div><div class="box"><h3>Onde ficar</h3><p>Pousadas e cabanas da região, para escolher pelo tipo de viagem.</p></div><div class="box"><h3>Cupons de desconto</h3><p>Descontos de parceiros em passeios e restaurantes.</p></div><div class="box"><h3>Mapa e rotas</h3><p>Os atrativos no mapa, com rotas para organizar o dia.</p></div><div class="box"><h3>Minha viagem</h3><p>Você monta o seu plano, dia a dia, e guarda no celular.</p></div></div>
<p class="mini">Também vem com utilidades da cidade: telefones, o que levar e como ficar conectado sem sinal. O conteúdo pode mudar até o lançamento. Preço e data ainda não foram definidos.</p>
<h2>Quer ser avisado do lançamento?</h2>
<p>Deixe seus dados. Avisamos você primeiro quando o Guia abrir. Entrar na lista não é compra e não tem compromisso.</p>
{_gf}
<p class="mini">Seus dados são usados só para avisar sobre o Guia. Veja a <a href="/privacidade/">política de privacidade</a>.</p></article>'''
page("pre-venda/index.html","Guia Dicas Urubici: o que tem e lista de interessados | Dicas Urubici","Veja o que vai ter no Guia Dicas Urubici (atrativos conferidos, roteiros prontos, cupons, mapa) e entre na lista para ser avisado do lançamento.",gb2)
urls.append("pre-venda/")

pv=f'''<article class="art"><p class="kick">Transparência</p><h1>Política de Privacidade e Cookies</h1><p class="lead2">Atualizada em 05/12/2026. Explica quais dados o Dicas Urubici usa, para quê e como você controla.</p>
<h2>Quem é o responsável</h2><p>Henrique Folster Martins, criador do Dicas Urubici (Urubici, SC). Contato sobre dados pessoais: <a href="mailto:dicasurubici@gmail.com">dicasurubici@gmail.com</a> ou mensagem direta no Instagram <a href="https://instagram.com/dicas.urubici" rel="noopener">@dicas.urubici</a>.</p>
<h2>O que coletamos</h2><ul><li><b>Medição de uso (só com seu aceite):</b> Google Analytics e Pixel da Meta registram páginas vistas, cliques e o dispositivo de forma agregada. Só carregam se você clicar em "Aceitar" no aviso de cookies. Se recusar, nada disso carrega.</li><li><b>Lista de espera do Guia:</b> se você preencher o formulário da pré-venda, guardamos nome, e-mail, WhatsApp (se informar), mês da visita e interesse, numa planilha do Google do Dicas Urubici. Usamos só para avisar do lançamento e do Guia. Você pode pedir a exclusão quando quiser.</li><li><b>Pedidos do Guia:</b> nome, contato e as informações da viagem que você mandar para montar o roteiro. Usamos só para entregar o que você comprou.</li><li><b>Mapa do Guia:</b> as imagens vêm da Esri, que recebe seu endereço IP técnico ao carregar o mapa.</li><li><b>Links de parceiros:</b> ao clicar em Booking.com, Mercado Livre ou outro parceiro, você sai do site e vale a política deles. O Dicas pode receber comissão, sem custo extra para você.</li></ul>
<h2>Para quê (base legal)</h2><p>Medição: seu consentimento (LGPD, art. 7º, I). Lista de espera e pedidos: consentimento e execução do contrato (art. 7º, I e V). Não vendemos seus dados.</p>
<h2>Com quem compartilhamos</h2><p>Google (Analytics e a planilha da lista de espera), Meta (Pixel) e Esri (mapa), nos limites acima. Esses serviços podem tratar dados fora do Brasil. Nada além disso é compartilhado sem sua autorização, salvo obrigação legal.</p>
<h2>Seus direitos</h2><p>Você pode pedir acesso, correção, exclusão, portabilidade e revogar o consentimento (LGPD, art. 18). Para mudar a escolha dos cookies, apague os dados do site no navegador e o aviso volta. Se não ficar satisfeito, pode reclamar à ANPD (gov.br/anpd).</p>
<h2>Segurança e guarda</h2><p>O site usa conexão segura (HTTPS). Guardamos e-mails e pedidos só pelo tempo necessário para o serviço e para obrigações legais.</p></article>'''
page("privacidade/index.html","Política de Privacidade e Cookies | Dicas Urubici","Quais dados o Dicas Urubici coleta, para quê, com quem compartilha e como você exerce seus direitos pela LGPD.",pv)
urls.append("privacidade/")

AD={a[0]:a for a in A}
hb=""
for tt,ss in GR:
    hb+=f'<h2>{e(tt)}</h2><div class="row3">'+"".join(f'<div class="box"><h3><a href="/{"atividades" if s in ATIV else "atrativos"}/{s}/">{e(AD[s][1])}</a></h3><p>{e(AD[s][6])}</p><p class="mini"><b>Entrada:</b> {e(AD[s][2])}</p><a class="more" href="/{"atividades" if s in ATIV else "atrativos"}/{s}/">Preço, horário e regras →</a></div>' for s in ss)+'</div>'
ob=f'''<article class="art"><p class="kick">Planeje</p><h1>O que fazer em Urubici: {len(A)} atrativos com preço e horário</h1><p class="lead2">Cachoeiras, mirantes, estrada de serra e aventura. Aqui você vê a entrada, o horário e a regra de cada atrativo, com link para a fonte oficial.</p>
<div class="by">Informações conferidas em {CONF} nas fontes oficiais. Preços mostrados como "a partir de", sem promoções: confirme no site do atrativo.</div>
{fig("nascer-do-sol","Nascer do sol com neblina sobre Urubici, visto de drone",1400,eager=True)}
{hb}
<h2>E se chover?</h2><p>O Salto de Pêndulo acontece com chuva ou sol, segundo o site oficial. Na Serra do Corvo Branco, evite chuva forte: há risco de deslizamento. No Morro da Igreja, o mirante pode ficar sem vista com neblina. O plano completo para dia de chuva está no Guia.</p>
<h2>Quantos dias?</h2><p>Os roteiros de 1, 2 e 3 dias, com a ordem certa e o que combina no mesmo dia, estão no Guia.</p>
<div class="box"><h2>Roteiro pronto para você</h2><p>Dicas de cada passeio, o que ir primeiro e plano B de chuva.</p><a class="more" href="/pre-venda/">Conhecer o Guia →</a> &nbsp; <a class="more" href="/como-chegar/">Como chegar →</a> &nbsp; <a class="more" href="/eventos/">Agenda →</a></div></article>'''
page("o-que-fazer-em-urubici/index.html","O que fazer em Urubici: atrativos, preços e horários | Dicas Urubici","O que fazer em Urubici: cachoeiras, mirantes, Corvo Branco e aventura, com preço de entrada, horário e regras conferidos nas fontes oficiais.",ob)
urls.append("o-que-fazer-em-urubici/")

def _al(slug,txt): return f'<a href="/{"atividades" if slug in ATIV else "atrativos"}/{slug}/">{txt}</a>'
cq=f'''<article class="art"><p class="kick">Planeje</p><h1>Com quem ir a Urubici: casal, família, 60+ e amigos</h1><p class="lead2">Os mesmos atrativos servem para todo mundo, mas mudam o ritmo, o preço e o cuidado. Aqui estão só fatos conferidos nas fontes oficiais, sempre com a data.</p>
<p class="mini">Informações conferidas em 20/11/2026 e 01/12/2026. Valores e regras mudam: confirme no site de cada atrativo.</p>
<h2>Viagem 60+</h2>
<p>Quem viaja com 60 anos ou mais encontra desconto em alguns atrativos e pode montar um dia sem pressa. Confirme a idade mínima do desconto, porque cada atrativo define a sua.</p>
<ul>
<li><b>{_al("cascata-veu-de-noiva","Véu de Noiva")}:</b> a partir de R$ 20 (bilheteria on-line do parque, conferido em 06/12/2026; o valor de cada tipo de ingresso aparece ao escolher a data). Estacionamento grátis e primeira queda a 150 m.</li>
<li><b>{_al("cascata-do-avencal-parque-mundo-novo","Cascata do Avencal (Parque Mundo Novo)")}:</b> idoso paga R$ 30 (entrada R$ 60). As vendas do elevador panorâmico estão temporariamente suspensas.</li>
<li><b>{_al("eco-parque-cachoeira-papua","Eco Parque Cachoeira Papuã")}:</b> estacionamento grátis e acessibilidade informada pelo parque. Pergunte antes sobre o trecho que você quer fazer.</li>
<li><b>{_al("gruta-nossa-senhora-de-lourdes","Gruta Nossa Senhora de Lourdes")}:</b> R$ 10 por pessoa, todos os dias das 8h às 17h30. Tem romaria em outubro.</li>
<li><b>{_al("serra-do-corvo-branco","Serra do Corvo Branco")}:</b> dá para ver de carro, sem entrada. A pavimentação foi inaugurada em 20/12/2026 e a serra está aberta nos dois sentidos, com restrição a veículos com mais de 10 m, acima de 16 t e, segundo a PMRv, mais de 4 m de altura.</li>
<li><b>{_al("morro-da-igreja","Morro da Igreja")}:</b> a entrada é grátis, mas exige agendamento no ICMBio. A trilha até a Pedra Furada só vai com condutor do ICMBio.</li>
<li><b><a href="/vinicolas/">Vinícolas</a>:</b> boa opção para a tarde. Várias só recebem com agendamento, então ligue antes e pergunte sobre o acesso e o piso.</li>
</ul>
<p>Dica de ritmo: junte no máximo dois atrativos por dia e deixe os de carro para o fim da manhã. Veja os roteiros em <a href="/o-que-fazer-em-urubici/">O que fazer em Urubici</a>.</p>
<h2>Casal</h2>
<ul>
<li><b>{_al("morro-do-campestre","Morro do Campestre")}:</b> R$ 50, sem agendamento, aberto todos os dias e melhor no pôr do sol. Tem o restaurante Paradouro.</li>
<li><b><a href="/vinicolas/">Vinícolas</a>:</b> a Quinta da Neve tem piquenique de R$ 195 por casal, a Leone di Venezia de R$ 375 por casal e a Alto dos Ventos tem taças ao pôr do sol sem reserva.</li>
<li><b><a href="/gastronomia/">Gastronomia a Dois</a>:</b> peça um prato e ganhe outro, ou tenha 50% em prato para duas pessoas, conforme a oferta de cada casa.</li>
</ul>
<h2>Família com crianças</h2>
<ul>
<li><b>Véu de Noiva:</b> crianças até 9 anos não pagam.</li>
<li><b>Cascata do Avencal:</b> crianças até 10 anos não pagam.</li>
<li><b>{_al("eco-parque-cachoeira-papua","Papuã")}:</b> tem Sky Bike (R$ 207 online) e balanço (R$ 57 online), além de estacionamento grátis.</li>
<li><b>Vinícolas:</b> a Serra do Sol cobra R$ 50 para crianças de 5 a 11 anos na degustação harmonizada, e a Quinta da Neve recebe crianças. Em Pericó há área verde para as crianças.</li>
<li><b>{_al("salto-de-pendulo","Salto de Pêndulo")}:</b> altura mínima de 1,40 m e peso máximo de 120 kg. Não serve para criança pequena.</li>
</ul>
<h2>Amigos e aventura</h2>
<ul>
<li><b>{_al("salto-de-pendulo","Salto de Pêndulo")}:</b> a partir de R$ 330, com altura mínima de 1,40 m e peso máximo de 120 kg.</li>
<li><b>{_al("abrigo-1500-cachoeira-rio-dos-bugres","Abrigo 1500")}:</b> R$ 40 por pessoa, cachoeira de 218 m. O local recomenda carro 4x4 e tem camping a R$ 60 por pessoa por diária.</li>
<li><b>{_al("morro-da-igreja","Morro da Igreja")}:</b> trilha até a Pedra Furada com condutor, depois de agendar no ICMBio.</li>
</ul>
<h2>Com pet</h2>
<p>O Morro da Igreja não aceita pets. Entre as vinícolas, Alto dos Ventos e Pericó (áreas externas) aceitam, e a Quinta da Neve recebe pets na guia. Confirme sempre antes de sair.</p>
<div class="box"><h2>Quer o roteiro pronto?</h2><p>O Guia pago traz a ordem das visitas, o que juntar no mesmo dia e o plano B para dia de chuva.</p><a class="more" href="/pre-venda/">Ver o Guia →</a></div></article>'''
page("com-quem-ir/index.html","Com quem ir a Urubici: casal, família, 60+ e amigos | Dicas Urubici","Atrativos de Urubici para casal, família com crianças, viagem 60+ e amigos: descontos, regras e cuidados conferidos nas fontes oficiais.",cq)
urls.append("com-quem-ir/")
# página 404 própria (GitHub Pages serve /404.html com status 404)
open(os.path.join(OUT,"404.html"),"w",encoding="utf-8").write("""<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Página não encontrada | Dicas Urubici</title>
<meta name="description" content="Esta página não existe ou mudou de endereço. Veja os atrativos, a agenda de eventos e o guia de Urubici.">
<meta name="robots" content="noindex">
<link rel="icon" href="/img/avatar.jpg"><link rel="apple-touch-icon" href="/img/avatar.jpg">
<style>
*{box-sizing:border-box;margin:0}
body{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;background:#111;color:#fff;min-height:100vh;display:flex;align-items:center;justify-content:center;padding:32px 20px;text-align:center}
.wrap{max-width:560px}
.kick{color:#f5c542;font-weight:800;letter-spacing:.18em;text-transform:uppercase;font-size:13px;margin-bottom:14px}
h1{font-size:64px;line-height:1;color:#f5c542;margin-bottom:10px}
h2{font-size:26px;margin-bottom:14px}
p{color:#ddd;line-height:1.6;margin-bottom:28px}
.btns{display:flex;flex-wrap:wrap;gap:12px;justify-content:center}
.btns a{background:#f5c542;color:#111;font-weight:800;text-decoration:none;padding:14px 22px;border-radius:999px}
.btns a.sec{background:transparent;color:#fff;border:2px solid #f5c542}
.foot{margin-top:36px;color:#999;font-size:13px}
</style></head><body><main class="wrap">
<p class="kick">Dicas Urubici</p>
<h1>404</h1>
<h2>Essa página não existe (ou mudou de endereço)</h2>
<p>O link pode estar errado ou a página saiu do ar. Não se perde na serra: volte para o início ou vá direto ao que você procura.</p>
<nav class="btns">
<a href="/">Página inicial</a>
<a class="sec" href="/atrativos/">Atrativos de Urubici</a>
<a class="sec" href="/eventos/">Agenda de eventos</a>
</nav>
<p class="foot">@dicas.urubici · Serra Catarinense, SC</p>
</main></body></html>
""")
# páginas escritas à mão (build2 não gera): lastmod = data de conferência escrita na própria página. Ao editar uma delas, atualizar aqui, no JSON-LD e no rodapé.
MANUAL={"links/":"17/12/2026","noticias/inauguracao-serra-do-corvo-branco/":"20/12/2026","o-que-fazer-em-urubici/1-dia/":"13/12/2026","o-que-fazer-em-urubici/2-dias/":"13/12/2026","o-que-fazer-em-urubici/3-dias/":"13/12/2026","o-que-fazer-em-urubici/a-noite/":"20/11/2026","o-que-fazer-em-urubici/com-chuva/":"20/11/2026"}
open(os.path.join(OUT,"sitemap.xml"),"w").write('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+"".join(f"<url><loc>{SITE}/{u}</loc><lastmod>{iso(MANUAL.get(u) or lm(u+'index.html'))}</lastmod></url>" for u in dict.fromkeys(urls+list(MANUAL)) if not u.startswith("guia/"))+"</urlset>")
open(os.path.join(OUT,"robots.txt"),"w").write("User-agent: *\n"+("Disallow: /\n" if NOINDEX else "Allow: /\n")+f"Sitemap: {SITE}/sitemap.xml\n")
print(len(urls),"urls")



# pós-processo: aspas tipográficas em texto visível
import re as _re
def _curly(txt):
    return _re.sub(r'"([^"<>]{1,60})"',lambda m:"\u201c"+m.group(1)+"\u201d",txt)
for _r,_d,_fs in os.walk(OUT):
    if any(x in _r for x in ("_tools",".git","/guia")) and not _r.rstrip("/").endswith("/guia/cascata-veu-de-noiva"): 
        if "/guia" in _r and _r.rstrip("/").split("/")[-1]=="guia": continue
    for _f in _fs:
        if _f!="index.html": continue
        _p=os.path.join(_r,_f)
        if _r.rstrip("/").endswith("/guia") or "_tools" in _r: continue
        _h=open(_p,encoding="utf-8").read()
        _parts=_re.split(r"(<script[\s\S]*?</script>|<style[\s\S]*?</style>|<[^>]+>)",_h)
        _o="".join(x if (x.startswith("<")) else _curly(x) for x in _parts)
        if _o!=_h: open(_p,"w",encoding="utf-8").write(_o)

import subprocess as _sp,sys as _sy
_sp.run([_sy.executable,os.path.join(os.path.dirname(os.path.abspath(__file__)),"sync_guia.py")],check=True)
