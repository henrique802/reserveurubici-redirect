# Como atualizar o site
- build.py guarda os dados (atrativos, restaurantes, eventos). build2.py gera as páginas: `OUT=<pasta do repo> python3 _tools/build2.py`.
- NEWS e EV (em build2.py/build.py) são as notícias e eventos: atualizar com fontes oficiais (urubici.sc.gov.br/noticias, urubici.com.br), sempre com fonte e data.
- A SPA do guia fica em guia/index.html (editada à mão). Não sobrescrever.
- Depois de publicar, copiar o site para o espelho: repo henrique802/reserveurubici-redirect (manter o CNAME reserveurubici.com.br; domínio principal e canonical: dicasurubici.com). Nunca copiar o CNAME de um repo para o outro, nem a pasta .git.
