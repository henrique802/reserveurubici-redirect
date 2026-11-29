#!/bin/bash
# copia o site para o espelho reserveurubici.com.br (canonical aponta para dicasurubici.com)
set -e
R=/home/claude/reserveurubici-redirect; S=/home/claude/dicasurubici
cd $R && git pull -q --rebase
find . -mindepth 1 -maxdepth 1 ! -name .git ! -name CNAME ! -name README.md -exec rm -rf {} +
(cd $S && tar --exclude=.git --exclude=CNAME -cf - .) | (cd $R && tar xf -)
echo -n "reserveurubici.com.br" > $R/CNAME
rm -rf $R/.github 2>/dev/null || true
touch $R/.nojekyll
git add -A && git -c user.name="Dicas Urubici" -c user.email="dicasurubici@gmail.com" commit -qm "Espelho do site" -m "Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01P7mJU9RHYcRXG63BGe4q9u" && git push -q
