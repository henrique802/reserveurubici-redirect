# Como atualizar o site
- build.py guarda os dados (atrativos, restaurantes, eventos). build2.py gera as páginas: `OUT=<pasta do repo> python3 _tools/build2.py`.
- NEWS e EV (em build2.py/build.py) são as notícias e eventos: atualizar com fontes oficiais (urubici.sc.gov.br/noticias, urubici.com.br), sempre com fonte e data.
- A SPA do guia fica em guia/index.html (editada à mão). Não sobrescrever.
- Depois de publicar, copiar o site para o espelho: repo henrique802/reserveurubici-redirect (manter o CNAME reserveurubici.com.br; domínio principal e canonical: dicasurubici.com). Nunca copiar o CNAME de um repo para o outro, nem a pasta .git.

# Regra permanente: empresas novas
Quando o Henrique passar empresas (vinícola, restaurante, pousada, parque, passeio): pesquisar site, Instagram e Google Meu Negócio (Firecrawl), criar `dados/negocios/<slug>.json` (com "tipo") e relatar o que achou e o que está incerto. Conferência diária pela tarefa agendada; mudanças vão para `dados/fila/` e só entram no site com aprovação dele. Conflito entre fontes: vale o canal oficial mais recente (Instagram/site da própria empresa) e registrar a divergência.

## Regra de cruzamento Site ↔ Guia (ordem do Henrique, 01/12/2026)
Tudo que entra no site também entra no Guia pago (nosso produto de venda). `sync_guia.py` roda no fim do `build2.py` e regrava o bloco `/*FICHAS-INI*/…/*FICHAS-FIM*/` em `guia/index.html` com as fichas de vinícolas e restaurantes (aba Atrativos, categoria Sabor). Pousadas (tipo "pousada") já entram na aba Ficar. Fichas novas de outros tipos (passeios): estender `sync_guia.py`. Texto novo, correção, link: conferir se o Guia precisa do mesmo ajuste.
