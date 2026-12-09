#!/bin/zsh
# 이매중 1·2학년 영어 분석 8편: 남은 3편 발행 재시도 → 링크 채워 8편 업데이트 (2026-12-09, 블로거 rateLimit 대응)
cd ~/Documents/mission/_tools
for K in CLIENT_ID CLIENT_SECRET REFRESH_TOKEN; do export BLOGGER_$K="$(security find-generic-password -s likasuni-BLOGGER_$K -w)"; done; export BLOGGER_BLOG_ID=489843540806914986
PY=~/.local/share/uv/python/cpython-3.12-macos-aarch64-none/bin/python3.12
LB2="내신분석,이매중,이매중 영어내신,영어,중2영어"
typeset -A T
T[cocos-2026-12-imaems-g2-english-q4.html]="2026 이매중 2학년 영어 내신 4번 사역동사 분석｜2학기 기말고사, made us create, got everyone to work"
T[cocos-2026-12-imaems-g2-english-q21.html]="2026 이매중 2학년 영어 내신 21번 어법 분석｜2학기 기말고사, 틀린 것만 모두 — 수 일치와 관계대명사"
T[cocos-2026-12-imaems-g2-english-seo.html]="2026 이매중 2학년 영어 내신 논술형 분석｜2학기 기말고사, 사역동사 + 원급 비교 15단어"
posted(){ python3 -c "import json,sys;d=json.load(open('blogger_posted.json'));sys.exit(0 if 'cocos:file:$1' in d else 1)"; }
for i in {1..18}; do
  left=0
  for f in cocos-2026-12-imaems-g2-english-q4.html cocos-2026-12-imaems-g2-english-q21.html cocos-2026-12-imaems-g2-english-seo.html; do
    posted $f && continue
    $PY blogger_publish_file.py blog_queue/$f "${T[$f]}" "$LB2" --blog=cocos 2>&1 | grep -E "발행|reason" | head -1
    posted $f || left=1
  done
  [ $left = 0 ] && break
  echo "$(date +%H:%M) 대기"; sleep 600
done
[ $left = 0 ] || { echo "포기: 아직 남음"; exit 1; }
python3 - <<'PY'
import json
d=json.load(open('blogger_posted.json'))
m={'g1':'g1-english','g1q8':'g1-english-q8','g1q16':'g1-english-q16','g1seo':'g1-english-seo','g2':'g2-english','g2q4':'g2-english-q4','g2q21':'g2-english-q21','g2seo':'g2-english-seo'}
json.dump({k:d['cocos:file:cocos-2026-12-imaems-'+v+'.html']['url'] for k,v in m.items()},open('blog_queue/imaems-g12-english-links.json','w'),ensure_ascii=False,indent=1)
PY
python3 gen_imaems_g12_english.py blog_queue/imaems-g12-english-links.json >/dev/null
python3 - <<'PY' > /tmp/imaems_titles.txt
import json
d=json.load(open('blogger_posted.json'))
for k,v in d.items():
  if 'imaems-g1-english' in k or 'imaems-g2-english' in k: print(k.split('file:')[1]+'\t'+v['title'])
PY
while IFS=$'\t' read f t; do
  case $f in *g1*) LB="내신분석,이매중,이매중 영어내신,영어,중1영어";; *) LB="$LB2";; esac
  for j in {1..6}; do
    out=$($PY blogger_publish_file.py blog_queue/$f "$t" "$LB" --blog=cocos --update 2>&1)
    echo "$out" | grep -q rateLimit || { echo "$out" | tail -1; break; }
    sleep 600
  done
done < /tmp/imaems_titles.txt
echo 완료
