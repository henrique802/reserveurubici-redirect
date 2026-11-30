import os,html,json
SITE="https://reserveurubici.com.br"
NOINDEX=True  # trocar para False no lancamento
CONF="20/11/2026"
A=[
("morro-da-igreja","Morro da Igreja e Pedra Furada","Grátis","Agendamento obrigatório no ICMBio, com 1 formulário por veículo. Abre cerca de 1 semana antes; para fim de semana, a partir de segunda às 8h30. Retire o ingresso na sede do Parque Nacional (Av. Pedro Bernardo Warmling, 1542). Não pode levar pets nem drones. A trilha até a Pedra Furada só vai com condutor do ICMBio.","gov.br/icmbio, Parna São Joaquim, agendamento","-28.1250,-49.4744","Um dos pontos mais frios do Brasil, famoso pelo visual do litoral nos dias limpos."),
("cascata-veu-de-noiva","Cascata Véu de Noiva","R$ 40 online (de R$ 50)","Idoso 65+ R$ 25. PCD R$ 20. Até 9 anos grátis. São 3 cachoeiras e o estacionamento é grátis. Aberto todos os dias, das 8h30 às 18h, e fecha no Natal. A 1ª queda fica a 150 m da entrada.","urubiciveudenoiva.com.br e @cascataveudenoiva","-28.0763,-49.5186","Parque com três quedas, perto do centro."),
("gruta-nossa-senhora-de-lourdes","Gruta Nossa Senhora de Lourdes","R$ 10 por pessoa","Aberta todos os dias, das 8h às 17h30 (bio do Instagram oficial, conferida em 20/11/2026). Não é mais gratuita. Fica em Santa Terezinha, a cerca de 10 km do centro. A romaria é em outubro.","@grutanossasenhoradelourdes_","-28.0269,-49.5020","Gruta e santuário na zona rural."),
("serra-do-corvo-branco","Serra do Corvo Branco","Grátis (rodovia SC-370)","Pavimentação acima de 90% em novembro de 2026. O trânsito deve reabrir nas próximas semanas e a inauguração está marcada para 19/12/2026. Melhor perto das 12h; depois das 15h a fenda fica na sombra.","noticias.sc.gov.br","-28.0554,-49.3678","Estrada entre paredões de rocha."),
("cascata-do-avencal-parque-mundo-novo","Cascata do Avencal (Parque Mundo Novo)","R$ 60","Idoso R$ 30. Até 10 anos grátis. Elevador panorâmico de 100 m: R$ 75 à parte (par R$ 120 no site). Aberto todos os dias, das 8h às 17h30. SC-110, km 34. O ingresso vale por 6 meses.","parquemundonovooficial.com.br e @parquemundonovo","-28.0511,-49.6165","Cachoeira com elevador panorâmico."),
("eco-parque-cachoeira-papua","Eco Parque Cachoeira Papuã","R$ 60 online, R$ 80 no balcão","Sky Bike de 150 m: R$ 207 online. Balanço: R$ 57 online. Aberto todos os dias, das 9h às 17h (site e Instagram oficiais). Estacionamento grátis e acessível.","cachoeirapapua.com.br e @cachoeirapapua","-28.0478,-49.6342","Cachoeira com atividades de aventura."),
("morro-do-campestre","Morro do Campestre","R$ 50","Sem agendamento, aberto todos os dias. Melhor no pôr do sol. Tem o restaurante Paradouro.","ingressos.parquemorrodocampestre.com.br e @morro.docampestre","-27.9726,-49.6497","Mirante com passarelas, bom para o fim da tarde."),
("abrigo-1500-cachoeira-rio-dos-bugres","Abrigo 1500 (Cachoeira Rio dos Bugres)","R$ 40 por pessoa","Prefira veículo 4x4, principalmente com chuva. Carro comum também consegue chegar. Camping: R$ 60 por diária por pessoa. Contato: (49) 99180-9621. A cachoeira tem 218 m.","@abrigo1500","-27.9493,-49.4461","Cachoeira alta, com camping."),
]
CSS="""
:root{--bg:#0e0e0e;--card:#181818;--linha:#2a2a2a;--amarelo:#ffd60a;--ciano:#35e0d0;--texto:#f4f2ea;--cinza:#9a988f}
*{box-sizing:border-box;margin:0;padding:0}body{font-family:Inter,system-ui,sans-serif;background:var(--bg);color:var(--texto);line-height:1.6}
h1,h2,h3{font-family:Oswald,Impact,sans-serif;text-transform:uppercase;line-height:1.1}
a{color:var(--ciano)}.wrap{max-width:860px;margin:0 auto;padding:0 20px}
header{border-bottom:1px solid var(--linha);padding:14px 0}header .wrap{display:flex;gap:16px;align-items:center;flex-wrap:wrap}
header b{font-family:Oswald,sans-serif;text-transform:uppercase;font-size:20px;color:var(--amarelo)}header nav a{margin-right:14px;font-size:14px}
main{padding:36px 0 56px}h1{font-size:clamp(34px,6vw,56px);margin-bottom:12px}h2{font-size:26px;margin:28px 0 8px}
.lead{color:#cfcdc4;font-size:18px}dl{display:grid;grid-template-columns:150px 1fr;gap:10px 16px;margin:18px 0;background:var(--card);border:1px solid var(--linha);border-radius:14px;padding:18px}
dt{color:var(--cinza);font-size:14px}dd{font-size:16px}.box{background:var(--card);border:1px solid var(--linha);border-radius:14px;padding:18px;margin:22px 0}
.btn{display:inline-block;background:var(--amarelo);color:#000;padding:12px 22px;border-radius:999px;font-weight:700;text-decoration:none;margin:6px 8px 0 0}
.btn.sec{background:transparent;color:var(--texto);border:2px solid var(--linha)}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:14px;margin-top:18px}
.grid a.c{display:block;background:var(--card);border:1px solid var(--linha);border-radius:14px;padding:16px;text-decoration:none;color:var(--texto)}.grid a.c b{display:block;font-family:Oswald,sans-serif;text-transform:uppercase;font-size:19px}
.grid a.c span{color:var(--cinza);font-size:14px}footer{border-top:1px solid var(--linha);padding:24px 0;color:var(--cinza);font-size:13px}.mini{color:var(--cinza);font-size:13px}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:14px;margin:18px 0}.kpi{background:var(--card);border:1px solid var(--linha);border-top:3px solid var(--amarelo);border-radius:14px;padding:16px}
.kpi:nth-child(2){border-top-color:var(--ciano)}.kpi .k{color:var(--cinza);font-size:13px}.kpi .v{font-family:Oswald,sans-serif;font-size:34px;color:var(--amarelo);margin:4px 0}.kpi .s{color:var(--cinza);font-size:12px}
.bars{display:grid;gap:10px;margin:14px 0}.br .t{display:flex;justify-content:space-between;font-size:15px}.bar{height:10px;border-radius:5px;margin-top:4px;background:linear-gradient(90deg,var(--ciano),var(--amarelo))}
@media(max-width:560px){dl{grid-template-columns:1fr}}
"""
def page(path,title,desc,body,schema=None):
    e=html.escape
    robots='<meta name="robots" content="noindex">' if NOINDEX else ''
    ld='<script type="application/ld+json">'+json.dumps(schema,ensure_ascii=False)+'</script>' if schema else ''
    canon=SITE+"/"+path.replace("index.html","")
    t=f'''<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}">{robots}<link rel="canonical" href="{canon}">
<link href="https://fonts.googleapis.com/css2?family=Oswald:wght@600;700&family=Inter:wght@400;600&display=swap" rel="stylesheet"><link rel="stylesheet" href="/portal.css">{ld}</head><body>
<header><div class="wrap"><b>Dicas Urubici</b><nav><a href="/atrativos/">Atrativos</a><a href="/gastronomia/">Onde comer</a><a href="/eventos/">Eventos</a><a href="/observatorio/">Observatório</a><a href="/#ficar">Onde ficar</a><a href="/#levar">O que levar</a></nav></div></header>
<main><div class="wrap">{body}</div></main>
<footer><div class="wrap">Dicas Urubici. Valores conferidos em {CONF} nas fontes oficiais e sujeitos a mudança: confirme antes de ir. Alguns links são de afiliado: o Dicas pode receber comissão, sem custo extra para você. A Serra Bela Eco Pousada pertence ao criador do Dicas.</div></footer><script src="/t.js"></script></body></html>'''
    full=os.path.join("site",path);os.makedirs(os.path.dirname(full),exist_ok=True);open(full,"w").write(t)
os.makedirs("site",exist_ok=True);open("site/portal.css","w").write(CSS)
urls=["","atrativos/"]
cards=""
TK={"eco-parque-cachoeira-papua":("https://cachoeirapapua.com.br/aventuras/visitacao-ao-mirante","cachoeirapapua.com.br"),
"morro-do-campestre":("https://ingressos.parquemorrodocampestre.com.br/","ingressos.parquemorrodocampestre.com.br"),
"cascata-veu-de-noiva":("https://ticket.nucleodeturismo.com.br/index.php?ticket_id=dfd7468ac613286cdbb40872c8ef3b06&acao=detalhes-produto&grupo=1&categoria=1","Visite Urubici"),
"cascata-do-avencal-parque-mundo-novo":("https://parquemundonovooficial.com.br/","parquemundonovooficial.com.br")}
for s,n,pr,det,fonte,coord,res in A:
    lat,lon=coord.split(",")
    body=f'''<p class="mini"><a href="/atrativos/">Atrativos de Urubici</a></p><h1>{html.escape(n)}</h1><p class="lead">{html.escape(res)} Valores e regras conferidos em {CONF}.</p>
<dl><dt>Entrada</dt><dd>{html.escape(pr)}</dd><dt>Regras e horários</dt><dd>{html.escape(det)}</dd><dt>Fonte oficial</dt><dd>{html.escape(fonte)}</dd><dt>Conferido em</dt><dd>{CONF}</dd></dl>
<p>{('<a class="btn" target="_blank" rel="noopener" href="'+TK[s][0]+'">Comprar ingresso online ('+TK[s][1]+')</a> ') if s in TK else ''}<a class="btn sec" target="_blank" rel="noopener" href="https://www.google.com/maps?q={lat},{lon}">Ver no mapa</a></p>
<div class="box"><h2 style="margin-top:0">Onde dormir perto</h2><p>Veja pousadas de Urubici com preço e datas disponíveis.</p><a class="btn" href="/#ficar">Ver pousadas</a></div>
<div class="box"><h2 style="margin-top:0">Monte seu roteiro</h2><p>Quer isso encaixado em um roteiro com os dias que você tem? Peça o roteiro personalizado.</p><a class="btn sec" href="/#roteiro">Ver roteiro personalizado</a></div>
<p class="mini">Preços mudam. Se algo estiver diferente, confirme na fonte oficial acima.</p>'''
    sch={"@context":"https://schema.org","@type":"TouristAttraction","name":n,"description":res,"geo":{"@type":"GeoCoordinates","latitude":lat,"longitude":lon},"address":{"@type":"PostalAddress","addressLocality":"Urubici","addressRegion":"SC","addressCountry":"BR"}}
    page(f"atrativos/{s}/index.html",f"{n}: preço, horário e regras | Dicas Urubici",f"{n} em Urubici: entrada {pr}. Regras e horários conferidos em {CONF}.",body,sch)
    urls.append(f"atrativos/{s}/")
    cards+=f'<a class="c" href="/atrativos/{s}/"><b>{html.escape(n)}</b><span>{html.escape(pr)}</span></a>'

R=[("Avencal Chocolates","Chocolateria"),("Brazza Parrilla","Restaurante"),("Chateau Du Valle","Restaurante"),("Guardião do Avencal Bar Café","Almoço"),("Hot Dog das Patroas","Lanches"),("Moller Haus Café Colonial","Café"),("Paradouro Don Jones","Restaurante"),("Pimenta Rosa","Restaurante"),("Rancho Urubici","Buffet"),("Restaurante Bodegão","Restaurante"),("Royal Urubici Pizza e Pasta","Pizzaria"),("Serranos Burguer","Burgueria"),("Sinhá","Restaurante"),("Velho Oeste Steak Burguer","Lanches"),("Villa Del Capo Pizzaria e Restaurante","Pizzaria")]
GAD="https://gastronomiaadois.com.br/passaporte-catarinense/comprar"
lis="".join(f"<li><b>{html.escape(n)}</b> <span class='mini'>({html.escape(t)})</span></li>" for n,t in R)
gb=f'''<h1>Onde comer em Urubici com desconto</h1><p class="lead">{len(R)} restaurantes e cafés de Urubici aceitam o Passaporte Catarinense do Gastronomia a Dois: você pede um prato e ganha outro, ou tem 50% em prato para duas pessoas, conforme a oferta de cada casa.</p>
<div class="box"><h2 style="margin-top:0">Cupom exclusivo do Dicas Urubici</h2><p>Use o cupom <b>dicasurubici</b> na compra do passaporte e ganhe <b>10% de desconto</b>.</p><p class="mini">Passaporte válido por 1 ano, em toda Santa Catarina. Compra pelo site do Gastronomia a Dois, uso no app.</p><a class="btn" rel="sponsored noopener" target="_blank" href="{GAD}">Comprar o passaporte</a></div>
<h2>Restaurantes de Urubici no passaporte</h2><ul style="margin-left:20px">{lis}</ul>
<p class="mini">Lista conferida no site do Gastronomia a Dois em 29/11/2026. As ofertas de cada casa mudam: veja no app antes de ir.</p>
<div class="box"><h2 style="margin-top:0">Monte seu roteiro com os restaurantes</h2><p>No roteiro personalizado, encaixamos almoço e jantar nos dias do passeio.</p><a class="btn sec" href="/#roteiro">Ver roteiro personalizado</a></div>'''
page("gastronomia/index.html","Onde comer em Urubici: restaurantes do Passaporte Gastronomia a Dois | Dicas Urubici","Restaurantes de Urubici no Passaporte Catarinense do Gastronomia a Dois. Cupom dicasurubici com 10% de desconto.",gb)
urls.append("gastronomia/")
page("atrativos/index.html","Atrativos de Urubici: preços, horários e regras | Dicas Urubici","Os principais atrativos de Urubici com preço de entrada, horário e regras, conferidos nas fontes oficiais.",f'<h1>Atrativos de Urubici</h1><p class="lead">Preço, horário e regras de cada atrativo, conferidos nas fontes oficiais em {CONF}.</p><div class="grid">{cards}</div>')

# ---- observatorio
def kpi(k,v,sub): return f'<div class="kpi"><div class="k">{k}</div><div class="v">{v}</div><div class="s">{sub}</div></div>'
def bars(rows):
    m=max(v for _,v in rows);return '<div class="bars">'+"".join(f'<div class="br"><div class="t"><span>{html.escape(n)}</span><b>{v}</b></div><div class="bar" style="width:{max(2,v/m*100):.1f}%"></div></div>' for n,v in rows)+'</div>'
SEG=[("Hospedagem",324),("Alimentação",163),("Agências e operadores",40),("Eventos e lazer",25),("Comércio turístico",8)]
CAD=[("Meios de hospedagem",65),("Guias de turismo",35),("Restaurantes, cafeterias e bares",23),("Agências de turismo",10),("Prestadores especializados em segmentos",10),("Parques e atrações de lazer",6),("Locadoras de veículos",3),("Organizadoras de eventos",2),("Transportadoras turísticas",2),("Acampamentos turísticos",2),("Casas de espetáculos",1),("Centros de convenções",1)]
ob=f'''<h1>Observatório do Turismo de Urubici</h1><p class="lead">Números públicos sobre população, empresas, prestadores cadastrados e hospedagem de temporada. Cada dado traz a fonte e a data. Atualizado em 29/11/2026.</p>
<p style="margin:16px 0">Urubici tem <b>560</b> empresas com atividade principal em turismo, <b>23,4%</b> das <b>2.397</b> do município. Só a hospedagem soma <b>324</b>.</p>
<div class="kpis">{kpi("População (Censo 2022)","10.834","Estimativa 2025: 11.064. Fonte: IBGE")}{kpi("PIB municipal 2023","R$ 471,8 mi","+21,2% sobre 2022, valores correntes. Fonte: IBGE")}{kpi("Empresas de turismo","560","23,4% de todas as empresas. Fonte: Receita Federal (CNPJ), lida em 28/11/2026")}{kpi("Empresas de hospedagem","324","29,3 por mil habitantes. Fonte: Receita Federal (CNPJ)")}</div>
<h2>Empresas de turismo por segmento</h2>{bars(SEG)}
<p class="mini">Fonte: base de CNPJ da Receita Federal, lida na Casa dos Dados em 28/11/2026. Só a atividade principal (CNAE) conta. O agrupamento em segmentos é nosso, não oficial. CNPJ não é leito nem estabelecimento.</p>
<h2>Prestadores cadastrados no Cadastur</h2><p>São <b>160</b> registros de atividade em Urubici (146 prestadores distintos). A hospedagem lidera, com <b>65</b>.</p>{bars(CAD)}
<p class="mini">Fonte: consulta pública do Cadastur (Ministério do Turismo), lida em 29/11/2026. Leitura automática, pode errar por poucos registros. Só quem se cadastrou aparece, por isso é bem menos que as empresas do CNPJ.</p>
<h2>Hospedagem de temporada em números</h2>
<div class="kpis">{kpi("Ocupação média","35%","Airbtics: 34%")}{kpi("Diária média","R$ 475","AirDNA: US$ 101")}{kpi("Anúncios ativos","1.495","Só Airbnb (Airbtics): 1.227")}{kpi("Receita anual por anúncio","R$ 61 mil","AirDNA: US$ 11,6 mil")}</div>
<p class="mini">Fontes: AirDNA (página pública grátis, atualizada em 24/11/2026, dados até out/2026, em dólar) e Airbtics (página pública grátis, atualizada em 16/10/2026, só Airbnb, em reais). São estimativas de mercado, não dados oficiais. As contagens de anúncios divergem porque os métodos são diferentes: não some nem compare direto.</p>
<h2>O que ainda falta</h2><ul style="margin-left:20px"><li>Anúncios por bairro e tipo (só em planos pagos).</li><li>Ocupação e diária reais, só com dados das pousadas ou da ACIUR.</li><li>Fluxo de visitantes: prefeitura e Parque Nacional de São Joaquim.</li><li>Série histórica de CNPJs.</li></ul>
<div class="box"><h2 style="margin-top:0">Vai visitar Urubici?</h2><p>Veja onde dormir, o que levar e monte seu roteiro.</p><a class="btn" href="/#ficar">Onde ficar</a><a class="btn sec" href="/atrativos/">Atrativos</a><a class="btn sec" href="/gastronomia/">Onde comer</a></div>'''
page("observatorio/index.html","Observatório do Turismo de Urubici: empresas, hospedagem e ocupação | Dicas Urubici","Números públicos do turismo de Urubici: empresas, Cadastur, ocupação e diária de temporada, com fonte e data.",ob)
urls.append("observatorio/")

EV=[("2026-12-11","11 a 13 de dezembro","PROVA | Fodaxman XTRI","Esporte","Serra Catarinense, região de Urubici","Etapa brasileira do circuito XTRI World Tour: natação, ciclismo e corrida de montanha, com cerimônia dos finishers na cidade no dia 13.","urubici.com.br/eventos","https://www.urubici.com.br/eventos/prova-fodaxman-xtri-2026-12-11"),
("2026-12-19","19 de dezembro","Inauguração da Serra do Corvo Branco","Urubici","SC-370, entre Urubici e Grão-Pará","Entrega da obra com programação especial. Horário não divulgado nas fontes lidas.","Portal Engeplus, 20/11/2026","https://engeplus.com.br/noticia/obra-da-serra-do-corvo-branco-ja-tem-data-de-inauguracao-e-programacao-tera-show"),
("2026-12-20","20 de dezembro","10ª Feira da Cidade: Feira de Natal","Feira","Urubici","Exposição e venda de produtos da região, no calendário oficial de eventos do município. A Prefeitura também anuncia uma grande atração de Natal nesse dia, dentro do Natal Iluminado.","urubici.com.br/eventos e Prefeitura de Urubici (nota de 09/11/2026)","https://www.urubici.com.br/eventos/10a-feira-da-cidade-feira-de-natal-2026-12-20"),
("2026-12-31","31 de dezembro a 1º de janeiro","Réveillon Empire Serra Royale","Réveillon","Empire Serra Royale, SC-110 km 391","Virada no hotel, a partir de R$ 350 segundo o portal oficial. Na Sympla as vendas constam como encerradas: confirme com a organização.","urubici.com.br/eventos e Sympla","https://www.urubici.com.br/eventos/reveillon-empire-serra-royale-2026-12-31"),
("2027-01-29","29 a 31 de janeiro de 2027","Corvo Branco Moto Festival","Moto","Parque de Exposições Manoel Prá, SC-110 km 371","Três dias de encontro de motociclistas e mototuristas, promovido pela equipe da Quati Republic.","urubici.com.br/eventos","https://www.urubici.com.br/eventos/corvo-branco-moto-festival-2027-01-29"),
("2027-03-12","12 a 14 de março de 2027","Expedição Urubici: Altos da Serra","Aventura","Serra Catarinense","Expedição self-drive para donos de 4x4 por trilhas e mirantes elevados, da Tropas Expedições, com estrutura de apoio.","urubici.com.br/eventos","https://www.urubici.com.br/eventos/expedicao-urubici-altos-da-serra-2027-03-12"),
("2027-03-25","25 a 28 de março de 2027","Expedição off-road da Duke Expedições","Aventura","Região de Urubici","Expedição guiada de 4 dias, com comboio 4x4, guias e equipe de apoio.","urubici.com.br/eventos","https://www.urubici.com.br/eventos/urubici-25-a-28-de-marco-de-2027-duke-expedicoes-2027-03-25"),
("2027-04-30","30 de abril a 2 de maio de 2027","Mons Ultra Trail Urubici 2027","Corrida","Arena a 917 m de altitude, Urubici","2ª edição, com provas de 50K, 25K e 12K nas montanhas de Urubici.","urubici.com.br/eventos","https://www.urubici.com.br/eventos/mons-ultra-trail-urubici-2027-2027-04-30")]
EXT={'prova-fodaxman-xtri-2026-12-11': ('https://zkystiwbznxulaxoxqgi.supabase.co/storage/v1/object/public/portals/9c5297ee-89af-4f6f-911a-541813232150/editorial/events/57144d48-689e-4349-a425-16d431aac5c2/hero-v2-fodaxman.jpg', 'https://en.fodaxman.com.br/inscricao', 'Site do Fodaxman'), 'reveillon-empire-serra-royale-2026-12-31': ('https://zkystiwbznxulaxoxqgi.supabase.co/storage/v1/object/public/portals/9c5297ee-89af-4f6f-911a-541813232150/editorial/events/3e23b5c4-658a-4a28-86e8-eb7b213f8568/hero-v2-reveillon.jpg', '', ''), 'corvo-branco-moto-festival-2027-01-29': ('https://zkystiwbznxulaxoxqgi.supabase.co/storage/v1/object/public/portals/9c5297ee-89af-4f6f-911a-541813232150/editorial/events/16d85155-16cd-4f8c-93f0-5db007dfe3db/hero-corvo-branco.webp', '', ''), 'expedicao-urubici-altos-da-serra-2027-03-12': ('https://zkystiwbznxulaxoxqgi.supabase.co/storage/v1/object/public/portals/9c5297ee-89af-4f6f-911a-541813232150/editorial/events/fdac182a-5d47-4ef3-a97a-3d0c13c51ff4/hero-v2-tropas.jpg', 'https://tropasexpedicoes.com.br/produto/expedicao-urubici-altos-da-serra/', 'Tropas Expedições'), '2027-03-25': ('https://zkystiwbznxulaxoxqgi.supabase.co/storage/v1/object/public/portals/9c5297ee-89af-4f6f-911a-541813232150/editorial/events/f456259c-4145-4098-99c3-0ee730e9fc48/hero-v2-duke.webp', 'https://www.dukexpedicoes.com.br/expedicoes/urubici-mar-2027/', 'Duke Expedições'), '2027-04-30': ('https://zkystiwbznxulaxoxqgi.supabase.co/storage/v1/object/public/portals/9c5297ee-89af-4f6f-911a-541813232150/editorial/events/d53659fc-6b99-4a14-8fd6-8123355cdb81/hero-mons.jpg', 'https://monsultratrail.com.br/urubici/', 'Mons Ultra Trail'), '2026-12-20': ('https://zkystiwbznxulaxoxqgi.supabase.co/storage/v1/object/public/portal-urubici-media/gastronomy/montes/lanches.jpg', '', '')}
evl="".join(f'<div class="box">{('<img loading="lazy" alt="'+html.escape(t)+'" style="width:100%;max-height:240px;object-fit:cover;border-radius:10px;margin-bottom:10px" src="'+x[0]+'">') if (x:=next((v for k,v in EXT.items() if u.endswith(k)),None)) else ''}<span class="mini">{html.escape(tp)}</span><h2 style="margin:4px 0 6px;font-size:22px">{html.escape(t)}</h2><p><b>{html.escape(dt)}</b> · {html.escape(loc)}</p><p>{html.escape(d)}</p><p class="mini">Fonte: <a rel="noopener" target="_blank" href="{u}">{html.escape(f)}</a>, lida em 29/11/2026.</p>{('<p><a class="btn sec" target="_blank" rel="noopener" href="'+x[1]+'">'+x[2]+'</a></p>') if x and x[1] else ''}</div>' for _,dt,t,tp,loc,d,f,u in EV)
eb=f'''<h1>Eventos em Urubici</h1><p class="lead">Próximos eventos da cidade, com fonte e data da leitura. Datas e horários podem mudar: confirme com a organização antes de ir.</p>{evl}
<div class="box"><h2 style="margin-top:0">Natal Iluminado</h2><p>A Prefeitura abriu o Natal Iluminado 2026 em 6 de novembro, com desfile, Papai Noel e acendimento das luzes. A programação segue em 20 de dezembro. Fonte: <a rel="noopener" target="_blank" href="https://www.urubici.sc.gov.br/noticia/848/urubici-celebra-natal-iluminado-2026-com-primeiro-desfile-natalino">Prefeitura de Urubici</a>, nota de 09/11/2026.</p></div>
<p class="mini">A Prefeitura recebe inscrições para o calendário oficial de 2027 até as 16h de 11/12.</p>
<div class="box"><h2 style="margin-top:0">Vai em um desses eventos?</h2><p>Reserve a hospedagem cedo: datas de evento lotam.</p><a class="btn" href="/#ficar">Onde ficar</a><a class="btn sec" href="/atrativos/">Atrativos</a></div>'''
page("eventos/index.html","Eventos em Urubici: agenda de dezembro de 2026 a 2027 | Dicas Urubici","Agenda de eventos de Urubici: Feira de Natal, réveillon, Corvo Branco Moto Festival, Mons Ultra Trail e mais, com fonte e data.",eb)
urls.append("eventos/")
open("site/sitemap.xml","w").write('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+"".join(f"<url><loc>{SITE}/{u}</loc></url>" for u in urls)+"</urlset>")
open("site/robots.txt","w").write("User-agent: *\n"+("Disallow: /\n" if NOINDEX else "Allow: /\n")+f"Sitemap: {SITE}/sitemap.xml\n")
print(len(urls),"urls")
