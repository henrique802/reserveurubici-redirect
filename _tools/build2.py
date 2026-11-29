import os,html,json,re,datetime,urllib.parse
SRC=open(""+os.path.join(os.path.dirname(os.path.abspath(__file__)),"build.py")+"").read().split("\n")
def grab(a,b): return "\n".join(SRC[a-1:b])
g={}
exec(grab(5,14),g)      # A
exec(grab(49,52),g)     # TK
exec(grab(66,67),g)     # R, GAD
exec(grab(82,83),g)     # SEG, CAD
exec(grab(99,107),g)    # EV, EXT
A,TK,R,GAD,SEG,CAD,EV,EXT=[g[k] for k in "A TK R GAD SEG CAD EV EXT".split()]

OUT=os.environ.get("OUT","/home/claude/dicasurubici")
SITE="https://dicasurubici.com"
NOINDEX=True
CONF="20/11/2026"
e=html.escape

# ---------- fotos (Wikimedia Commons, licencas livres; credito obrigatorio) ----------
def C(f,autor,lic): return {"f":f,"a":autor,"l":lic}
PH={
"hero":C("Entre o céu e a terra de Urubici.jpg","Sharlene Melanie","CC BY-SA 4.0"),
"morro-da-igreja":C("Morro da Igreja by Eduardo Trauer 01.jpg","Etrauer","CC BY-SA 3.0"),
"cascata-veu-de-noiva":{"d":"11iEMv9khmF9QDjwnu4VPW6kYjsh59w3y","a":"Jonathan / Agência Somah","l":""},
"gruta-nossa-senhora-de-lourdes":C("Gruta Nossa Senhora de Lourdes Urubici.jpg","Rachmaninoff","CC BY-SA 4.0"),
"serra-do-corvo-branco":C("Paisagem na Serra do Corvo Branco.jpg","João Batista Gonçalves Lostada","CC BY-SA 4.0"),
"cascata-do-avencal-parque-mundo-novo":C("Cachoeira do Avencal (15958653334).jpg","Otávio Nogueira","CC BY 2.0"),
"morro-do-campestre":C("Morro do Campestre Urubici.jpg","Rachmaninoff","CC BY-SA 4.0"),
"abrigo-1500-cachoeira-rio-dos-bugres":C("Urubici- Rio dos Bugres (15819655634).jpg","Otávio Nogueira","CC BY 2.0"),
"eco-parque-cachoeira-papua":{"u":"https://cachoeirapapua.com.br/images/og-share.jpg","a":"Eco Parque Cachoeira do Papuã (divulgação)","l":"","site":"https://cachoeirapapua.com.br/"},
"nascer-do-sol":{"d":"1Eb8FSOBWrR1gSXoyKuNq_aFOhAagIFWH","a":"Jonathan / Agência Somah","l":""},
"noite":C("Anoitecendo em Urubici.jpg","Scarlet silva","CC BY-SA 4.0"),
}
def pu(k,w=900):
    if "d" in PH[k]: return f"https://lh3.googleusercontent.com/d/{PH[k]['d']}=w{w}"
    if "u" in PH[k]: return PH[k]["u"]
    return "https://commons.wikimedia.org/wiki/Special:FilePath/"+urllib.parse.quote(PH[k]["f"].replace(" ","_"))+f"?width={w}"
def pdesc(k): return "" if "d" in PH[k] else "https://commons.wikimedia.org/wiki/File:"+urllib.parse.quote(PH[k]["f"].replace(" ","_"),safe="()_.,-")
def LOCK(s,n):
    return '<div class="lock"><span class="tag">GUIA · ACESSO PAGO</span><h2>As dicas de '+e(n)+' ficam no Guia</h2><p>Aqui no portal você vê o básico (entrada e mapa). Regras, horários e dicas para aproveitar melhor ficam no Guia:</p><ul><li>Regras, horários e quem paga menos</li><li>Como chegar e onde estacionar</li><li>Como encaixar no roteiro do dia</li><li>Plano B para dia de chuva</li></ul><a class="btn" href="/guia/'+s+'/">Ver como fica no Guia</a><a class="btn sec" href="/guia/">Conhecer o Guia</a></div>'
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

CSS="""
:root{--ink:#111;--paper:#fff;--soft:#f5f3ee;--line:#d9d6cc;--g:#14532d;--gl:#e7f1ea;--mut:#5d5b54;--y:#ffd60a}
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
dl{display:grid;grid-template-columns:150px 1fr;gap:10px 16px;margin:22px 0;border-top:3px solid var(--ink);border-bottom:1px solid var(--line);padding:16px 0}dt{color:var(--mut);font-size:13px;font-weight:700;text-transform:uppercase;letter-spacing:.06em}
.box{background:var(--soft);border-left:5px solid var(--g);padding:16px 20px;margin:22px 0}.box h2{margin:0 0 6px!important;font-size:22px!important}
.btn{display:inline-block;background:var(--ink);color:#fff;padding:10px 18px;font-weight:700;font-size:14px;text-decoration:none;margin:6px 8px 0 0}.btn:hover{background:var(--g)}
.gbar{background:#0f3d2a;color:#fff;border-bottom:4px solid #c8102e}.gw{max-width:1100px;margin:0 auto;padding:12px 18px;display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap}.gbrand{font:800 24px "Playfair Display",serif;color:#fff;text-decoration:none}.gbrand i{font-style:normal;color:#ffd9de}.gbrand span{font:800 10px Inter,sans-serif;letter-spacing:.1em;background:#c8102e;color:#fff;padding:3px 7px;margin-left:10px;vertical-align:middle}.gback{color:#fff;font:600 14px Inter,sans-serif;text-decoration:none;border:1px solid rgba(255,255,255,.5);padding:7px 12px}.gback:hover{background:#fff;color:#0f3d2a}.navg{background:#c8102e;color:#fff!important;padding:6px 12px!important;border-radius:2px}.lock{border:2px solid #c8102e;background:#fff5f6;padding:16px 18px;margin:18px 0}.lock h2{margin:0 0 6px;font-size:20px}.lock ul{margin:8px 0 12px 18px}.lock li{color:#777;filter:blur(3.5px);user-select:none}.lock .tag,.gr .tag{display:inline-block;background:#c8102e;color:#fff;font:800 11px Inter;letter-spacing:.08em;padding:3px 8px;margin-bottom:8px}.gr{background:#0f3d2a;color:#fff;text-align:center;padding:10px;font:700 13px Inter;letter-spacing:.04em}.gr a{color:#ffd9de}.two{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin:18px 0}@media(max-width:700px){.two{grid-template-columns:1fr}}.two>div{border:1px solid #ccc;padding:14px 16px}.two .g{border:2px solid #c8102e}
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
"""

DIAS=["segunda-feira","terça-feira","quarta-feira","quinta-feira","sexta-feira","sábado","domingo"]
MESES=["janeiro","fevereiro","março","abril","maio","junho","julho","agosto","setembro","outubro","novembro","dezembro"]
hoje=datetime.date.today()
DATA=f"{DIAS[hoje.weekday()]}, {hoje.day} de {MESES[hoje.month-1]} de {hoje.year}"

GBAR='''<div class="gbar"><div class="gw"><a class="gbrand" href="/guia/">Guia <i>Dicas Urubici</i><span>ACESSO PAGO</span></a><a class="gback" href="/">← Voltar ao portal (grátis)</a></div></div>'''
def page(path,title,desc,body,schema=None,og=None):
    robots='<meta name="robots" content="noindex">' if NOINDEX else ''
    ld='<script type="application/ld+json">'+json.dumps(schema,ensure_ascii=False)+'</script>' if schema else ''
    HEAD=GBAR if path.startswith("guia/") else f'''<div class="topbar"><div class="wrap"><span>{DATA} · Urubici, Serra Catarinense (SC)</span><span><a href="/guia/">Guia pago: roteiros e dicas</a><a href="/gastronomia/">Cupom de desconto</a></span></div></div>
<div class="mast"><a href="/"><div class="logo">Dicas <i>Urubici</i></div></a><p>Turismo e serviço na Serra Catarinense</p></div>
<nav class="main"><div class="wrap"><a href="/">Início</a><a href="/noticias/">Notícias</a><a href="/eventos/">Agenda</a><a href="/atrativos/">Atrativos</a><a href="/gastronomia/">Onde comer</a><a href="/como-chegar/">Como chegar</a><a href="/observatorio/">Observatório</a><a class="navg" href="/guia/">GUIA · acesso pago</a></div></nav>'''
    canon=SITE+"/"+path.replace("index.html","")
    ogi=f'<meta property="og:image" content="{og}">' if og else ''
    t=f'''<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}">{robots}<link rel="canonical" href="{canon}"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">{ogi}
<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700;800;900&family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet"><link rel="stylesheet" href="/portal.css?v=20261129c">{ld}</head><body>
{HEAD}
<main><div class="wrap">{body}</div></main>
<footer><div class="wrap"><h4>Dicas Urubici</h4><p>Valores, horários e regras conferidos em {CONF} nas fontes oficiais e sujeitos a mudança: confirme antes de ir. Alguns links são de afiliado: o Dicas pode receber comissão, sem custo extra para você. A Serra Bela Eco Pousada pertence ao criador do Dicas.</p><p style="margin-top:8px">Fotos de atrativos: Wikimedia Commons, licenças CC BY e CC BY-SA, com autoria em cada legenda. Fotos de eventos: divulgação dos organizadores e do portal urubici.com.br.</p></div></footer><script src="/t.js"></script></body></html>'''
    full=os.path.join(OUT,path);os.makedirs(os.path.dirname(full),exist_ok=True);open(full,"w").write(t)

os.makedirs(OUT,exist_ok=True);open(os.path.join(OUT,"portal.css"),"w").write(CSS)
urls=["","guia/","atrativos/","gastronomia/","observatorio/","eventos/"]


P="https://www.urubici.sc.gov.br"
NEWS=[
("25/11/2026","Obras","CASAN atualiza cronograma das obras de esgoto em Urubici","As obras de rede coletora seguem no Centro e nos bairros Nossa Senhora de Fátima e Baiano. A repavimentação de duas ruas está prevista para 18 de dezembro. Pode haver mudança temporária no trânsito: respeite a sinalização.","Notícias SC (Casan)","https://noticias.sc.gov.br/casan-atualiza-cronograma-das-obras-de-esgoto-em-urubici/",None),
("18/11/2026","Região","Urubici recebe encontro regional do Avança SC","Reunião promovida pela Amures ouviu setores da sociedade para definir propostas de desenvolvimento da Serra Catarinense.","Prefeitura de Urubici",P+"/noticia/853/urubici-recebe-encontro-regional-do-avanca-sc",P+"/imagens_noticia/1795020073343.jpeg"),
("16/11/2026","Turismo","Urubici apresenta atrativos a operadores no Festuris","O município levou seus atrativos a operadores de vários estados e participou de rodadas de negócios em uma das principais feiras de turismo do país.","Prefeitura de Urubici",P+"/noticia/852/urubici-abre-portas-para-novos-negocios-no-turismo-durante-o-festuris",P+"/imagens_noticia/1794859660753.jpg"),
("10/11/2026","Turismo","Urubici entre os principais destinos turísticos do Brasil","Segundo a Prefeitura, Urubici foi a cidade mais procurada para hospedagem na Serra Catarinense no inverno de 2026, com 54% das escolhas registradas.","Prefeitura de Urubici",P+"/noticia/849/muito-alem-do-frio:-urubici-conquista-espaco-entre-os-principais-destinos-turisticos-do-brasil",P+"/imagens_noticia/1794340352412.png"),
("09/11/2026","Eventos","Natal Iluminado 2026 começa com desfile natalino","O lançamento teve chegada do Papai Noel e acendimento das luzes de Natal.","Prefeitura de Urubici",P+"/noticia/848/urubici-celebra-natal-iluminado-2026-com-primeiro-desfile-natalino",P+"/imagens_noticia/1794254117806.png"),
("22/10/2026","Obras","Primeira rua do pacote de pavimentação recebe asfalto","A Rua Boanerges Pereira de Medeiros, onde fica o Hospital São José, abre o programa Urubici no Capricho, o maior de pavimentação da história do município.","Prefeitura de Urubici",P+"/noticia/846/primeira-rua-do-pacote-de-pavimentacao-recebe-asfalto-em-urubici",P+"/imagens_noticia/1792675142939.jpeg"),
("19/10/2026","Turismo","Urubici participa da FITPAR, no Paraguai","A participação na maior feira de turismo do Paraguai amplia parcerias com o trade internacional.","Prefeitura de Urubici",P+"/noticia/845/urubici-participa-da-fitpar-e-fortalece-lacos-com-o-turismo-paraguaio",P+"/imagens_noticia/1792433548725.png"),
("03/09/2026","Cultura","Fenatruta chega à 10ª edição","O Festival Nacional da Truta aconteceu de 4 a 6 de setembro, com música, gastronomia e Feira da Cidade.","Prefeitura de Urubici",P+"/noticia/839/fenatruta-chega-a-10%C2%AA-edicao-e-destaca-sabores-e-cultura-em-urubici",P+"/imagens_noticia/1788464772863.jpg"),
]
def ncard(n,big=False):
    d,cat,t,res,fonte,u,img=n
    im=f'<figure class="fig"><img loading="lazy" alt="{e(t)}" src="{img}"></figure>' if img else ''
    return f'<div class="story">{im}<span class="kick">{e(cat)} · {d}</span><h3><a rel="noopener" target="_blank" href="{u}">{e(t)}</a></h3><p>{e(res)}</p><p class="mini">Fonte: {e(fonte)}</p></div>'

# ---------- eventos ----------
def ev_img(u):
    return next((v for k,v in EXT.items() if u.endswith(k)),None)
def dia(d): return d[8:10].lstrip("0") or d[8:10], MESES[int(d[5:7])-1][:3].upper()

# ---------- paginas de atrativos ----------
cards=""
for s,n,pr,det,fonte,coord,res in A:
    lat,lon=coord.split(",")
    has=s in PH
    ticket=(f'<a class="btn" target="_blank" rel="noopener" href="{TK[s][0]}">Comprar ingresso online ({TK[s][1]})</a> ') if s in TK else ''
    body=f'''<article class="art"><p class="kick"><a href="/atrativos/" style="text-decoration:none">Atrativos</a></p><h1>{e(n)}</h1><p class="lead2">{e(res)}</p>
<div class="by">Informações conferidas em {CONF} · Fonte: {e(fonte)}</div>
{fig(s,n,1400,eager=True) if has else ''}{gal(s)}
<dl><dt>Entrada</dt><dd>{e(pr)}</dd><dt>Fonte oficial</dt><dd>{e(fonte)}</dd><dt>Conferido em</dt><dd>{CONF}</dd></dl>
<p>{ticket}<a class="btn sec" target="_blank" rel="noopener" href="https://www.google.com/maps?q={lat},{lon}">Ver no mapa</a></p>
{LOCK(s,n)}
<div class="box"><h2>Onde dormir perto</h2><p>Pousadas de Urubici com preço e datas disponíveis.</p><a class="more" href="/guia/#ficar">Ver pousadas →</a></div>
<div class="box"><h2>Monte seu roteiro</h2><p>Quer isso encaixado nos dias que você tem?</p><a class="more" href="/guia/#roteiro">Ver roteiro personalizado →</a></div>
<p class="mini">Preços mudam. Se algo estiver diferente, confirme na fonte oficial acima.</p></article>'''
    sch={"@context":"https://schema.org","@type":"TouristAttraction","name":n,"description":res,"geo":{"@type":"GeoCoordinates","latitude":lat,"longitude":lon},"address":{"@type":"PostalAddress","addressLocality":"Urubici","addressRegion":"SC","addressCountry":"BR"}}
    page(f"atrativos/{s}/index.html",f"{n}: preço, horário e regras | Dicas Urubici",f"{n} em Urubici: entrada {pr}. Regras e horários conferidos em {CONF}.",body,sch,pu(s,1200) if has else None)
    urls.append(f"atrativos/{s}/")
    rota={"morro-da-igreja":1,"cascata-veu-de-noiva":1,"gruta-nossa-senhora-de-lourdes":1,"serra-do-corvo-branco":1,"cascata-do-avencal-parque-mundo-novo":2,"eco-parque-cachoeira-papua":2,"morro-do-campestre":2,"abrigo-1500-cachoeira-rio-dos-bugres":3}.get(s)
    rtxt={1:"Rota 1 do Guia: Morro da Igreja, Véu de Noiva, Gruta Nossa Senhora de Lourdes e Serra do Corvo Branco.",2:"Rota 2 do Guia: Guardião do Avencal, Parque Mundo Novo (Avencal), Eco Parque Cachoeira do Papuã e Morro do Campestre.",3:"Rota 3 do Guia: Abrigo 1500 (Cachoeira Rio dos Bugres), em rota própria.",None:""}[rota]
    gb=f'''<div class="gr">ÁREA DO GUIA · EXEMPLO DE COMO FICA PARA QUEM ASSINA · <a href="/guia/">Conhecer o Guia</a></div>
<article class="art"><p class="kick"><span class="tag" style="background:#c8102e;color:#fff;padding:3px 8px;font-size:11px">GUIA · ACESSO PAGO</span></p><h1>{e(n)}: dicas do Guia</h1><p class="lead2">{e(res)}</p>
<div class="by">Dados conferidos em {CONF} · Fonte: {e(fonte)}</div>
{fig(s,n,1400,eager=True) if has else ''}{gal(s)}
<h2>Entrada</h2><p>{e(pr)}</p>
<h2>Regras e horários</h2><p>{e(det)}</p>
<h2>Encaixe no roteiro</h2><p>{e(rtxt)}</p>
<p>{ticket}<a class="btn sec" target="_blank" rel="noopener" href="https://www.google.com/maps?q={lat},{lon}">Ver no mapa</a><a class="btn sec" href="/atrativos/{s}/">Voltar à página do portal</a></p>
<p class="mini">Exemplo de página do Guia. Preços mudam: confirme na fonte oficial ({e(fonte)}).</p></article>'''
    page(f"guia/{s}/index.html",f"{n}: dicas do Guia | Dicas Urubici","Página do Guia Dicas Urubici.",gb)
    urls.append(f"guia/{s}/")
    ph=f'<span class="ph">{thumb(s,n)}</span>' if has else f'<span class="ph nophoto">{e(n[0])}</span>'
    cards+=f'<div class="card"><a href="/atrativos/{s}/">{ph}<b>{e(n)}</b><span class="p">Entrada: {e(pr)}</span></a></div>'

page("atrativos/index.html","Atrativos de Urubici: preços, horários e regras | Dicas Urubici","Os principais atrativos de Urubici com preço de entrada, horário e regras, conferidos nas fontes oficiais.",
f'<p class="kick">Guia</p><h1 class="pg">Atrativos de Urubici</h1><p class="lead">Preço, horário e regras de cada atrativo, conferidos nas fontes oficiais em {CONF}.</p><div class="sec"><div class="cards">{cards}</div></div>')

# ---------- gastronomia ----------
lis="".join(f"<li><b>{e(n)}</b> <span class='mini'>({e(t)})</span></li>" for n,t in R)


CH=[("Florianópolis","174 km","2h49","Pela BR-101 e BR-282, passando por Santo Amaro da Imperatriz, Rancho Queimado e Alfredo Wagner."),("Lages","112 km","1h42","Rota mais curta para quem vem do planalto ou do interior de SC."),("Porto Alegre","434 km","6h03","Rota mais rápida começa pela BR-101."),("Curitiba","455 km","6h24","Rota mais rápida pelo litoral e depois sobe a serra.")]
rows="".join(f"<tr><td><b>{a}</b></td><td>{b}</td><td>{c}</td><td>{e(d)}</td></tr>" for a,b,c,d in CH)
cb=f'''<article class="art"><p class="kick">Planeje</p><h1>Como chegar a Urubici</h1><p class="lead2">Urubici fica na Serra Catarinense. A maioria dos visitantes vem de carro, saindo de Florianópolis ou de Lages.</p>
<div class="by">Distâncias e tempos pela rota de carro mais rápida, calculados em 29/11/2026. Com trânsito, chuva ou neblina na serra, o tempo muda.</div>
{fig("nascer-do-sol","Nascer do sol com neblina sobre Urubici, visto de drone",1400,eager=True)}
<h2>Distância de carro</h2>
<table class="tbl" style="width:100%;border-collapse:collapse;margin:10px 0"><tr><th style="text-align:left">De</th><th style="text-align:left">Distância</th><th style="text-align:left">Tempo</th><th style="text-align:left">Caminho</th></tr>{rows}</table>
<p class="mini">Fonte: rotas calculadas em mapa online em 29/11/2026. O caminho citado para Florianópolis vem do guia Hotéis e Pousadas Brasil; confira no GPS antes de sair.</p>
<h2>De avião</h2><p>O aeroporto de Florianópolis (FLN) é o que tem mais voos para quem vem de longe. De lá são cerca de 3 horas de carro até Urubici, com aluguel de carro no aeroporto.</p>
<h2>Dicas de estrada</h2><ul><li>Na serra há curvas, neblina e chuva: saia com tempo e abasteça antes de subir.</li><li>A Serra do Corvo Branco (SC-370) está em obra de pavimentação. A inauguração está prevista para 19 de dezembro de 2026: <a href="/atrativos/serra-do-corvo-branco/">veja a situação</a>.</li><li>O sinal de celular falha em trechos: baixe o mapa offline.</li></ul>
<div class="box"><h2>Já sabe quando vem?</h2><p>Veja onde ficar e monte o roteiro.</p><a class="more" href="/guia/#ficar">Onde ficar →</a> &nbsp; <a class="more" href="/guia/#roteiro">Roteiro →</a></div></article>'''
page("como-chegar/index.html","Como chegar a Urubici: distância e tempo de carro | Dicas Urubici","Distância e tempo de carro de Florianópolis, Lages, Porto Alegre e Curitiba até Urubici, com dicas de estrada.",cb)
urls.append("como-chegar/")
open(os.path.join(OUT,"sitemap.xml"),"w").write('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+"".join(f"<url><loc>{SITE}/{u}</loc></url>" for u in urls)+"</urlset>")
open(os.path.join(OUT,"robots.txt"),"w").write("User-agent: *\n"+("Disallow: /\n" if NOINDEX else "Allow: /\n")+f"Sitemap: {SITE}/sitemap.xml\n")
print(len(urls),"urls")
