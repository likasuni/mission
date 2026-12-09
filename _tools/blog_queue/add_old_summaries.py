"""지난 분석 글 맨 위(인사말 앞)에 한 줄 요약(cocos-summary)을 넣는다. 원본은 blog_queue/_backup_before_summary/ 에 있음."""
import json, sys, time, html, urllib.request
sys.path.insert(0, '.')
import blogger_post as bp
S = json.load(open('blog_queue/old-analysis-summaries.json'))
log = json.load(open('blogger_posted.json'))
tok = bp.access_token()
P = '<p class="cocos-summary" style="margin:0 0 14px;font-weight:800;color:#1B2A4A;">{}</p>\n'
def ins(c, s):
    if 'cocos-summary' in c: return None
    i = c.find('안녕하세요'); j = c.rfind('<p', 0, i)
    return c[:j] + P.format(html.escape(s, quote=False)) + c[j:]
for name, s in S.items():
    e = log[f'cocos:file:{name}.html']
    p = json.load(open(f'blog_queue/_backup_before_summary/{name}.json'))
    new = ins(p['content'], s)
    if new is None: print('skip(있음)', name); continue
    for t in range(6):
        try:
            bp.update(tok, e['id'], p['title'], new, p.get('labels') or []); print('ok', name); break
        except Exception as ex:
            print('retry', name, str(ex)[:120]); time.sleep(60 * (t + 1))
    else: print('FAIL', name)
    try:
        lf = f'blog_queue/{name}.html'; lc = open(lf).read(); ln = ins(lc, s)
        if ln: open(lf, 'w').write(ln)
    except FileNotFoundError: pass
    time.sleep(2)
