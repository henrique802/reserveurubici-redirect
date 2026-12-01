# Fichas vivas dos negócios
- `negocios/<slug>.json`: preço, horário, regras, fontes (site, Instagram, Google Meu Negócio), data da última conferência e o que mudou. O site lê estas fichas ao ser gerado (`_tools/build2.py`).
- `fila/AAAA-MM-DD.md`: mudanças que o robô achou e que esperam aprovação do dono. Nada vai para o site sem aprovação.
- Ferramenta: `python3 _tools/fichas.py` (lista, conferir, mudanca).
