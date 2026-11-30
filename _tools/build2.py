import os,html,json,re,datetime,urllib.parse
SRC=open(""+os.path.join(os.path.dirname(os.path.abspath(__file__)),"build.py")+"").read().split("\n")
def grab(a,b): return "\n".join(SRC[a-1:b])
g={}
exec(grab(5,16),g)      # A
exec(grab(51,55),g)     # TK
exec(grab(69,70),g)     # R, GAD
exec(grab(85,86),g)     # SEG, CAD
exec(grab(102,110),g)    # EV, EXT
A,TK,R,GAD,SEG,CAD,EV,EXT=[g[k] for k in "A TK R GAD SEG CAD EV EXT".split()]

OUT=os.environ.get("OUT","/home/claude/dicasurubici")
SITE="https://dicasurubici.com"
NOINDEX=False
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
"abrigo-1500-cachoeira-rio-dos-bugres":{"u":"https://turismo.urubici.sc.gov.br/uploads/sites/507/2022/11/3120477.jpg","a":"Portal Municipal de Turismo de Urubici (divulgação)","l":"","site":"https://turismo.urubici.sc.gov.br/post-20244/"},
"salto-de-pendulo":{"u":"https://static.wixstatic.com/media/134943_acd0fde46ae64708a4c375b68480ba72~mv2.jpg/v1/fill/w_1400,h_790,al_c/134943_acd0fde46ae64708a4c375b68480ba72~mv2.jpg","a":"Natural Extremo (divulgação)","l":"","site":"https://www.saltodependulo.com.br/"},
"guardiao-do-avencal":{"u":"https://www.urubici.sc.gov.br/imagens_turismo/16093/maior_inscricoesrupestres1.jpg","a":"Prefeitura de Urubici, turismo (divulgação)","l":"","site":"https://www.urubici.sc.gov.br/turismo/41/inscricoes-rupestres"},
"eco-parque-cachoeira-papua":{"u":"https://cachoeirapapua.com.br/images/og-share.jpg","a":"Eco Parque Cachoeira do Papuã (divulgação)","l":"","site":"https://cachoeirapapua.com.br/"},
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
"guardiao-do-avencal":{"Horário":"Férias coletivas de 25/11 a 09/12/2026 (Instagram oficial). Depois: confirme com o parque","Instagram":"guardiaodoavencal"},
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
SITEL={"cascata-veu-de-noiva":"https://urubiciveudenoiva.com.br/","gruta-nossa-senhora-de-lourdes":"https://www.instagram.com/grutanossasenhoradelourdes_/","cascata-do-avencal-parque-mundo-novo":"https://parquemundonovooficial.com.br/","eco-parque-cachoeira-papua":"https://cachoeirapapua.com.br/","morro-do-campestre":"https://ingressos.parquemorrodocampestre.com.br/","abrigo-1500-cachoeira-rio-dos-bugres":"https://www.instagram.com/abrigo1500/","guardiao-do-avencal":"https://www.instagram.com/guardiaodoavencal/","salto-de-pendulo":"https://www.saltodependulo.com.br/"}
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
    return '<div class="lock"><span class="tag">GUIA · ACESSO PAGO</span><h2>As dicas de '+e(n)+' ficam no Guia</h2><p>Aqui no portal você vê o básico: entrada, horário, contato e mapa. As dicas ficam no Guia:</p><ul><li>Qual visitar primeiro e quais juntar no mesmo dia</li><li>Regras, quem paga menos e como chegar</li><li>Roteiros prontos por dia</li><li>Plano B para dia de chuva</li></ul><a class="btn" href="/guia/'+s+'/">Ver como fica no Guia</a><a class="btn sec" href="/guia/">Conhecer o Guia</a></div>'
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
.vchart{display:flex;align-items:flex-end;gap:3px;height:200px;margin:18px 0 6px;padding-top:18px}.vc{flex:1;height:100%;display:flex;flex-direction:column;justify-content:flex-end;align-items:center;min-width:0}.vb{width:100%;background:var(--g)}.vn{font-size:9px;color:var(--mut,#666);margin-bottom:2px}.vy{font-size:10px;margin-top:3px}@media(max-width:600px){.vn{display:none}}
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
PIXEL=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"pixel.html")).read()
def page(path,title,desc,body,schema=None,og=None):
    robots='<meta name="robots" content="noindex">' if NOINDEX else ''
    ld='<script type="application/ld+json">'+json.dumps(schema,ensure_ascii=False)+'</script>' if schema else ''
    HEAD=GBAR if path.startswith("guia/") else f'''<div class="topbar"><div class="wrap"><span>{DATA} · Urubici, Serra Catarinense (SC)</span><span><a href="/guia/">Guia pago: roteiros e dicas</a><a href="/gastronomia/">Cupom de desconto</a></span></div></div>
<div class="mast"><a href="/"><div class="logo">Dicas <i>Urubici</i></div></a><p>Turismo e serviço na Serra Catarinense</p></div>
<nav class="main"><div class="wrap"><a href="/">Início</a><a href="/noticias/">Notícias</a><a href="/eventos/">Agenda</a><a href="/atrativos/">Atrativos</a><a href="/o-que-fazer-em-urubici/">O que fazer</a><a href="/gastronomia/">Onde comer</a><a href="/como-chegar/">Como chegar</a><a href="/observatorio/">Observatório</a><a class="navg" href="/guia/">GUIA · acesso pago</a></div></nav>'''
    canon=SITE+"/"+path.replace("index.html","")
    og=og or pu("hero",1200)
    ogi=f'<meta property="og:image" content="{og}"><meta property="og:type" content="website"><meta property="og:site_name" content="Dicas Urubici"><meta property="og:locale" content="pt_BR"><meta property="og:url" content="{canon}"><meta name="twitter:card" content="summary_large_image">'
    t=f'''<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}">{robots}<link rel="canonical" href="{canon}"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">{ogi}
<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700;800;900&family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet"><link rel="stylesheet" href="/portal.css?v=20261129e">{ld}{PIXEL}</head><body>
{HEAD}
<main><div class="wrap">{body}</div></main>
<footer><div class="wrap"><h4>Dicas Urubici</h4><p>Valores, horários e regras conferidos em {CONF} nas fontes oficiais e sujeitos a mudança: confirme antes de ir. Alguns links são de afiliado: o Dicas pode receber comissão, sem custo extra para você. A Serra Bela Eco Pousada pertence ao criador do Dicas.</p><p style="margin-top:8px">Fotos de atrativos: Wikimedia Commons, licenças CC BY e CC BY-SA, com autoria em cada legenda. Fotos de eventos: divulgação dos organizadores e do portal urubici.com.br.</p></div></footer><script src="/t.js"></script></body></html>'''
    # Guia pago ainda nao lancado: links viram "em breve" (sem clique) e as paginas do guia ficam fora do Google
    if path.startswith("guia/") and 'name="robots"' not in t: t=t.replace('<meta name="description"','<meta name="robots" content="noindex"><meta name="description"',1)
    t=t.replace("GUIA · acesso pago","GUIA").replace("GUIA · ACESSO PAGO","GUIA · EM BREVE").replace("ÁREA DO GUIA · EXEMPLO DE COMO FICA PARA QUEM ASSINA","ÁREA DO GUIA · EM BREVE")
    t=re.sub(r'<a([^>]*?)href="[^"]*/guia/[^"]*"([^>]*)>(.*?)</a>',lambda m:'<span'+m.group(1)+m.group(2)+'>'+m.group(3).replace(" →","").replace("→","").strip()+' · <a href="/pre-venda/">em breve</a></span>',t,flags=re.S)
    t=t.replace("estão no Guia.","estarão no Guia, que chega em breve.").replace("ficam no Guia","ficarão no Guia (em breve)")
    full=os.path.join(OUT,path);os.makedirs(os.path.dirname(full),exist_ok=True);open(full,"w").write(t)

os.makedirs(OUT,exist_ok=True);open(os.path.join(OUT,"portal.css"),"w").write(CSS)
urls=["","guia/","atrativos/","gastronomia/","observatorio/","eventos/"]


P="https://www.urubici.sc.gov.br"
NEWS=[
("25/11/2026","Obras","CASAN atualiza cronograma das obras de esgoto em Urubici","As obras de rede coletora seguem no Centro e nos bairros Nossa Senhora de Fátima e Baiano. A repavimentação de duas ruas está prevista para 18 de dezembro. Pode haver mudança temporária no trânsito: respeite a sinalização.","Notícias SC (Casan)","https://noticias.sc.gov.br/casan-atualiza-cronograma-das-obras-de-esgoto-em-urubici/",None),
("30/11/2026","Obras","Corvo Branco: o que se sabe sobre a inauguração de 19 de dezembro","A pavimentação da SC-370 passou de 90%, faltam cerca de 150 m de concretagem e a inauguração tem show de Sérgio Reis. Veja datas, números da obra e o que as fontes ainda não informam.","Governo de SC (20/11) e NSC Total (24/11)","/noticias/inauguracao-serra-do-corvo-branco/",None),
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
    return f'<div class="story">{im}<span class="kick">{e(cat)} · {d}</span><h3><a {'' if u.startswith('/') else 'rel="noopener" target="_blank" '}href="{u}">{e(t)}</a></h3><p>{e(res)}</p><p class="mini">Fonte: {e(fonte)}</p></div>'

# ---------- eventos ----------
def ev_img(u):
    return next((v for k,v in EXT.items() if u.endswith(k)),None)
def dia(d): return d[8:10].lstrip("0") or d[8:10], MESES[int(d[5:7])-1][:3].upper()

# ---------- cameras ao vivo (Parque Altos da Serra do Corvo Branco, com autorizacao) ----------
CAMV="0d7916ba-db88-466c-bad1-75d0a5ddf931"
def camblock(s):
    if s!="serra-do-corvo-branco": return ""
    f=lambda i,t:f'<div><p class="mini"><b>{t}</b></p><div style="position:relative;padding-bottom:56.25%;height:0;overflow:hidden;background:#111"><iframe src="https://itechvision.ai/embed/video/{CAMV}/{i}" title="{t}" loading="lazy" allowfullscreen style="position:absolute;top:0;left:0;width:100%;height:100%;border:0"></iframe></div></div>'
    return ('<div class="box" id="cameras"><h2>Como está agora: câmeras ao vivo</h2>'
      '<p>Duas câmeras do Parque Altos da Serra do Corvo Branco, no alto da serra. O parque não abre com chuva ou neblina forte: veja o tempo antes de subir.</p>'
      '<div class="row3" style="grid-template-columns:repeat(auto-fit,minmax(280px,1fr))">'+f("85d0a8fd-a440-41ec-81a9-2970d2c28083","Câmera 1")+f("e2c99c59-475c-4a67-abf2-0f40b45d5415","Câmera 2")+'</div>'
      '<p class="mini">Imagens do Parque Altos da Serra do Corvo Branco, exibidas com autorização. Se a imagem não carregar, veja no <a rel="noopener" target="_blank" href="https://altoscorvobranco.com.br/">site do parque</a>.</p></div>')

# ---------- paginas de atrativos ----------
cards=""
for s,n,pr,det,fonte,coord,res in A:
    lat,lon=coord.split(",")
    has=s in PH
    ticket=(f'<a class="btn" target="_blank" rel="noopener" href="{TK[s][0]}">Comprar ingresso online ({TK[s][1]})</a> ') if s in TK else ''
    if s in SITEL: ticket+=f'<a class="btn sec" target="_blank" rel="noopener" href="{SITEL[s]}">Ver preço atual no site oficial</a> '
    body=f'''<article class="art"><p class="kick"><a href="/atrativos/" style="text-decoration:none">Atrativos</a></p><h1>{e(n)}</h1><p class="lead2">{e(res)}</p>
<div class="by">Informações conferidas em {CONF} · Fonte: {e(fonte)}</div>
{fig(s,n,1400,eager=True) if has else ''}{gal(s)}
<dl><dt>Entrada</dt><dd>{e(pr)}</dd>{basic(s)}<dt>Fonte oficial</dt><dd>{e(fonte)}</dd><dt>Conferido em</dt><dd>{CONF}</dd></dl>
<p>{ticket}<a class="btn sec" target="_blank" rel="noopener" href="{gmaps(n)}">Ver no Google Maps</a></p>
{camblock(s)}{LOCK(s,n)}
<div class="box"><h2>Onde dormir perto</h2><p>Pousadas de Urubici com preço e datas disponíveis.</p><a class="more" href="/guia/#ficar">Ver pousadas →</a></div>
<div class="box"><h2>Monte seu roteiro</h2><p>Quer isso encaixado nos dias que você tem?</p><a class="more" href="/guia/#roteiro">Ver roteiro personalizado →</a></div>
<p class="mini">Preços mudam. Se algo estiver diferente, confirme na fonte oficial acima.</p></article>'''
    sch={"@context":"https://schema.org","@type":"TouristAttraction","name":n,"description":res,"geo":{"@type":"GeoCoordinates","latitude":lat,"longitude":lon},"address":{"@type":"PostalAddress","addressLocality":"Urubici","addressRegion":"SC","addressCountry":"BR"}}
    page(f"atrativos/{s}/index.html",f"{n}: preço, horário e regras | Dicas Urubici",f"{n} em Urubici: entrada {pr}. Regras e horários conferidos em {CONF}.",body,sch,pu(s,1200) if has else None)
    urls.append(f"atrativos/{s}/")
    rota={"morro-da-igreja":1,"cascata-veu-de-noiva":1,"gruta-nossa-senhora-de-lourdes":1,"serra-do-corvo-branco":1,"cascata-do-avencal-parque-mundo-novo":2,"eco-parque-cachoeira-papua":2,"guardiao-do-avencal":2,"salto-de-pendulo":2,"morro-do-campestre":2,"abrigo-1500-cachoeira-rio-dos-bugres":3}.get(s)
    rtxt={1:"Rota 1 do Guia: Morro da Igreja, Véu de Noiva, Gruta Nossa Senhora de Lourdes e Serra do Corvo Branco.",2:"Rota 2 do Guia: Guardião do Avencal, Parque Mundo Novo (Avencal), Eco Parque Cachoeira do Papuã e Morro do Campestre.",3:"Rota 3 do Guia: Abrigo 1500 (Cachoeira Rio dos Bugres), em rota própria.",None:""}[rota]
    gb=f'''<div class="gr">ÁREA DO GUIA · EXEMPLO DE COMO FICA PARA QUEM ASSINA · <a href="/guia/">Conhecer o Guia</a></div>
<article class="art"><p class="kick"><span class="tag" style="background:#c8102e;color:#fff;padding:3px 8px;font-size:11px">GUIA · ACESSO PAGO</span></p><h1>{e(n)}: dicas do Guia</h1><p class="lead2">{e(res)}</p>
<div class="by">Dados conferidos em {CONF} · Fonte: {e(fonte)}</div>
{fig(s,n,1400,eager=True) if has else ''}{gal(s)}
{ficha(s,pr,rota)}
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
gb=f'''<article class="art"><p class="kick">Onde comer</p><h1>Onde comer em Urubici com desconto</h1><p class="lead2">{len(R)} restaurantes e cafés de Urubici aceitam o Passaporte Catarinense do Gastronomia a Dois: você pede um prato e ganha outro, ou tem 50% em prato para duas pessoas, conforme a oferta de cada casa.</p>
<div class="box"><h2>Cupom exclusivo do Dicas Urubici</h2><p>Use o cupom <b>dicasurubici</b> na compra do passaporte e ganhe <b>10% de desconto</b>.</p><p class="mini">Passaporte válido por 1 ano, em toda Santa Catarina. Compra pelo site do Gastronomia a Dois, uso no app.</p><a class="btn" rel="sponsored noopener" target="_blank" href="{GAD}">Comprar o passaporte</a></div>
<h2>Restaurantes de Urubici no passaporte</h2><ul>{lis}</ul>
<p class="mini">Lista conferida no site do Gastronomia a Dois em 29/11/2026. As ofertas de cada casa mudam: veja no app antes de ir.</p>
<div class="box"><h2>Monte seu roteiro com os restaurantes</h2><p>No roteiro personalizado, encaixamos almoço e jantar nos dias do passeio.</p><a class="more" href="/guia/#roteiro">Ver roteiro personalizado →</a></div></article>'''
page("gastronomia/index.html","Onde comer em Urubici: restaurantes do Passaporte Gastronomia a Dois | Dicas Urubici","Restaurantes de Urubici no Passaporte Catarinense do Gastronomia a Dois. Cupom dicasurubici com 10% de desconto.",gb)

# ---------- observatorio ----------
def kpi(k,v,sub): return f'<div class="kpi"><div class="k">{k}</div><div class="v">{v}</div><div class="s">{sub}</div></div>'
def bars(rows):
    m=max(v for _,v in rows);return '<div class="bars">'+"".join(f'<div class="br"><div class="t"><span>{e(n)}</span><b>{v}</b></div><div class="bar" style="width:{max(2,v/m*100):.1f}%"></div></div>' for n,v in rows)+'</div>'
VIS=[(2007,111062),(2008,101113),(2009,65889),(2010,66309),(2011,71320),(2012,110819),(2013,139743),(2014,87650),(2015,94412),(2016,108148),(2017,119631),(2018,54881),(2019,51449),(2020,38245),(2021,99463),(2022,109499),(2023,104537),(2024,120795),(2025,119898)]
def pt(n): return f"{n:,}".replace(",",".")
def vchart():
    m=max(v for _,v in VIS);cols=""
    for a,v in VIS:
        h=max(3,v/m*100);cols+=f'<div class="vc"><span class="vn">{round(v/1000)}k</span><div class="vb" style="height:{h:.1f}%" title="{a}: {pt(v)} visitas"></div><span class="vy">{str(a)[2:]}</span></div>'
    return f'<div class="vchart" role="img" aria-label="Visitas por ano ao Parque Nacional de São Joaquim, de 2007 a 2025">{cols}</div>'
ob=f'''<article class="art"><p class="kick">Observatório</p><h1>Observatório do Turismo de Urubici</h1><p class="lead2">Números públicos sobre população, empresas, prestadores cadastrados e hospedagem de temporada. Cada dado traz a fonte e a data. Atualizado em 30/11/2026.</p>
<p style="margin:16px 0">Urubici tem <b>560</b> empresas com atividade principal em turismo, <b>23,4%</b> das <b>2.397</b> do município. Só a hospedagem soma <b>324</b>.</p>
<h2>Visitantes: Parque Nacional de São Joaquim</h2><p>O parque recebeu <b>119.898 visitas em 2025</b>, quase igual a 2024 (120.795). O recorde da série é 2013, com <b>139.743</b>. É a única contagem oficial de visitantes de um atrativo de Urubici.</p>{vchart()}<p class="mini">Fonte: painel de visitação das unidades de conservação federais (ICMBio/MMA), atualizado em 23/06/2026 e lido em 30/11/2026. São visitas, não pessoas diferentes. O painel não traz 2000 a 2006 para este parque e pode ser revisado sem aviso. O acesso turístico do parque é pelo Morro da Igreja, com agendamento no ICMBio.</p>
<div class="kpis">{kpi("População (Censo 2022)","10.834","Estimativa 2025: 11.064. Fonte: IBGE")}{kpi("PIB municipal 2023","R$ 471,8 mi","+21,2% sobre 2022, valores correntes. Fonte: IBGE")}{kpi("Empresas de turismo","560","23,4% de todas as empresas. Fonte: Receita Federal (CNPJ), lida em 28/11/2026")}{kpi("Empresas de hospedagem","324","29,3 por mil habitantes. Fonte: Receita Federal (CNPJ)")}</div>
<h2>Empresas de turismo por segmento</h2>{bars(SEG)}
<p class="mini">Fonte: base de CNPJ da Receita Federal, lida na Casa dos Dados em 28/11/2026. Só a atividade principal (CNAE) conta. O agrupamento em segmentos é nosso, não oficial. CNPJ não é leito nem estabelecimento.</p>
<h2>Prestadores cadastrados no Cadastur</h2><p>São <b>160</b> registros de atividade em Urubici (146 prestadores distintos). A hospedagem lidera, com <b>65</b>.</p>{bars(CAD)}
<p class="mini">Fonte: consulta pública do Cadastur (Ministério do Turismo), lida em 29/11/2026. Leitura automática, pode errar por poucos registros. Só quem se cadastrou aparece, por isso é bem menos que as empresas do CNPJ.</p>
<h2>Hospedagem de temporada em números</h2>
<div class="kpis">{kpi("Ocupação média","35%","Airbtics: 34%")}{kpi("Diária média","R$ 475","AirDNA: US$ 101")}{kpi("Anúncios ativos","1.495","Só Airbnb (Airbtics): 1.227")}{kpi("Receita anual por anúncio","R$ 61 mil","AirDNA: US$ 11,6 mil")}</div>
<p class="mini">Fontes: AirDNA (página pública grátis, atualizada em 24/11/2026, dados até out/2026, em dólar) e Airbtics (página pública grátis, atualizada em 16/10/2026, só Airbnb, em reais). São estimativas de mercado, não dados oficiais. As contagens de anúncios divergem porque os métodos são diferentes: não some nem compare direto.</p>
<h2>O que ainda falta</h2><ul><li>Anúncios por bairro e tipo (só em planos pagos).</li><li>Ocupação e diária reais, só com dados das pousadas ou da ACIUR.</li><li>Fluxo de visitantes dos outros atrativos: só com dados da prefeitura ou dos próprios parques.</li><li>Série histórica de CNPJs.</li></ul>
<div class="box"><h2>Vai visitar Urubici?</h2><p>Veja onde dormir, o que levar e monte seu roteiro.</p><a class="more" href="/guia/#ficar">Onde ficar →</a> &nbsp; <a class="more" href="/atrativos/">Atrativos →</a> &nbsp; <a class="more" href="/gastronomia/">Onde comer →</a></div></article>'''
page("observatorio/index.html","Observatório do Turismo de Urubici: empresas, hospedagem e ocupação | Dicas Urubici","Números públicos do turismo de Urubici: visitantes do Parque Nacional de São Joaquim, empresas, Cadastur, ocupação e diária, com fonte e data.",ob)

# ---------- eventos ----------
evl=""
for d,dt,t,tp,loc,ds,f,u in EV:
    x=ev_img(u)
    img=f'<img loading="lazy" alt="{e(t)}" src="{x[0]}">' if x else '<div style="aspect-ratio:3/2;background:var(--gl)"></div>'
    btn=f'<p><a class="btn sec" target="_blank" rel="noopener" href="{x[1]}">{e(x[2])}</a></p>' if x and x[1] else ''
    evl+=f'<div class="ev">{img}<div><span class="kick">{e(tp)}</span><h2>{e(t)}</h2><p><b>{e(dt)}</b> · {e(loc)}</p><p>{e(ds)}</p><p class="mini">Fonte: <a rel="noopener" target="_blank" href="{u}">{e(f)}</a>, lida em 30/11/2026.</p>{btn}</div></div>'
eb=f'''<p class="kick">Agenda</p><h1 class="pg">Eventos em Urubici</h1><p class="lead">Próximos eventos da cidade, com fonte e data da leitura. Datas e horários podem mudar: confirme com a organização antes de ir.</p>{evl}
<div class="box"><h2>Natal Iluminado</h2><p>A Prefeitura abriu o Natal Iluminado 2026 em 6 de novembro, com desfile, Papai Noel e acendimento das luzes. A programação segue em 20 de dezembro. Fonte: <a rel="noopener" target="_blank" href="https://www.urubici.sc.gov.br/noticia/848/urubici-celebra-natal-iluminado-2026-com-primeiro-desfile-natalino">Prefeitura de Urubici</a>, nota de 09/11/2026.</p></div>
<p class="mini">A Prefeitura recebe inscrições para o calendário oficial de 2027 até as 16h de 11/12.</p>
<div class="box"><h2>Vai em um desses eventos?</h2><p>Reserve a hospedagem cedo: datas de evento lotam.</p><a class="more" href="/guia/#ficar">Onde ficar →</a></div>'''
page("eventos/index.html","Eventos em Urubici: agenda de dezembro de 2026 a 2027 | Dicas Urubici","Agenda de eventos de Urubici: Feira de Natal, réveillon, Corvo Branco Moto Festival, Mons Ultra Trail e mais, com fonte e data.",eb)

# ---------- home (portal) ----------
cb=[a for a in A if a[0]=="serra-do-corvo-branco"][0]
agenda="".join(f'<li><div class="d"><b>{dia(d)[0]}</b><span>{dia(d)[1]}</span></div><div><a href="/eventos/">{e(t)}</a><small>{e(loc)}</small></div></li>' for d,dt,t,tp,loc,ds,f,u in EV[:6])
def story(i,txt):
    d,dt,t,tp,loc,ds,f,u=EV[i];x=ev_img(u)
    im=f'<figure class="fig"><img loading="lazy" alt="{e(t)}" src="{x[0]}"></figure>' if x else ''
    return f'<div class="story">{im}<span class="kick">{e(tp)} · {e(dt)}</span><h3><a href="/eventos/">{e(t)}</a></h3><p>{e(txt)}</p></div>'
stories=story(0,EV[0][5])+story(2,EV[2][5])+story(3,EV[3][5])
home=f'''<div class="lead-grid"><div class="lead"><span class="kick">Estrada · Inauguração em 19 de dezembro</span>
<h1><a style="text-decoration:none" href="/atrativos/serra-do-corvo-branco/">Serra do Corvo Branco tem mais de 90% da pavimentação pronta</a></h1>
<p class="deck">A inauguração da obra na SC-370 está marcada para 19 de dezembro de 2026. O trânsito deve reabrir nas próximas semanas, segundo o governo de Santa Catarina.</p>
{fig("serra-do-corvo-branco","Serra do Corvo Branco, entre Urubici e Grão-Pará",1400,eager=True)}
<p style="margin-top:10px"><a class="more" href="/atrativos/serra-do-corvo-branco/">Veja como visitar →</a> &nbsp; <a class="more" href="/atrativos/serra-do-corvo-branco/#cameras">Câmeras ao vivo →</a></p></div>
<aside class="side"><h2>Agenda</h2><ul class="ag">{agenda}</ul><p style="margin-top:10px"><a class="more" href="/eventos/">Agenda completa →</a></p></aside></div>
<section class="sec"><div class="band"><span class="kick">Dados do turismo · Observatório</span><h2 style="margin:6px 0"><a style="text-decoration:none" href="/observatorio/">Parque Nacional de São Joaquim recebeu 119.898 visitas em 2025</a></h2><p>É a única contagem oficial de visitantes de um atrativo de Urubici. O número ficou perto do de 2024 (120.795); o recorde é de 2013, com 139.743. Fonte: ICMBio, lida em 30/11/2026.</p><p style="margin-top:8px"><a class="more" href="/observatorio/">Ver os dados →</a></p><hr style="border:0;border-top:1px solid var(--gl,#ddd);margin:14px 0"><p><b>Quase 1 em cada 4 empresas de Urubici é de turismo:</b> são 560 de 2.397, e a hospedagem lidera, com 324. Fonte: Receita Federal (CNPJ), lida em 28/11/2026.</p></div></section>
<section class="sec"><div class="sec-h"><h2>Em destaque na agenda</h2><a class="more" href="/eventos/">Todos os eventos →</a></div><div class="row3">{stories}</div></section>
<section class="sec"><div class="sec-h"><h2>Últimas notícias</h2><a class="more" href="/noticias/">Todas as notícias →</a></div><div class="row3">{"".join(ncard(n) for n in NEWS[:3])}</div></section>
<section class="sec"><div class="sec-h"><h2>Portal e Guia: o que é cada um</h2></div><div class="two"><div><span class="tag" style="background:#0f3d2a">PORTAL · GRÁTIS</span><h3>Notícias e informação básica</h3><p>Notícias, agenda de eventos, preço e horário dos atrativos, como chegar e dados do turismo. Livre para todos.</p></div><div class="g"><span class="tag">GUIA · ACESSO PAGO</span><h3>Dicas, roteiros e cupons</h3><p>Dicas de cada atrativo, roteiros prontos, onde ficar, o que levar e cupons de desconto dos parceiros.</p><a class="btn" href="/guia/">Conhecer o Guia</a></div></div></section>
<section class="sec"><div class="sec-h"><h2>Atrativos de Urubici</h2><a class="more" href="/atrativos/">Ver todos →</a></div><div class="cards">{cards}</div></section>
<section class="sec"><div class="sec-h"><h2>Observatório do turismo</h2><a class="more" href="/observatorio/">Ver os dados →</a></div>
<div class="nums"><div><div class="v">10.834</div><div class="k">habitantes (Censo 2022, IBGE)</div></div><div><div class="v">560</div><div class="k">empresas de turismo (Receita Federal)</div></div><div><div class="v">35%</div><div class="k">ocupação média (AirDNA, Airbtics)</div></div><div><div class="v">R$ 475</div><div class="k">diária média de temporada</div></div></div></section>
<section class="sec two"><div class="band"><span class="kick">Onde comer</span><h3>{len(R)} restaurantes de Urubici no Passaporte Gastronomia a Dois</h3><p>Peça um prato e ganhe outro. Com o cupom <b>dicasurubici</b> o passaporte sai com 10% de desconto.</p><p style="margin-top:8px"><a class="more" href="/gastronomia/">Ver restaurantes →</a></p></div>
<div class="band" style="background:var(--soft);border-color:var(--ink)"><span class="kick">Planeje a viagem</span><h3>Onde ficar, o que levar e roteiro</h3><p>Pousadas da cidade, lista do que levar para o frio da serra e um roteiro montado para os seus dias.</p><p style="margin-top:8px"><a class="more" href="/guia/#ficar">Onde ficar →</a> &nbsp; <a class="more" href="/guia/#roteiro">Roteiro →</a></p></div></section>'''
page("index.html","Dicas Urubici: atrativos, agenda e turismo na Serra Catarinense","Preços, horários e regras dos atrativos de Urubici, agenda de eventos e dados do turismo, conferidos nas fontes oficiais.",home,None,pu("serra-do-corvo-branco",1200))


page("noticias/index.html","Notícias de Urubici: turismo, obras e eventos | Dicas Urubici","Últimas notícias de Urubici com fonte e data: turismo, obras, estrada e eventos.",
f'<p class="kick">Notícias</p><h1 class="pg">Notícias de Urubici</h1><p class="lead">Resumos do que importa para quem vai visitar, com link para a fonte original. Atualizado em 30/11/2026.</p>'
f'<div class="box"><h2>Serra do Corvo Branco</h2><p>A inauguração da obra na SC-370 está marcada para 19 de dezembro de 2026, com mais de 90% da pavimentação pronta.</p><a class="more" href="/atrativos/serra-do-corvo-branco/">Veja como visitar →</a></div>'
f'<div class="sec"><div class="row3">{"".join(ncard(n) for n in NEWS)}</div></div>')
urls.append("noticias/")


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

GR=[("Região do Morro da Igreja e Corvo Branco",["morro-da-igreja","cascata-veu-de-noiva","gruta-nossa-senhora-de-lourdes","serra-do-corvo-branco"]),("Região do Avencal, Papuã e Campestre",["guardiao-do-avencal","cascata-do-avencal-parque-mundo-novo","salto-de-pendulo","eco-parque-cachoeira-papua","morro-do-campestre"]),("Rota própria",["abrigo-1500-cachoeira-rio-dos-bugres"])]
AD={a[0]:a for a in A}
hb=""
for tt,ss in GR:
    hb+=f'<h2>{e(tt)}</h2><div class="row3">'+"".join(f'<div class="box"><h3><a href="/atrativos/{s}/">{e(AD[s][1])}</a></h3><p>{e(AD[s][6])}</p><p class="mini"><b>Entrada:</b> {e(AD[s][2])}</p><a class="more" href="/atrativos/{s}/">Preço, horário e regras →</a></div>' for s in ss)+'</div>'
ob=f'''<article class="art"><p class="kick">Planeje</p><h1>O que fazer em Urubici: {len(A)} atrativos com preço e horário</h1><p class="lead2">Cachoeiras, mirantes, estrada de serra e aventura. Aqui você vê a entrada, o horário e a regra de cada atrativo, com link para a fonte oficial.</p>
<div class="by">Informações conferidas em {CONF} nas fontes oficiais. Preços mostrados como "a partir de", sem promoções: confirme no site do atrativo.</div>
{fig("nascer-do-sol","Nascer do sol com neblina sobre Urubici, visto de drone",1400,eager=True)}
{hb}
<h2>Roteiros grátis, por tempo e situação</h2><div class="row3">
<div class="box"><h3><a href="/o-que-fazer-em-urubici/1-dia/">Urubici em 1 dia</a></h3><p>Qual rota escolher quando você tem só um dia.</p></div>
<div class="box"><h3><a href="/o-que-fazer-em-urubici/2-dias/">Urubici em 2 dias</a></h3><p>As Rotas 1 e 2, uma por dia.</p></div>
<div class="box"><h3><a href="/o-que-fazer-em-urubici/3-dias/">Urubici em 3 dias</a></h3><p>As Rotas 1, 2 e 3, com o Abrigo 1500.</p></div>
<div class="box"><h3><a href="/o-que-fazer-em-urubici/com-chuva/">O que fazer com chuva</a></h3><p>O que funciona e o que evitar em dia de chuva.</p></div>
<div class="box"><h3><a href="/o-que-fazer-em-urubici/a-noite/">O que fazer à noite</a></h3><p>Jantar, agenda e cuidados na estrada.</p></div></div>
<p class="mini">Os roteiros completos, com a ordem certa, o que combina no mesmo dia e o plano de chuva detalhado, estão no Guia.</p>
<div class="box"><h2>Roteiro pronto para você</h2><p>Dicas de cada passeio, o que ir primeiro e plano B de chuva.</p><a class="more" href="/guia/">Conhecer o Guia →</a> &nbsp; <a class="more" href="/como-chegar/">Como chegar →</a> &nbsp; <a class="more" href="/eventos/">Agenda →</a></div></article>'''
page("o-que-fazer-em-urubici/index.html","O que fazer em Urubici: atrativos, preços e horários | Dicas Urubici","O que fazer em Urubici: cachoeiras, mirantes, Corvo Branco e aventura, com preço de entrada, horário e regras conferidos nas fontes oficiais.",ob)
urls.append("o-que-fazer-em-urubici/")

# ---------- paginas filhas do hub + noticia Corvo Branco ----------
def lk(sl):
    return f'<a href="/atrativos/{sl}/">{e(AD[sl][1])}</a>'
def li(sl,extra):
    return f'<li><b>{lk(sl)}</b> — entrada: {e(AD[sl][2])}. {extra}</li>'
R1=[("morro-da-igreja","Agende antes no ICMBio, pois abre cerca de 1 semana antes."),("cascata-veu-de-noiva","Aberta das 8h30 às 18h; fecha no Natal."),("gruta-nossa-senhora-de-lourdes","Aberta das 8h às 17h30."),("serra-do-corvo-branco","Melhor perto das 12h; depois das 15h a fenda fica na sombra. Confira a situação da obra.")]
R2=[("guardiao-do-avencal","Valor não confirmado; o Instagram oficial avisou férias coletivas de 25/11 a 09/12/2026."),("cascata-do-avencal-parque-mundo-novo","Aberta das 8h às 17h30."),("eco-parque-cachoeira-papua","O site oficial traz dois horários: confirme antes de ir."),("morro-do-campestre","Melhor no pôr do sol; sem agendamento.")]
R3=[("abrigo-1500-cachoeira-rio-dos-bugres","Prefira veículo 4x4; carro comum também consegue chegar. Contato: (49) 99180-9621.")]
def rota(t,sub,L): return f'<h2>{t}: {sub}</h2><ul style="margin-left:20px">'+"".join(li(a,b) for a,b in L)+'</ul>'
GUIA_BOX='<div class="box"><h2>Quer o roteiro completo?</h2><p>A ordem certa, o que combina no mesmo dia, dicas de cada passeio e o plano para dia de chuva estão no Guia.</p><a class="more" href="/guia/">Conhecer o Guia →</a> &nbsp; <a class="more" href="/o-que-fazer-em-urubici/">Todos os roteiros grátis →</a></div>'
NAVF='<p class="mini"><a href="/o-que-fazer-em-urubici/">O que fazer em Urubici</a> · <a href="/o-que-fazer-em-urubici/1-dia/">1 dia</a> · <a href="/o-que-fazer-em-urubici/2-dias/">2 dias</a> · <a href="/o-que-fazer-em-urubici/3-dias/">3 dias</a> · <a href="/o-que-fazer-em-urubici/com-chuva/">Com chuva</a> · <a href="/o-que-fazer-em-urubici/a-noite/">À noite</a></p>'
BY=f'<div class="by">Preços "a partir de" e horários conferidos em {CONF} nas fontes oficiais de cada atrativo. Mudam: confirme antes de ir.</div>'
def filha(slug,h1,lead,corpo,title,desc):
    body=f'<article class="art"><p class="kick">Planeje</p><h1>{h1}</h1><p class="lead2">{lead}</p>{BY}{corpo}{GUIA_BOX}{NAVF}</article>'
    page(f"o-que-fazer-em-urubici/{slug}/index.html",title,desc,body)
    urls.append(f"o-que-fazer-em-urubici/{slug}/")

filha("1-dia","O que fazer em Urubici em 1 dia","Com um dia só, escolha uma rota e não misture regiões. Os atrativos fecham entre 17h30 e 18h, então comece cedo.",
 '<p>Os atrativos de Urubici estão agrupados em rotas. Em 1 dia, o mais prático é fazer uma delas.</p>'+rota("Rota 1","Igreja, Véu, Gruta e Corvo",R1)+rota("Rota 2","Guardião, Mundo Novo, Papuã e Campestre",R2)+
 '<h2>Como escolher</h2><ul style="margin-left:20px"><li>Rota 1 tem entrada mais barata (Morro da Igreja é grátis, mas exige agendamento) e inclui o Corvo Branco.</li><li>Rota 2 junta os parques com cachoeira e aventura, e termina no pôr do sol do Campestre.</li><li>O Abrigo 1500 (Rota 3) e o Morro do Campestre ficam em lados opostos: não dá para encaixar os dois no mesmo dia.</li></ul>',
 "O que fazer em Urubici em 1 dia | Dicas Urubici","Qual rota escolher para visitar Urubici em 1 dia, com preço de entrada e horário dos atrativos conferidos nas fontes oficiais.")
filha("2-dias","O que fazer em Urubici em 2 dias","Com dois dias, uma rota por dia: Rota 1 em um e Rota 2 no outro.",
 rota("Dia com a Rota 1","Igreja, Véu, Gruta e Corvo",R1)+rota("Dia com a Rota 2","Guardião, Mundo Novo, Papuã e Campestre",R2)+
 '<h2>Antes de ir</h2><ul style="margin-left:20px"><li>Agende o Morro da Igreja assim que o formulário abrir: ele abre cerca de 1 semana antes, e para fim de semana a partir de segunda às 8h30.</li><li>O Véu de Noiva fecha no Natal.</li><li>Ver a situação do Corvo Branco: <a href="/noticias/inauguracao-serra-do-corvo-branco/">notícia sobre a inauguração</a>.</li></ul>',
 "O que fazer em Urubici em 2 dias | Dicas Urubici","Roteiro grátis de 2 dias em Urubici: Rota 1 e Rota 2, com preço e horário dos atrativos conferidos nas fontes oficiais.")
filha("3-dias","O que fazer em Urubici em 3 dias","Com três dias dá para fazer as três rotas, uma por dia.",
 rota("Dia 1","Rota 1",R1)+rota("Dia 2","Rota 2",R2)+rota("Dia 3","Rota 3",R3)+
 '<h2>Sobre o Abrigo 1500</h2><p>A cachoeira tem 218 m. Há camping a R$ 60 por diária por pessoa, segundo o Instagram oficial. A estrada pede cuidado, principalmente com chuva.</p>',
 "O que fazer em Urubici em 3 dias | Dicas Urubici","Roteiro grátis de 3 dias em Urubici: Rotas 1, 2 e 3, com preço e horário dos atrativos conferidos nas fontes oficiais.")
filha("com-chuva","O que fazer em Urubici com chuva","Nem toda atração para com chuva. Veja o que funciona, o que evitar e como ler a previsão.",
 '<h2>O que funciona com chuva</h2><ul style="margin-left:20px">'+li("salto-de-pendulo","Segundo o site oficial, a experiência acontece com chuva ou sol.")+
 '<li><b>Museu Brunken</b> — coleção de carros antigos, descrita no guia Serra Bela como programa coberto. Confirme horário e valor antes de ir.</li><li><b>Avencal Chocolates</b> — café e chocolate quente, parada indicada no Guia para dia de chuva. Consumo no local.</li><li><b>Igreja Matriz Nossa Senhora Mãe dos Homens</b> — no centro, visita rápida.</li>'+
 li("guardiao-do-avencal","Marcado no Guia como opção para dia de chuva; confirme horário e valor.")+'</ul>'
 '<h2>O que evitar ou confirmar</h2><ul style="margin-left:20px"><li><b>Serra do Corvo Branco:</b> a obra precisou de contenção de encostas por causa de deslizamentos (Governo de SC). Com chuva forte, confira a situação antes de ir.</li><li><b>Morro da Igreja:</b> a vista do litoral aparece nos dias limpos; com neblina ela pode sumir.</li><li><b>Abrigo 1500:</b> prefira veículo 4x4, principalmente com chuva.</li></ul>'
 '<h2>Como ler a previsão</h2><p>O ícone de chuva engana. Veja quantos milímetros estão previstos: muitas vezes é só uma garoa curta.</p>',
 "O que fazer em Urubici com chuva | Dicas Urubici","O que fazer em Urubici em dia de chuva: o que funciona, o que evitar e como ler a previsão, com base em fontes oficiais.")
filha("a-noite","O que fazer em Urubici à noite","Os atrativos fecham no fim da tarde. A noite é de jantar, agenda de eventos e estrada com cuidado.",
 '<h2>Atrativos fecham cedo</h2><p>Véu de Noiva fecha às 18h; Gruta e Cascata do Avencal, às 17h30. Para o fim do dia, o Morro do Campestre é indicado no pôr do sol.</p>'
 f'<h2>Jantar</h2><p>{len(R)} restaurantes de Urubici estão no Passaporte Gastronomia a Dois, entre eles Brazza Parrilla, Royal Urubici Pizza e Pasta, Villa Del Capo Pizzaria e Restaurante e Sinhá. Não temos os horários de cada casa: confirme antes de ir. <a href="/gastronomia/">Veja a lista e o cupom →</a></p>'
 '<h2>Eventos</h2><p>A Prefeitura informou que o Natal Iluminado 2026 começou em 9/11, com acendimento das luzes de Natal. Veja datas e locais na <a href="/eventos/">agenda</a>.</p>'
 '<h2>Na estrada à noite</h2><p>Na serra há curvas, neblina e chuva, e o sinal de celular falha em trechos. Baixe o mapa offline e saia com tempo.</p><p class="mini">Não temos dados verificados sobre bares e vida noturna: por isso não listamos.</p>',
 "O que fazer em Urubici à noite | Dicas Urubici","O que fazer em Urubici à noite: jantar, agenda de eventos e cuidados na estrada, com base em fontes verificadas.")

# noticia: Corvo Branco
GOV="https://noticias.sc.gov.br/pavimentacao-da-serra-do-corvo-branco-ultrapassa-90-de-conclusao-e-ja-tem-data-para-inauguracao/"
NSC="https://www.nsctotal.com.br/infraestrutura/serra-que-ja-foi-considerada-a-mais-temivel-do-brasil-ficou-fechada-por-quase-dois-anos-e-tem-data-para-reabrir-em-sc"
nb=f"""<article class="art"><p class="kick">Obras · Estrada</p><h1>Corvo Branco: o que se sabe sobre a inauguração de 19 de dezembro</h1>
<p class="lead2">A pavimentação da SC-370, entre Urubici e Grão-Pará, passou de 90%. O Governo de Santa Catarina marcou a inauguração para 19 de dezembro de 2026.</p>
<div class="by">Publicado em 30/11/2026, com base no Governo de SC (20/11/2026) e na NSC Total (24/11/2026). Só fatos das fontes.</div>
{fig("serra-do-corvo-branco","Serra do Corvo Branco, entre Urubici e Grão-Pará",1400,eager=True)}
<h2>O que está confirmado</h2><ul style="margin-left:20px"><li><b>Data:</b> inauguração em 19 de dezembro de 2026, um sábado.</li><li><b>Evento:</b> show do cantor Sérgio Reis com a Camerata de Florianópolis. Uma banda cultural de Treze Tílias e um concerto da Camerata também estão previstos, segundo a coluna de Edson Varela.</li><li><b>Obra:</b> trecho de 9,4 km da SC-370, sendo 2,6 km em concreto. O asfalto nos acessos por Urubici e por Grão-Pará já está concluído e sinalizado.</li><li><b>Andamento:</b> mais de 90% de execução. Restam cerca de 150 metros de pista para concretar, além de muros, contenções, barreiras de proteção e sinalização.</li><li><b>Investimento:</b> mais de R$ 56 milhões, pelo Programa Estrada Boa.</li><li><b>Tráfego:</b> a Secretaria de Infraestrutura e Mobilidade estima reabrir a rodovia nas próximas semanas. A NSC Total diz que a expectativa é liberar totalmente o tráfego na semana do Natal e do Ano-Novo.</li></ul>
<h2>Há quanto tempo está fechada</h2><p>Segundo a NSC Total, a serra está interditada para as obras desde março de 2025. Quem vinha de Grão-Pará a Urubici faz hoje um desvio de cerca de 3h30, contra pouco menos de 1 hora antes.</p>
<h2>O que as fontes ainda não informam</h2><p>Nenhuma delas traz o horário nem o local exato do evento de inauguração, nem a data certa da reabertura ao trânsito. Assim que houver comunicado oficial, o Dicas Urubici atualiza esta página.</p>
<h2>Para quem vai visitar</h2><p>Até a reabertura, confira a situação antes de ir. Veja a ficha do atrativo: <a href="/atrativos/serra-do-corvo-branco/">Serra do Corvo Branco</a>. Entrada grátis (rodovia SC-370); melhor perto das 12h.</p>
<p class="mini">Fontes: <a rel="noopener" target="_blank" href="{GOV}">Governo de SC, Notícias SC, 20/11/2026</a> · <a rel="noopener" target="_blank" href="{NSC}">NSC Total, 24/11/2026</a> · <a rel="noopener" target="_blank" href="https://edsonvarela.com.br/geral/sergio-reis-inaugura-corvo-branco/">Edson Varela</a>. Foto: Wikimedia Commons, com crédito na legenda.</p></article>"""
page("noticias/inauguracao-serra-do-corvo-branco/index.html","Corvo Branco: o que se sabe sobre a inauguração de 19 de dezembro | Dicas Urubici","Pavimentação da SC-370 passou de 90%. Inauguração marcada para 19/12/2026, com fatos e fontes do Governo de SC e da NSC Total.",nb,None,pu("serra-do-corvo-branco",1200))
urls.append("noticias/inauguracao-serra-do-corvo-branco/")

# ---------- formulario de interessados na pre-venda ----------
FORM_ENDPOINT=""   # coloque aqui a URL do Formspree/Apps Script para receber os cadastros; vazio = abre o e-mail do visitante
FORM_EMAIL="dicasurubici@gmail.com"
pv=f"""<article class="art"><p class="kick">Guia Dicas Urubici</p><h1>Pré-venda: entre na lista de interessados</h1>
<p class="lead2">O Guia Dicas Urubici chega em breve, com dicas de cada passeio, roteiros prontos e cupons de desconto. Deixe seus dados e avisamos primeiro quando abrir a pré-venda.</p>
<form id="pv" style="display:grid;gap:12px;max-width:560px;margin:18px 0">
<label>Nome<br><input name="nome" required autocomplete="name" style="width:100%;padding:10px;border:1px solid var(--line);border-radius:8px;font:inherit"></label>
<label>E-mail<br><input name="email" type="email" required autocomplete="email" style="width:100%;padding:10px;border:1px solid var(--line);border-radius:8px;font:inherit"></label>
<label>WhatsApp (opcional)<br><input name="whatsapp" type="tel" autocomplete="tel" placeholder="(48) 99999-9999" style="width:100%;padding:10px;border:1px solid var(--line);border-radius:8px;font:inherit"></label>
<label>Quando pretende visitar Urubici?<br><select name="quando" style="width:100%;padding:10px;border:1px solid var(--line);border-radius:8px;font:inherit"><option value="">Ainda não sei</option><option>Dezembro de 2026</option><option>Janeiro de 2027</option><option>Fevereiro de 2027</option><option>Março de 2027 ou depois</option><option>Já moro ou estou em Urubici</option></select></label>
<label>O que mais interessa?<br><select name="interesse" style="width:100%;padding:10px;border:1px solid var(--line);border-radius:8px;font:inherit"><option>Roteiros e dicas dos passeios</option><option>Cupons de desconto</option><option>Roteiro personalizado</option><option>Tudo isso</option></select></label>
<label style="display:flex;gap:8px;align-items:flex-start"><input type="checkbox" name="aceite" required style="margin-top:4px"><span>Aceito receber avisos sobre a pré-venda do Guia por e-mail ou WhatsApp. Uso seus dados só para isso e você pode pedir a exclusão a qualquer momento.</span></label>
<button class="btn" type="submit" style="justify-self:start;border:0;cursor:pointer">Quero ser avisado</button>
<p id="pvmsg" class="mini" role="status"></p></form>
<p class="mini">Entrar na lista não é compra e não tem compromisso. Preço e data da pré-venda ainda não foram definidos.</p>
<script>(function(){{var EP={json.dumps(FORM_ENDPOINT)},EM={json.dumps(FORM_EMAIL)};var f=document.getElementById("pv"),m=document.getElementById("pvmsg");
f.addEventListener("submit",function(ev){{ev.preventDefault();var d={{}};new FormData(f).forEach(function(v,k){{d[k]=v}});d.origem=location.href;d.data=new Date().toISOString();
if(EP){{m.textContent="Enviando...";fetch(EP,{{method:"POST",headers:{{"Content-Type":"application/json","Accept":"application/json"}},body:JSON.stringify(d)}}).then(function(r){{if(!r.ok)throw 0;f.reset();m.textContent="Pronto! Você está na lista. Avisaremos quando abrir a pré-venda.";if(window.fbq)fbq("track","Lead")}}).catch(function(){{m.textContent="Não foi possível enviar agora. Tente de novo em instantes."}})}}
else{{var b="Quero entrar na lista da pré-venda do Guia Dicas Urubici.%0A%0ANome: "+encodeURIComponent(d.nome)+"%0AE-mail: "+encodeURIComponent(d.email)+"%0AWhatsApp: "+encodeURIComponent(d.whatsapp||"")+"%0AQuando visita: "+encodeURIComponent(d.quando||"")+"%0AInteresse: "+encodeURIComponent(d.interesse);location.href="mailto:"+EM+"?subject="+encodeURIComponent("Pré-venda Guia Dicas Urubici")+"&body="+b;m.textContent="Abrimos seu e-mail com os dados prontos: é só enviar."}}}})}})();</script></article>"""
page("pre-venda/index.html","Pré-venda do Guia Dicas Urubici: entre na lista | Dicas Urubici","Entre na lista de interessados na pré-venda do Guia Dicas Urubici e seja avisado primeiro.",pv)
urls.append("pre-venda/")
urls=[u for u in urls if not u.startswith("guia/")]
open(os.path.join(OUT,"sitemap.xml"),"w").write('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+"".join(f"<url><loc>{SITE}/{u}</loc></url>" for u in urls)+"</urlset>")
open(os.path.join(OUT,"robots.txt"),"w").write("User-agent: *\n"+("Disallow: /\n" if NOINDEX else "Allow: /\n")+f"Sitemap: {SITE}/sitemap.xml\n")
print(len(urls),"urls")
