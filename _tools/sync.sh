#!/bin/bash
# copia o site para o espelho reserveurubici.com.br (canonical aponta para dicasurubici.com; JS leve leva o visitante ao mesmo caminho em dicasurubici.com)
set -e
R=/home/claude/reserveurubici-redirect; S=/home/claude/dicasurubici
cd $R && git fetch -q origin && git checkout -q -B main origin/main
find . -mindepth 1 -maxdepth 1 ! -name .git ! -name CNAME ! -name README.md -exec rm -rf {} +
(cd $S && tar --exclude=.git --exclude=CNAME -cf - .) | (cd $R && tar xf -)
echo -n "reserveurubici.com.br" > $R/CNAME
rm -rf $R/.github 2>/dev/null || true
touch $R/.nojekyll
# redirecionamento leve (GitHub Pages nao faz 301): mantem caminho, query e #hash. So roda no host do espelho.
python3 - "$R" <<'PY'
import sys,os
R=sys.argv[1]
JS=r'<script>if(/(^|\.)reserveurubici\.com\.br$/.test(location.hostname)){location.replace("https://dicasurubici.com"+location.pathname+location.search+location.hash)}</script>'
for d,_,fs in os.walk(R):
    if "/.git" in d: continue
    for f in fs:
        if f.endswith(".html"):
            p=os.path.join(d,f); t=open(p,encoding="utf-8").read()
            if "location.replace(\"https://dicasurubici.com" in t: continue
            i=t.find("<head>")
            if i<0: continue
            open(p,"w",encoding="utf-8").write(t[:i+6]+JS+t[i+6:])
PY
git add -A && git -c user.name="Dicas Urubici" -c user.email="dicasurubici@gmail.com" commit -qm "Espelho do site" -m "Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01P7mJU8HsmhU8uxD2kWpykK" && git push -q origin HEAD:main
