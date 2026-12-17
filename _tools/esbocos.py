# Esboços de comparação (liberado ao Google). Rodar depois do build2.py.
import os,re
OUT=os.environ.get("OUT",".")
def rd(p): return open(os.path.join(OUT,p),encoding="utf-8").read()
def wr(p,s):
    os.makedirs(os.path.dirname(os.path.join(OUT,p)),exist_ok=True)
    open(os.path.join(OUT,p),"w",encoding="utf-8").write(s)

DARK="""<style>
:root{--ink:#111;--paper:#fff;--soft:#f7f5ef;--line:#e3e0d5;--g:#ffd60a;--gl:#fff3b0;--mut:#5d5b54;--y:#ffd60a}
body{background:radial-gradient(120% 40% at 50% 0,#f7f5ef,#111 100%) no-repeat,#111}
nav.main{background:#111;border-top-color:#ffd60a;border-bottom-color:#e3e0d5}
.btn{background:#ffd60a;color:#3a2a00}.btn:hover{background:#fff}
.btn.sec{background:transparent;color:#111;border-color:#111}.btn.sec:hover{background:#111;color:#fff}
.ag .d{background:#ffd60a;color:#3a2a00}
footer{background:#111;color:#bbb}footer a{color:#ddd}footer h4{color:#ffd60a}
.lead,.lead .deck,.art .lead2{color:#222}.story p{color:#444}
.fig img{background:#f7f5ef}
a{color:inherit}
</style>"""
h=rd("index.html")
h=h.replace("</head>",DARK+"</head>",1)
h=re.sub(r'<link rel="canonical"[^>]*>','',h)
h=h.replace("<title>","<title>[ESBOÇO verde] ",1)
pass  # sem noindex: site aberto ao Google
wr("esboco/index.html",h)

# /links com o visual do site (jornal)
l=rd("links/index.html")
items=re.findall(r'<a class="link" href="([^"]+)">\s*<span class="ico">([^<]*)</span>\s*<span><b>([^<]*)</b><small>(.*?)</small></span>',l,re.S)
secs=re.findall(r'<h3 class="sec"[^>]*>([^<]*)</h3>',l)
quick=re.findall(r'<nav class="quick".*?</nav>',l,re.S)[0]
qa=re.findall(r'<a href="([^"]+)">([^<]*)</a>',quick)
hero=re.search(r'<a class="hero" href="([^"]+)">',l).group(1)
head=re.search(r'<head>.*?</head>',rd("index.html"),re.S).group(0)
head=re.sub(r'<title>.*?</title>','<title>Dicas Urubici | Links (esboço jornal)</title>',head,flags=re.S)
head=re.sub(r'<link rel="canonical"[^>]*>','<link rel="canonical" href="https://dicasurubici.com/links/jornal/">',head)
head=head.replace('<meta property="og:url" content="https://dicasurubici.com/">','<meta property="og:url" content="https://dicasurubici.com/links/jornal/">')
head=re.sub(r'<script>.*?</script>','',head,flags=re.S)
css="""<style>
.lk{max-width:620px;margin:0 auto;padding:0 20px}
.lk .mast{padding:26px 0 10px}
.lk .handle{text-align:center;font-size:13px;color:var(--mut);margin-bottom:6px}
.lk .tagl{text-align:center;font-family:"Playfair Display",Georgia,serif;font-size:19px;font-style:italic;margin:10px 0 22px;color:#333}
.lk .top{border-top:3px solid var(--ink);border-bottom:1px solid var(--ink);padding:18px 0;margin-bottom:6px}
.lk .top .kick{display:block;margin-bottom:6px}
.lk .top h2{font-size:30px;margin-bottom:8px}.lk .top p{font-size:15px;color:#333;margin-bottom:10px}
.lk .qk{display:flex;gap:0;border-bottom:1px solid var(--ink);margin-bottom:6px}
.lk .qk a{flex:1;text-align:center;padding:12px 4px;font-weight:700;font-size:13px;text-transform:uppercase;letter-spacing:.08em;text-decoration:none;border-right:1px solid var(--line)}
.lk .qk a:last-child{border:0}.lk .qk a:hover{color:var(--g)}
.lk h3.sec{font-family:Inter,system-ui,sans-serif;font-size:11px;font-weight:800;letter-spacing:.14em;text-transform:uppercase;color:var(--g);margin:24px 0 4px;padding-bottom:6px;border-bottom:1px solid var(--line)}
.lk .it{display:flex;gap:14px;align-items:baseline;padding:14px 0;border-bottom:1px solid var(--line);text-decoration:none}
.lk .it:hover b{color:var(--g)}
.lk .it .n{font-size:22px;width:30px;flex:none}
.lk .it b{display:block;font-family:"Playfair Display",Georgia,serif;font-size:20px;line-height:1.2}
.lk .it small{display:block;font-size:13.5px;color:var(--mut);margin-top:4px;line-height:1.4}
.lk .it .ar{margin-left:auto;font-size:20px;color:var(--g)}
.lk .cupom{background:var(--y);font-weight:800;font-size:12px;padding:1px 7px}
.lk .fin{text-align:center;font-size:12px;color:var(--mut);padding:26px 0 40px;line-height:1.6}
</style>"""
body='<body><div class="lk"><div class="mast"><a href="/"><div class="logo">Dicas <i>Urubici</i></div></a><p>Serra Catarinense · SC</p></div><div class="handle">@dicas.urubici</div><p class="tagl">Urubici é o nosso lugar no mundo. E queremos mostrar ele pra você.</p>'
body+=f'<a class="top" style="display:block;text-decoration:none" href="{hero}"><span class="kick">Novo site</span><h2>dicasurubici.com</h2><p>Atrativos com preço e horário, agenda de eventos, notícias e o guia de roteiros da Serra Catarinense.</p><span class="btn" style="margin:0">Acessar o site →</span></a>'
body+='<nav class="qk">'+"".join(f'<a href="{u}">{t}</a>' for u,t in qa)+'</nav>'
# primeira seção: 3 primeiros; segunda: resto
cut=[0,3,len(items)]
for i,s in enumerate(secs[:2]):
    body+=f'<h3 class="sec">{s}</h3>'
    for u,ic,t,sm in items[cut[i]:cut[i+1]]:
        body+=f'<a class="it" href="{u}"><span class="n">{ic}</span><span><b>{t}</b><small>{sm}</small></span><span class="ar">›</span></a>'
body+='<div class="fin">Preços e regras podem mudar. Confirme no site oficial de cada atrativo.<br>Dicas Urubici · Serra Catarinense, SC</div></div></body></html>'
wr("links/jornal/index.html",head.replace("</head>",css+'</head>',1).join(["<!DOCTYPE html><html lang=\"pt-BR\">",""])+body)
print("esbocos ok")
