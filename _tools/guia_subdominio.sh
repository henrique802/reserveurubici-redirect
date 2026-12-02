#!/bin/bash
# Gera a pasta do subdominio guia.dicasurubici.com (repo separado do GitHub Pages) a partir de guia/ deste site.
set -e
S=/home/claude/dicasurubici; D=${1:-/home/claude/guia-subdominio}
rm -rf "$D"; mkdir -p "$D"
cp -r $S/guia/. "$D"/
find "$D" -name .aba -delete
echo -n "guia.dicasurubici.com" > "$D/CNAME"; touch "$D/.nojekyll"
printf 'User-agent: *\nDisallow: /\n' > "$D/robots.txt"
python3 - "$D" <<'PY'
import sys,os,re
D=sys.argv[1]; H="https://dicasurubici.com"
for d,_,fs in os.walk(D):
    for f in fs:
        if not f.endswith(".html"): continue
        p=os.path.join(d,f); t=open(p,encoding="utf-8").read()
        # caminhos do portal (fora do guia) passam a apontar para o dominio principal
        t=re.sub(r'(href|src)="/(?!guia/)([^"]*)"',lambda m:f'{m.group(1)}="{H}/{m.group(2)}"',t)
        t=re.sub(r'(["\'])/(fotos|atrativos|eventos|gastronomia|observatorio|privacidade|t\.js)',lambda m:f'{m.group(1)}{H}/{m.group(2)}',t)
        t=t.replace('href="/guia/','href="/')
        t=t.replace('href="https://dicasurubici.com/"','href="https://dicasurubici.com/"')
        open(p,"w",encoding="utf-8").write(t)
PY
echo "pronto em $D"; ls "$D" | head -50 | tr '\n' ' '
