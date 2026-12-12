#!/usr/bin/env python3
"""리카수니 자료실 정적 페이지 생성기

_tools/catalog.json (구글드라이브 기출 PDF 목록)을 읽어
홈 / 학년 / 회차 / 과목 페이지와 sitemap.xml 을 저장소 루트에 만든다.
자료가 추가되면 catalog.json 만 갱신하고 다시 실행하면 된다.
"""
import json, os, html, datetime, collections, shutil, urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://data.likasuni.com'
ADS_CLIENT = 'ca-pub-3951386769813957'
AD_SLOT = '8157681795'          # data자료실_섹션사이_반응형 (자료실 전용, 2026-10-16)
GA_ID = 'G-J12SZ4Z4K7'  # 구글 애널리틱스(GA4) 속성 '리카수니 자료실' (2026-10-19)
GA = (f'<script async src="https://www.googletagmanager.com/gtag/js?id={GA_ID}"></script>'
      f"<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());gtag('config','{GA_ID}');</script>")
TODAY = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).date().isoformat()  # 한국 시간

SLUG = {'국어': 'kor', '수학': 'math', '수학 가형': 'math-ga', '수학 나형': 'math-na', '영어': 'eng',
        '한국사': 'history', '통합사회': 'social', '통합과학': 'science',
        '생활과윤리': 'ethics', '윤리와사상': 'ethics-thought', '한국지리': 'korean-geo', '세계지리': 'world-geo',
        '동아시아사': 'east-asia', '세계사': 'world-history', '경제': 'economics', '정치와법': 'politics-law',
        '사회문화': 'society-culture', '물리학1': 'physics1', '물리학2': 'physics2', '화학1': 'chem1', '화학2': 'chem2',
        '생명과학1': 'bio1', '생명과학2': 'bio2', '지구과학1': 'earth1', '지구과학2': 'earth2'}
DISP = {'물리학1': '물리학Ⅰ', '물리학2': '물리학Ⅱ', '화학1': '화학Ⅰ', '화학2': '화학Ⅱ', '생명과학1': '생명과학Ⅰ',
        '생명과학2': '생명과학Ⅱ', '지구과학1': '지구과학Ⅰ', '지구과학2': '지구과학Ⅱ', '생활과윤리': '생활과 윤리',
        '윤리와사상': '윤리와 사상', '정치와법': '정치와 법', '사회문화': '사회·문화'}
GROUP_ORDER = ['국어', '수학', '영어', '한국사', '사회', '과학', '사회탐구', '과학탐구']
GROUP_NAME = {'사회': '통합사회', '과학': '통합과학', '기타': '전과목 정답·해설'}
SUBJ_ORDER = list(SLUG)
KIND_ORDER = ['문제', '해설', '정답', '듣기대본']
KIND_LABEL = {'문제': '문제지', '해설': '해설', '정답': '정답표', '듣기대본': '듣기대본'}

e = html.escape
def dname(s): return DISP.get(s, s)
def view(i): return f'https://drive.google.com/file/d/{i}/view'
def down(i): return f'https://drive.google.com/uc?export=download&id={i}'
def mb(n): return f'{n/1048576:.1f}MB' if n else ''

R = json.load(open(os.path.join(ROOT, '_tools', 'catalog.json')))
import re as _re
# 스타일을 페이지 안에 직접 넣어 첫 화면 표시를 앞당김 (별도 파일 요청 1회 절약)
CSS = _re.sub(r'\s+', ' ', _re.sub(r'/\*.*?\*/', '', open(os.path.join(ROOT, 'style.css')).read(), flags=_re.S))
CSS = _re.sub(r'\s*([{};:,>])\s*', r'\1', CSS).strip()
INFO = json.load(open(os.path.join(ROOT, '_tools', 'exam_info.json')))

# 리카수니 변형문제 (드라이브 '모의고사 변형문제' 폴더, sync_drive.py 가 variants.json 으로 저장)
VAR = collections.defaultdict(list)
_vp = os.path.join(ROOT, '_tools', 'variants.json')
for v in (json.load(open(_vp)) if os.path.exists(_vp) else []):
    t = v['title']
    _ex = r'(\d{4})\s*(년|학년도)[\s_]*(\d{1,2})\s*월[\s_]*고\s*(\d)'
    m = _re.search(_ex, t) or _re.search(_ex, v['path'][-1])  # 파일명에 회차가 없으면(예: 18번_변형문제.pdf) 폴더 이름에서
    nm = _re.search(r'[_\s](\d{1,2}(?:\s*[~-]\s*\d{1,2})?)\s*번', '_' + t)
    m2 = None if m else _re.match(r'고(\d)_(\d{4})_(\d{1,2})월', v['path'][-1])  # 폴더 이름 '고3_2025_6월_변형문제_18-45번' (연도는 학년도, PDF 제목 기준)
    msn = None if (m or m2) else (_re.search(r'(\d{4})\s*학년도[\s_]*(?:대학수학능력시험|수능)', t) or _re.search(r'(\d{4})\s*학년도[\s_]*(?:대학수학능력시험|수능)', v['path'][-1]))
    if msn and nm:  # 수능 변형문제 (폴더 '2027학년도 수능', 2026-11-20~)
        VAR[('sn', 0, int(msn.group(1)), 0)].append((nm.group(1).replace(' ', '').replace('-', '~'), v['id']))
        continue
    if not (m or m2) or not nm: continue
    if m2:
        VAR[('moe', int(m2.group(1)), int(m2.group(2)), int(m2.group(3)))].append((nm.group(1).replace(' ', '').replace('-', '~'), v['id']))
        continue
    y, mo, g = int(m.group(1)), int(m.group(3)), int(m.group(4))
    if g == 3 and mo in (6, 9) and m.group(2) == '년': y += 1  # 고3 모의평가는 학년도 기준 회차로
    VAR[('moe', g, y, mo)].append((nm.group(1).replace(' ', '').replace('-', '~'), v['id']))
def vkey(n): return int(_re.match(r'\d+', n).group())

# 문항별 해설 글 (_tools/posts/*.json) — 원장님이 자료를 주면 Claude 가 JSON 으로 써서 올림
POSTS = []
_pd = os.path.join(ROOT, '_tools', 'posts')
for _f in sorted(os.listdir(_pd)) if os.path.isdir(_pd) else []:
    if not _f.endswith('.json'): continue
    _p = json.load(open(os.path.join(_pd, _f)))
    if _p['date'] > TODAY: continue  # 예약 글: date 날짜 새벽 빌드(drive-sync) 때 공개
    _x = _p['exam'].split('-')  # sn-2022 / moe-1-2026-9
    _p['k'] = ('sn', 0, int(_x[1]), 0) if _x[0] == 'sn' else ('moe', int(_x[1]), int(_x[2]), int(_x[3]))
    _p['subj'] = _p.get('subj', '영어')
    _p['qs'] = _p.get('qs') or [_p]  # 장문 세트(41~42 등)는 qs 에 문항별 정답·근거·선택지
    POSTS.append(_p)
POSTS.sort(key=lambda p: (p['date'], p['n']), reverse=True)
POSTS_BY = collections.defaultdict(list)
for _p in POSTS: POSTS_BY[_p['k']].append(_p)
CIRC = '①②③④⑤'
def post_no(p): return f"{p['n']}~{p['n2']}" if p.get('n2') else str(p['n'])
def post_url(p): return subj_url(p['k'], p['subj']) + (f"{p['n']}-{p['n2']}/" if p.get('n2') else f"{p['n']}/")
def post_name(p): return f"{s_name(p['k'])} {dname(p['subj'])} {post_no(p)}번"
def post_ans(p):
    if p.get('n2'): return ' · '.join(f"{q['n']}번 {CIRC[q['answer'] - 1]}" for q in p['qs'])
    return f"정답 {CIRC[p['answer'] - 1]}"
_nvf = os.path.join(ROOT, 'notes', 'view', 'index.json')
NV = json.load(open(_nvf, encoding='utf-8')) if os.path.exists(_nvf) else {}  # 분석노트 전자책 목록 (note_view.py)
def nv_key(k, no):  # 전자책 키: 모의고사 moe-g1-2026-10-24, 수능 moe-g3-2027-0-31 (요청 query {g:3, y:학년도, m:0} 와 같게)
    return f"moe-g3-{k[2]}-0-{no}" if k[0] == 'sn' else f"moe-g{k[1]}-{s_year(k)}-{k[3]}-{no}"
def post_quick(ps):
    # 영어 회차 페이지 맨 위 '화면으로 바로 보기' (2026-11-15 원장님 확정): 광고가 있는 전자책·해설 페이지로 가는 번호 칩.
    # 수익이 회차 페이지에 몰려 있어서, 들어온 학생이 해설을 한 장 더 보게 하는 자리. 자세한 목록(#posts)은 아래에 그대로 둠.
    def chip(p):
        k = p['k']
        eb = nv_key(k, post_no(p).replace('~', '-')) in NV
        return f'<a class="nb rd{" eb" if eb else ""}" href="{post_url(p)}{"#ebook" if eb else ""}">{"📘 " if eb else ""}{post_no(p)}번</a>'
    has_eb = '📘 ' in ''.join(chip(p) for p in ps)
    return ('<section class="card en-sec" id="read"><style>.nb.rd{background:#fff;color:#1e3a8a;border:1.5px solid #c7d2fe}.nb.rd.eb{background:#eef2ff;border-color:#1e3a8a}</style>'
            '<h2>화면으로 바로 보기 <small>다운로드 없이 · 무료</small></h2>'
            + (f'<p class="muted"><b>📘 번호는 분석노트 전자책</b>(끊어읽기·해석·어휘)까지, 나머지 번호는 정답 근거·오답 이유 해설을 바로 볼 수 있어요.</p>' if has_eb
               else '<p class="muted">번호를 누르면 정답 근거·오답 이유 해설을 바로 볼 수 있어요.</p>')
            + POP_JS
            + '<div class="nbs">' + ''.join(chip(p) for p in sorted(ps, key=lambda p: p['n'])) + '</div></section>')
# '많이 본 해설' 칩 (2026-11-26 원장님): 최근 7일 실제 조회 수(Supabase RPC popular_posts) 상위 3개를 '화면으로 바로 보기' 위에.
# 회차 페이지에서 광고가 있는 해설·전자책으로 더 넘어가게 하는 자리. 조회가 적으면(5회 미만) 안 보여요. 링크는 아래 번호 칩과 같게(📘 → #ebook).
POP_JS = '''<div id="pop-posts" hidden><style>#pop-posts{margin:2px 0 12px;padding:10px 12px;border-radius:12px;background:#fff7ed;border:1px solid #fed7aa}
#pop-posts b{color:#9a3412;font-size:15px;margin-right:6px}#pop-posts .pp{display:inline-flex;align-items:center;gap:6px;margin:4px 6px 4px 0;padding:7px 14px;border-radius:999px;background:#fff;border:1.5px solid #fb923c;color:#9a3412;font-weight:800;text-decoration:none}
#pop-posts .pp i{font-style:normal;font-size:12px;background:#fb923c;color:#fff;border-radius:999px;padding:1px 7px}</style></div>
<script>(function(){try{var pre=location.pathname;if(!/\\/eng\\/$/.test(pre))return;var box=document.getElementById('pop-posts');
fetch('https://iiyhmskvdjgstoikonwu.supabase.co/rest/v1/rpc/popular_posts',{method:'POST',headers:{apikey:'sb_publishable_JHxdlqWVh26TqD36jLflYQ_KoUmeuUj','Content-Type':'application/json'},body:JSON.stringify({p_prefix:pre,p_days:7,p_limit:3})})
.then(function(r){return r.json()}).then(function(a){a=(a||[]).filter(function(x){return x.n>=5});if(!a.length)return;var h='<b>많이 본 해설</b>';
a.forEach(function(x,i){var no=x.path.replace(/\\/$/,'').split('/').pop();var c=document.querySelector('#read .nbs a[href^="'+x.path+'"]');var href=c?c.getAttribute('href'):x.path;
h+='<a class="pp" href="'+href+'" onclick="try{gtag(\\'event\\',\\'pop_post\\',{to:\\''+no+'\\'})}catch(e){}"><i>'+(i+1)+'위</i>'+no.replace('-','~')+'번</a>';});
box.insertAdjacentHTML('beforeend',h);box.hidden=false;});}catch(e){}})();</script>'''
def post_card(ps, title):
    return (f'<div class="card" id="posts"><h2>{e(title)}</h2><div class="plist">' + ''.join(
        f'<a href="{post_url(p)}"><b>{e(post_name(p))}</b><span>{post_ans(p)} · {e(p["type"])} · {e(p["topic"])}</span></a>' for p in ps)
        + '</div></div>')


def skey(t):  # 제목·폴더 이름에서 회차 (moe, 학년, 연도, 월) · 수능은 'YYYY학년도 수능' → (sn, 0, 학년도, 0) (2026-11-20~)
    m = _re.search(r'(\d{4})\s*(년|학년도)[\s_]*(\d{1,2})\s*월[\s_]*고\s*(\d)', t)
    if not m:
        m = _re.search(r'(\d{4})\s*학년도[\s_]*(?:대학수학능력시험|수능)', t)
        return ('sn', 0, int(m.group(1)), 0) if m else None
    y, mo, g = int(m.group(1)), int(m.group(3)), int(m.group(4))
    if g == 3 and mo in (6, 9) and m.group(2) == '년': y += 1
    return ('moe', g, y, mo)

# 분석노트(18~20·25~29·41~45 공개, 21~24·30~40 카톡 요청) · 모의고사 단어 · 부교재 단어 (sync_drive.py → extras.json)
NOTES = collections.defaultdict(dict); WORDS = {}; BWORDS = collections.defaultdict(list)
_xp = os.path.join(ROOT, '_tools', 'extras.json')
import unicodedata as _ud
for x in (json.load(open(_xp)) if os.path.exists(_xp) else []):
    x['title'] = _ud.normalize('NFC', x['title']); x['path'] = [_ud.normalize('NFC', q) for q in x['path']]  # 맥에서 올린 이름(NFD) 보정
    t, p0 = x['title'], x['path'][0]
    if not t.lower().endswith('.pdf'): continue
    if p0 == '모의고사 분석노트':
        if _re.search('문제|정답|해설|듣기', t): continue  # 같은 폴더의 시험지 원본은 제외
        k = skey(' '.join(x['path'][1:])) or skey(t)
        nm = (_re.search(r'(?<!\d)(\d{1,2})\s*(?:[-~]\s*(\d{1,2}))?\s*번', t)  # '..._30번.pdf', '41-42번'
              or _re.match(r'^(\d{1,2})(?:\s*[-~]\s*(\d{1,2}))?\s*\.pdf$', t))  # '30.pdf', '41-42.pdf'
        if k and nm: NOTES[k][nm.group(1) + ('~' + nm.group(2) if nm.group(2) else '')] = x['id']
    elif p0 == '모의고사 단어':
        k = skey(t)
        if k: WORDS[k] = x['id']
    elif p0 == '부교재 단어':
        BWORDS[x['path'][1] if len(x['path']) > 1 else '기타'].append((t, x['id']))
# 회차별 어휘 워크북 (2026-11-30~): _tools/workbooks/*.json 중 cat 'vocab' 이고 공개일이 지난 것 → link.href(회차 영어 주소) 로 찾기
VOCAB_WB = {}
for _f in sorted(os.listdir(os.path.join(ROOT, '_tools', 'workbooks'))) if os.path.isdir(os.path.join(ROOT, '_tools', 'workbooks')) else []:
    if _f.endswith('.json'):
        _w = json.load(open(os.path.join(ROOT, '_tools', 'workbooks', _f), encoding='utf-8'))
        if _w.get('cat') == 'vocab' and _w.get('link') and _w['date'] <= TODAY: VOCAB_WB[_w['link']['href']] = _w
NOTE_NUMS = [str(i) for i in range(18, 41)] + ['41~42', '43~45']
REQ_RANGES = [(21, 24), (30, 40)]  # 카톡 요청으로만 받는 번호 (21~24번 추가 2026-11-04). Apps Script PRIVATE 와 같게
def is_req(n): return any(a <= vkey(n) <= b for a, b in REQ_RANGES)

def ikey(k):
    ex, g, y, m = k
    return f'moe-{g}-{y}-{m}' if ex == 'moe' else f'sn-{y}'

def cut_table(rows):
    if not rows: return ''
    n = max([len(r.get('c', r.get('abs', []))) for r in rows] + [1])
    n = max(n, 1)
    head = ''.join(f'<th>{i + 1}등급</th>' for i in range(n))
    has_max = any('max' in r for r in rows)
    has_r1 = any('r1' in r or 'rates' in r for r in rows)
    body = ''
    for r in rows:
        cells = ''
        if 'abs' in r:
            rt = r.get('rates', [])
            for i in range(n):
                if i < len(r['abs']):
                    sub = (f'<small>{rt[i]}%{" 누적" if i else ""}</small>' if i < len(rt) else '')
                    cells += f'<td>{r["abs"][i]}{sub}</td>'
                else:
                    cells += '<td>–</td>'
            basis = '원점수(절대평가)'
            r1 = f'{rt[0]}%' if rt else '–'
        elif 'c' in r:
            cells = ''.join(f'<td>{r["c"][i]:g}</td>' if i < len(r['c']) else '<td>–</td>' for i in range(n))
            basis = r.get('basis', '')
            r1 = r.get('r1', '–')
        else:
            cells = '<td>–</td>' * n
            basis = ''
            r1 = r.get('r1', '–')
        body += (f'<tr><th>{e(dname(r["s"]))}<small>{e(basis)}</small></th>{cells}'
                 + (f'<td>{r.get("max", "–")}</td>' if has_max else '') + (f'<td>{r1}</td>' if has_r1 else '') + '</tr>')
    return (f'<div class="cut-wrap"><table class="cut"><thead><tr><th>과목</th>{head}'
            + ('<th>표준점수<br>최고점</th>' if has_max else '') + ('<th>1등급<br>비율</th>' if has_r1 else '')
            + f'</tr></thead><tbody>{body}</tbody></table></div>')

CUT_NOTE = '<p class="note">교육청·평가원 채점 결과 기준이에요. 절대평가 과목은 등급별 비율(누적)을 함께 적었어요. 학습 참고용이며, 정확한 성적은 개인 성적표를 확인하세요.</p>'

# 순차 단어학습 (2026-12-06 원장님): 회차별 '18→45번 순차 단어학습 + 파트별 테스트' PDF, 카카오 회원 하루 1개 카톡 (note-request kind 'seq')
# 목록 _tools/seqwords.json [{g, y(화면 시행 연도), m(자료실 월), file}] → /words/seq.json (함수가 읽음, 파일 이름만). 드라이브 비공개 '기타자료/모의고사 단어 워크북(요청)'
SEQ = json.load(open(os.path.join(ROOT, '_tools', 'seqwords.json'), encoding='utf-8'))
SEQ_SET = {(x['g'], x['y'], x['m']) for x in SEQ}
def seq_box(g, y, m):
    return (f'<div class="seq-box" id="seq-req" data-g="{g}" data-y="{y}" data-m="{m}"><h3>순차 단어학습 <small>파트별 테스트 · 정답 포함 PDF</small></h3>'
            '<p>18번부터 45번까지 시험지 순서대로 단어를 익히고, 파트(18~25 / 26~33 / 34~45)마다 30문항 테스트로 확인해요. 단어마다 지문 속 문장이 함께 있어요.</p>'
            '<div class="seq-row"><a class="seq-pv" href="/img/seqwords-sample.webp" target="_blank" rel="noopener"><img src="/img/seqwords-sample.webp" alt="순차 단어학습 1쪽 미리보기" loading="lazy" width="640" height="605"></a><div class="seq-side">'
            f'<p class="seq-act"><button type="button" class="btn btn-gold seq-go" disabled>{y}년 {m}월 고{g} 카톡으로 받기</button></p>'
            '<p class="seq-note meta">카카오 회원 하루 1개 (분석노트·워크북과 따로) · 받은 자료는 내 자료함에 남아요.</p><div class="seq-out"></div></div></div></div>')
SEQ_CSS = ('<style>.seq-box{margin:14px 0 0;padding:16px 18px;border:1px solid #cfe6f5;border-radius:12px;background:#f6fbfe}.seq-box h3{margin:0 0 6px;font-size:1.02rem;color:var(--navy-d)}'
           '.seq-box h3 small{font-size:.8rem;font-weight:600;color:var(--muted)}.seq-box p{margin:0 0 10px;font-size:.92rem;line-height:1.6}'
           '.seq-row{display:flex;gap:20px;align-items:center}.seq-side{flex:1;min-width:0}@media(max-width:640px){.seq-row{display:block}.seq-pv{margin:0 0 12px!important}}.seq-pv{display:block;flex:0 0 280px;max-width:280px;margin:0;border:1px solid var(--line);border-radius:8px;overflow:hidden}.seq-pv img{display:block;width:100%;height:auto}'
           '.seq-act{margin:0 0 6px!important}.seq-note{margin:0!important}.seq-sel{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 12px}.seq-sel select{min-height:42px;padding:6px 10px;border:1px solid var(--line);border-radius:8px;font:inherit}'
           '.card > .ad-slot.seq-ad{margin-top:22px}@media(max-width:640px){.card > .ad-slot.seq-ad{margin-top:44px;padding-top:20px}}</style>')

# 난이도별 모의고사 (2026-12-09 원장님) — 자세한 설명은 아래 /levels/ 부분
LVLS = [('하', '★☆☆', '목적·심경·주장·도표·내용 일치·안내문·장문(43~45) 등 기본 유형'),
        ('중', '★★☆', '요지·주제·제목·어법·어휘·무관한 문장·요약문·장문(41~42) 등'),
        ('상', '★★★', '함축 의미·빈칸·글의 순서·문장 삽입 등 3점 고난도 유형')]
LVL = [dict(x, files={l: x['file'].replace(' 순차 단어학습_학생용.pdf', f' 모의고사_{l}.pdf') for l, _, _ in LVLS}) for x in SEQ]
LVL_CSS = ('<style>.lv-tbl{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin:0 0 14px}@media(max-width:640px){.lv-tbl{grid-template-columns:1fr}}'
           '.lv-tbl div{border:1px solid var(--line);border-radius:10px;padding:10px 12px;background:#fff}.lv-tbl b{display:block;color:var(--navy-d)}'
           '.lv-tbl b span{color:#d97706;letter-spacing:1px;margin-left:4px;font-size:.9rem}.lv-tbl small{display:block;color:var(--muted);font-size:.84rem;line-height:1.5;margin-top:2px}'
           '.lv-pv{display:block;margin:-2px -4px 8px;border:1px solid var(--line);border-radius:6px;overflow:hidden;background:#fff}.lv-pv img{display:block;width:100%;height:auto}'
           '.lv-ans{display:flex;gap:14px;align-items:center;margin:0 0 14px;border:1px solid var(--line);border-radius:10px;padding:10px 12px;background:#fff}.lv-ans .lv-pv{flex:0 0 46%;margin:0}'
           '.lv-ans p{margin:0;font-size:.9rem;line-height:1.6}.lv-ans b{display:block;color:var(--navy-d)}.lv-ans small{display:block;color:var(--muted);font-size:.8rem;margin-top:4px}'
           '@media(max-width:640px){.lv-tbl > div{display:grid;grid-template-columns:42% 1fr;column-gap:12px;align-items:start}.lv-tbl > div .lv-pv{grid-row:1 / 3;margin:0}.lv-tbl small{font-size:.8rem}.lv-ans{gap:12px;align-items:start}.lv-ans .lv-pv{flex:0 0 42%}.lv-ans p{font-size:.84rem}}'
           '@media(max-width:640px){#lvl-req .seq-sel select{flex:1 1 calc(50% - 4px);min-width:0}#lvl-req .seq-sel .seq-go{flex:1 1 100%}}</style>')
LVL_IMG = {'하': 'low', '중': 'mid', '상': 'high'}
def _lv_cards():  # 난이도 카드 3개 + 카드마다 1쪽 미리보기, 아래에 4쪽 답 정리표 미리보기(정답 줄은 가림). 예시 회차는 2024년 10월 고1 (2026-12-09 원장님)
    pv = lambda src, alt, w, h: f'<a class="lv-pv" href="/img/{src}" target="_blank" rel="noopener"><img src="/img/{src}" alt="{alt}" loading="lazy" width="{w}" height="{h}"></a>'
    return ('<div class="lv-tbl">' + ''.join(f'<div>{pv(f"levels-sample-{LVL_IMG[l]}.webp", f"난이도별 모의고사 {l} 1쪽 미리보기", 640, 538)}<b>{l}<span>{st}</span></b><small>{d}</small></div>' for l, st, d in LVLS) + '</div>'
            '<div class="lv-ans">' + pv('levels-sample-ans.webp', '난이도별 모의고사 4쪽 답 정리표 미리보기', 640, 416)
            + '<p><b>4쪽 답 정리표</b>문제지에 표시한 답을 옮겨 적고 맞은 개수를 세요. 정답은 같은 쪽 아래에 있어요.<small>미리보기는 2024년 10월 고1 예시예요. 누르면 크게 보여요.</small></p></div>')
def lvl_pick():
    opts = json.dumps(sorted([[x['g'], x['y'], x['m']] for x in LVL]), separators=(',', ':'))
    return (SEQ_CSS + LVL_CSS + f'<section class="card"><div class="seq-box" id="lvl-req" data-pick=\'{opts}\' style="margin:0"><h3>난이도별 모의고사 <small>하·중·상 문제지 · 답 정리표·정답 포함 PDF · 2022~2026년 고1·고2·고3</small></h3>'
            '<p>한 회차의 독해 문항(18~45번)을 난이도별로 나눠 9~10문항씩 문제지로 만들었어요. 학년·연도·월과 난이도를 고르면 카카오톡으로 보내 드려요.</p>'
            + _lv_cards() +
            '<div class="seq-sel">' + _seq_selects() + '<select data-k="lv" aria-label="난이도">' + ''.join(f'<option value="{l}">{l} {st}</option>' for l, st, _ in LVLS) + '</select></div>'
            '<p class="seq-act"><button type="button" class="btn btn-gold seq-go" disabled>카톡으로 받기</button></p>'
            '<p class="seq-note meta">카카오 회원 하루 1개 (분석노트·워크북·순차 단어학습과 따로) · 받은 자료는 내 자료함에 남아요.</p><div class="seq-out"></div></div>'
            + ad(True).replace('class="ad-slot"', 'class="ad-slot seq-ad"', 1) + '</section>')
def lvl_box(g, y, m):  # 영어 회차 페이지 '난이도별 모의고사' 칸 (그 회차 고정, 난이도만 고름. 광고 없음)
    return (SEQ_CSS + LVL_CSS + f'<section class="card en-sec" id="levels"><h2>난이도별 모의고사 <small>하·중·상 문제지 · 정답 포함</small></h2>'
            f'<div class="seq-box" id="lvl-req" data-g="{g}" data-y="{y}" data-m="{m}" style="margin:0"><p>이 회차 독해 문항을 난이도별로 나눠 9~10문항씩 풀어 보는 문제지예요. 끝에 답 정리표와 정답이 있어요.</p>'
            + _lv_cards() +
            '<div class="seq-sel"><select data-k="lv" aria-label="난이도">' + ''.join(f'<option value="{l}">{l} {st}</option>' for l, st, _ in LVLS) + '</select>'
            f'<button type="button" class="btn btn-gold seq-go" disabled>{y}년 {m}월 고{g} 카톡으로 받기</button></div>'
            '<p class="seq-note meta">카카오 회원 하루 1개 (분석노트·워크북·순차 단어학습과 따로) · 다른 회차는 <a href="/levels/">난이도별 모의고사</a>에서.</p><div class="seq-out"></div></div></section>')

def _seq_selects():  # 스크립트가 불리기 전에도 보이게 기본 선택지(고1 · 가장 최근 연도)를 미리 그려 둠. lib.js seqFill 이 다시 그림
    gs = sorted({x['g'] for x in SEQ}); g = gs[0]
    ys = sorted({x['y'] for x in SEQ if x['g'] == g}, reverse=True); y = ys[0]
    ms = sorted({x['m'] for x in SEQ if x['g'] == g and x['y'] == y})
    opt = lambda vals, fmt: ''.join(f'<option value="{v}">{fmt(v)}</option>' for v in vals)
    return (f'<select data-k="g" aria-label="학년">{opt(gs, lambda v: f"고{v}")}</select><select data-k="y" aria-label="연도">{opt(ys, lambda v: f"{v}년")}</select>'
            f'<select data-k="m" aria-label="월">{opt(ms, lambda v: f"{v}월")}</select>')
def seq_pick(adv=False):  # 학년·연도·월을 골라 받는 칸 (/notes/·/words/, 2026-12-06). adv = 상자 맨 아래 직접 광고 (/words/ 만, 2026-12-07 원장님 — 받기 버튼과 떨어뜨림)
    opts = json.dumps(sorted([[x['g'], x['y'], x['m']] for x in SEQ]), separators=(',', ':'))
    return (SEQ_CSS + f'<section class="card"><div class="seq-box" id="seq-req" data-pick=\'{opts}\' style="margin:0"><h3>순차 단어학습 <small>파트별 테스트 · 정답 포함 PDF · 2022~2026년 고1·고2·고3</small></h3>'
            '<p>18번부터 45번까지 시험지 순서대로 단어를 익히고, 파트마다 30문항 테스트로 확인해요. 회차를 고르면 카카오톡으로 보내 드려요.</p>'
            '<div class="seq-row"><a class="seq-pv" href="/img/seqwords-sample.webp" target="_blank" rel="noopener"><img src="/img/seqwords-sample.webp" alt="순차 단어학습 1쪽 미리보기" loading="lazy" width="640" height="605"></a><div class="seq-side">'
            '<div class="seq-sel">' + _seq_selects() + '</div>'
            '<p class="seq-act"><button type="button" class="btn btn-gold seq-go" disabled>카톡으로 받기</button></p>'
            '<p class="seq-note meta">카카오 회원 하루 1개 (분석노트·워크북과 따로) · 받은 자료는 내 자료함에 남아요.</p><div class="seq-out"></div></div></div></div>'
            + ((ad(True).replace('class="ad-slot"', 'class="ad-slot seq-ad"', 1)) if adv else '') + '</section>')

# ---------- 회차(session) 묶기 ----------
sessions = collections.OrderedDict()
for r in R:
    if r['exam'] == 'moe':
        k = ('moe', r['grade'], r['year'], r['month'])
    else:
        k = ('sn', 0, r['year'], 0)
    sessions.setdefault(k, []).append(r)

def s_url(k):
    ex, g, y, m = k
    return f'/moe/go{g}/{y}-{m:02d}/' if ex == 'moe' else f'/suneung/{y}/'

def s_year(k):  # 화면·정렬용 시행 연도 (평가원 6·9월 모평은 학년도 - 1)
    ex, g, y, m = k
    return y - 1 if ex == 'moe' and g == 3 and m in (6, 9) else y

def s_name(k, short=False):
    ex, g, y, m = k
    if ex == 'moe':
        if g == 3 and m in (6, 9):  # 평가원 모의평가: 내부 키 y = 학년도 (드라이브 폴더 연도 + 1, classify.py), 시행은 y - 1
            return f'{y - 1}년 {m}월 고3 모의고사' if not short else f'{m}월'  # 화면은 시행 연도로 통일 (2026-11-01 원장님 확정), 주소·내부 키는 학년도 그대로
        return f'{y}년 {m}월 고{g} 모의고사' if not short else f'{m}월'
    return f'{y}학년도 수능'

def s_alias(k):  # 검색 제목용 다른 이름 (2026-11-21 원장님, 네이버 유입 검색어: '2026 수능 영어 pdf'·'2026 고1 10모 영어')
    ex, g, y, m = k
    return f'{y - 1} 수능' if ex == 'sn' else f'{m}모'  # 수능은 시행 연도로도 찾고, 모의고사는 '10모' 줄임말로 찾음

def s_org(k):
    ex, g, y, m = k
    if ex == 'sn': return '한국교육과정평가원 (대학수학능력시험)'
    if g == 3 and m in (6, 9): return '한국교육과정평가원 (모의평가)'
    return '시·도교육청 (전국연합학력평가)'

def s_when(k):
    ex, g, y, m = k
    if ex == 'sn': return '2020년 12월 시행' if y == 2021 else f'{y - 1}년 11월 시행'
    if g == 3 and m in (6, 9): return f'{y - 1}년 {m}월 시행 ({y}학년도 {m}월 모의평가)'  # 검색어 '학년도 모의평가'를 남김
    return f'{y}년 {m}월 시행'

import hashlib
def sslug(s): return SLUG.get(s) or ('all' if s == '전과목' else 'x-' + hashlib.md5(s.encode()).hexdigest()[:6])  # 제2외국어·직업탐구 등
def subj_url(k, s): return s_url(k) + sslug(s) + '/'

def bysubj(rs):
    d = collections.OrderedDict()
    for s in sorted({r['subject'] for r in rs}, key=lambda x: (SUBJ_ORDER.index(x) if x in SUBJ_ORDER else 99, x)):  # 이름으로 동점 정렬 → 빌드마다 순서 고정
        d[s] = sorted([r for r in rs if r['subject'] == s], key=lambda r: KIND_ORDER.index(r['kind']))
    return d

# ---------- 공통 레이아웃 ----------
# 메뉴 (2026-11-01 원장님 확정, 2026-11-14 쇼핑 → 신간 소개): 홈 · 모의고사▾ · 부교재 · 자료 요청 · 신간 소개 · 코코스학원
# 쿠팡 링크는 신간 소개(교재 소식) 글 안에만 (2026-11-14 원장님: 회차·해설·기출 페이지 쿠팡 상자, /shop/, /books/kit/ 뺌)
# '모의고사'는 누르면 아래 줄(nav-sub)이 펼쳐짐 — 묶음 페이지(PDF 자료받기·전자책·기출시험지)에선 처음부터 펼쳐져 탭 줄 역할
# '자료 요청'은 머리글 파란 버튼(hdr-cta)과 겹쳐 메뉴에서 뺌, 휴대폰에선 '홈'도 숨김(로고가 홈) → 메뉴가 한 줄에 다 보임 (2026-11-30)
NAV = [('/', '홈'), ('moe', '모의고사'), ('/books/', '부교재'), ('wb', '워크북'), ('/books/news/', '신간 소개'), ('/sale/', '판매교재'), ('https://www.cocosedu.co.kr/', '코코스학원')]  # 코코스학원 = 학원 홈페이지로 바로 (2026-11-23 원장님, 블로그 메뉴와 같게). 내신 분석·학원 소식(/naesin/)은 첫 화면 띠·바닥 안내로
# 판매교재 (2026-12-02 원장님): 회차별 분석노트 PDF 단건 판매. 결제·다운로드는 네이버 프리미엄콘텐츠에서만 (자료실에 PDF 를 올리지 않음)
#   상품은 _tools/sale.json 에 한 줄씩 추가 (그림은 sale/img/). eng_url 이 있으면 그 영어 회차 페이지에 안내 한 줄
SALE = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sale.json'), encoding='utf-8'))
SALE_BY_ENG = {x['eng_url']: x for x in SALE if x.get('eng_url')}
# 판매교재 탭 (2026-12-02 원장님): [모의고사 분석노트] [수능문법 교재] 두 탭. 첫 화면·/sale/·블로그 홈 모두 같은 탭. 처음엔 분석노트 탭
#   문법교재는 학년당 한 줄에 [학생용 구매][교사용 구매] (sale.json 의 buys). 분석노트는 최신 회차가 위, 문법교재는 고1→고3
SALE_KINDS = [('note', '모의고사 분석노트', '무료 분석노트는 카톡으로 하루 1개씩, 판매교재는 한 회차 전 문항을 한 번에'),
              ('grammar', '수능문법 교재', '모의고사 기출 어법을 문법별로 — 학년별 한 권 (학생용 · 교사용)')]
def sale_of(kind):
    xs = [x for x in SALE if x.get('kind', 'note') == kind]
    return sorted(xs, key=lambda x: x['id']) if kind == 'grammar' else xs
def sale_buys(x):  # [(버튼 글자, 주소)]
    return [((f'{b["label"]} 구매' if b.get('label') else '구매하기'), b['url']) for b in x.get('buys', [])] or [('구매하기', x['buy'])]
SALE_TAB_CSS = ('.stb{display:flex;gap:6px;padding:10px 12px 0;border-bottom:1px solid #d6e6f2;background:#fff}'
                '.stb button{flex:1 1 0;min-height:44px;padding:8px 10px;border:1px solid #cfdbe8;border-bottom:0;border-radius:10px 10px 0 0;background:#f3f7fb;color:#475569;font:inherit;font-weight:800;font-size:.95rem;cursor:pointer;margin-bottom:-1px}'
                '.stb button[aria-selected=true]{background:#fff;color:#0074b5;border-color:#0074b5;box-shadow:inset 0 3px 0 #0074b5}'
                '.stb button i{font-style:normal;margin-left:6px;padding:0 7px;border-radius:999px;background:#e2e8f0;color:#475569;font-size:.78rem}'
                '.stb button[aria-selected=true] i{background:#0074b5;color:#fff}[data-sp][hidden]{display:none!important}')
def sale_tab_js(scope):  # scope 안의 .stb 버튼 ↔ [data-sp] 칸. 주소 #note / #grammar / #상품id 로 그 탭을 열어요
    return ('<script>(function(){var r=document.querySelector("' + scope + '");if(!r)return;var bs=r.querySelectorAll(".stb button"),ps=r.querySelectorAll("[data-sp]");'
            'function go(k){bs.forEach(function(b){b.setAttribute("aria-selected",b.dataset.st===k)});ps.forEach(function(p){p.hidden=p.dataset.sp!==k})}'
            'bs.forEach(function(b){b.addEventListener("click",function(){go(b.dataset.st);try{gtag("event","sale_tab",{tab:b.dataset.st})}catch(e){}})});'
            'var h=decodeURIComponent(location.hash.slice(1)),k="note";if(h){if(r.querySelector("[data-sp=\'"+h+"\']"))k=h;else ps.forEach(function(p){if(p.querySelector("[id=\'"+h+"\']")||(h.indexOf("grammar-")==0&&p.dataset.sp=="grammar"))k=p.dataset.sp})}go(k)})()</script>')
def sale_tabs():
    return '<div class="stb" role="tablist">' + ''.join(f'<button type="button" role="tab" data-st="{k}" aria-selected="{"true" if k == "note" else "false"}">{e(n)}<i>{len(sale_of(k))}</i></button>' for k, n, _ in SALE_KINDS) + '</div>'
def home_sale():  # 자료실 첫 화면 요청 게시판 안 판매교재 칸 (2026-12-02 원장님)
    if not SALE: return ''
    css = ('<style>.hs{margin:14px 0 4px;border:1px solid #d6e6f2;border-radius:14px;background:#fff;overflow:hidden}'
           '.hs-h{display:flex;flex-wrap:wrap;align-items:center;gap:4px 10px;padding:11px 16px;background:#e9f5fc}'
           '.hs-h b{color:#0074b5;font-size:1rem}.hs-h a{margin-left:auto;font-size:.88rem;font-weight:700;color:#0074b5;text-decoration:none}'
           '.hs-sub{margin:0;padding:9px 16px;font-size:.86rem;color:#475569;background:#f8fbfd;border-bottom:1px solid #eef1f6}'
           '.hs-it{display:grid;grid-template-columns:96px minmax(0,1fr) auto;gap:12px 16px;align-items:center;padding:14px 16px}.hs-it+.hs-it{border-top:1px solid #eef1f6}'
           '.hs-it img{display:block;width:96px;height:96px;border-radius:8px;border:1px solid #e5e7eb}'
           '.hs-it strong{display:block;font-size:1.02rem;color:#182c44;line-height:1.4}.hs-it small{display:block;margin-top:2px;font-size:.84rem;color:#64748b}'
           '.hs-bx{display:flex;flex-wrap:wrap;align-items:center;justify-content:flex-end;gap:8px}'
           '.hs-pr{display:inline-flex;align-items:center;gap:6px;padding:6px 10px;border:2px solid #d92d20;border-radius:10px;background:#fff6f5;white-space:nowrap}'
           '.hs-pr i{font-style:normal;padding:1px 7px;border-radius:999px;background:#d92d20;color:#fff;font-size:.76rem;font-weight:800}.hs-pr b{font-size:1.15rem;font-weight:900;color:#b42318}'
           '.hs-bx a{display:inline-flex;align-items:center;justify-content:center;min-height:40px;padding:6px 14px;border-radius:10px;font-weight:800;font-size:.92rem;text-decoration:none;white-space:nowrap}'
           '.hs-bx a.b1{background:#03c75a;color:#fff}.hs-bx a.b2{background:#fff;color:#0074b5;border:1px solid #0074b5}'
           '.hs-nt{margin:0;padding:8px 16px;background:#fff6f5;border-top:1px solid #f6d5d1;font-size:.82rem;color:#7a271a}'
           + SALE_TAB_CSS +
           '@media(max-width:640px){.hs-it{grid-template-columns:72px minmax(0,1fr)}.hs-it img{width:72px;height:72px}.hs-bx{grid-column:1/-1;justify-content:stretch}.hs-bx>*{flex:1 1 30%;justify-content:center}.hs-h a{margin-left:0}.stb button{font-size:.88rem;padding:8px 6px}}</style>')
    def row(x):
        return (f'<div class="hs-it"><a href="/sale/#{e(x["id"])}"><img src="{e(x["thumb"])}" alt="{e(x["title"])} PDF" loading="lazy" width="96" height="96"></a>'
                f'<div><strong>{e(x["title"])}</strong><small>{e(x["spec"])} · 결제 후 바로</small></div><div class="hs-bx">'
                + (f'<span class="hs-pr"><i>{e(x.get("price_label", "판매가"))}</i><b>{x["price"]:,}원</b></span>' if x.get('price') else '')
                + ''.join(f'<a class="b1" href="{e(u)}" target="_blank" rel="noopener" data-sale="{e(x["id"])}">{e(t)}</a>' for t, u in sale_buys(x))
                + f'<a class="b2" href="/sale/#{e(x["id"])}">미리보기</a></div></div>')
    panes = ''.join(f'<div data-sp="{k}"{"" if k == "note" else " hidden"}><p class="hs-sub">{e(sub)}</p>' + (''.join(row(x) for x in sale_of(k)) or '<p class="hs-sub">곧 올라와요.</p>') + '</div>' for k, _, sub in SALE_KINDS)
    return (css + '<div class="hs" id="hs" aria-label="판매교재"><div class="hs-h"><b>판매교재 — 기다리지 않고 바로</b><a href="/sale/">모두 보기 →</a></div>'
            + sale_tabs() + panes + '<p class="hs-nt">PDF(디지털 콘텐츠)라 결제 후 환불이 불가해요. 미리보기를 확인하고 신중하게 구매해 주세요. 결제는 네이버 프리미엄콘텐츠에서 진행돼요.</p>'
            '<script>document.querySelectorAll(".hs [data-sale]").forEach(function(a){a.addEventListener("click",function(){try{gtag("event","sale_click",{item:a.dataset.sale,from:"home"})}catch(e){}})})</script>'
            + sale_tab_js('#hs').replace('var h=decodeURIComponent(location.hash.slice(1))', 'var h=""') + '</div>')
def sale_line(x):  # 영어 회차 페이지 맨 위 작은 안내 한 줄 → /sale/ 그 상품 (2026-12-02)
    if not x: return ''
    return (f'<a class="sale-line" href="/sale/#{e(x["id"])}" style="display:flex;flex-wrap:wrap;align-items:center;gap:4px 10px;margin:0 0 14px;padding:10px 14px;'
            'border:1px solid #f3d38a;border-radius:10px;background:#fffaf0;color:#7c2d12;text-decoration:none;font-size:.92rem;line-height:1.5">'
            f'<b style="color:#b42318">기다리지 않고 바로</b><span>{e(x["title"])} 전 문항 PDF ({e(x["spec"])}) — 판매교재 보기 →</span></a>\n')
LIM_NOTE = '<p class="lim-note"><b>하루 최대 2개</b><span class="lim-pair"><span class="lim-k">모의고사 1개</span>+<span class="lim-k">부교재 1개</span></span><small>각각 1개씩만 돼요. 모의고사 2개, 부교재 2개는 안 돼요. (요청·받기 모두, 한국 시간 자정에 다시 채워져요)</small></p>'  # 2026-11-27 원장님, lib.js LIM_NOTE 와 같게
WB_NAV = [('/workbook/', '문법 워크북'), ('/vocab/', '어휘 워크북'), ('/academy/', '학원문법자료'), ('/translate/', '번역'), ('/preposition/', '전치사')]  # 전치사 탭 추가 (2026-12-11 원장님)  # 번역 탭 추가 (2026-12-08 원장님)  # 학원문법자료 탭 추가 (2026-12-01 원장님) · '워크북▾' 한 메뉴로 묶음 (2026-11-30 원장님: 메뉴 줄이기) — 워크북 페이지들에선 아래 줄이 탭 역할
MOE_NAV = [('/english/', '자료받기'), ('/variants/', '변형문제'), ('/words/', '단어'), ('/levels/', '난이도별'), ('/posts/', '전자책'), ('/exams/', '<i class="sx">전과목 </i>기출')]  # 2026-12-01 원장님: 변형문제·단어를 아래 줄에 넣고 이름을 짧게(휴대폰 한 줄). 페이지 제목은 그대로
#  # /posts/ = 전자책 + 문항별 해설 (옛 '수업자료')

MANUAL_ADS = False  # 전체 페이지 직접 광고 끄기 (원장님 요청 2026-11-05). 다시 켜려면 True
# 많이 보는 자리만 직접 광고, 모두 상자 안 맨 아래 (2026-11-05 원장님 확정): 해설(정답 근거 상자 · 핵심 어휘 상자), 전자책 1쪽 상자, 영어 회차 요청 상자. 자동광고는 애드센스에서 줄이기
def ad(on=False):
    if not (MANUAL_ADS or on): return ''
    return (f'<div class="ad-slot"><ins class="adsbygoogle" style="display:block" data-ad-client="{ADS_CLIENT}" '
            f'data-ad-slot="{AD_SLOT}" data-ad-format="auto" data-full-width-responsive="true"></ins>'
            f'<script>(adsbygoogle=window.adsbygoogle||[]).push({{}});</script></div>')

# 교재 소식 글의 쿠팡 자리 (글 폴더의 coupang.json, Actions coupang-links 가 url 을 채움). url 이 없으면 자리째 사라짐
#   <!--CPDIS--> 맨 위 수수료 문구 · <!--BUY:key--> 책 하나 버튼 · <!--BUYBOX--> 구매 상자 · <!--CPNOTE--> 끝 표기에 붙는 수수료 한 줄
def cp_card(b, sub=None):  # 표지(쿠팡 상품 사진)가 보이는 구매 카드. 사진이 없으면 글자 카드
    img = f'<img src="{e(b["image"])}" alt="{e(b["name"])}" loading="lazy" referrerpolicy="no-referrer">' if b.get('image') else ''
    sub = sub if sub is not None else b.get('note', '')
    return (f'<a class="cp-card" href="{e(b["url"])}" target="_blank" rel="sponsored nofollow noopener" data-cp="{e(b["name"])}" data-pos="top">{img}<span><b>{e(b["name"])}</b>'
            + (f'<small>{e(sub)}</small>' if sub else '') + '<i>구매하기</i></span></a>')
def cp_news(body, d, top=False):
    # top=True (교재 소식 글, 2026-11-23 원장님): 구매 상자는 맨 위 수수료 문구 바로 아래 한 번만, 크게. 본문 중간 <!--BUY:key-->·<!--BUYBOX--> 는 지움
    f = os.path.join(d, 'coupang.json')
    bs = [b for b in (json.load(open(f, encoding='utf-8')) if os.path.exists(f) else []) if b.get('url')]
    dis = ('<p style="font-size:14.5px;color:#92400e;background:#fffaf0;border:1px solid #f3d38a;border-radius:8px;padding:10px 14px;margin:0 0 16px;width:100%;max-width:100%;box-sizing:border-box;overflow:hidden;">'
           '이 포스팅은 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다.</p>') if bs else ''
    if top and '<!--BUY:' in body and ',' in ''.join(_re.findall(r'<!--BUY:([\w,-]+)-->', body)):  # 여러 권 추천 글(2026-12-12 원장님): 맨 위 큰 구매 상자 대신 책마다 작은 버튼, 수수료 문구는 맨 위 한 번
        by = {b.get('key'): b for b in bs}
        def mini(mm):
            xs = [by[k] for k in mm.group(1).split(',') if k in by]
            return ('<div class="cp-mini">' + ''.join(f'<a href="{e(b["url"])}" target="_blank" rel="sponsored nofollow noopener" data-cp="{e(b["name"])}" data-pos="list">{e(b["name"])} 구매하기</a>' for b in xs) + '</div>') if xs else ''
        return _re.sub(r'<!--BUY:([\w,-]+)-->', mini, body).replace('<!--CPDIS-->', dis).replace('<!--CPNOTE-->', '')
    if top:
        box = ('<div class="cp-top"><p class="cp-top-h">교재 구매하기</p><div class="cp-cards big">' + ''.join(cp_card(b) for b in bs) + '</div></div>') if bs else ''
        body = _re.sub(r'\s*<!--(?:BUY:[\w-]+|BUYBOX)-->', '', body)
        return body.replace('<!--CPDIS-->', dis + box).replace('<!--CPNOTE-->', '')
    body = _re.sub(r'<!--BUY:([\w-]+)-->', lambda mm: next((f'<div class="cp-cards one">{cp_card(b)}</div>' for b in bs if b.get('key') == mm.group(1)), ''), body)
    box = ('<div style="width:100%;max-width:100%;box-sizing:border-box;overflow:hidden;background:#fff5f3;border:1px solid #f5c2b8;border-radius:10px;padding:12px 16px;margin:14px 0;text-align:center;">'
           '<p style="margin:0 0 6px;font-weight:800;color:#b42318;">교재 구매하기</p><div class="cp-cards">' + ''.join(cp_card(b) for b in bs)
           + '</div></div>') if bs else ''  # 쿠팡 문구는 글 맨 위 <!--CPDIS--> 한 번만
    return body.replace('<!--BUYBOX-->', box).replace('<!--CPDIS-->', dis).replace('<!--CPNOTE-->', '')
# 교재 소식 글 끝 작은 구매 한 줄 (2026-12-07 원장님: 다 읽은 사람이 맨 위로 올라가지 않아도 되게, 수수료 문구는 맨 위 한 번 그대로)
def cp_end(d):
    f = os.path.join(d, 'coupang.json')
    bs = [b for b in (json.load(open(f, encoding='utf-8')) if os.path.exists(f) else []) if b.get('url')]
    if not bs: return ''
    return ('<p class="cp-end"><b>이 교재 구매하기</b>' + ''.join(
        f'<a href="{e(b["url"])}" target="_blank" rel="sponsored nofollow noopener" data-cp="{e(b["name"])}" data-pos="end">{e(b["name"])}</a>' for b in bs) + '</p>')
# 쿠팡 구매 버튼 누른 횟수: GA 이벤트 cp_click (book·pos top/end·page, 2026-12-07 원장님)
CP_JS = ('<script>document.querySelectorAll("a[data-cp]").forEach(function(a){a.addEventListener("click",function(){'
         'try{gtag("event","cp_click",{book:a.dataset.cp,pos:a.dataset.pos||"",page:location.pathname})}catch(e){}})})</script>')
# 교재 소식 글 → 첫 화면 '신간교재 요청'(#talk)으로 이끄는 상자 (2026-11-23 원장님: 문의글 활성화, 원장님이 답글로 답변)
def ask_box(m):
    nm = _re.split(r'\s+[—–-]\s+', m['title'])[0]
    from urllib.parse import quote
    return (f'<div class="ask-box"><b>이 교재 자료가 필요하다면?</b>'
            f'<p>「{e(nm)}」 분석노트·단어 시험지·변형문제가 필요하면 <b>신간교재 요청</b>에 남겨 주세요. 원장님이 답글로 알려 드리고, 가능한 자료는 요청 목록에 추가해요.</p>'
            f'<a class="btn btn-navy" href="/?ask={quote(nm)}#talk">신간교재 요청 남기기</a></div>')

# 코코스학원 안내 띠: 모든 페이지 바닥글 바로 위 (2026-11-15 원장님 확정 — 자료실 방향 = 학원 원생 모집 우선).
# 누른 횟수는 GA 이벤트 cocos_click (to: home·tel·talk) 로 재요. 홍보 문구에 '예비'·'선행' 은 쓰지 않아요.
# 방문자 수 (2026-11-20 원장님 요청, 관리자 '방문자' 탭 · SQL _tools/sql/2026-11-20_visits.sql). 브라우저마다 임의 번호로 하루 한 번만 셈, 검색 로봇·관리자(lks_admin)는 빼요
VISIT_JS = '''<script>
(function () { try {
  if (/bot|crawl|spider|slurp|yeti|headless|lighthouse|preview|facebookexternal/i.test(navigator.userAgent) || navigator.webdriver || location.hostname !== 'data.likasuni.com' || localStorage.getItem('lks_admin')) return;
  var vid = localStorage.getItem('lks_vid'); if (!vid) { vid = Math.random().toString(36).slice(2, 12) + Date.now().toString(36); localStorage.setItem('lks_vid', vid); }
  var h = ''; try { h = document.referrer ? new URL(document.referrer).hostname : ''; } catch (e) {}
  var src = (/[?&]from=threads/.test(location.search) || /threads\\.(net|com)/.test(h) || /Barcelona/.test(navigator.userAgent)) ? 'threads' : !h ? (/KAKAOTALK/i.test(navigator.userAgent) ? 'kakao' : 'direct') : h === location.hostname ? 'inside' : /naver/.test(h) ? 'naver' : /google/.test(h) ? 'google' : /daum/.test(h) ? 'daum' : /kakao/.test(h) ? 'kakao' : /likasuni\\.com|blogger|blogspot/.test(h) ? 'blog' : /bing/.test(h) ? 'bing' : 'other';
  setTimeout(function () { fetch('https://iiyhmskvdjgstoikonwu.supabase.co/rest/v1/rpc/hit', { method: 'POST', keepalive: true, headers: { apikey: 'sb_publishable_JHxdlqWVh26TqD36jLflYQ_KoUmeuUj', 'Content-Type': 'application/json' }, body: JSON.stringify({ p_path: location.pathname, p_vid: vid, p_src: src }) }).catch(function () {}); }, 800);
} catch (e) {} })();
</script>'''

COCOS_BAND = '''<aside class="cc-band" aria-label="코코스학원 안내"><style>
.cc-band{max-width:1040px;margin:-28px auto 0;padding:0 16px 8px;box-sizing:border-box}
.cc-in{display:flex;flex-wrap:wrap;align-items:center;gap:12px 20px;padding:18px 20px;border-radius:16px;background:#142943;color:#fff}
.cc-tx{flex:1 1 300px;min-width:0}
.cc-tx b{display:block;font-size:1.05rem;line-height:1.45}
.cc-tx span{display:block;margin-top:4px;font-size:.88rem;line-height:1.6;color:#c9d6e8}
.cc-bt{display:flex;flex-wrap:wrap;gap:8px}
.cc-bt a{display:inline-flex;align-items:center;justify-content:center;min-height:42px;padding:8px 14px;border-radius:10px;background:#fff;color:#142943;font-weight:700;font-size:.9rem;text-decoration:none;white-space:nowrap}
.cc-bt a.g{background:#ffc857}
@media(max-width:560px){.cc-bt{width:100%}.cc-bt a{flex:1 1 40%}.cc-bt a[data-cc=tel]{flex:1 1 100%;order:3}}
@media print{.cc-band{display:none}}
</style><div class="cc-in"><div class="cc-tx"><b>이 자료를 만든 리카수니 원장이 분당 이매동에서 직접 가르쳐요</b>
<span>코코스학원 · 초등·중등·고등 영어·수학 · 한 반 최대 7명 · 무료 레벨테스트<br>경기 성남시 분당구 판교로 476 2층</span></div>
<div class="cc-bt"><a class="g" data-cc="home" href="https://www.cocosedu.co.kr/" target="_blank" rel="noopener">학원 홈페이지</a>
<a data-cc="tel" href="tel:0317060505">전화 031-706-0505</a>
<a data-cc="talk" href="https://talk.naver.com/profile/c/cocos" target="_blank" rel="noopener">네이버 톡톡</a></div></div>
<script>document.querySelectorAll('.cc-bt a').forEach(function(a){a.addEventListener('click',function(){try{gtag('event','cocos_click',{to:a.dataset.cc,from:location.pathname})}catch(e){}})})</script></aside>'''


def page(path, title, desc, body, crumbs=(), active='/', comments=None, extra_ld=(), og_type='website', og_image=None):
    url = SITE + path
    META[path] = (title, desc)
    ld = list(extra_ld) + ([{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + u} for i, (u, n) in enumerate(crumbs)]}] if crumbs else [])
    crumb_html = ('<nav class="crumb">' + ' › '.join(f'<a href="{u}">{e(n)}</a>' for u, n in crumbs) + '</nav>') if crumbs else ''
    act = '/exams/' if (active.startswith('/moe/') or active == '/suneung/') else ('/naesin/' if active == '/news/' else active)  # 학년별·수능 페이지는 '기출문제' 메뉴에 불이 들어옴
    g_on = act in [u for u, _ in MOE_NAV]
    # 모의고사: 누르면 모의고사 첫 페이지(/english/)로 이동 — 하위 줄은 모의고사 페이지들에서만 펼쳐짐 (2026-11-23 원장님: 다른 메뉴 위에서 하위 줄만 열려 헷갈림)
    w_on = act in [u for u, _ in WB_NAV]
    grp = {'moe': ('/english/', g_on), 'wb': ('/workbook/', w_on)}
    nav = ''.join((f'<a href="{grp[u][0]}" class="nav-g{" on" if grp[u][1] else ""}">{n}<i class="cr">▾</i></a>')
                  if u in grp else f'<a href="{u}" class="{"on " if u == act else ""}">{n}</a>' for u, n in NAV)
    sub = MOE_NAV if g_on else WB_NAV if w_on else MOE_NAV
    nav_sub = (f'<div class="nav-sub" id="nav-sub"{"" if (g_on or w_on) else " hidden"}><div class="nav-sub-in"{" style=\"justify-content:flex-start\"" if w_on else ""}>'
               + ''.join(f'<a href="{u}"{" class=on" if u == act else ""}>{n}</a>' for u, n in sub) + '</div></div>')
    cm = ''
    if comments:
        cm = f'<section class="card" id="comments" data-page-key="{e(comments[0])}" data-page-title="{e(comments[1])}"><h2>댓글</h2><p class="muted">댓글 불러오는 중...</p></section>'
    out = f'''<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<link rel="alternate" type="application/rss+xml" title="리카수니 자료실 새 글" href="{SITE}/rss.xml">
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="리카수니 자료실">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{og_image or SITE + '/og.png'}">
<meta name="robots" content="max-image-preview:large">
<meta name="google-site-verification" content="BckdSBCPVseYvq2HonB5Q7G9pfCOG10GZvoCOIoK4sk">
<meta name="naver-site-verification" content="7e1745db79feaa04ab25201be2de4645c4641c34">
<link rel="icon" href="/favicon.png">
<link rel="manifest" href="/manifest.webmanifest">
<link rel="apple-touch-icon" href="/img/icon-180.png">
<meta name="theme-color" content="#172556">
<style>{CSS}</style>
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={ADS_CLIENT}" crossorigin="anonymous"></script>
{GA}
{''.join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in ld)}
</head>
<body>
<header class="top"><div class="top-in"><a class="brand" href="/">리카수니 <b>자료실</b></a><div class="top-r"><button class="push-btn push-ic" type="button" title="새 자료 알림 받기" aria-label="새 자료 알림 받기">🔔</button><a class="hdr-cta" href="/notes/">자료 요청</a><div class="auth" id="auth"><button class="btn btn-gold btn-sm" onclick="lazyLogin()">로그인</button></div></div></div></header>
<nav class="nav"><div class="nav-in">{nav}</div>{nav_sub}</nav>
<main class="wrap">
{crumb_html}
{body}
{cm}
</main>
{COCOS_BAND}
<footer>
© 리카수니 자료실 · <a href="https://www.likasuni.com" target="_blank" rel="noopener">리카수니 블로그</a>
<a href="/privacy.html">개인정보처리방침</a> <a href="/admin.html" rel="nofollow">관리자</a>
<div class="biz">기출문제 저작권은 한국교육과정평가원·각 시도교육청에 있으며, 학습 목적으로 공개 자료를 정리해 제공합니다.<br>상호: 리카수니</div>
</footer>
<script src="/push.js?v=9" defer></script>
{VISIT_JS}
<script>
/* 로그인·댓글 기능은 필요할 때만 불러옴: 로그인했던 회원 / 댓글 영역 근처까지 스크롤 / 로그인 버튼 클릭 */
(function () {{
  if (location.pathname.indexOf('/notes') === 0 && location.hash === '#etc-req') {{ location.replace('/#talk'); return; }}  /* 옛 기타 자료 요청 → 자료 문의 (2026-11-14) */
  var done = false, after = null, srcs = ['https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2.58.0/dist/umd/supabase.js', '/common.js?v=6', '/lib.js?v=69'];
  function next(i) {{ if (i >= srcs.length) {{ if (after) after(); return; }} var s = document.createElement('script'); s.src = srcs[i]; s.onload = function () {{ next(i + 1); }}; document.body.appendChild(s); }}
  function go() {{ if (!done) {{ done = true; next(0); }} }}
  window.lazyLogin = function () {{ after = function () {{ showLogin(); }}; if (done) {{ if (window.showLogin) showLogin(); }} else go(); }};
  /* 광고 차단으로 광고 스크립트 자체가 안 불러와졌을 때만 확보해 둔 자리를 접음 */
  addEventListener('load', function () {{ setTimeout(function () {{ if (window.adsbygoogle && window.adsbygoogle.loaded) return; document.querySelectorAll('.ad-slot').forEach(function (d) {{ d.style.display = 'none'; }}); }}, 8000); }});
  var had = false; try {{ had = !!localStorage.getItem('sb-iiyhmskvdjgstoikonwu-auth-token'); }} catch (e) {{}}
  if (had || location.hash.indexOf('access_token') > -1) {{ go(); return; }}
  var els = ['note-req', 'wb-req', 'comments', 'recent-cmt', 'talk', 'ns-member', 'my-box', 'wb-ask', 'ac-box', 'seq-req', 'lvl-req'].map(function (id) {{ return document.getElementById(id); }}).filter(Boolean);
  if (els.length && 'IntersectionObserver' in window) {{
    var io = new IntersectionObserver(function (es) {{ if (es.some(function (x) {{ return x.isIntersecting; }})) {{ io.disconnect(); go(); }} }}, {{ rootMargin: '600px' }});
    els.forEach(function (el) {{ io.observe(el); }});
  }}
}})();
</script>
</body>
</html>
'''
    fp = os.path.join(ROOT, path.lstrip('/'), 'index.html') if path.endswith('/') else os.path.join(ROOT, path.lstrip('/'))
    os.makedirs(os.path.dirname(fp), exist_ok=True)
    open(fp, 'w').write(out)
    PAGES.append(path)

PAGES = []
PUB = {}  # RSS 발행일 (해설·노트·소식의 date)
META = {}  # RSS 용 페이지 제목·설명
LASTMOD = {}  # 사이트맵 lastmod: 실제 날짜를 아는 페이지(해설)만 넣음

def dl_buttons(rs):
    return '<div class="dl">' + ''.join(
        f'<a href="{view(r["id"])}" target="_blank" rel="noopener">{KIND_LABEL[r["kind"]]}</a>' for r in rs) + '</div>'

def session_list(keys):
    by_year = collections.OrderedDict()
    for k in sorted(keys, key=lambda k: (-s_year(k), k[3])):
        by_year.setdefault(s_year(k), []).append(k)
    h = ''
    for y, ks in by_year.items():
        h += f'<h3 class="year">{y}년</h3><div class="chips">' + ''.join(
            f'<a class="chip" href="{s_url(k)}">{s_name(k, True)}<small>{len(bysubj(sessions[k]))}과목</small></a>' for k in ks) + '</div>'
    return h

# ---------- 폴더 정리 (이전 생성물 삭제) ----------
for d in ('moe', 'suneung'):
    shutil.rmtree(os.path.join(ROOT, d), ignore_errors=True)

# ---------- 회차 · 과목 페이지 ----------
keys_sorted = sorted(sessions, key=lambda k: (k[0], k[1], k[2], k[3]))
for idx, k in enumerate(keys_sorted):
    rs = sessions[k]; subs = bysubj(rs); name = s_name(k)
    same = [x for x in keys_sorted if x[0] == k[0] and x[1] == k[1]]
    i = same.index(k); prev_k = same[i - 1] if i > 0 else None; next_k = same[i + 1] if i + 1 < len(same) else None
    if k[0] == 'moe':
        crumbs = [('/', '홈'), (f'/moe/go{k[1]}/', f'고{k[1]} 모의고사'), (s_url(k), name)]; active = f'/moe/go{k[1]}/'
    else:
        crumbs = [('/', '홈'), ('/suneung/', '수능 기출'), (s_url(k), name)]; active = '/suneung/'

    # 회차 페이지
    groups = collections.OrderedDict()
    for s, xs in subs.items():
        groups.setdefault(xs[0]['group'], []).append((s, xs))
    rows = ''
    core = [g for g in GROUP_ORDER[:6] if g in groups]
    blocks = ([('주요 과목', core)] if core else []) + [(GROUP_NAME.get(g, g), [g]) for g in ('사회탐구', '과학탐구', '직업탐구', '제2외국어·한문', '기타') if g in groups]
    for label, gs in blocks:
        rows += f'<div class="card"><p class="grp">{e(label)}</p>'
        for g in gs:
            for s, xs in groups[g]:
                rows += f'<div class="subj"><a class="nm" href="{subj_url(k, s)}">{e(dname(s))}</a>{dl_buttons(xs)}</div>'
        rows += '</div>'
    sub_names = ', '.join(dname(s) for s in subs)
    inf = INFO.get(ikey(k), {})
    note_banner = ''
    if k[0] == 'moe' and '영어' in subs:
        note_banner = (f'<a class="banner note" href="/notes/?y={s_year(k)}&m={k[3]}&g={k[1]}"><b>이 회차 영어 문항별 분석노트, 카톡으로 받기</b>'
                       '<p>번호만 고르면 카카오톡으로 바로 보내드려요. 하루 모의고사 1개 + 부교재 1개 (같은 종류 2개는 안 돼요) · 링크 24시간</p></a>')
    # 기출 → 영어 해설 띠 (2026-11-30 원장님: 광고가 있는 해설·전자책 페이지로 한 장 더 보게)
    _ep = [x for x in POSTS_BY.get(k, []) if x['subj'] == '영어']
    if _ep:
        note_banner = (f'<a class="banner note" href="{subj_url(k, "영어")}#read"><b>이 회차 영어 해설·분석노트, 화면으로 바로 보기</b>'
                       f'<p>문항별 정답 근거·오답 풀이·핵심 어휘 {len(_ep)}개 문항 · 로그인 없이 바로 읽어요</p></a>') + note_banner
    info_html = ''
    if inf.get('summary'):
        info_html += '<div class="card"><h2>시험 요약</h2>' + (f'<p class="muted">{e(inf["date"])}</p>' if inf.get('date') else '') + \
                     '<ul class="sum">' + ''.join(f'<li>{e(x)}</li>' for x in inf['summary']) + '</ul></div>'
    if inf.get('rows'):
        info_html += f'<div class="card"><h2>{e(name)} 등급컷</h2>{cut_table(inf["rows"])}{CUT_NOTE}</div>'
    else:
        info_html += '<div class="card"><h2>등급컷</h2><p class="muted">확정 등급컷을 정리하고 있어요. 확인되는 대로 업데이트할게요.</p></div>'
    if inf.get('wrong'):
        info_html += '<div class="card"><h2>오답이 많았던 문항</h2><table class="info">' + ''.join(
            f'<tr><th>{e(dname(x))}</th><td>{e(v)}</td></tr>' for x, v in inf['wrong'].items()) + '</table></div>'
    pn = '<div class="pn">' + (f'<a href="{s_url(prev_k)}">← {s_name(prev_k)}</a>' if prev_k else '<span></span>') + \
         (f'<a href="{s_url(next_k)}">{s_name(next_k)} →</a>' if next_k else '<span></span>') + '</div>'
    body = f'''<h1 class="page-h1">{e(name)} 기출문제·정답·해설 PDF</h1>
<p class="lead">{e(name)} 전과목({len(subs)}과목) 문제지와 정답·해설을 무료로 내려받을 수 있어요.</p>
{note_banner}
<div class="card"><table class="info">
<tr><th>시행</th><td>{s_when(k)}</td></tr>
<tr><th>주관</th><td>{s_org(k)}</td></tr>
<tr><th>과목</th><td>{e(sub_names)}</td></tr>
</table></div>
{info_html}
{ad(True) if info_html else ''}
{rows}
{'' if info_html else ad(True)}
{pn}'''
    page(s_url(k), f'{name} ({s_alias(k)}) ' + ('등급컷 · ' if inf.get('rows') else '') + '전과목 기출문제·정답·해설 PDF | 리카수니 자료실',
         # 설명에 과목 이름을 다 나열하지 않음 (2026-11-27, 검색 결과에서 잘리고 키워드 나열로 보임)
         f'{name}({s_when(k)}) 국어·수학·영어·한국사·탐구' + ('·제2외국어' if k[0] == 'sn' else '') + ' 전과목 시험지와 정답·해설 PDF를 무료로 받으세요.' + (' 등급컷·시험 요약도 함께.' if inf else '') + ' 리카수니 자료실', body, crumbs, active,
         comments=(s_url(k).strip('/'), name))

    # 과목 페이지
    for s, xs in subs.items():
        sn = dname(s); full = f'{name} {sn}'
        files = ''.join(f'''<div class="file"><div><div class="t">{e(full)} {KIND_LABEL[r["kind"]]}</div><div class="s">PDF {mb(r.get("size", 0))}</div></div>
<div class="dl"><a href="{view(r["id"])}" target="_blank" rel="noopener">미리보기</a><a href="{down(r["id"])}" rel="noopener">다운로드</a></div></div>''' for r in xs)
        extra = ''
        en_top = ''
        if s == '영어' and k[0] in ('moe', 'sn'):  # 수능도 같은 틀 (2026-11-20 원장님)
            nt = NOTES.get(k, {})
            def nbtn(n):
                if is_req(n):
                    return f'<a class="nb req" href="#note-req" data-n="{vkey(n)}" title="카톡으로 요청">{e(n)}번</a>'
                if n in nt:
                    return f'<a class="nb open" href="{view(nt[n])}" target="_blank" rel="noopener">{e(n)}번</a>'
                if True:  # 바로 보기 번호 중 아직 없는 번호도 요청 (2026-11-02, 41~42·43~45 묶음도 2026-11-04)
                    return f'<a class="nb req" href="#note-req" data-n="{vkey(n)}" title="아직 없어요. 요청하면 원장님이 만들어요">{e(n)}번</a>'
                return f'<span class="nb off" title="준비 중">{e(n)}번</span>'
            vs0 = sorted(dict(VAR.get(k, [])).items(), key=lambda x: vkey(x[0]))
            wd = WORDS.get(k)
            _vw = VOCAB_WB.get(subj_url(k, '영어'))  # 이 회차 어휘 워크북 (2026-11-30~)
            _seqh = (SEQ_CSS + seq_box(k[1], s_year(k), k[3])) if k[0] == 'moe' and (k[1], s_year(k), k[3]) in SEQ_SET else ''  # 순차 단어학습 (2026-12-06)
            _lvlh = lvl_box(k[1], s_year(k), k[3]) if k[0] == 'moe' and (k[1], s_year(k), k[3]) in SEQ_SET else ''  # 난이도별 모의고사 그 회차 받기 (2026-12-09 원장님, 광고 없음)
            vwbh = (f'<p style="margin:0 0 8px"><a href="/workbook/{_vw["slug"]}/"><b>어휘 워크북 PDF – 핵심 어휘 정리 + 연습문제 20문항 →</b></a></p>' if _vw else '')
            en_top = (f'''<section class="card en-sec" id="notes"><h2>문항별 분석노트</h2>
<div class="legend"><span><i class="nb open"></i>바로 보기</span><span><i class="nb req"></i>카톡 요청</span><span><i class="nb off"></i>준비 중</span></div>
<p class="hot"><b>21~24번·30~40번은 카톡 요청 자료</b>예요. 번호를 누르고 아래 요청 칸에서 카카오톡으로 받아 가세요. 나머지 번호 중 <b>아직 없는 번호</b>도 주황 버튼을 눌러 요청할 수 있어요.</p>''' + LIM_NOTE + '''
<div class="nbs">''' + ''.join(nbtn(n) for n in NOTE_NUMS) + '</div></section><!--READ-->'
                + ('<section class="card en-sec" id="var"><h2>변형문제 <small>무료 · 번호별 전체 공개</small></h2><div class="nbs">'
                   + ''.join(f'<a class="nb var" href="{view(i)}" target="_blank" rel="noopener">{e(n)}번</a>' for n, i in vs0) + '</div></section>'
                   if vs0 else '<section class="card en-sec" id="var"><h2>변형문제</h2><p class="muted">이 회차 변형문제는 준비 중이에요.</p></section>') + ad()
                + (('<section class="card en-sec" id="words"><h2>영어 단어</h2>' + vwbh + _seqh + '</section>') if _seqh  # 순차 단어학습이 있는 회차는 기존 단어 총정리(미리보기·다운로드)를 뺌 (2026-12-07 원장님: 둘이 붙어 있어 헷갈림)
                   else '') + _lvlh)  # 단어 제공은 순차 단어학습이 있는 2022~2026년 회차만 (2026-12-07 원장님: 기존 단어 총정리는 모두 안 보이게)
        if s == '영어':
            pre = f' data-y="{s_year(k)}" data-m="{k[3]}" data-g="{k[1]}"' if k[0] == 'moe' else f' data-y="{k[2]}" data-m="0" data-g="3"'  # 수능: m=0, y=학년도 (2026-11-20~)
            vs = sorted(dict(VAR.get(k, [])).items(), key=lambda x: vkey(x[0]))
            var_html = ('<div class="soon"><b>변형문제</b> · 준비 중이에요</div>' if not vs else
                        '<div class="var" id="var"><b>리카수니 변형문제 (무료)</b><p class="muted">번호를 누르면 PDF가 열려요. 미리보기 화면에서 바로 내려받을 수 있어요.</p><div class="chips">'
                        + ''.join(f'<a class="chip" href="{view(i)}" target="_blank" rel="noopener">{e(n)}번</a>' for n, i in vs) + '</div></div>')
            extra = f'''<section class="card mission req-box"><div id="note-req"{pre}><h2>분석노트 카톡 요청 <small>18~45번</small></h2><p class="muted">이 회차 18~45번 분석노트를 카카오톡으로 받을 수 있어요. 불러오는 중...</p></div>{ad(True)}</section>'''  # 광고는 요청 상자 안 맨 아래 (lib.js 는 #note-req 안만 다시 그림)
            if not en_top: extra += f'<div class="card">{var_html}</div>'
        # 같은 과목 다른 회차
        others = [x for x in same if x != k and s in {r['subject'] for r in sessions[x]}]
        others = sorted(others, key=lambda x: (-s_year(x), -x[3]))[:12]
        rel = ''
        if others:
            rel = '<div class="card"><h2>다른 회차 ' + e(sn) + '</h2><div class="chips">' + ''.join(
                f'<a class="chip" href="{subj_url(x, s)}">{e(s_name(x))}</a>' for x in others) + '</div></div>'
        sibs = '<div class="chips">' + ''.join(
            f'<a class="chip" href="{subj_url(k, x)}">{e(dname(x))}</a>' for x in subs if x != s) + '</div>'
        srows = [r for r in inf.get('rows', []) if r['s'] == s or (s == '수학' and r['s'].startswith('수학'))]
        sinfo = ''
        if srows or (inf.get('wrong') or {}).get(s):
            sinfo = f'<div class="card"><h2>{e(full)} 등급컷</h2>' + (cut_table(srows) + CUT_NOTE if srows else '') + \
                    (f'<p><b>오답이 많았던 문항</b> · {e(inf["wrong"][s])}</p>' if (inf.get('wrong') or {}).get(s) else '') + \
                    f'<p><a href="{s_url(k)}">{e(name)} 전체 요약·등급컷 보기 →</a></p></div>'
        if en_top:
            # 2026-12-07 원장님: 해설이 다 있는 회차는 h1·설명문에 '해설·정답' (검색에 보이는 <title> 은 그대로 — 10월 순위)
            _hd = sum(p.get('n2', p['n']) - p['n'] + 1 for p in POSTS_BY.get(k, []) if p['subj'] == s) >= 20  # 설명문 (수능 포함)
            _hx = k[0] != 'sn' and _hd  # h1 (수능 h1 은 이미 '해설')
            body = f'''<h1 class="page-h1">{e(full)} {"문제·정답·해설·분석노트" if k[0] == "sn" else ("해설·정답·" if _hx else "") + ("분석노트·변형문제·단어" if _seqh else "분석노트·변형문제")}</h1>
<p class="lead">{e(s_when(k))} · 리카수니 원장이 직접 만든 영어 자료와 기출 원본(문제지·정답표·듣기대본)을 한곳에 모았어요.</p>
{sale_line(SALE_BY_ENG.get(subj_url(k, s)))}{en_top}
{extra}
{ad()}
<div class="card" id="orig"><h2>{e(full)} 기출 원본</h2>{files}</div>
{sinfo}'''
        else:
            body = f'''<h1 class="page-h1">{e(full)} 문제·정답·해설 PDF</h1>
<p class="lead">{e(s_when(k))} · {e(s_org(k))}</p>
<!--READ-->
{files}
{sinfo}
{ad(True) if sinfo else ''}
{extra}
<div class="card"><h2>{e(name)} 다른 과목</h2>{sibs}</div>
{'' if sinfo else ad(True)}
{rel}'''
        if POSTS_BY.get(k) and any(p['subj'] == s for p in POSTS_BY[k]):
            # 수능 영어 등 en_top 이 없는 회차도 해설 번호 칩을 PDF 위에 (2026-11-20, 해설이 맨 아래라 안 보였음)
            body = body.replace('<!--READ-->', post_quick([p for p in POSTS_BY[k] if p['subj'] == s]))
            body += post_card([p for p in POSTS_BY[k] if p['subj'] == s], f'{full} 문항별 해설')
        body = body.replace('<!--READ-->\n', '').replace('<!--READ-->', '')
        if en_top:
            page(subj_url(k, s), f'{full} ({s_alias(k)}) ' + ('기출문제·정답·해설·분석노트 PDF' if k[0] == 'sn' else ('기출문제·분석노트·변형문제·단어 PDF' if _seqh else '기출문제·분석노트·변형문제 PDF')) + ' | 리카수니 자료실',
                 (f'{full} 18~45번 문항별 해설·정답(유형·정답 근거·오답 이유)과 ' if _hd else f'{full} ') + '문항별 분석노트, 변형문제' + (', 순차 단어학습과' if _seqh else '와') + f' 기출 원본(문제지·정답) PDF 무료. {s_when(k)}. 리카수니 자료실',
                 body, crumbs + [(subj_url(k, s), sn)], '/english/', comments=(subj_url(k, s).strip('/'), full))
        else:
            page(subj_url(k, s), (f'{full} 시험지·정답·해설 PDF | {s_alias(k)} {sn} 기출문제 | 리카수니 자료실' if k[0] == 'sn'
                                  else f'{full} ({s_alias(k)}) 시험지·기출문제·해설 PDF | 리카수니 자료실'),
                 f'{full} 시험지(문제지)·정답·해설 PDF 무료 다운로드. {s_when(k)}. 리카수니 자료실',
                 body, crumbs + [(subj_url(k, s), sn)], active, comments=(subj_url(k, s).strip('/'), full))

# ---------- 문항별 해설 ----------
# 분석노트 전자책 (_tools/note_view.py 가 만든 notes/view/*.webp + index.json) → 해설 페이지 '분석노트 전자책' 칸 (#ebook)
# 첫 화면·블로그 '받을 수 있어요'의 [전자책 보기] 버튼은 notes/view/list.json(번호 키 → 해설 주소#ebook)을 읽음
EBOOK = {}  # 요청 번호 키(moe-g1-2026-10-41) → 주소, 세트(41-42)는 번호마다
def note_view(p, nm):
    k = p['k']
    key = nv_key(k, post_no(p).replace('~', '-'))
    nv = NV.get(key)
    if not nv: return ''
    for x in range(p['n'], p.get('n2', p['n']) + 1):
        EBOOK[nv_key(k, x)] = post_url(p) + '#ebook'
    pgs = []
    for i in range(nv['pages']):
        src = f"/notes/view/{key}-{i + 1}.webp?v={nv['v']}"
        lazy = 'fetchpriority="high"' if i == 0 else 'loading="lazy"'
        pgs.append(f'<a class="nv-pg" href="{src}" target="_blank" rel="noopener"><img src="{src}" width="1600" height="2264" '
                   f'alt="{e(nm)} 분석노트 전자책 {i + 1}쪽 - 리카수니 원장" {lazy} decoding="async"></a>')
    txt = ''.join(f'<p class="en">{e(x)}</p>' for x in nv.get('en', []))
    return (f'<div class="card nv" id="ebook"><h2>분석노트 전자책 <small>리카수니 원장 · 끊어읽기 · 해석 · 어휘</small></h2>'
            f'<p class="muted">다운로드 없이 바로 보세요. 그림을 누르면 크게 열려요.</p>'
            + (pgs[0] + ad(True) + ''.join('</div><div class="card nv">' + x for x in pgs[1:]) if pgs else '')  # 광고는 1쪽 상자 안 맨 아래
            + f'<p class="nv-src">지문 출처: {e(s_name(k))} 영어 {post_no(p)}번 · {e(s_org(k))}<br>분석·해석·어휘 정리: 리카수니 원장 (이매동 코코스학원)</p>'
            + (f'<details class="nv-text"><summary>분석노트 속 영어 문장 글자로 보기</summary>{txt}</details>' if txt else '')
            + '<div class="dl"><a href="/notes/">인쇄용 PDF 카톡으로 받기</a></div></div>')

for p in POSTS:
    k, n = p['k'], p['n']
    nm, url = post_name(p), post_url(p)
    sn = dname(p['subj'])
    qs, multi = p['qs'], len(p['qs']) > 1
    pts = f' [{p["points"]}점]' if p.get('points') == 3 else ''
    ans_s = post_ans(p)
    LASTMOD[url] = p.get('updated', p['date'])
    # 전자책이 나중에 붙은 해설은 그 날짜로 (2026-12-10: 사이트맵 날짜가 첫 공개일에 묶여 구글이 바뀐 걸 모름)
    _nv = NV.get(nv_key(k, post_no(p).replace('~', '-')))
    if _nv and _nv.get('v'):
        _ed = datetime.datetime.fromtimestamp(int(_nv['v']), datetime.timezone(datetime.timedelta(hours=9))).date().isoformat()
        if LASTMOD[url] < _ed <= TODAY: LASTMOD[url] = _ed
    # 회차 영어 페이지·회차 페이지는 그 회차 해설 중 가장 최근 날짜로
    for _u in (subj_url(k, p['subj']), s_url(k)):
        if LASTMOD.get(_u, '') < LASTMOD[url]: LASTMOD[_u] = LASTMOD[url]
    PUB[url] = p['date']
    # 검색 결과에 정답 번호는 내지 않음 (2026-11-27 원장님: 결과만 보고 떠나지 않게 — 정답은 페이지 안 표에)
    _ld = _re.sub('^' + _re.escape(nm) + '[은는]\\s*', '', p['lead'])
    _ld = _re.sub(r'\s*[^.]*(정답은|[①②③④⑤])[^.]*\.', '', _ld).strip()
    # 줄임말 (2026-12-07 원장님: 네이버 유입 검색어 '2026 고2 10모 영어 21번' 꼴) — 설명문과 본문 첫 줄에 한 번씩, 제목은 그대로
    _al = f'{k[2] - 1} 수능 영어 {post_no(p)}번' if k[0] == 'sn' else f'{s_year(k)} 고{k[1]} {k[3]}모 영어 {post_no(p)}번'
    desc = f'{_al} 해설. {nm}({p["type"]}) 정답 근거와 오답 이유, 구문·어휘 분석. ' + _ld
    _ogf = f"og/p/{p['exam']}-{post_no(p).replace('~', '-')}.jpg"  # 문항별 대표 그림 (_tools/post_og.js 가 만듦, 없으면 og.png)
    _og = f'{SITE}/{_ogf}' if os.path.exists(os.path.join(ROOT, _ogf)) else None
    h1 = f'{nm} 해설·분석 · {p["type"]} {ans_s}'
    flow = ''.join(f'<li><b>{e(a)}</b> {e(b)}</li>' for a, b in p.get('flow', []))
    def _ev(q): return ''.join(f'<blockquote class="ev"><p class="en">{e(x["en"])}</p><p class="ko">{e(x["ko"])}</p><p class="nt">{e(x["note"])}</p></blockquote>' for x in q.get('evidence', []))
    def _ch(q): return ''.join(f'<li class="{"ok" if i + 1 == q["answer"] else ""}"><span class="no">{CIRC[i]}</span><div><p class="en">{e(c["en"])}</p><p class="ko">{e(c["ko"])}</p><p class="why">{e(c["why"])}</p></div></li>' for i, c in enumerate(q.get('choices', [])))
    def _qh(q, t): return f'{q["n"]}번 {q["type"]} · {t}' if multi else t
    if multi:
        qtd = ' · '.join(f'{q["n"]}번 {e(q["type"])}' + (' [3점]' if q.get('points') == 3 else '') for q in qs)
        atd = '<br>'.join(f'{q["n"]}번 <b class="ans">{CIRC[q["answer"] - 1]}</b> {e(q["choices"][q["answer"] - 1]["en"])}' for q in qs)
    else:
        qtd = f'{n}번 · {e(p["type"])}{pts}'
        atd = f'<b class="ans">{CIRC[p["answer"] - 1]}</b> {e(p["choices"][p["answer"] - 1]["en"]) if p.get("choices") else ""}'
    ncard = note_view(p, nm)
    qcards = ''.join(f'''<div class="card"><h2>{e(_qh(q, "정답 근거 문장"))}</h2>{_ev(q)}{ad(True) if i == 0 and not ncard else ''}</div>
<div class="card"><h2>{e(_qh(q, "선택지 해석과 오답 이유"))}</h2><ol class="chs">{_ch(q)}</ol></div>
''' for i, q in enumerate(qs))
    gr = ''.join(f'<div class="gr"><b>{e(g["t"])}</b><p class="en">{e(g["ex"])}</p><p>{e(g["d"])}</p></div>' for g in p.get('grammar', []))
    vo = ''.join(f'<tr><th>{e(a)}</th><td>{e(b)}</td></tr>' for a, b in p.get('vocab', []))
    faq = ''.join(f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in p.get('faq', []))
    sm, wr = p.get('summary'), p.get('writing')
    others = [x for x in POSTS_BY[k] if x is not p]
    _seq = sorted([x for x in POSTS_BY[k] if x['subj'] == p['subj']], key=lambda x: x['n'])
    _i = _seq.index(p)
    _pv, _nx = (_seq[_i - 1] if _i else None), (_seq[_i + 1] if _i + 1 < len(_seq) else None)
    pn2 = ('<nav class="pn2" aria-label="이전·다음 문항">'
           + (f'<a class="pv" href="{post_url(_pv)}"><small>← 이전</small><b>{post_no(_pv)}번 {e(_pv["type"])}</b></a>' if _pv else '<span></span>')
           + (f'<a class="nx" href="{post_url(_nx)}"><small>다음 →</small><b>{post_no(_nx)}번 {e(_nx["type"])}</b></a>' if _nx
              else f'<a class="nx" href="{subj_url(k, p["subj"])}"><small>끝까지 봤어요</small><b>회차 자료 전체 보기</b></a>') + '</nav>') if len(_seq) > 1 else ''
    # 같은 번호 변형문제가 있으면 제목·본문에 연결 (41~42 같은 묶음 번호도 포함)
    def _cov(r):
        a = [int(x) for x in _re.findall(r'\d+', r)]
        return a[0] <= p.get('n2', n) and n <= a[-1]
    vid = next((i for r, i in VAR.get(k, []) if _cov(r)), None) if p['subj'] == '영어' else None
    vtag = ' · 변형문제' if vid else ''
    if ncard: vtag = ' · 분석노트' + vtag
    vcard = (f'<div class="card"><h2>{e(nm)} 변형문제</h2><p class="muted">같은 지문으로 만든 리카수니 변형문제예요. 해설로 정리한 뒤 바로 풀어 보세요.</p>'
             f'<div class="dl"><a href="{view(vid)}" target="_blank" rel="noopener">변형문제 PDF 보기</a></div></div>') if vid else ''
    body = f'''<h1 class="page-h1">{e(h1)}</h1>
<p class="lead">{e(p["lead"])} <span class="alias">흔히 '{e(_al)}'으로 찾는 문항이에요.</span></p>
<div class="card"><table class="info">
<tr><th>시험</th><td><a href="{subj_url(k, p['subj'])}">{e(s_name(k))} {e(sn)}</a> ({s_when(k)})</td></tr>
<tr><th>문항</th><td>{qtd}</td></tr>
<tr><th>정답</th><td>{atd}</td></tr>
<tr><th>핵심</th><td>{e(p["topic"])}</td></tr>
</table></div>
{ncard}
<div class="card"><h2>글의 흐름 한눈에</h2><ol class="flow">{flow}</ol></div>
{qcards}{f'<div class="tip"><b>풀이 요령</b> {e(p["tip"])}</div>' if p.get("tip") else ''}
{f'<div class="note"><b>원장님 한마디</b><p>{e(p["note"])}</p><small>— 리카수니 원장</small></div>' if p.get("note") else ''}
<div class="card"><h2>꼭 알아야 할 구문</h2>{gr}</div>
<div class="card"><h2>핵심 어휘</h2><table class="info vocab">{vo}</table>{ad(True)}</div>
{f'<div class="card"><h2>한 줄 요약</h2><p class="en">{e(sm["en"])}</p><p class="ko">{e(sm["ko"])}</p></div>' if sm else ''}
{f'<div class="card"><h2>서술형 대비 문장</h2><p class="en">{e(wr["en"])}</p><p class="ko">{e(wr["ko"])}</p></div>' if wr else ''}
{vcard}
{f'<div class="card faq"><h2>자주 묻는 질문</h2>{faq}</div>' if faq else ''}
{pn2}
<div class="card"><h2>함께 보면 좋은 자료</h2><div class="chips">
<a class="chip go" href="{subj_url(k, p['subj'])}#read">{e(s_name(k))} {e(sn)} 해설 전체 보기</a>
<a class="chip" href="{subj_url(k, p['subj'])}">{e(s_name(k))} {e(sn)} 기출 원본 PDF</a>
<a class="chip" href="/notes/">분석노트 카톡 요청</a><a class="chip" href="/posts/">전자책·해설 전체</a></div></div>
{post_card(others, f"{s_name(k)} {sn} 다른 문항 해설") if others else ''}'''
    ld = [{"@context": "https://schema.org", "@type": "Article", "headline": h1, "description": p['lead'], "datePublished": p['date'],
           "dateModified": LASTMOD[url], "inLanguage": "ko", "keywords": ', '.join(p.get('keywords', [])), "mainEntityOfPage": SITE + url,
           "author": {"@type": "Person", "name": "리카수니 원장"},
           "publisher": {"@type": "Organization", "name": "리카수니 자료실", "logo": {"@type": "ImageObject", "url": SITE + "/og.png"}}}
          | ({"image": _og} if _og else {})]
    if p.get('faq'):
        ld.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in p['faq']]})
    crumbs = [('/', '홈'), ('/suneung/' if k[0] == 'sn' else f'/moe/go{k[1]}/', '수능 기출' if k[0] == 'sn' else f'고{k[1]} 모의고사'),
              (s_url(k), s_name(k)), (subj_url(k, p['subj']), sn), (url, f'{post_no(p)}번 해설')]
    page(url, f'{nm}' + (f' ({s_alias(p["k"])})' if p['k'][0] == 'sn' else '') + f' 해설·분석 | {p["type"]} 정답 근거{vtag} - 리카수니 자료실',
         desc[:150], body, crumbs, '/posts/',
         comments=(url.strip('/'), f'{nm} 해설'), extra_ld=ld, og_type='article', og_image=_og)
    for q in qs if multi else []:  # 세트로 합치기 전 번호별 주소(…/41/)는 세트 페이지로 넘겨 줌
        _d = os.path.join(ROOT, subj_url(k, p['subj']).strip('/'), str(q['n']))
        os.makedirs(_d, exist_ok=True)
        open(os.path.join(_d, 'index.html'), 'w').write(
            f'<!DOCTYPE html><meta charset="UTF-8"><title>{e(nm)} 해설</title><link rel="canonical" href="{SITE}{url}">'
            f'<meta http-equiv="refresh" content="0; url={url}"><a href="{url}">{e(nm)} 해설로 이동</a>')

# 분석노트 전자책 (메뉴 모의고사 ▸ 분석노트 전자책, 옛 이름 '수업자료'·'전자책 보기', 회차별 목록) — 전자책이 있는 문항은 📘 표시
def _exam_order(k): return (0 if k[0] == 'sn' else 1, -s_year(k), -k[3], k[1])
EB_URLS = set(EBOOK.values())
pb = '''<h1 class="page-h1">분석노트 전자책 · 영어 모의고사 문항별 해설</h1>
<p class="lead">리카수니 원장이 모의고사반 수업을 준비하며 만든 분석노트를 다운로드 없이 바로 보는 전자책이에요. <b class="eb-b">📘 전자책</b> 표시가 있는 문항은 끊어읽기·해석·어휘 노트를 바로 볼 수 있고, 모든 문항에 정답 근거·오답 이유·핵심 구문 해설이 있어요.</p>'''
# 연도 탭 → 그 연도의 회차 버튼 → 고른 회차 목록 하나만 보임 (JS 없으면 전부 보임). 수능은 '수능' 탭 하나로 묶음.
def _p_year(k):  # 시행 연도 (평가원 6·9월 모평은 학년도 - 1)
    ex, g, y, m = k
    return '수능' if ex == 'sn' else str(y - 1 if g == 3 and m in (6, 9) else y)
def _p_label(k):
    ex, g, y, m = k
    if ex == 'sn': return f'{y}학년도'
    return f'{m}월 고{g}'
def _p_id(k): return "-".join(map(str, k))
if POSTS:
    pk = sorted(POSTS_BY, key=lambda k: (0 if k[0] == 'moe' else 1, -(int(_p_year(k)) if k[0] == 'moe' else 0), -k[3], k[1], -k[2]))
    years = list(collections.OrderedDict.fromkeys(_p_year(k) for k in pk))
    pb += '<div class="y-tabs" role="tablist">' + ''.join(
        f'<button type="button" class="y-tab" role="tab" data-y="{y}">{y if y == "수능" else y + "년"}'
        f'<small>{sum(len(POSTS_BY[k]) for k in pk if _p_year(k) == y)}문항</small></button>' for y in years) + '</div>'
    pb += '<div class="s-tabs">' + ''.join(
        f'<a class="s-tab" href="#{_p_id(k)}" data-y="{_p_year(k)}" data-k="{_p_id(k)}">{e(_p_label(k))}<small>{len(POSTS_BY[k])}문항</small></a>' for k in pk) + '</div>'
    for k in pk:
        ps = sorted(POSTS_BY[k], key=lambda p: p['n'])
        pb += (f'<div class="card p-panel" id="{_p_id(k)}" data-y="{_p_year(k)}"><h2>{e(s_name(k))} 영어 <small class="muted">{len(ps)}문항</small></h2><div class="plist">' + ''.join(
            f'<a href="{post_url(p)}"><b>{post_no(p)}번 · {e(p["type"])}{" <i class=eb-b>📘 전자책</i>" if post_url(p) + "#ebook" in EB_URLS else ""}</b><span>{post_ans(p)} · {e(p["topic"])}</span></a>' for p in ps)
            + f'</div><p class="more-l" style="margin:10px 0 0"><a href="{subj_url(k, "영어")}">{e(s_name(k))} 영어 기출·자료 보기 →</a></p></div>')
    pb += ad() + '''<script>(function(){var Y=document.querySelectorAll('.y-tab'),S=document.querySelectorAll('.s-tab'),P=document.querySelectorAll('.p-panel');
function pick(k,push){var p=document.getElementById(k);if(!p||!p.classList.contains('p-panel'))return false;var y=p.dataset.y;
Y.forEach(function(b){var on=b.dataset.y==y;b.classList.toggle('on',on);b.setAttribute('aria-selected',on)});
S.forEach(function(a){a.hidden=a.dataset.y!=y;a.classList.toggle('on',a.dataset.k==k)});
P.forEach(function(x){x.hidden=x.id!=k});if(push)history.replaceState(null,'','#'+k);try{localStorage.setItem('postSess',k)}catch(e){}return true}
function first(y){for(var i=0;i<S.length;i++)if(S[i].dataset.y==y)return S[i].dataset.k}
Y.forEach(function(b){b.onclick=function(){pick(first(b.dataset.y),true)}});
S.forEach(function(a){a.onclick=function(ev){ev.preventDefault();pick(a.dataset.k,true)}});
var s=null;try{s=localStorage.getItem('postSess')}catch(e){}
if(pick(decodeURIComponent(location.hash.slice(1))))setTimeout(function(){scrollTo(0,0)},0);else(s&&pick(s))||pick(S[0].dataset.k)})();</script>'''
else:
    pb += '<div class="card"><p class="muted">곧 첫 전자책이 올라와요.</p></div>'
page('/posts/', '영어 모의고사 분석노트 전자책 · 문항별 해설 모음 | 리카수니 자료실',
     '고1·고2·고3 모의고사와 수능 영어 분석노트를 다운로드 없이 보는 전자책과 문항별 해설. 끊어읽기·해석·어휘, 정답 근거와 오답 이유. 리카수니 자료실', pb,
     [('/', '홈'), ('/posts/', '분석노트 전자책')], '/posts/', comments=('posts', '분석노트 전자책'))

# ---------- 학교별 내신 분석 (코코스 학원생 전용) ----------
# 공개 페이지에는 학교 목록과 시험 제목만. 분석 내용은 공개 저장소에 두지 않고 학원생 인증 후 Supabase 에서 불러올 예정.
NAESIN = json.load(open(os.path.join(ROOT, '_tools', 'naesin.json')))['schools']
import glob as _glob
NS_PUB = collections.defaultdict(list)  # (학교, 시험key) → 공개 문항 분석 (검색 노출·학원 홍보용, 문항 원문은 옮기지 않음)
for _f in sorted(_glob.glob(os.path.join(ROOT, '_tools', 'naesin_public', '*.json'))):
    _it = json.load(open(_f))
    if _it.get('date', '') <= TODAY: NS_PUB[(_it['school'], _it['exam'])].append(_it)
ACADEMY = ('<div class="card ns-cocos"><h2>이매동 코코스학원</h2><p>리카수니 원장이 직접 가르치는 성남 분당 이매동 영어학원이에요. '
           '학교별 기출을 분석해 내신 대비 수업에 그대로 반영해요. 상담·등록 문의는 학원으로 연락 주세요.</p>'
           '<p><a class="btn-cocos" href="https://www.cocosedu.co.kr/" target="_blank" rel="noopener">코코스학원 홈페이지 →</a></p></div>')  # www 없는 주소는 인증서 경고가 떠서 www 로
# 학원생 칸: JS 가 로그인 → 인증 신청 → 승인 대기 → (승인되면) 분석 글을 Supabase 에서 불러와 채움. JS 전 내용은 이용 방법 안내.
def ns_member(slug=''):
    sj = e(json.dumps([[x['slug'], x['short']] for x in NAESIN], ensure_ascii=False))
    return (f'<div class="card ns-member" id="ns-member" data-school="{slug}" data-schools="{sj}"><h2>🔒 학원생 전용 분석</h2><ol class="sum">'
            '<li>카카오로 로그인해요.</li><li>학원생 인증을 신청하면 원장님이 한 명씩 확인 후 승인해요.</li>'
            '<li>승인되면 학교별 시험 분석을 볼 수 있어요.</li></ol>'
            '<p><button type="button" class="btn btn-kakao" onclick="lazyLogin()">카카오로 로그인</button></p>'
            '<p class="muted">학교 시험지의 저작권은 각 학교에 있어요. 분석 내용은 코코스 학원생 수업용으로만 공개하고, 외부 공유는 하지 말아 주세요.</p></div>')
def ns_card(sc):
    n = len(sc.get('exams', []))
    return (f'<a class="ns-school" href="/naesin/{sc["slug"]}/"><b>{e(sc["short"])}</b><span>{e(sc["name"])}</span>'
            f'<em class="{"ok" if n else ""}">{f"시험 {n}개 분석" if n else "준비 중"}</em></a>')
# 학원 소식 목록 (내신 목록 위 '학원 소식' 칸과 /news/ 에서 씀)
NEWS = []
_nd = os.path.join(ROOT, '_tools', 'news')
for d in sorted(os.listdir(_nd)) if os.path.isdir(_nd) else []:
    mp = os.path.join(_nd, d, 'meta.json')
    if os.path.exists(mp):
        m = json.load(open(mp, encoding='utf-8'))
        if m['date'] <= TODAY: m['_dir'] = os.path.join(_nd, d); NEWS.append(m)
NEWS.sort(key=lambda m: (m['date'], m['slug']), reverse=True)
def nurl(m): return f'/books/news/{m["slug"]}/' if m.get('cat') == 'book' else f'/news/{m["slug"]}/'  # cat=book → 부교재 메뉴 '교재 소식'
BOOKNEWS = [m for m in NEWS if m.get('cat') == 'book']
NEWS = [m for m in NEWS if m.get('cat') != 'book']  # 학원 소식만
NEWS_CSS = '.nw-list{list-style:none;margin:0;padding:0}.nw-list li+li{border-top:1px dashed var(--line)}.nw-list a{display:flex;gap:14px;align-items:center;padding:12px 0;color:inherit;text-decoration:none}.nw-list img.nw-cover{object-fit:contain;background:#fff}.nw-list img{flex:none;width:84px;height:84px;object-fit:cover;border-radius:10px;border:1px solid var(--line)}.nw-list small{color:var(--muted);font-size:.8rem}.nw-list b{display:block;color:var(--navy-d);margin:2px 0;line-height:1.4}.nw-list span{color:var(--muted);font-size:.9rem}.nw-list a:hover b{text-decoration:underline}.nw-list em{display:block;font-style:normal;color:#475569;font-size:.88rem;line-height:1.45}.nw-chip{display:inline-block;font-style:normal;font-size:.72rem;font-weight:700;padding:1px 8px;border-radius:999px;background:#eef2ff;color:#1f3a8a;margin-right:6px}.nw-chip.new{background:#fff1e6;color:#c2410c}.nw-chip.buy{background:#fee2e2;color:#b42318}.nw-cols{display:grid;grid-template-columns:1fr 1fr;gap:6px 28px}.nw-cols h3{font-size:1rem;margin:4px 0 0;color:var(--navy-d)}.nw-cols h3 small{color:var(--muted);font-weight:500}.nw-cols img{width:64px;height:64px}@media(max-width:760px){.nw-cols{grid-template-columns:1fr}}.nw-grid{display:grid;grid-template-columns:1fr 1fr;column-gap:28px}.nw-grid li+li{border-top:0}.nw-grid li{border-bottom:1px dashed var(--line)}@media(max-width:760px){.nw-grid{grid-template-columns:1fr}}' + '.nw-compact{display:block}.nw-compact section+section{margin-top:14px}.nw-compact .nw-list{display:grid;grid-template-columns:1fr 1fr;gap:10px}.nw-compact .nw-list li,.nw-compact .nw-list li+li{border:1px solid var(--line);border-radius:12px;background:#fff;min-width:0}.nw-compact .nw-list li:hover{border-color:#c9d6f5;box-shadow:0 2px 8px rgba(30,58,138,.08)}.nw-compact a{padding:10px 12px;gap:12px}.nw-compact img{width:64px;height:64px}.nw-compact a>div{min-width:0}.nw-compact b{font-size:.95rem;margin:1px 0}.nw-compact small{font-size:.74rem}.nw-compact em{font-size:.82rem;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}@media(max-width:760px){.nw-compact .nw-list{grid-template-columns:1fr}}'
def news_kind(m):  # 교재 소식 분류: 신간 소개 / 자료·정보
    return 'new' if m.get('tag', '').startswith('교재 신간') else 'info'
BOOK_TYPES = ['독해', '어법·어휘', '구문·서술형', '기출']  # 신간 소개 분류 (2026-11-23 원장님, 2026-12-07 [듣기] 탭 뺌 — 듣기 전용 교재는 더 쓰지 않음). meta.json "types" 가 없으면 제목으로 짐작
def book_types(m):
    if m.get('types'): return m['types']
    t = m['title']
    rules = [('독해', r'독해|빈칸|순서|삽입'), ('어법·어휘', r'어법|어휘|VOCA|보카|단어'), ('구문·서술형', r'구문|서술형|영작'), ('기출', r'기출|모의고사|학력평가|모의평가')]
    return [k for k, rx in rules if _re.search(rx, t, _re.I)]
from urllib.parse import quote
def pub_txt(v):  # 출간일 '2026-11-01' 또는 '2026-11-01~2026-11-10' → '2026.11.01' / '2026.11.01~11.10'
    a, _, z = v.partition('~')
    return a.replace('-', '.') + ('~' + z[5:].replace('-', '.') if z else '')
def news_line(m, req=False):
    th = os.path.exists(os.path.join(m['_dir'], 'thumb.png'))
    main, _, sub = m['title'].partition(' — ')  # 목록에선 긴 제목을 두 줄로: 굵은 이름 + 작은 설명
    sub = _re.sub(r'\s*\((이매동 )?코코스학원[^)]*\)\s*$', '', sub)
    tag = m.get('tag', '학원 소식')
    chip = f'<i class="nw-chip{" new" if tag.startswith("교재 신간") else ""}">{e(tag)}</i>'
    _cf = os.path.join(m['_dir'], 'coupang.json')
    _cp = json.load(open(_cf, encoding='utf-8')) if os.path.exists(_cf) else []
    # 신간 소개 목록 썸네일 = 쿠팡 상품 사진(교재 표지, 쿠팡 서버에서 바로 불러옴 — 우리 서버엔 저장 안 함). 없으면 남색 썸네일. og:image 도 표지 (2026-11-29 원장님, 글 본문엔 썸네일 없음)
    cover = next((b['image'] for b in _cp if b.get('url') and b.get('image')), '') if m.get('cat') == 'book' and not m.get('pin') else ''
    img = (f'<img class="nw-cover" src="{e(cover)}" alt="{e(main)} 표지" loading="lazy" width="84" height="84" referrerpolicy="no-referrer">' if cover
           else f'<img src="{nurl(m)}thumb.png" alt="" loading="lazy" width="84" height="84">' if th else '')
    dt = f' data-t="{e("|".join(book_types(m)))}"' if m.get('cat') == 'book' else ''
    return (f'<li{dt}><a href="{nurl(m)}">' + img +
            f'<div><small>{chip}' + (f'<i class="nw-pub">{pub_txt(m["pub"])} 출간</i><span class="nw-date">소개 {m["date"][5:].replace("-", ".")}</span>' if m.get('pub') else m["date"].replace("-", ".")) + '</small>'
            f'<b>{e(main)}</b>' + (f'<em>{e(sub)}</em>' if sub else '') + '</div></a>'
            + (f'<a class="nw-req" href="/?ask={quote(main)}#talk">자료<br> 요청하기</a>' if req and news_kind(m) == 'new' else '') + '</li>')
def book_tabs(ms):  # 신간 소개 목록 위 분류 탭: 전체 · 독해 · 어법·어휘 · 구문·서술형 · 기출 (누르면 그 분류 글만)
    cnt = {k: sum(k in book_types(m) for m in ms) for k in BOOK_TYPES}
    tabs = f'<button type="button" class="on" data-f="">전체 <small>{len(ms)}</small></button>' + ''.join(
        f'<button type="button" data-f="{e(k)}">{e(k)} <small>{c}</small></button>' for k, c in cnt.items() if c)
    return (f'<div class="bk-tabs" id="bk-tabs">{tabs}</div><script>(function(){{var b=document.getElementById("bk-tabs");'
            'b.onclick=function(ev){var t=ev.target.closest("button");if(!t)return;var f=t.dataset.f;'
            'b.querySelectorAll("button").forEach(function(x){x.classList.toggle("on",x===t)});'
            'document.querySelectorAll(".nw-compact section").forEach(function(sec){var n=0;sec.querySelectorAll("li").forEach(function(li){'
            'var ok=!f||(li.dataset.t||"").split("|").indexOf(f)>=0;li.style.display=ok?"":"none";if(ok)n++});sec.style.display=n?"":"none"})};})();</script>')
def book_groups(ms, n=None, one=False):  # 교재 소식: 신간 소개 · 자료·정보 두 칸 (칸마다 테두리, 썸네일 포함). one = 한 줄에 1개·표지 크게 (/books/news/, 2026-11-23)
    cols = [(k, h, [m for m in ms if news_kind(m) == k]) for k, h in (('new', '신간 소개'), ('info', '자료·정보'))]
    return f'<div class="nw-cols nw-compact{" nw-one" if one else ""}">' + ''.join(f'<section class="nw-{k}"><h3>{h} <small>{len(g)}</small></h3><ul class="nw-list">{"".join(news_line(m, one) for m in (g[:n] if n else g))}</ul></section>' for k, h, g in cols if g) + '</div>'

nb = ('<h1 class="page-h1">학교별 영어 내신 분석 <small class="ns-lock">🔒 코코스 학원생 전용</small></h1>'
      '<p class="lead">이매동 코코스학원 리카수니 원장이 학교 기출 시험지를 직접 분석해요. 출제 범위, 문항별 포인트, 서술형 대비까지 정리하고, '
      '<b>분석 내용은 코코스 학원생만</b> 볼 수 있어요. 학교별 분석은 시험이 끝날 때마다 계속 채워 가요.</p>')
if NEWS:  # 코코스학원 메뉴: 위에 학원 소식, 아래 학교별 내신 분석
    nb += (f'<div class="card"><style>{NEWS_CSS}</style><h2>학원 소식</h2><ul class="nw-list nw-grid">{"".join(news_line(m) for m in NEWS[:6])}</ul>'
           + (f'<p style="margin:6px 0 0"><a href="/news/">학원 소식 전체 보기 ({len(NEWS)}개) →</a></p>' if len(NEWS) > 6 else '') + '</div>')
for lv, lname in (('고', '고등학교'), ('중', '중학교')):
    nb += f'<div class="card"><h2>{lname}</h2><div class="ns-grid">' + ''.join(ns_card(sc) for sc in NAESIN if sc['level'] == lv) + '</div></div>'
nb += ns_member() + ACADEMY
page('/naesin/', '학교별 영어 내신 분석 · 태원고 송림고 이매고 돌마고 판교고 · 이매중 야탑중 하탑중 송림중 매송중 | 리카수니 자료실',
     '분당 태원고·송림고·이매고·돌마고·판교고, 이매중·야탑중·하탑중·송림중·매송중 영어 내신 기출 분석. 이매동 코코스학원 학원생 전용. 리카수니 원장 직접 분석.',
     nb, [('/', '홈'), ('/naesin/', '코코스학원')], '/naesin/')
for sc in NAESIN:
    ex = sc.get('exams', [])
    sb_ = (f'<h1 class="page-h1">{e(sc["name"])} 영어 내신 분석 <small class="ns-lock">🔒 코코스 학원생 전용</small></h1>'
           f'<p class="lead">{e(sc["short"])} 영어 내신 기출을 이매동 코코스학원 리카수니 원장이 직접 분석했어요. 출제 범위와 문항별 포인트, 서술형 대비 방법을 정리해요. '
           '분석 내용은 코코스 학원생 인증 후 볼 수 있어요.</p>'
           '<div class="card"><h2>시험별 분석</h2>'
           + (''.join(f'<div class="ns-exam"><div class="ns-exam-h"><b>{e(x["full"])}</b><span class="meta">{e(x["date"])} 시행 · {e(x["info"])}</span></div>'
                      + (('<p class="ns-free">무료 공개 문항</p><ul class="ns-exams">' + ''.join(
                          f'<li><a href="/naesin/{sc["slug"]}/{x["key"]}/{it["n"]}/"><b>{e(it.get("label") or it["n"] + "번")} · {e(it["type"])}</b> {e(it["title"])}</a><span class="ns-open">공개</span></li>'
                          for it in sorted(NS_PUB[(sc['slug'], x['key'])], key=lambda it: int(''.join(c for c in it['n'] if c.isdigit()) or 0) + (100 if it['n'].startswith('seo') else 0))) + '</ul>')
                         if NS_PUB[(sc['slug'], x['key'])] else '')
                      + '<p class="ns-rest">🔒 전체 문항 분석·시험 총평은 코코스 학원생 전용이에요 (아래 학원생 칸)</p></div>' for x in ex) if ex
              else '<p class="muted">첫 분석을 준비하고 있어요. 시험이 끝나면 차례대로 올라와요.</p>') + '</div>'
           + ns_member(sc['slug'])
           + '<div class="card"><h2>다른 학교</h2><div class="chips">' + ''.join(
               f'<a class="chip" href="/naesin/{o["slug"]}/">{e(o["short"])}</a>' for o in NAESIN if o is not sc) + '</div></div>'
           + ACADEMY)
    page(f'/naesin/{sc["slug"]}/', f'{sc["name"]} 영어 내신 기출 분석 ({sc["short"]}) | 리카수니 자료실',
         f'{sc["name"]}({sc["short"]}) 영어 내신 기출문제 분석. 출제 범위, 문항별 포인트, 서술형 대비. 이매동 코코스학원 학원생 전용, 리카수니 원장 직접 분석.',
         sb_, [('/', '홈'), ('/naesin/', '내신 분석'), (f'/naesin/{sc["slug"]}/', sc['short'])], '/naesin/')

def ns_text(t):
    """공개 문항 본문: ' / ', '<br>', ①②… 로 이어 쓴 항목을 줄 목록으로 나눠 읽기 쉽게 (○·✗ 표시는 색 배지)"""
    mk = lambda x: x.replace('○', '<span class="mk ok">○</span>').replace('✗', '<span class="mk ng">✗</span>')
    if isinstance(t, list): parts, intro = t, ''
    elif ' / ' in t: parts, intro = t.split(' / '), ''
    elif '<br>' in t: parts, intro = t.split('<br>'), ''
    else:
        parts = _re.split(r'\s(?=[①②③④⑤⑥⑦⑧⑨]\s)', t)
        intro = '' if parts[0][:1] in '①②③④⑤⑥⑦⑧⑨' else parts.pop(0)
        if len(parts) < 2:
            sents = [x + ('' if x.endswith('.') else '.') for x in _re.split(r'(?<=요\.)\s+', t) if x.strip()]
            if len(t) > 140 and len(sents) >= 3:  # 긴 문단은 문장마다 한 줄씩
                return '<ul class="ns-list">' + ''.join(f'<li>{mk(x)}</li>' for x in sents) + '</ul>'
            return f'<p>{mk(t)}</p>'
    return (f'<p>{mk(intro)}</p>' if intro else '') + '<ul class="ns-list">' + ''.join(f'<li>{mk(x.strip())}</li>' for x in parts if x.strip()) + '</ul>'

for sc in NAESIN:
    for x in sc.get('exams', []):
        for it in NS_PUB[(sc['slug'], x['key'])]:
            url = f'/naesin/{sc["slug"]}/{x["key"]}/{it["n"]}/'
            lbl = it.get('label') or f'{it["n"]}번'
            nm = f'{sc["short"]} {x["title"]} {lbl}'
            body = (f'<h1 class="page-h1">{e(nm)} 분석 · {e(it["type"])}</h1><p class="lead">{e(it["lead"])}</p>'
                    f'<div class="card"><table class="info"><tr><th>시험</th><td>{e(sc["name"])} {e(x["full"])} ({e(x["date"])} 시행)</td></tr>'
                    f'<tr><th>문항</th><td>{e(lbl)} · {e(it["type"])} [{e(it["points"])}]</td></tr>'
                    f'<tr><th>{"모범 답안" if len(it["answer"]) > 3 else "정답"}</th><td><b>{e(it["answer"])}</b></td></tr><tr><th>구성</th><td>{e(x["info"])}</td></tr></table>'
                    '<p class="muted">시험 문제의 저작권은 학교와 관할 교육청에 있어요. 이 글은 문제 원문을 옮기지 않고 리카수니 원장의 분석만 담았어요.</p></div>')
            if it.get('pairs'):
                body += ('<div class="card"><h2>선택지 단어 짝 한눈에</h2><table class="ns-pairs"><tr><th>밑줄 단어</th><th>바꾼 단어</th><th>같은 뜻?</th><th>설명</th></tr>'
                         + ''.join(f'<tr class="{"bad" if ok == "✗" else ""}"><td><b>{e(w)}</b></td><td>{e(a2)}</td><td>{e(ok)}</td><td>{e(d)}</td></tr>' for w, a2, ok, d in it['pairs'])
                         + '</table></div>')
            body += ''.join(f'<div class="card"><h2>{e(h)}</h2>{ns_text(t)}</div>' for h, t in it.get('sections', []))
            if it.get('tip'): body += f'<div class="tip"><b>풀이 팁</b>{e(it["tip"])}</div>'
            body += (f'<div class="card ns-cta"><h2>🔒 {e(sc["short"])} {e(x["title"])} 전체 분석</h2><p>{e(x["info"])} 전체 문항 분석, 시험 총평, 다음 시험 대비 포인트는 <b>코코스 학원생 전용</b>이에요.</p>'
                     f'<p><a class="btn-cocos" href="/naesin/{sc["slug"]}/#ns-member">학원생으로 전체 분석 보기 →</a></p></div>' + ACADEMY)
            LASTMOD[url] = it.get('updated', it['date'])
            PUB[url] = it['date']
            ld = [{"@context": "https://schema.org", "@type": "Article", "headline": f'{nm} 분석 · {it["type"]}', "description": it['lead'][:200],
                   "datePublished": it['date'], "dateModified": LASTMOD[url], "inLanguage": "ko", "keywords": ', '.join(it.get('keywords', [])),
                   "author": {"@type": "Person", "name": "리카수니 원장"}, "publisher": {"@type": "Organization", "name": "리카수니 자료실"},
                   "about": f'{sc["name"]} 영어 내신 기출', "mainEntityOfPage": SITE + url}]
            page(url, f'{nm} 영어 내신 기출 해설·분석 ({it["type"]}) | 리카수니 자료실',
                 it['lead'][:150], body,
                 [('/', '홈'), ('/naesin/', '내신 분석'), (f'/naesin/{sc["slug"]}/', sc['short']), (url, lbl)], '/naesin/', extra_ld=ld, og_type='article')

# ---------- 학년 / 수능 목록 ----------
for g in (1, 2, 3):
    ks = [k for k in sessions if k[0] == 'moe' and k[1] == g]
    body = f'''<h1 class="page-h1">고{g} 모의고사 기출문제 전과목 PDF</h1>
<p class="lead">연도·월별 고{g} 모의고사 문제지와 정답·해설을 모았어요. 총 {len(ks)}개 회차.</p>
<div class="card">{session_list(ks)}</div>{ad()}'''
    page(f'/moe/go{g}/', f'고{g} 모의고사 기출문제 전과목 PDF 모음 | 리카수니 자료실',
         f'고{g} 모의고사 기출문제 연도별·월별 전과목 문제지·정답·해설 PDF 무료 다운로드.', body,
         [('/', '홈'), (f'/moe/go{g}/', f'고{g} 모의고사')], f'/moe/go{g}/')

ks = sorted([k for k in sessions if k[0] == 'sn'], key=lambda k: -k[2])
body = '''<h1 class="page-h1">대학수학능력시험(수능) 기출문제 전과목 PDF</h1>
<p class="lead">학년도별 수능 문제지와 정답·해설을 모았어요.</p>''' + '<div class="card"><div class="chips">' + ''.join(
    f'<a class="chip" href="{s_url(k)}">{k[2]}학년도<small>{len(bysubj(sessions[k]))}과목</small></a>' for k in ks) + '</div></div>' + ad()
page('/suneung/', '수능 기출문제 전과목 PDF 모음 | 리카수니 자료실', '대학수학능력시험 학년도별 전과목 기출문제·정답·해설 PDF 무료 다운로드.',
     body, [('/', '홈'), ('/suneung/', '수능 기출')], '/suneung/')

# ---------- 홈 ----------
cnt = collections.Counter(k[1] if k[0] == 'moe' else 'sn' for k in sessions)
latest = sorted([k for k in sessions if k[0] == 'moe'], key=lambda k: (-s_year(k), -k[3], k[1]))[:9]
var_sess = sorted([k for k in VAR if k in sessions], key=lambda k: (k[1], -s_year(k), -k[3]))
# ---------- 학원 소식 (_tools/news/<slug>/meta.json + body.html [+ thumb.png] → /news/<slug>/) ----------
# 본문은 받은 HTML 그대로. <!--THUMB--> 자리에 썸네일(있을 때만), <!--AD--> 자리에 자료실 수동 광고. date 가 미래면 그날 공개
for m in NEWS + BOOKNEWS:
    url = nurl(m); isbook = m.get('cat') == 'book'
    LASTMOD[url] = m.get('updated', m['date'])
    PUB[url] = m['date']
    body = open(os.path.join(m['_dir'], 'body.html'), encoding='utf-8').read()
    has_th = os.path.exists(os.path.join(m['_dir'], 'thumb.png'))
    th_html = (f'<div style="box-sizing:border-box;margin:0 0 16px;max-width:100%;overflow:hidden;text-align:center;width:100%;"><img src="thumb.png" alt="{e(m["title"])}" width="1080" height="1080" loading="eager" style="border-radius:10px;height:auto;max-width:560px;width:100%;"></div>') if has_th and not isbook else ''
    # 교재 소식(2026-11-29 원장님): 본문 맨 위 남색 썸네일은 빼고, 대표 이미지(og:image)는 책 표지(쿠팡 상품 사진, 목록과 같은 것). 표지가 없으면 남색 썸네일
    _cf = os.path.join(m['_dir'], 'coupang.json')
    cover = next((b['image'] for b in json.load(open(_cf, encoding='utf-8')) if b.get('url') and b.get('image')), '') if isbook and not m.get('pin') and os.path.exists(_cf) else ''
    og_img = cover or ((SITE + url + 'thumb.png') if has_th else None)
    body = body.replace('<!--THUMB-->', th_html).replace('<!--AD-->', ad())
    body = cp_news(body, m['_dir'], isbook)
    if isbook:  # 신간교재 요청 상자: 끝 표기(※) 바로 앞, 없으면 글 끝
        mm = _re.search(r'<p[^>]*>\s*※', body)
        tail = '' if m.get('pin') else cp_end(m['_dir']) + ask_box(m)  # pin = 여러 권 추천 글
        body = (body[:mm.start()] + tail + body[mm.start():] if mm else body + tail) + CP_JS
    others = sorted([x for x in (BOOKNEWS if isbook else NEWS) if x is not m], key=lambda x: not x.get('pin'))[:5]  # 고정 글(교재 추천)을 맨 앞에
    body = f'<div class="card">{body}</div>' + (f'<div class="card"><style>{NEWS_CSS}</style><h2 style="font-size:1rem;margin:0 0 4px">{"다른 교재 소식" if isbook else "다른 학원 소식"}</h2><ul class="nw-list">{"".join(news_line(x) for x in others)}</ul></div>' if others else '')
    ld = [{"@context": "https://schema.org", "@type": "Article", "headline": m['title'], "description": m['desc'], "datePublished": m['date'],
           "dateModified": LASTMOD[url], "inLanguage": "ko", "author": {"@type": "Person", "name": "리카수니"},
           "publisher": {"@type": "Organization", "name": "리카수니 자료실"}, "keywords": ', '.join(m.get('keywords', [])), "mainEntityOfPage": SITE + url}
          | ({"image": og_img} if og_img else {})]
    if m.get('faq'):
        ld.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q['q'], "acceptedAnswer": {"@type": "Answer", "text": q['a']}} for q in m['faq']]})
    page(url, f'{m["title"]} | 리카수니 자료실', m['desc'], body,
         ([('/', '홈'), ('/books/news/', '신간 소개'), (url, m.get('tag', '교재 소식'))] if isbook else
          [('/', '홈'), ('/naesin/', '코코스학원'), ('/news/', '학원 소식'), (url, m.get('tag', '학원 소식'))]), '/books/news/' if isbook else '/news/', extra_ld=ld, og_type='article',
         og_image=og_img)
    if has_th: shutil.copyfile(os.path.join(m['_dir'], 'thumb.png'), os.path.join(ROOT, url.strip('/'), 'thumb.png'))
_bn = [m for m in BOOKNEWS if not m.get('pin')]
page('/books/news/', '신간 소개 – 고등 영어 부교재 신간 · 개정 교재 정리 | 리카수니 자료실',
     '고등 영어 부교재 신간·개정 소식을 리카수니 원장이 요약해 알려 드려요. 교재 구성과 대상, 출판사 이벤트 정보.',
     f'<style>{NEWS_CSS}</style><section class="hero"><h1>신간 소개</h1><p>고등 영어 부교재 신간·개정 교재를 리카수니 원장이 정리해요. 책 구성과 고르는 법을 보고, 필요한 책은 글 안에서 바로 구매할 수 있어요.</p></section>'
     + ''.join(f'<div class="card bk-pin"><ul class="nw-list">{news_line(m)}</ul></div>' for m in BOOKNEWS if m.get('pin'))  # 교재 추천 글 맨 위 고정 (2026-12-12 원장님, meta.json "pin": true)
     + '<div class="ask-box ask-band"><b>원하는 신간 교재가 있나요?</b><p>새로 나온 교재의 분석노트·단어 시험지·변형문제가 필요하면 <b>신간교재 요청</b>에 남겨 주세요. 원장님이 답글로 알려 드리고, 가능한 자료는 요청 목록에 추가해요.</p><a class="btn btn-navy" href="/#talk">신간교재 요청 남기기</a></div>'  # 2026-11-23 원장님
     + (f'<div class="card">{book_tabs(_bn)}{book_groups(_bn, one=True)}</div>' if BOOKNEWS else '<div class="card"><p class="muted">곧 첫 소식이 올라와요.</p></div>'),
     [('/', '홈'), ('/books/news/', '신간 소개')], '/books/news/')
# ---------- 판매교재 /sale/ (2026-12-02 원장님) ----------
# 회차별 분석노트 PDF 단건 판매. 구매 버튼은 네이버 프리미엄콘텐츠(새 창)로만. 구매 전 안내(신중한 구매·환불 불가·개인 학습용)는 꼭 보이게
SALE_CSS = '''
.sl-head{display:flex;flex-wrap:wrap;align-items:center;gap:14px 22px;padding:22px 20px;margin:6px 0 16px;border:1px solid var(--line,#e5e7eb);border-radius:16px;background:#fff}
.sl-head div{flex:1 1 300px;min-width:0}
.sl-head h1{margin:0 0 6px;font-size:1.55rem;color:var(--navy-d);line-height:1.35}
.sl-head p{margin:0;color:var(--muted);line-height:1.65}
.sl-warn{border:2px solid #d92d20;border-radius:12px;background:#fff6f5;padding:14px 18px;margin:0 0 16px}
.sl-warn b.h{display:block;color:#b42318;font-size:1.02rem;margin-bottom:6px}
.sl-warn ul{margin:0;padding-left:18px;line-height:1.75;color:#3b1d1a}
.sl-card{display:grid;grid-template-columns:240px 1fr;gap:18px 22px;padding:18px;border:1px solid var(--line,#e5e7eb);border-radius:14px;background:#fff;margin:0 0 16px;scroll-margin-top:70px}
.sl-card .th img{width:100%;height:auto;border-radius:10px;display:block;border:1px solid #e5e7eb}
.sl-card .pr{display:flex;align-items:center;justify-content:center;gap:10px;margin:12px 0 0;padding:12px 10px;border:2px solid #d92d20;border-radius:12px;background:#fff6f5}
.sl-card .pr span{display:inline-block;padding:3px 10px;border-radius:999px;background:#d92d20;color:#fff;font-weight:800;font-size:.9rem}
.sl-card .pr b{font-size:1.7rem;font-weight:900;color:#b42318;letter-spacing:-.02em}
.sl-card .tag{display:inline-block;font-size:.82rem;font-weight:700;color:#0074b5;background:#e9f5fc;border-radius:999px;padding:3px 10px}
.sl-card h2{margin:8px 0 4px;font-size:1.25rem;color:var(--navy-d);line-height:1.4}
.sl-card .spec{margin:0 0 10px;font-weight:700;color:#334155}
.sl-card ul{margin:0 0 10px;padding-left:18px;line-height:1.7;font-size:.95rem}
.sl-card .its{margin:0 0 12px;font-size:.86rem;color:var(--muted);line-height:1.65}
.sl-bt{display:flex;flex-wrap:wrap;gap:8px}
.sl-bt a{display:inline-flex;align-items:center;justify-content:center;min-height:46px;padding:10px 18px;border-radius:10px;font-weight:800;text-decoration:none}
.sl-bt a.buy{background:#03c75a;color:#fff}
.sl-bt a.pv{background:#fff;color:#0074b5;border:1px solid #0074b5}
.sl-card details{grid-column:1/-1;border-top:1px dashed #d0d7e2;padding-top:10px}
.sl-card summary{cursor:pointer;font-weight:700;color:#0074b5}
.sl-card details img{display:block;width:100%;max-width:640px;height:auto;margin:10px auto 0;border:1px solid #e5e7eb;border-radius:8px}
.sl-fast{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin:0 0 16px}
.sl-fast>div{padding:14px 16px;border-radius:12px;border:1px solid #d6e6f2;background:#f5fafd}
.sl-fast>div.on{border:2px solid #0074b5;background:#e9f5fc}
.sl-fast>div>b{display:block;margin-bottom:4px;color:#182c44;font-size:1rem}
.sl-fast p{margin:0;font-size:.9rem;line-height:1.65;color:#475569}
.sl-fast .on>b{color:#0074b5}
.sl-fast-h{grid-column:1/-1;margin:0;font-weight:800;color:#182c44}
@media(max-width:640px){.sl-fast{grid-template-columns:1fr}}
.sl-note{font-size:.86rem;color:var(--muted);line-height:1.7;margin:0 0 8px}
@media(max-width:640px){.sl-card{grid-template-columns:1fr;padding:14px}.sl-card .th{max-width:300px}.sl-bt a{flex:1 1 100%}.sl-head{padding:18px 16px}.sl-head h1{font-size:1.35rem}}
'''
SALE_FAST = ('<div class="sl-fast"><p class="sl-fast-h">무료 자료와 판매교재, 이렇게 달라요</p>'
             '<div><b>무료 분석노트</b><p>자료실에서 번호를 골라 요청하면 <b>카톡으로 하루 1개씩</b> 받아요. 아직 없는 번호는 만들어질 때까지 기다려야 해요. <a href="/notes/">무료로 요청하기</a></p></div>'
             '<div class="on"><b>판매교재 — 기다리지 않고 바로</b><p>한 회차 <b>18~45번 전 문항</b>을 결제 후 <b>한 파일로 바로</b> 받아요. 시험 직전 빠르게 복습하거나, 수업 준비가 급할 때 좋아요.</p></div></div>')
SALE_WARN = ('<div class="sl-warn" role="note"><b class="h">구매 전 꼭 확인해 주세요</b><ul>'
             '<li>모든 판매교재는 <b>PDF 파일(디지털 콘텐츠)</b>이에요. 구성과 미리보기를 확인하신 뒤 <b>신중하게 구매</b>해 주세요.</li>'
             '<li>디지털 콘텐츠 특성상 <b>결제 후에는 환불이 불가</b>해요.</li>'
             '<li>분석노트·학생용은 <b>구매자 개인 학습용</b>, 교사용은 <b>구매한 선생님 본인 수업용</b>(담당 학생용 인쇄 가능)이에요. 파일 공유·재판매·온라인 게시 등 재배포는 금지돼요.</li>'  # 교사용 이용 범위 (2026-12-02 원장님)
             '<li>열람·다운로드는 <b>구매 화면에 표시된 이용 기간</b> 동안만 돼요. 기간 안에 PDF를 꼭 내려받아 주세요.</li>'
             '<li>결제와 다운로드는 <b>네이버 프리미엄콘텐츠</b>에서 진행돼요. 자료실에서는 판매 PDF를 내려받을 수 없어요.</li></ul></div>')
def sale_card(x):
    pvs = x.get('previews') or ([{'cap': x.get('preview_cap', '미리보기'), 'img': x['preview']}] if x.get('preview') else [])
    pv = ''.join(f'<details><summary>{e(v["cap"])} 펼쳐 보기</summary><img src="{e(v["img"])}" alt="{e(x["title"])} {e(v["cap"])}" loading="lazy" width="989" height="1400"></details>' for v in pvs)
    return (f'<article class="sl-card" id="{e(x["id"])}"><div class="th"><img src="{e(x["thumb"])}" alt="{e(x["title"])} PDF 표지" loading="lazy" width="720" height="720">'
            + (f'<p class="pr"><span>{e(x.get("price_label", "판매가"))}</span><b>{x["price"]:,}원</b></p>' if x.get('price') else '') + '</div>'
            f'<div><span class="tag">{e(x["tag"])}</span><h2>{e(x["title"])}</h2><p class="spec">{e(x["spec"])}</p>'
            + ('<ul>' + ''.join(f'<li>{e(t)}</li>' for t in x.get('points', [])) + '</ul>' if x.get('points') else '')
            + (f'<p class="its"><b>{"챕터별 문항 수" if x.get("kind") == "grammar" else "수록 문항"}</b> {e(x["items"])}</p>' if x.get('items') else '')
            + '<div class="sl-bt">' + ''.join(f'<a class="buy" href="{e(u)}" target="_blank" rel="noopener" data-sale="{e(x["id"])}">{e(t)} (네이버 프리미엄콘텐츠)</a>' for t, u in sale_buys(x))
            + (f'<a class="pv" href="{e(x["eng_url"])}">이 회차 무료 자료 보기</a>' if x.get('eng_url') else '')
            + f'</div></div>{pv}</article>')
_sale_names = ', '.join(x['title'] for x in SALE)
page('/sale/', '판매교재 – 모의고사 영어 분석노트 · 수능문법 실전문제 PDF | 리카수니 자료실',
     ('리카수니 원장이 만든 모의고사 영어 분석노트(회차별)와 수능문법 실전문제(모의고사 기출 어법, 학생용·교사용)를 PDF로 판매해요. 결제는 네이버 프리미엄콘텐츠.'
      if SALE else '리카수니 원장이 만든 모의고사 영어 분석노트를 회차별 PDF로 판매해요. 끊어읽기·해석·단어 뜻·구문·정답 근거.'),
     f'<style>{SALE_CSS}</style>'
     '<section class="sl-head">'  # 로고는 뺌 (2026-12-02 원장님)
     '<div><h1>리카수니 판매교재</h1><p>모의고사 영어 분석노트를 <b>회차별 PDF</b>로, 모의고사 기출 어법을 문법별로 묶은 <b>수능문법 실전문제</b>를 학년별 PDF(학생용·교사용)로 판매해요.</p></div></section>'
     + SALE_WARN
     + '<div id="sl-tabs"><style>' + SALE_TAB_CSS + '.sl-tabs-wrap .stb{background:transparent;padding:0;margin:0 0 14px}</style><div class="sl-tabs-wrap">' + sale_tabs() + '</div>'
     + ''.join(f'<div data-sp="{k}"{"" if k == "note" else " hidden"}>' + (SALE_FAST if k == 'note' else '') + (''.join(sale_card(x) for x in sale_of(k)) or '<div class="card"><p class="muted">곧 올라와요.</p></div>') + '</div>' for k, _, _ in SALE_KINDS)
     + sale_tab_js('#sl-tabs') + '<script>(function(){var h=location.hash.slice(1);if(h.indexOf("grammar-")==0&&!document.getElementById(h)){var m=h.match(/^(grammar-g\\d)/);if(m)h=m[1]}var t=h&&document.getElementById(h);if(t)setTimeout(function(){t.scrollIntoView()},50)})()</script></div>'
     + '<script>document.querySelectorAll("[data-sale]").forEach(function(a){a.addEventListener("click",function(){try{gtag("event","sale_click",{item:a.dataset.sale})}catch(e){}})})</script>',
     [('/', '홈'), ('/sale/', '판매교재')], '/sale/',
     extra_ld=[{"@context": "https://schema.org", "@type": "ItemList", "name": "리카수니 판매교재 — 모의고사 영어 분석노트 · 수능문법 실전문제 PDF",
                "keywords": ', '.join([_sale_names, '모의고사 영어 분석노트', '분석노트 PDF', '수능문법', '어법 기출', '문법교재 PDF', '끊어읽기', '모의고사 해석', '리카수니', '코코스학원']),
                "itemListElement": [{"@type": "ListItem", "position": i + 1, "item": {"@type": "Product", "name": f'{x["title"]} PDF', "url": f'{SITE}/sale/#{x["id"]}',
                                     "image": SITE + x['thumb'], "description": f'{x["title"]} PDF ({x["spec"]})', "brand": {"@type": "Brand", "name": "리카수니"}}
                                     | ({"offers": [{"@type": "Offer", "name": t, "price": x['price'], "priceCurrency": "KRW", "availability": "https://schema.org/InStock", "url": u} for t, u in sale_buys(x)]} if x.get('price') else {})} for i, x in enumerate(SALE)]}],
     og_image=(SITE + SALE[0]['thumb']) if SALE else None)
# 옛 쿠팡 모음 페이지 (/books/kit/ 수험생 준비물, /shop/ 쇼핑) → 신간 소개로 넘김 (2026-11-14 원장님: 쿠팡은 신간 소개 글 안에만)
for _old in ('books/kit', 'shop'):
    os.makedirs(os.path.join(ROOT, _old), exist_ok=True)
    open(os.path.join(ROOT, _old, 'index.html'), 'w', encoding='utf-8').write(
        '<!doctype html><meta charset="utf-8"><meta name="robots" content="noindex"><link rel="canonical" href="' + SITE + '/books/news/">'
        '<meta http-equiv="refresh" content="0;url=/books/news/"><title>신간 소개 | 리카수니 자료실</title><a href="/books/news/">신간 소개로 가기</a>')

page('/news/', '학원 소식 – 이매동 코코스학원 시험 대비 · 수업 안내 | 리카수니 자료실',
     '이매동 코코스학원 소식. 중등·고등 시험 대비 핵심 정리와 대비반·수업 안내를 모았어요.',
     f'<style>{NEWS_CSS}</style><section class="hero"><h1>학원 소식</h1><p>이매동 코코스학원의 시험 대비 정리와 수업 안내를 모아 두는 곳이에요.</p></section>'
     + (f'<div class="card"><ul class="nw-list">{"".join(news_line(m) for m in NEWS)}</ul></div>' if NEWS else '<div class="card"><p class="muted">곧 첫 소식이 올라와요.</p></div>'),
     [('/', '홈'), ('/naesin/', '코코스학원'), ('/news/', '학원 소식')], '/news/')


# ---------- 수능·입시 소식 칸 (2026-12-11 원장님: 글은 리카수니 블로그 '입시소식' 라벨, 첫 화면엔 최근 글 목록만) ----------
IPSI_LABEL = '입시소식'
IPSI_FEED = 'https://www.likasuni.com/feeds/posts/default/-/' + urllib.parse.quote(IPSI_LABEL) + '?alt=json&max-results=10'
def ipsi_items():
    cache = os.path.join(ROOT, '_tools', 'ipsi_news.json')
    items = None
    try:
        import urllib.request
        d = json.load(urllib.request.urlopen(urllib.request.Request(IPSI_FEED, headers={'User-Agent': 'Mozilla/5.0'}), timeout=15))
        items = [{'title': x['title']['$t'], 'date': x['published']['$t'][:10],
                  'url': next(l['href'] for l in x['link'] if l['rel'] == 'alternate')} for x in d['feed'].get('entry', [])]
        json.dump(items, open(cache, 'w'), ensure_ascii=False, indent=1)
    except Exception as ex:  # 블로그를 못 읽으면 지난번 목록으로
        print('수능·입시 소식: 블로그 읽기 실패, 저장된 목록 사용 -', ex)
        items = json.load(open(cache)) if os.path.exists(cache) else []
    extra = os.path.join(ROOT, '_tools', 'ipsi_extra.json')  # 학원 홈페이지 등 블로그 밖 글 (손으로 추가)
    if os.path.exists(extra): items = items + json.load(open(extra))
    seen, out = set(), []
    for it in sorted(items, key=lambda x: x['date'], reverse=True):
        if it['url'] not in seen: seen.add(it['url']); out.append(it)
    return out[:6]
IPSI_CACHE = ipsi_items()
def home_ipsi():
    its = IPSI_CACHE[:5]
    if not its: return ''
    li = ''.join(f'<li><a href="{e(it["url"])}"><span class="ip-d">{int(it["date"][5:7])}/{int(it["date"][8:10])}</span><b>{e(it["title"])}</b></a></li>' for it in its)
    more = 'https://www.likasuni.com/search/label/' + urllib.parse.quote(IPSI_LABEL)
    return ('<style>.ip-list{list-style:none;margin:0;padding:0}.ip-list li{border-bottom:1px solid var(--line)}.ip-list li:last-child{border-bottom:0}'
            '.ip-list a{display:flex;gap:12px;align-items:baseline;padding:10px 2px;color:inherit;text-decoration:none}.ip-list a:hover b{text-decoration:underline}'
            '.ip-d{flex:0 0 auto;font-size:.8rem;font-weight:700;color:#0074b5;min-width:34px}.ip-list b{font-weight:600;line-height:1.45}'
            '.ip-more{margin:8px 0 0;text-align:right;font-size:.88rem}</style>'
            '<section class="card bx" id="ipsi"><h2 class="bx-h">수능·입시 소식<small>평가원·교육청·대교협 발표 기준</small></h2><div class="bx-b">'
            f'<ul class="ip-list">{li}</ul><p class="ip-more"><a href="{more}">수능·입시 소식 전체 보기 →</a></p></div></section>\n')
# ---------- 원장님 노트 (_tools/memos/<slug>.json → /memo/<slug>/) ----------
# 원장님이 채팅으로 준 분석노트 메모를 Claude 가 JSON 으로 정리. date 가 미래면 그날 공개 (해설과 같게)
# 원장님이 쓴 설명은 그대로, Claude 가 덧붙인 예문·확인 문제는 'Claude 추가' 표시
MEMO_CSS = _re.sub(r'\s+', ' ', """
.mm{max-width:780px;margin:0 auto}
.mm-tags{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:8px}
.mm-tag{font-size:.78rem;font-weight:800;padding:3px 10px;border-radius:999px;background:#eef1fa;color:var(--navy)}
.mm-tag.bk{background:var(--navy);color:#fff}
.mm h1{font-size:1.5rem;line-height:1.35;margin:4px 0}
.mm .sub{color:var(--muted);margin:0 0 16px}
.mm h2{font-size:1.1rem;margin:22px 0 10px;padding-left:10px;border-left:4px solid var(--navy)}
.mm-one{border-left:5px solid var(--gold);background:#fff8e6;border-radius:0 12px 12px 0;padding:14px 18px;margin:0 0 6px}
.mm-one small{display:block;color:#92400e;font-weight:800;margin-bottom:2px}
.mm-one b{color:var(--navy)} .mm-one span{color:var(--muted)}
.mm-sent{background:#f8fafc;border:1px solid var(--line);border-radius:12px;padding:14px 16px}
.mm-sent .en{font-family:Georgia,'Times New Roman',serif;font-size:1.08rem;line-height:1.7;margin:0 0 8px}
.mm-sent .en i{color:#94a3b8;font-style:normal;padding:0 2px}
.mm-sent .ko{margin:0;color:#334155}
.mm-flow{display:inline-block;margin-top:10px;font-size:.88rem;font-weight:700;color:#166534;background:#ecfdf3;border-radius:8px;padding:4px 10px}
.mm-pt{border:1px solid var(--line);border-radius:12px;padding:12px 16px;margin:0 0 10px;background:#fff}
.mm-pt h3{margin:0 0 6px;font-size:.98rem} .mm-pt p{margin:4px 0} .mm-pt .en{font-family:Georgia,serif}
.mm u{text-decoration-color:var(--gold);text-decoration-thickness:3px} .mm .rs{color:#2563eb}
.mm-grid{display:grid;grid-template-columns:1fr 1fr;gap:10px}
@media(max-width:640px){.mm-grid{grid-template-columns:1fr}.mm h1{font-size:1.28rem}}
.mm-k{background:#fff;border:1px solid var(--line);border-radius:12px;padding:12px 14px}
.mm-k h3{margin:0 0 4px;font-size:.82rem;color:var(--muted)} .mm-k p{margin:0}
.mm-k.warn{border-color:#fecaca;background:#fff5f5} .mm-k.warn h3{color:#dc2626}
.mm-add{font-size:.72rem;font-weight:700;color:#6366f1;background:#eef2ff;border-radius:6px;padding:2px 7px;margin-left:6px;vertical-align:middle}
.mm-ex{background:#f3f6ff;border-radius:12px;padding:12px 16px;margin:0 0 8px} .mm-ex p{margin:4px 0} .mm-ex .en{font-family:Georgia,serif;font-size:1.04rem}
.mm-q{border:1px dashed #c7d2fe;border-radius:12px;padding:10px 16px;margin:0 0 8px} .mm-q p{margin:4px 0} .mm-q summary{cursor:pointer;color:var(--navy);font-weight:700}
.mm-cta{display:flex;flex-wrap:wrap;gap:8px;margin-top:20px}
.mm-foot{margin-top:14px;color:var(--muted);font-size:.86rem}
.mm-list{list-style:none;margin:0;padding:0} .mm-list li+li{border-top:1px dashed var(--line)}
.mm-list a{display:block;padding:10px 0;color:inherit;text-decoration:none} .mm-list a:hover b{text-decoration:underline}
.mm-hero{display:block;width:100%;height:auto;border-radius:12px;margin:0 0 14px;border:1px solid var(--line)}
.mm-row{display:flex;gap:12px;overflow-x:auto;scroll-snap-type:x mandatory;padding:4px 2px 10px;margin:0 -2px;-webkit-overflow-scrolling:touch}
.mm-row a{flex:0 0 240px;scroll-snap-align:start;display:block;border:1px solid var(--line);border-radius:12px;overflow:hidden;background:#fff;color:inherit;text-decoration:none}
.mm-row a:hover{border-color:#c9d6f5;box-shadow:0 2px 8px rgba(30,58,138,.08)} .mm-row a:hover b{text-decoration:underline}
.mm-row .th{display:block;width:100%;height:auto;aspect-ratio:3/2;object-fit:cover;background:#eef1fa}
.mm-row .th.ph{display:flex;align-items:center;justify-content:center;padding:12px;text-align:center;font-weight:800;color:var(--navy);font-size:1.05rem}
.mm-row .tx{display:block;padding:8px 12px 10px} .mm-row small{display:block;color:var(--muted);font-size:.76rem;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.mm-row b{display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;color:var(--navy-d);font-size:.92rem;line-height:1.4;margin-top:2px}
@media(max-width:640px){.mm-row a{flex-basis:72%}}
.mm-two{overflow:visible;flex-wrap:wrap} .mm-two a{flex:0 1 calc(25% - 9px);min-width:0} .mm-two .mm-ad{flex:1 1 260px;min-width:0;min-height:250px} .mm-two .mm-ad .ad-slot{margin:0}
@media(max-width:640px){.mm-two a{flex:0 1 calc(50% - 6px)} .mm-two .mm-ad{flex-basis:100%;border-top:1px dashed var(--line);padding-top:10px}}
.mm-list small{color:var(--muted);font-size:.8rem} .mm-list b{display:block;color:var(--navy-d);margin:2px 0} .mm-list span{color:var(--muted);font-size:.9rem}
""").strip()
MEMOS = []
_md = os.path.join(ROOT, '_tools', 'memos')
for f in sorted(os.listdir(_md)) if os.path.isdir(_md) else []:
    if f.endswith('.json'):
        m = json.load(open(os.path.join(_md, f), encoding='utf-8'))
        if m['date'] <= TODAY: MEMOS.append(m)
MEMOS.sort(key=lambda m: (m['date'], m['slug']), reverse=True)
def memo_line(m):  # 목록·첫 화면 한 줄
    o = m['one']
    return (f'<li><a href="/memo/{m["slug"]}/"><small>{m["date"][5:].replace("-", ".")} · {e(m["book"])} {e(m["where"])}</small>'
            f'<b>{e(m["h1"])}</b><span>{e(o["key"])}: {e(o["text"])}</span></a></li>')
for m in MEMOS:
    url = f'/memo/{m["slug"]}/'
    LASTMOD[url] = m.get('updated', m['date'])
    PUB[url] = m['date']
    o, st = m['one'], m.get('sentence')
    add = '<span class="mm-add">Claude 추가</span>'
    h = [f'<style>{MEMO_CSS}</style><article class="mm card">',
         '<div class="mm-tags">' + f'<span class="mm-tag bk">{e(m["book"])}</span><span class="mm-tag">{e(m["where"])}</span>' + ''.join(f'<span class="mm-tag">{e(t)}</span>' for t in m.get('tags', [])) + '</div>',
         f'<h1>{e(m["h1"])}</h1><p class="sub">{e(m.get("sub", ""))}</p>',
         (f'<img class="mm-hero" src="images/og.jpg" alt="{e(m["h1"])}" width="1200" height="800" loading="eager">'
          if not m.get('html') and os.path.exists(os.path.join(_md, 'img', m['slug'], 'og.jpg')) else ''),  # 대표 그림 (HTML 노트는 본문 첫 그림이 대신)
         f'<div class="mm-one"><small>분석노트 한 줄</small><b>{e(o["key"])}</b>: {e(o["text"])}' + (f' <span>— {e(o["note"])}</span>' if o.get('note') else '') + '</div>']
    if m.get('html'):  # 원장님이 준 HTML 본문 그대로 (_tools/memos/<파일>.html, <!--AD--> 자리에 광고)
        h.append(open(os.path.join(_md, m['html']), encoding='utf-8').read().replace('<!--AD-->', ad()))
    if st:
        h.append('<h2>문장 끊어 읽기</h2><div class="mm-sent"><p class="en">' + e(st['en']).replace(' / ', ' <i>/</i> ') + f'</p><p class="ko">{e(st["ko"])}</p>'
                 + (f'<span class="mm-flow">✔ {e(st["flow"])}</span>' if st.get('flow') else '') + '</div>')
    if m.get('points'):
        h.append('<h2>구문 포인트</h2>' + ''.join(f'<div class="mm-pt"><h3>{"①②③④⑤⑥"[i]} {e(pt["title"])}</h3>' + (f'<p class="en">{pt["en"]}</p>' if pt.get('en') else '') + f'<p>{e(pt["body"])}</p></div>' for i, pt in enumerate(m['points'])))
    if m.get('vocab'):
        h.append(f'<h2>어휘 포인트: {e(m["vocab"]["title"])}</h2><div class="mm-grid">' + ''.join(
            f'<div class="mm-k{" warn" if len(c) > 2 and c[2] == "warn" else ""}"><h3>{e(c[0])}</h3><p>{e(c[1])}</p></div>' for c in m['vocab']['cards']) + '</div>')
    if m.get('examples'):
        h.append(f'<h2>예문으로 한 번 더{add}</h2>' + ''.join(f'<div class="mm-ex"><p class="en">{x["en"]}</p><p>{e(x["ko"])}</p></div>' for x in m['examples']))
    if m.get('quiz'):
        h.append(f'<h2>확인 문제{add}</h2>' + ''.join(f'<div class="mm-q"><p>{i + 1}. {q["q"]}</p><details><summary>정답 보기</summary><p>{q["a"]}</p></details></div>' for i, q in enumerate(m['quiz'])))
    if m.get('faq'):
        h.append('<h2>자주 묻는 질문</h2><div class="faq">' + ''.join(f'<details><summary>{e(q["q"])}</summary><p>{e(q["a"])}</p></details>' for q in m['faq']) + '</div>')
    cta = [x for x in (m.get('cta'), m.get('more')) if x]
    if cta:
        h.append('<div class="mm-cta">' + ''.join(f'<a class="btn {"btn-navy" if i == 0 else "btn-line"}" href="{e(x["href"])}">{e(x["label"])}</a>' for i, x in enumerate(cta)) + '</div>')
    h.append(f'<p class="mm-foot">리카수니 원장 · {m["date"].replace("-", ".")} · <a href="/memo/">원장님 노트 전체 보기</a></p></article>')
    others = [x for x in MEMOS if x is not m][:5]
    if others:
        h.append(f'<div class="card mm" style="margin-top:16px"><h2 style="font-size:1rem;margin:0 0 4px">원장님 노트 더보기</h2><ul class="mm-list">{"".join(memo_line(x) for x in others)}</ul></div>')
    ld = [{"@context": "https://schema.org", "@type": "Article", "headline": m['h1'], "description": m['desc'], "datePublished": m['date'],
           "dateModified": LASTMOD[url], "inLanguage": "ko", "author": {"@type": "Person", "name": "리카수니"},
           "publisher": {"@type": "Organization", "name": "리카수니 자료실"}, "keywords": ', '.join(m.get('keywords', [])), "mainEntityOfPage": SITE + url}]
    if m.get('faq'):
        ld.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q['q'], "acceptedAnswer": {"@type": "Answer", "text": q['a']}} for q in m['faq']]})
    page(url, f'{m["title"]} | 리카수니 자료실', m['desc'], ''.join(h),
         [('/', '홈'), ('/memo/', '원장님 노트'), (url, f'{m["book"]} {m["where"]}')], '/', extra_ld=ld, og_type='article',
         og_image=(SITE + url + 'images/og.jpg') if os.path.exists(os.path.join(_md, 'img', m['slug'], 'og.jpg')) else None)
    _mi = os.path.join(_md, 'img', m['slug'])  # 노트 그림: _tools/memos/img/<slug>/ → /memo/<slug>/images/ (og.jpg 는 대표 이미지)
    if os.path.isdir(_mi): shutil.copytree(_mi, os.path.join(ROOT, url.strip('/'), 'images'), dirs_exist_ok=True)
page('/memo/', '원장님 노트 – 수능특강·모의고사 영어 구문·어휘 분석 메모 | 리카수니 자료실',
     '리카수니 원장이 분석노트를 만들며 정리한 영어 구문·어휘 포인트. 수능특강 라이트·모의고사 문장별 핵심 설명을 짧게 모았어요.',
     f'<style>{MEMO_CSS}</style><section class="hero"><h1>원장님 노트</h1><p>분석노트를 만들면서 짚은 구문·어휘 포인트를 짧게 모아 두는 곳이에요.</p></section>'
     + (f'<div class="card mm"><ul class="mm-list">{"".join(memo_line(m) for m in MEMOS)}</ul></div>' if MEMOS else '<div class="card"><p class="muted">곧 첫 노트가 올라와요.</p></div>'),
     [('/', '홈'), ('/memo/', '원장님 노트')], '/')
def memo_card(m):  # 첫 화면 썸네일 카드 (한 줄 가로 나열, 넘치면 옆으로 밀기)
    th = os.path.exists(os.path.join(_md, 'img', m['slug'], 'thumb.webp'))
    img = (f'<img class="th" src="/memo/{m["slug"]}/images/thumb.webp" alt="{e(m["h1"])}" width="480" height="320" loading="lazy">' if th
           else f'<span class="th ph">{e(m["one"]["key"])}</span>')
    return (f'<a href="/memo/{m["slug"]}/">{img}<span class="tx"><small>{m["date"][5:].replace("-", ".")} · {e(m["book"])} {e(m["where"])}</small>'
            f'<b>{e(m["h1"])}</b></span></a>')
def memo_mini(m):  # 첫 화면: 그림 없이 제목 한 줄 (2026-11-15 원장님: 자료 요청 흐름 아래로 작게)
    return (f'<li><a href="/memo/{m["slug"]}/" style="padding:7px 0"><small>{m["date"][5:].replace("-", ".")} · {e(m["book"])} {e(m["where"])}</small> '
            f'<b style="font-size:.95rem">{e(m["h1"])}</b></a></li>')
# 첫 화면 '원장님 노트' 자리 → '문법 워크북' (2026-11-29 원장님). 원장님 노트는 /memo/ 에 그대로 있어요
def _wb_home():  # 첫 화면 '워크북 PDF 받기' (2026-12-01 원장님: 2단 → 워크북 메뉴처럼 [문법 워크북][어휘 워크북][학원문법자료] 버튼 3개, 누른 칸만 보임), 칸마다 검색 → 신간교재 요청 게시판 바로 위
    ws = []
    for f in _glob.glob(os.path.join(ROOT, '_tools', 'workbooks', '*.json')):
        w = json.load(open(f, encoding='utf-8'))
        if w['date'] <= TODAY: ws.append(w)
    if not ws: return ''
    ws.sort(key=lambda w: (w['date'], w.get('no', 0)), reverse=True)
    def col(title, lst, act, ph, more, intro=''):
        li = ''.join(f'<li><a href="/workbook/{w["slug"]}/" style="padding:7px 0"><small>{w["date"][5:].replace("-", ".")}</small> '
                     f'<b style="font-size:.95rem">{e(w["name"])}</b></a></li>' for w in lst[:3])
        return (f'<div class="wbh-c"><h3>{title} <small>{len(lst)}종</small></h3>'
                + (f'<p class="wbh-i">{intro}</p>' if intro else '') +
                f'<form action="{act}" method="get" class="wbh-f"><input name="q" type="search" placeholder="{ph}" aria-label="{e(more)} 검색"><button class="btn btn-navy btn-sm" type="submit">검색</button></form>'
                f'<ul class="mm-list">{li}</ul><p style="margin:6px 0 0"><a href="{act}">{more} 전체 보기 →</a></p></div>')
    g = [w for w in ws if w.get('cat') != 'vocab']; v = [w for w in ws if w.get('cat') == 'vocab']
    css = ('<style>.wbh-cols{display:grid;grid-template-columns:1fr 1fr;gap:6px 28px}.wbh-c{min-width:0}.wbh-c h3{margin:6px 0 2px;font-size:1rem;color:var(--navy-d)}'
           '.wbh-i{margin:2px 0 4px;font-size:.88rem;line-height:1.5;color:var(--muted)}.wbh-c h3 small{color:var(--muted);font-size:.78rem;font-weight:600}.wbh-f{display:flex;gap:6px;margin:6px 0 2px}.wbh-f input{flex:1;min-width:0;font-size:.95rem;padding:9px 12px;border:1.5px solid #c9d6f5;border-radius:10px}'
           '.wbh-c .mm-list a{display:flex;align-items:baseline;gap:10px}.wbh-c .mm-list small{flex:none;min-width:2.6em}.wbh-c .mm-list b{display:block;min-width:0;margin:0}'  # 날짜 옆에 제목 한 줄 (2026-12-01 원장님: 공간 절약)
           '@media(max-width:760px){.wbh-cols{grid-template-columns:1fr}.wbh-c+.wbh-c{margin-top:14px;padding-top:12px;border-top:1px dashed var(--line)}}'
           '.wb-ask-home{margin-top:18px;padding:16px 18px;border:2px dashed #c9d6f5;border-radius:14px}.wb-ask-home h2{margin:0 0 4px;font-size:1.05rem}'
           '.wb-ask-home .row{display:flex;gap:8px;flex-wrap:wrap}.wb-ask-home input{flex:1 1 220px;min-width:0;font-size:1rem;padding:11px 14px;border:1.5px solid #c9d6f5;border-radius:10px}'
           '.wa-cats{display:flex;gap:6px;margin:6px 0 10px}.wa-cats button{border:1.5px solid #c9d6f5;background:#fff;border-radius:999px;padding:6px 14px;font-weight:700;cursor:pointer;color:var(--navy-d)}.wa-cats button.on{background:var(--navy);border-color:var(--navy);color:#fff}</style>')
    # 학원문법자료 (2026-12-01 원장님: 첫 화면 칸도 워크북 메뉴처럼 [문법][어휘][학원문법자료] 버튼으로) — 목록은 _tools/academy/materials.json
    _af = os.path.join(ROOT, '_tools', 'academy', 'materials.json')
    ac = sorted([m for m in (json.load(open(_af, encoding='utf-8')) if os.path.exists(_af) else []) if m['date'] <= TODAY], key=lambda m: (m['date'], m['id']), reverse=True)
    ac_li = ''.join(f'<li><a href="/academy/#{e(m["id"])}" style="padding:7px 0"><small>{m["date"][5:].replace("-", ".")}</small> '
                    f'<b style="font-size:.95rem">{e(m["name"])}</b></a></li>' for m in ac[:3])
    ac_col = (f'<div class="wbh-c"><h3>학원문법자료 <small>{len(ac)}종</small></h3>'
              '<p class="wbh-i">리카수니 원장이 <b>학원 수업에서 실제로 쓰는 문법 시험지와 정답</b>이에요. 자료 1개에 시험지·정답 PDF가 함께 와요.</p>'
              + (f'<ul class="mm-list">{ac_li}</ul>' if ac_li else '<p class="muted">곧 첫 자료가 올라와요.</p>')
              + '<p style="margin:6px 0 0"><a href="/academy/">학원문법자료 전체 보기 →</a></p></div>')
    # 번역 (2026-12-08 원장님: 첫 화면 칸에도 네 번째 버튼) — 글은 _tools/translate/*.json
    _tf = _glob.glob(os.path.join(ROOT, '_tools', 'translate', '*.json'))
    tr = sorted([t for t in (json.load(open(f, encoding='utf-8')) for f in _tf) if t['date'] <= TODAY], key=lambda t: (t['date'], t['slug']), reverse=True)
    tr_li = ''.join(f'<li><a href="/translate/{e(t["slug"])}/" style="padding:7px 0"><small>{t["date"][5:].replace("-", ".")}</small> '
                    f'<b style="font-size:.95rem">{e(t["name"])}</b></a></li>' for t in tr[:3])
    tr_col = (f'<div class="wbh-c"><h3>번역 <small>{len(tr)}개</small></h3>'
              '<p class="wbh-i">직역하면 어색한 영어 문장을 <b>자연스러운 우리말로 옮기는 기법과 표현</b>이에요. 표현마다 <b>[복사] 버튼</b>이 있어 분석노트·수업 자료에 바로 붙여 쓸 수 있고, 연습문제·모범 번역이 든 <b>워크북 PDF</b>도 카톡으로 받아요.</p>'
              '<form action="/translate/" method="get" class="wbh-f"><input name="q" type="search" placeholder="번역 표현 검색 (예: allow, 물주구문)" aria-label="번역 검색"><button class="btn btn-navy btn-sm" type="submit">검색</button></form>'
              + (f'<ul class="mm-list">{tr_li}</ul>' if tr_li else '<p class="muted">곧 첫 글이 올라와요.</p>')
              + '<p style="margin:6px 0 0"><a href="/translate/">번역 전체 보기 →</a></p></div>')
    # 전치사 (2026-12-11 원장님: 첫 화면 칸에도 다섯 번째 버튼) — 글은 _tools/preposition/*.json
    _pf = _glob.glob(os.path.join(ROOT, '_tools', 'preposition', '*.json'))
    pr = sorted([t for t in (json.load(open(f, encoding='utf-8')) for f in _pf) if t['date'] <= TODAY], key=lambda t: (t['date'], t['slug']), reverse=True)
    pr_li = ''.join(f'<li><a href="/preposition/{e(t["slug"])}/" style="padding:7px 0"><small>{t["date"][5:].replace("-", ".")}</small> '
                    f'<b style="font-size:.95rem">{e(t["name"])}</b></a></li>' for t in pr[:3])
    pr_col = (f'<div class="wbh-c"><h3>전치사 <small>{len(pr)}개</small></h3>'
              '<p class="wbh-i">on·in·at처럼 헷갈리는 전치사를 <b>핵심 그림 하나에서 뜻이 넓어지는 과정</b>으로 정리했어요. 표현마다 <b>[복사] 버튼</b>이 있고, 연습문제·정답이 든 <b>워크북 PDF</b>도 카톡으로 받아요.</p>'
              '<form action="/preposition/" method="get" class="wbh-f"><input name="q" type="search" placeholder="전치사 검색 (예: on, depend on)" aria-label="전치사 검색"><button class="btn btn-navy btn-sm" type="submit">검색</button></form>'
              + (f'<ul class="mm-list">{pr_li}</ul>' if pr_li else '<p class="muted">곧 첫 글이 올라와요.</p>')
              + '<p style="margin:6px 0 0"><a href="/preposition/">전치사 전체 보기 →</a></p></div>')
    tabs = [('g', '문법 워크북'), ('v', '어휘 워크북'), ('a', '학원문법자료'), ('t', '번역'), ('p', '전치사')]
    tab_css = ('<style>.wbh-tabs{display:flex;gap:6px;margin:2px 0 12px;flex-wrap:wrap}'
               '.wbh-tabs button{font:inherit;padding:7px 14px;border-radius:6px;background:#fff;border:1px solid var(--line);font-size:.9rem;font-weight:700;color:var(--navy-d);cursor:pointer}'
               '.wbh-tabs button.on{background:var(--navy-d);border-color:var(--navy-d);color:#fff}'
               '.wbh-p{display:none}.wbh-p.on{display:block}.wbh-p .wbh-c h3{display:none}'
               '@media(max-width:480px){.wbh-tabs{gap:4px}.wbh-tabs button{flex:1;padding:7px 4px;font-size:.82rem}}</style>')
    tab_js = ('<script>(function(){var b=document.getElementById("workbooks");if(!b)return;var bs=b.querySelectorAll(".wbh-tabs button"),ps=b.querySelectorAll(".wbh-p");'
              'function go(t){bs.forEach(function(x){var on=x.dataset.t===t;x.classList.toggle("on",on);x.setAttribute("aria-selected",on)});ps.forEach(function(p){p.classList.toggle("on",p.dataset.t===t)})}'
              'bs.forEach(function(x){x.onclick=function(){go(x.dataset.t);try{gtag("event","wb_home_tab",{tab:x.dataset.t})}catch(e){}}})})();</script>')
    panels = {'g': col('문법 워크북', g, '/workbook/', '문법 검색 (예: used to, 관계대명사)', '문법 워크북',
                       'used to·would, make·let·have처럼 <b>헷갈리는 문법을 한 주제씩</b> 개념·연습문제로 정리했어요. 표마다 <b>[복사] 버튼</b>이 있어 분석노트·수업 자료에 바로 붙여 쓸 수 있어요. 원하는 주제는 요청하면 만들어 드려요.'),
              'v': col('어휘 워크북', v, '/vocab/', '단어 검색 (예: adapt, lie)', '어휘 워크북',
                       'adapt·adopt, rise·raise처럼 <b>헷갈리는 어휘를 짝으로</b> 뜻 비교·연습문제로 정리했어요. 표마다 <b>[복사] 버튼</b>이 있어 분석노트·수업 자료에 바로 붙여 쓸 수 있어요. 원하는 단어는 요청하면 만들어 드려요.'),
              'a': ac_col, 't': tr_col, 'p': pr_col}
    return (f'<section class="card mm-home bx" id="workbooks"><style>{MEMO_CSS}</style>{css}{tab_css}<h2 class="bx-h">워크북 PDF '
            '<small>하루 문법 1개 · 어휘 1개 · 학원문법자료 1개 · 번역 1개 · 전치사 1개, 카톡으로 받기 · 표 내용은 [복사] 버튼으로 바로 복사</small></h2>'
            '<div class="bx-b"><div class="wbh-tabs" role="tablist">'
            + ''.join(f'<button type="button" role="tab" data-t="{k}" aria-selected="{"true" if k == "g" else "false"}"{" class=on" if k == "g" else ""}>{n}</button>' for k, n in tabs)
            + '</div>' + ''.join(f'<div class="wbh-p{" on" if k == "g" else ""}" data-t="{k}" role="tabpanel">{panels[k]}</div>' for k, _ in tabs)
            # 원하는 워크북 요청 칸 (2026-11-30 원장님: 첫 화면에도)
            + '<p style="margin:14px 0 0;padding-top:12px;border-top:1px dashed var(--line)">원하는 주제가 없나요? <a href="/workbook/#wb-ask"><b>문법 워크북 요청</b></a> · <a href="/vocab/#wb-ask"><b>어휘 워크북 요청</b></a> — 만들어서 카톡으로 보내 드려요.</p></div>'
            + tab_js + '</section>')
memo_home = _wb_home()

var_files = sum(len(dict(VAR[k])) for k in var_sess)
tiles = f'''<div class="grid4">
<a class="tile" href="/moe/go1/"><b>고1</b><span>{cnt[1]}개 회차</span></a>
<a class="tile" href="/moe/go2/"><b>고2</b><span>{cnt[2]}개 회차</span></a>
<a class="tile" href="/moe/go3/"><b>고3</b><span>{cnt[3]}개 회차</span></a>
<a class="tile gold" href="/suneung/"><b>수능</b><span>{cnt["sn"]}개 학년도</span></a>
</div>'''
recent = '<div class="card"><h2>최근 회차</h2><div class="chips">' + ''.join(
    f'<a class="chip" href="{s_url(k)}">{e(s_name(k))}</a>' for k in latest) + '</div></div>'
en_sess = sorted([k for k in sessions if k[0] == 'moe' and '영어' in {r['subject'] for r in sessions[k]}], key=lambda k: (k[1], -s_year(k), -k[3]))
note_files = sum(len(NOTES[k]) for k in en_sess)
word_sess = [k for k in en_sess if k in WORDS]

RQ_CSS = ('<style>.rq-in{margin:12px 0 0}.rq-in .rqb{min-height:60px;padding:10px 12px}'  # 자료 요청 버튼 3개를 요청 게시판 안으로 (2026-11-30 원장님: 겹치는 상자 합치기)
          '@media(max-width:760px){.rq-in.rq-box-btns{grid-template-columns:repeat(3,minmax(0,1fr));gap:6px}.rq-in .rqb{min-height:56px;padding:8px 6px;text-align:center}.rq-in .rqb b{font-size:.86rem}.rq-in .rqb small{display:none}}</style>')
# 첫 화면 큰 띠 (2026-12-01 원장님: 블로그 첫 화면처럼 코코스 로고 색 띠를 화면 양 끝까지 + 오른쪽에 바로 가기 버튼 3개: 내 자료함 · 알림 받기 · 공지사항)
HB_CSS = ('<style>body{overflow-x:hidden;overflow-x:clip}'
          '.hband{position:relative;display:grid;grid-template-columns:minmax(0,1fr) 300px;gap:32px;align-items:center;margin:-20px 0 14px;padding:34px 0}'
          '.hband::before{content:"";position:absolute;top:0;bottom:0;left:50%;width:100vw;transform:translateX(-50%);background:linear-gradient(105deg,#14233a 0%,#182c44 48%,#22426c 100%)}'
          '.hband>*{position:relative}'
          '.hb-chips{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 14px}.hb-chips span{padding:6px 13px;border-radius:999px;background:#ffe103;color:#10243f;font-size:.86rem;font-weight:700}'
          '.hb-chips span+span{background:rgba(255,255,255,.18);color:#fff;font-weight:600}'
          '.hband h1{margin:0;color:#fff;font-size:2.7rem;font-weight:700;line-height:1.22;letter-spacing:-.03em}'
          '.hb-lead{margin:12px 0 0;color:#fff;font-size:1.12rem;font-weight:500;line-height:1.6}.hb-lead b{color:#ffe103}'
          '.hb-btns{display:flex;flex-direction:column;gap:10px}'
          '.hb-b{display:flex;flex-direction:column;justify-content:center;gap:1px;min-height:56px;padding:8px 18px;border-radius:10px;border:1px solid rgba(255,255,255,.7);background:rgba(255,255,255,.14);color:#fff;font:inherit;font-size:1rem;font-weight:700;text-align:left;text-decoration:none;cursor:pointer;transition:background .18s}'
          '.hb-b:hover{background:rgba(255,255,255,.26)}.hb-b small{font-size:.78rem;font-weight:500;opacity:.92}'
          '.hb-b.p{background:#ffe103;border-color:#ffe103;color:#10243f}.hb-b.p:hover{background:#fff06a}'
          '.hb-b.on{background:rgba(255,255,255,.3)}'
          '#push-news:not(.open),#push-news:not(.open)+.push-help{display:none}#push-news{margin-top:0}'  # 공지 칸·알림 켜는 법은 띠의 '공지사항' 버튼을 눌렀을 때만 (2026-12-01 원장님: 띠 버튼과 겹쳐서 평소엔 숨김)
          '.push-help summary{position:static;display:inline-block}.push-help:not([open]){border:0;background:none;padding:0;margin:0 0 14px}.push-help[open]{margin:0 0 14px}.push-help[open] summary{margin-bottom:8px}'
          '@media(max-width:760px){.hband{grid-template-columns:minmax(0,1fr);gap:16px;padding:22px 0}.hband h1{font-size:1.75rem}.hb-lead{font-size:.98rem}.hb-lead br{display:none}.hb-chips{margin-bottom:10px}.hb-chips span+span{display:none}'
          '.hb-btns{flex-direction:row;gap:6px}.hb-b{flex:1 1 0;min-width:0;min-height:50px;padding:6px 4px;align-items:center;text-align:center;font-size:.84rem}.hb-b small{display:none}}'
          '@media(prefers-reduced-motion:reduce){.hb-b{transition:none}}</style>')
body = f'''{HB_CSS}<section class="hband"><div class="hb-t"><p class="hb-chips"><span>리카수니 영어</span><span>이매동 코코스학원 원장이 직접 만든 자료</span></p>
<h1>리카수니 영어 자료실</h1>
<p class="hb-lead">고1·고2·고3 영어 모의고사를 회차별로 정리했어요.<br> 원장이 직접 만든 <b>분석노트·변형문제·단어</b>를 무료로 받아 가세요.</p></div>
<div class="hb-btns"><a class="hb-b p" href="/my/"><span>내 자료함</span><small>요청한 자료 · 받은 자료</small></a>
<button class="push-btn hb-b" type="button"><span><span class="pt">새 자료 알림 받기</span></span><small>새 해설·분석노트 소식</small></button>
<a class="hb-b" href="#push-news" data-pn-open role="button" aria-expanded="false"><span>공지사항</span><small data-pn-count>새 소식 · 알림 켜는 법</small></a></div></section>
{{NOTICES}}
<details class="push-help"><summary>알림 켜는 법</summary><ol>
<li><b>켜기</b>: 위 '새 자료 알림 받기'를 누르고 알림 <b>'허용'</b>을 눌러 주세요. 휴대폰·PC 크롬, 삼성 인터넷, 엣지에서 바로 돼요.</li>
<li><b>아이폰·아이패드</b>: 사파리 아래 공유 버튼 → <b>'홈 화면에 추가'</b> → 홈 화면의 '리카수니' 아이콘으로 열고 버튼을 눌러 주세요 (iOS 16.4 이상).</li>
<li><b>언제 오나요</b>: 새 분석노트·해설이 올라오면 알려 드려요. 하루 1~2번 정도만 보내요.</li>
<li><b>끄기</b>: '알림 켜짐' 버튼을 다시 누르면 꺼져요.</li>
<li><b>알림이 안 오면</b>: 휴대폰·브라우저 설정에서 data.likasuni.com 알림이 '허용'인지 확인해 주세요.</li>
</ol></details>
''' + home_ipsi() + '''<section class="card bx"><h2 class="bx-h">최근 영어 모의고사</h2><div class="bx-b"><div class="chips chip-grid">''' + ''.join(
    f'<a class="chip" href="{subj_url(k, "영어")}">{e(s_name(k))}</a>' for k in sorted(en_sess, key=lambda k: (-s_year(k), -k[3], k[1]))[:6]) + '''</div>
<p class="hm-links"><a href="/english/"><b>분석노트</b> ''' + f'{note_files}개' + '''</a><a href="/variants/"><b>변형문제</b> ''' + f'{len(var_sess)}회차' + '''</a><a href="/words/"><b>단어</b> ''' + f'{len(SEQ)}회차' + '''</a><a href="/books/"><b>부교재</b> {NBOOKS}권</a><a href="/exams/"><b>전과목 기출</b> 국어·수학·탐구</a></p></div></section>''' + f'''
<!--WBHOME-->
<section id="recent-cmt">{RQ_CSS}<div class="rc-head"><span class="rc-live"><i></i>실시간</span><b class="rc-title">자료 요청 · 신간교재 요청</b></div>
<div class="rc-body"><div class="rq-box-btns rq-in"><a class="rqb r1" href="/notes/"><b>모의고사 분석노트</b><small>18~45번 요청</small></a>
<a class="rqb r2" href="/notes/?book=%EC%88%98%EB%8A%A5%ED%8A%B9%EA%B0%95%20%EB%9D%BC%EC%9D%B4%ED%8A%B8"><b>부교재 분석노트</b><small>수능특강 라이트·올림포스 등</small></a>
<a class="rqb r3" href="/words/#seq-req"><b>모의고사 단어</b><small>순차 단어학습 · 하루 1개</small></a></div>
<p class="rc-tip"><b>하루 모의고사 1개 + 부교재 1개</b> 무료 (각각 1개씩, 자정에 다시 채워져요). <b>카카오로 로그인</b>해서 요청하면 카톡 <b>'나와의 채팅'</b>으로 보내 드려요 — 로그인할 때 <b>카톡 메시지 받기</b>에 동의해 주세요.<button type="button" class="rc-login" onclick="showLogin()">카카오로 로그인</button><br><a href="https://contents.premium.naver.com/likasuni/cocos/category" rel="noopener">부교재 강 단위 구매</a> · <a href="https://drive.google.com/open?id=105f20gSuhZvR44gCK6oW5mxn2-ZFG12J" target="_blank" rel="noopener">분석노트 샘플 보기</a></p>
<div class="rc-list"><p class="muted">불러오는 중...</p></div>
''' + home_sale() + ad(True).replace('class="ad-slot"', 'class="ad-slot rc-ad"') + '''
<div id="talk" class="tk-in tk-fold"><div class="tk-h"><b>신간교재 요청</b><span class="tk-sub2">찾는 자료가 없나요? 원장님께 물어보세요 · 신간 교재·목록에 없는 자료 문의</span><button type="button" class="tk-tog" aria-expanded="false">요청 글 쓰기</button></div>
<div class="tk-form"></div><div class="tk-list"><p class="muted">불러오는 중...</p></div></div></div></section>
<!--NSBAN-->''' + f'''
'''
body = body.replace('<!--WBHOME-->', memo_home, 1).replace('<!--NSBAN-->', f'''<a class="ns-banner" href="/naesin/"><b>🔒 학교별 영어 내신 분석 <small>코코스 학원생 전용</small></b><span>{" · ".join(x["short"] for x in NAESIN)}</span><em>학교 목록 보기 →</em></a>''')  # 내신 띠: 자료 요청 상자 바로 아래 (2026-11-15)

# 블로그(likasuni.com) 첫 화면 위젯 blog-home.js (2026-11-30 원장님: 블로그도 자료실과 같은 구성) — 최근 회차·워크북 목록을 넣어 날마다 새로 만듦
def _blog_home():
    ws = [json.load(open(f, encoding='utf-8')) for f in _glob.glob(os.path.join(ROOT, '_tools', 'workbooks', '*.json'))]
    ws = sorted([w for w in ws if w['date'] <= TODAY], key=lambda w: (w['date'], w.get('no', 0)), reverse=True)
    wl = lambda vocab: [[f'/workbook/{w["slug"]}/', w['name']] for w in ws if (w.get('cat') == 'vocab') == vocab][:3]
    d = {'moe': [[subj_url(k, '영어'), s_name(k)] for k in sorted(en_sess, key=lambda k: (-s_year(k), -k[3], k[1]))[:6]], 'g': wl(False), 'v': wl(True)}
    _af = os.path.join(ROOT, '_tools', 'academy', 'materials.json')  # 학원문법자료 (2026-12-01 원장님: 블로그 첫 화면 워크북 칸에도 세 번째 버튼)
    d['a'] = [[f'/academy/#{m["id"]}', m['name']] for m in sorted([m for m in (json.load(open(_af, encoding='utf-8')) if os.path.exists(_af) else []) if m['date'] <= TODAY], key=lambda m: (m['date'], m['id']), reverse=True)[:3]]
    d['t'] = [[f'/translate/{t["slug"]}/', t['name']] for t in sorted([t for t in (json.load(open(f, encoding='utf-8')) for f in _glob.glob(os.path.join(ROOT, '_tools', 'translate', '*.json'))) if t['date'] <= TODAY], key=lambda t: (t['date'], t['slug']), reverse=True)[:3]]  # 번역 (2026-12-08 원장님: 네 번째 버튼)
    d['p'] = [[f'/preposition/{t["slug"]}/', t['name']] for t in sorted([t for t in (json.load(open(f, encoding='utf-8')) for f in _glob.glob(os.path.join(ROOT, '_tools', 'preposition', '*.json'))) if t['date'] <= TODAY], key=lambda t: (t['date'], t['slug']), reverse=True)[:3]]  # 전치사 (2026-12-11 원장님: 다섯 번째 버튼)
    # 블로그 첫 화면 '신간 소개' 칸 자리 → 판매교재 홍보 칸 (2026-12-02 원장님)
    d['sale'] = [{k: x[k] for k in ('id', 'kind', 'title', 'tag', 'spec', 'price', 'price_label', 'thumb', 'buy', 'buys', 'points') if k in x} for kk, _, _ in SALE_KINDS for x in sale_of(kk)]
    d['saleKinds'] = [[k, n, sub] for k, n, sub in SALE_KINDS]  # 블로그 홈 칸도 같은 탭 (2026-12-02 원장님)
    # 자료실 중심 첫 화면 (2026-12-09 원장님): 새로 올라온 해설 6개 · 공지 3개
    # 2026-12-11 원장님: 블로그 첫 화면 '새로 올라온 해설' → '수능·입시 소식'(자료실 #ipsi 와 같은 목록, 6개). 블로그→자료실 유입이 1.7%라 해설 칸 효과가 작음
    d['ipsi'] = [[it['url'], f'{int(it["date"][5:7])}/{int(it["date"][8:10])}', '코코스학원 홈페이지' if 'cocosedu' in it['url'] else '리카수니 블로그', it['title']] for it in IPSI_CACHE][:6]
    _nf = os.path.join(ROOT, '_tools', 'notices.json')
    d['notice'] = [[f'{int(n["date"][5:7])}/{int(n["date"][8:10])}', n['title'], n.get('url', '/')] for n in sorted([n for n in (json.load(open(_nf, encoding='utf-8')) if os.path.exists(_nf) else []) if n['date'] <= TODAY], key=lambda n: n['date'], reverse=True)[:3]]
    t = open(os.path.join(ROOT, '_tools', 'blog', 'home.tpl.js'), encoding='utf-8').read()
    i, j = t.index('/*DATA*/'), t.index('/*END*/')
    open(os.path.join(ROOT, 'blog-home.js'), 'w', encoding='utf-8').write(t[:i] + json.dumps(d, ensure_ascii=False) + t[j + 7:])
_blog_home()

# ---------- 영어 모의고사 허브 ----------
# 2026-11-27 원장님: 숫자 표(분석노트·변형문제·단어 개수)는 오해가 생겨서 빼고, 회차만 누르기 쉽게 연도별 버튼으로.
# 문항 해설이 공개된 회차엔 작은 '해설' 표시 (해설 페이지로 가는 길)
EN_CSS = """<style>.en-y{display:flex;flex-wrap:wrap;align-items:center;gap:8px;padding:12px 0;border-bottom:1px solid var(--line)}
.en-y:last-child{border-bottom:0}.en-y>b{flex:0 0 64px;font-size:.95rem;color:#475069}
.en-y a{display:inline-flex;align-items:center;gap:6px;padding:9px 14px;border:1px solid var(--line);border-radius:10px;background:#fff;color:#1e2a44;font-weight:700;text-decoration:none;font-size:.95rem}
.en-y a:hover{border-color:#3355cc;color:#3355cc}.en-y a small{font-size:.72rem;font-weight:700;color:#fff;background:#3355cc;border-radius:6px;padding:2px 6px}
.en-h{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:10px;margin-bottom:4px}.en-h h2{margin:0}
.en-rq{display:flex;flex-wrap:wrap;gap:6px}.en-rq a{padding:8px 12px;border-radius:10px;font-size:.88rem;font-weight:700;text-decoration:none;white-space:nowrap}
.en-rq .r1{background:#f97316;color:#fff}.en-rq .r2{background:#fff;color:#c2410c;border:1px solid #fdba74}
@media(max-width:560px){.en-rq{width:100%}.en-rq a{flex:1;text-align:center}.en-y>b{flex-basis:100%}.en-y a{flex:0 0 calc(25% - 6px);justify-content:center;padding:10px 4px;gap:4px;font-size:.9rem}}</style>"""
def _en_rows(ks, label):
    by = collections.defaultdict(list)
    for k in ks: by[k[2] if k[0] == 'sn' else s_year(k)].append(k)
    out = ''
    for y in sorted(by, reverse=True):
        chips = ''.join(f'<a href="{subj_url(k, "영어")}">{e(label(k))}' + ('<small>해설</small>' if POSTS_BY.get(k) else '') + '</a>'
                        for k in sorted(by[y], key=lambda k: -k[3]))
        out += f'<div class="en-y"><b>{y}{"학년도" if ks[0][0] == "sn" else "년"}</b>{chips}</div>'
    return out
def en_head(title, req):  # 제목 옆 요청 버튼 (2026-11-27 원장님): 분석노트는 카톡 요청 칸, 변형문제·단어는 자료 문의 게시판
    return (f'<div class="en-h"><h2>{title}</h2><div class="en-rq"><a class="r1" href="{e(req)}">분석노트 요청</a>'
            '<a class="r2" href="/#talk">변형문제·단어 문의</a></div></div>')
def en_table(g):
    ks = [k for k in en_sess if k[1] == g]
    if not ks: return ''
    return (f'<div class="card g-panel" id="go{g}" data-g="{g}">' + en_head(f'고{g} 영어 모의고사', f'/notes/?g={g}#note-req')
            + _en_rows(ks, lambda k: f'{k[3]}월') + '</div>')
# 수능 탭 (2026-11-20 원장님: 영어 PDF 자료받기에 수능도). 학년도 순
sn_en = sorted([k for k in sessions if k[0] == 'sn' and '영어' in {r['subject'] for r in sessions[k]}], key=lambda k: -k[2])
def sn_table():
    if not sn_en: return ''
    return (f'<div class="card g-panel" id="gosn" data-g="sn">' + en_head('수능 영어', f'/notes/?y={sn_en[0][2]}&m=0&g=3#note-req')
            + _en_rows(sn_en, lambda k: f'{k[2]}학년도 수능') + '</div>')
enbody = ('''<h1 class="page-h1">영어 모의고사 분석노트·변형문제·단어</h1>
<p class="lead">회차를 누르면 문항별 해설·분석노트, 변형문제, 단어학습, 영어 기출 원본을 한 페이지에서 볼 수 있어요.
<b>해설</b> 표시가 있는 회차는 번호별 해설을 화면으로 바로 볼 수 있어요. 바로 보기 없는 번호의 분석노트는 카카오톡 요청으로 받아요.</p>''' + LIM_NOTE + EN_CSS
          # 고1·고2·고3 탭: 누른 학년 표만 보임 (JS 없으면 세 표 모두 보임), 고른 학년은 주소(#go2)와 브라우저에 기억
          + '<div class="g-tabs" role="tablist">' + ''.join(
              f'<button type="button" class="g-tab" role="tab" data-g="{g}">고{g}<small>{sum(1 for k in en_sess if k[1] == g)}회차</small></button>'
              for g in (1, 2, 3) if any(k[1] == g for k in en_sess))
          + (f'<button type="button" class="g-tab" role="tab" data-g="sn">수능<small>{len(sn_en)}회</small></button>' if sn_en else '') + '</div>'
          + en_table(1) + en_table(2) + en_table(3) + sn_table() + ad()
          + '''<script>(function(){var t=document.querySelectorAll('.g-tab'),p=document.querySelectorAll('.g-panel');
function show(g){t.forEach(function(b){var on=b.dataset.g==g;b.classList.toggle('on',on);b.setAttribute('aria-selected',on)});
p.forEach(function(x){x.hidden=x.dataset.g!=g});try{localStorage.setItem('enGrade',g)}catch(e){}}
t.forEach(function(b){b.onclick=function(){show(b.dataset.g);history.replaceState(null,'','#go'+b.dataset.g)}});
var h=(location.hash.match(/go([123]|sn)/)||[])[1],s=null;try{s=localStorage.getItem('enGrade')}catch(e){}
show(h||s||'1')})();</script>''')
page('/english/', '영어 모의고사 분석노트·변형문제·단어 PDF | 리카수니 자료실',
     '고1·고2·고3 영어 모의고사 회차별 문항 분석노트, 변형문제, 단어학습 PDF 무료. 리카수니 원장 직접 제작.', enbody,
     [('/', '홈'), ('/english/', '영어 모의고사')], '/english/')

# ---------- 기출문제 허브 ----------
# 기출 고르기 화면 (2026-12-01 원장님: 학년·연도·월·과목을 한 화면에서 고르고 결과 표를 바로 — 세 번 누르던 것을 한 화면으로). 줄은 모두 HTML 에 있고(검색 로봇도 읽음) 스크립트는 가리기만 해요
def _ex_grp(r):
    g = r['group']
    return {'사회탐구': '사회', '사회': '사회', '과학탐구': '과학', '과학': '과학'}.get(g, g if g in ('국어', '수학', '영어', '한국사') else '기타')
EX_SUBS = ['국어', '수학', '영어', '한국사', '사회', '과학', '기타']
def _ex_row(k):
    ex, g, y, m = k
    rs = sessions[k]; subs = bysubj(rs)
    grp = {sj: _ex_grp(v[0]) for sj, v in subs.items()}
    chips = ''.join(f'<a data-r="{grp[sj]}" href="{subj_url(k, sj)}">{e(sj)}</a>' for sj in subs)
    gl = '수능' if ex == 'sn' else f'고{g}'
    yl = f'{y}학년도' if ex == 'sn' else f'{s_year(k)}년'
    ml = '수능' if ex == 'sn' else f'{m}월'
    org = '평가원' if (ex == 'sn' or (g == 3 and m in (6, 9))) else '교육청'
    return (f'<li data-g="{"sn" if ex == "sn" else g}" data-y="{y if ex == "sn" else s_year(k)}" data-m="{11 if ex == "sn" else m}" data-s="{" ".join(sorted(set(grp.values())))}">'
            f'<a class="ex-t" href="{s_url(k)}"><b>{gl}</b><span>{yl}</span><span>{ml}</span><small>{org}</small></a>'
            f'<div class="ex-c">{chips}</div><span class="ex-n">{len(rs)}개</span><a class="ex-go" href="{s_url(k)}">전과목 보기</a></li>')
_ex_keys = sorted(sessions, key=lambda k: (-(k[2] if k[0] == 'sn' else s_year(k)), -(11.5 if k[0] == 'sn' else k[3]), k[1]))
_ex_years = sorted({k[2] if k[0] == 'sn' else s_year(k) for k in sessions}, reverse=True)
_ex_months = sorted({k[3] for k in sessions if k[0] == 'moe'} | {11})
def _ex_f(name, key, opts):
    return (f'<div class="ex-f" data-k="{key}"><b>{name}</b><div>' + ''.join(f'<button type="button" data-v="{v}">{l}</button>' for v, l in opts) + '</div></div>')
EX_CSS = ('<style>.ex-box{padding:6px 20px 14px}.ex-f{display:grid;grid-template-columns:52px minmax(0,1fr);gap:10px;align-items:start;padding:10px 0;border-bottom:1px solid var(--line)}'
          '.ex-f>b{padding-top:7px;font-size:.9rem;color:var(--navy-d)}.ex-f>div{display:flex;flex-wrap:wrap;gap:6px}'
          '.ex-f button{min-height:36px;padding:5px 13px;border:1px solid var(--line);border-radius:999px;background:#f6f8fb;color:var(--navy-d);font:inherit;font-size:.88rem;font-weight:600;cursor:pointer}'
          '.ex-f button:hover{border-color:var(--navy)}.ex-f button.on{background:var(--navy);border-color:var(--navy);color:#fff}'
          '.ex-bar{display:flex;flex-wrap:wrap;align-items:center;gap:8px 12px;padding-top:12px}.ex-bar p{margin:0;flex:1 1 auto;font-size:.92rem}.ex-bar p b{color:var(--navy)}'
          '.ex-bar button{min-height:38px;padding:6px 16px;border:1px solid var(--line);border-radius:8px;background:#fff;color:var(--navy-d);font:inherit;font-size:.88rem;font-weight:700;cursor:pointer}'
          '.ex-list{list-style:none;margin:14px 0 0;padding:0;background:var(--card);border:1px solid var(--line);border-radius:14px;overflow:hidden}'
          '.ex-list li{display:grid;grid-template-columns:250px minmax(0,1fr) 56px 104px;gap:12px;align-items:center;padding:11px 18px;border-top:1px solid var(--line)}.ex-list li:first-child{border-top:0}'
          '.ex-list li[hidden]{display:none}.ex-list li:hover{background:#f8fafd}'
          '.ex-t{display:flex;align-items:baseline;gap:8px;color:var(--navy-d);text-decoration:none;white-space:nowrap}.ex-t b{min-width:2.4em;color:var(--navy)}.ex-t span{font-weight:700}.ex-t small{color:var(--muted);font-size:.78rem}'
          '.ex-c{display:flex;flex-wrap:wrap;gap:5px}.ex-c a{padding:4px 9px;border:1px solid var(--line);border-radius:6px;background:#fff;color:var(--navy-d);font-size:.82rem;font-weight:600;text-decoration:none}'
          '.ex-c a:hover{border-color:var(--navy);color:var(--navy)}.ex-c a[data-r="사회"],.ex-c a[data-r="과학"],.ex-c a[data-r="기타"]{display:none}'
          '.ex-list[data-s="사회"] .ex-c a,.ex-list[data-s="과학"] .ex-c a,.ex-list[data-s="기타"] .ex-c a,.ex-list[data-s="국어"] .ex-c a,.ex-list[data-s="수학"] .ex-c a,.ex-list[data-s="영어"] .ex-c a,.ex-list[data-s="한국사"] .ex-c a{display:none}'
          + ''.join(f'.ex-list[data-s="{x}"] .ex-c a[data-r="{x}"]{{display:inline-block}}' for x in EX_SUBS) +
          '.ex-n{color:var(--muted);font-size:.82rem;text-align:right}.ex-go{padding:7px 0;border-radius:8px;background:var(--navy);color:#fff;font-size:.84rem;font-weight:700;text-align:center;text-decoration:none}'
          '.ex-more{display:block;width:100%;margin:12px 0 0;min-height:44px;border:1px solid var(--line);border-radius:10px;background:#fff;color:var(--navy-d);font:inherit;font-weight:700;cursor:pointer}'
          '.ex-more[hidden],.ex-none[hidden],.ex-list[hidden]{display:none}.ex-none{margin:14px 0 0;padding:22px;border:1px dashed var(--line);border-radius:12px;text-align:center;color:var(--muted)}'
          '@media(max-width:760px){.ex-box{padding:4px 14px 12px}.ex-f{grid-template-columns:40px minmax(0,1fr);gap:8px}.ex-f button{padding:5px 11px}.ex-f>div{flex-wrap:nowrap;overflow-x:auto;scrollbar-width:none;margin-right:-14px;padding-right:14px}.ex-f>div::-webkit-scrollbar{display:none}.ex-f button{flex:none}'
          '.ex-list li{grid-template-columns:minmax(0,1fr) auto;gap:8px 10px;padding:12px 14px}.ex-c{grid-column:1/-1;order:3}.ex-n{display:none}.ex-go{padding:7px 12px}}</style>')
EX_JS = ('<script>(function(){var L=document.getElementById("ex-list");if(!L)return;var li=[].slice.call(L.children),F={g:"",y:"",m:"",s:""},P=new URLSearchParams(location.search),STEP=30,lim=STEP,'
         'cnt=document.getElementById("ex-cnt"),more=document.getElementById("ex-more"),none=document.getElementById("ex-none");'
         '["g","y","m","s"].forEach(function(k){if(P.get(k))F[k]=P.get(k)});'
         'function draw(){var n=0;li.forEach(function(x){var ok=(!F.g||x.dataset.g==F.g)&&(!F.y||x.dataset.y==F.y)&&(!F.m||x.dataset.m==F.m)&&(!F.s||(" "+x.dataset.s+" ").indexOf(" "+F.s+" ")>-1);if(ok)n++;x.hidden=!ok||n>lim});'
         'cnt.textContent=n;L.dataset.s=F.s;L.hidden=!n;none.hidden=!!n;more.hidden=n<=lim;if(n>lim)more.textContent="더 보기 ("+(n-lim)+"개 남음)";'
         '[].forEach.call(document.querySelectorAll(".ex-f"),function(f){[].forEach.call(f.querySelectorAll("button"),function(b){var on=F[f.dataset.k]==b.dataset.v;b.classList.toggle("on",on);b.setAttribute("aria-pressed",on)})});'
         'var q=["g","y","m","s"].filter(function(k){return F[k]}).map(function(k){return k+"="+encodeURIComponent(F[k])}).join("&");try{history.replaceState(null,"",location.pathname+(q?"?"+q:""))}catch(e){}}'
         'document.addEventListener("click",function(ev){var b=ev.target.closest&&ev.target.closest(".ex-f button");if(b){var k=b.parentNode.parentNode.dataset.k;F[k]=F[k]==b.dataset.v?"":b.dataset.v;lim=STEP;draw();return}'
         'if(ev.target.id=="ex-reset"){F={g:"",y:"",m:"",s:""};lim=STEP;draw()}if(ev.target.id=="ex-more"){lim+=STEP;draw()}});draw()})();</script>')
ebody = (f'''<h1 class="page-h1">모의고사·수능 기출문제 전과목 PDF</h1>
<p class="lead">학년·연도·월·과목을 고르면 아래에 바로 나와요. 회차마다 전과목 문제지·정답·해설과 등급컷을 볼 수 있어요. 총 {len(sessions)}개 회차, {len(R):,}개 파일.</p>{EX_CSS}
<section class="card bx"><h2 class="bx-h">기출문제 찾기 <small>고르지 않은 항목은 전체로 찾아요</small></h2><div class="ex-box">'''
         + _ex_f('학년', 'g', [(1, '고1'), (2, '고2'), (3, '고3'), ('sn', '수능')])
         + _ex_f('연도', 'y', [(y, f'{y}년') for y in _ex_years])
         + _ex_f('월', 'm', [(m, f'{m}월') for m in _ex_months])
         + _ex_f('과목', 's', [(x, x) for x in EX_SUBS])
         + f'''<div class="ex-bar"><p>검색 결과 <b id="ex-cnt">{len(sessions)}</b>개 회차</p><button type="button" id="ex-reset">고른 것 지우기</button></div></div></section>
<ul class="ex-list" id="ex-list">''' + ''.join(_ex_row(k) for k in _ex_keys) + '''</ul>
<p class="ex-none" id="ex-none" hidden>고른 조건에 맞는 회차가 없어요. 항목을 하나 빼 보세요.</p>
<button type="button" class="ex-more" id="ex-more" hidden>더 보기</button>''' + EX_JS
         + '<h2 class="sec-h">학년별로 보기</h2>' + tiles + ad())
page('/exams/', '모의고사·수능 기출문제 전과목 PDF | 리카수니 자료실', '고1·고2·고3 모의고사와 수능 기출문제 전과목 문제지·정답·해설 PDF를 학년·연도·월별로 무료 다운로드.',
     ebody, [('/', '홈'), ('/exams/', '기출문제')], '/exams/')

# ---------- 변형문제 모음 ----------
def var_block(g):
    ks = [k for k in var_sess if k[1] == g]
    if not ks: return ''
    out = f'<div class="card"><h2>고{g} 영어 변형문제</h2>'
    for y in sorted({s_year(k) for k in ks}, reverse=True):
        out += f'<p class="grp">{y}년</p><div class="chips">' + ''.join(
            f'<a class="chip" href="{subj_url(k, "영어")}#var">{k[3]}월<small>{len(dict(VAR[k]))}문항</small></a>'
            for k in sorted([x for x in ks if s_year(x) == y], key=lambda x: x[3])) + '</div>'
    return out + '</div>'
vbody = ('''<h1 class="page-h1">모의고사 영어 변형문제 (무료)</h1>
<p class="lead">리카수니 원장이 전국연합학력평가 영어 지문으로 직접 만든 문항별 변형문제예요. 회차를 고르면 18번부터 45번까지 번호별 PDF를 바로 받을 수 있어요.</p>'''
         + var_block(1) + var_block(2) + var_block(3) + '''<div class="card"><h2>이용 방법</h2><ul class="sum">
<li>회차를 누르면 해당 회차 영어 페이지의 변형문제로 이동해요.</li>
<li>번호를 누르면 PDF 미리보기가 열리고, 그 화면에서 바로 내려받을 수 있어요.</li>
<li>같은 페이지에서 원본 기출문제와 문항별 분석노트(카톡 요청)도 함께 이용할 수 있어요.</li>
</ul></div>''' + ad())
page('/variants/', '고1·고2 모의고사 영어 변형문제 PDF 무료 | 리카수니 자료실',
     '전국연합학력평가 고1·고2 영어 문항별 변형문제 PDF 무료 다운로드. 리카수니 원장 직접 제작.', vbody,
     [('/', '홈'), ('/variants/', '변형문제')], '/variants/')

# ---------- 단어 모음 (2026-12-01 원장님: 첫 화면 '영어 단어 총정리' 카드가 갈 곳이 없었음 → 변형문제 모음과 같은 틀) ----------
def word_block(g):
    ks = [k for k in word_sess if k[1] == g]
    if not ks: return ''
    out = f'<div class="card"><h2>고{g} 영어 단어 총정리</h2>'
    for y in sorted({s_year(k) for k in ks}, reverse=True):
        out += f'<p class="grp">{y}년</p><div class="chips">' + ''.join(
            f'<a class="chip" href="{subj_url(k, "영어")}#words">{k[3]}월</a>'
            for k in sorted([x for x in ks if s_year(x) == y], key=lambda x: x[3])) + '</div>'
    return out + '</div>'
wbody = (f'''<h1 class="page-h1">모의고사 영어 순차 단어학습 PDF (무료)</h1>
<p class="lead">리카수니 원장이 전국연합학력평가 영어 18번부터 45번까지 지문의 단어를 시험지 순서대로 정리하고 파트별 테스트를 붙인 단어학습 PDF예요. 2022~2026년 고1·고2·고3 {len(SEQ)}개 회차가 있어요.</p>'''
         + seq_pick(True) + '''<div class="card"><h2>이용 방법</h2><ul class="sum">
<li>학년·연도·월을 고르고 [카톡으로 받기]를 누르면 카카오톡 '나와의 채팅'으로 보내 드려요.</li>
<li>카카오 회원 하루 1개예요. 받은 자료는 내 자료함에 남아요.</li>
<li>회차 영어 페이지의 '영어 단어' 칸에서도 그 회차를 바로 받을 수 있어요.</li>
</ul></div>''' + ad())
page('/words/', '고1·고2·고3 모의고사 영어 단어 PDF 무료 (순차 단어학습) | 리카수니 자료실',
     '전국연합학력평가 고1·고2·고3 영어 모의고사 회차별 단어학습 PDF 무료. 18~45번 순서 단어 + 파트별 테스트, 2022~2026년. 리카수니 원장 직접 제작.', wbody,
     [('/', '홈'), ('/words/', '영어 단어')], '/words/')
with open(os.path.join(ROOT, 'words', 'seq.json'), 'w', encoding='utf-8') as _f:  # 함수 note-request(seqWords)가 읽는 목록 (파일 이름만)
    json.dump([{'g': x['g'], 'y': x['y'], 'm': x['m'], 'file': x['file']} for x in SEQ], _f, ensure_ascii=False, separators=(',', ':'))

# 자료 요청: 광고는 요청 네모칸 안 맨 아래에만 (따로 떨어진 광고는 뺌, 2026-11-04 원장님 확정). lib.js 가 #note-req 안만 다시 그려서 광고는 그대로 남음
nbody = '''<h1 class="page-h1">자료 요청 <small>분석노트 · 단어 시험지 · 변형문제</small></h1>
<p class="lead">고1·고2·고3 영어 모의고사와 부교재(수능특강 라이트 등)의 문항별 분석노트를 여기서 요청하면 카카오톡으로 받아요.</p>
<section class="card mission req-box"><div id="note-req"><h2>자료 요청 <small>모의고사 · 부교재 · 기타 자료</small></h2><p class="muted">불러오는 중...</p></div>''' + ad() + '''</section>''' + seq_pick() + '''
<div class="card"><h2>이용 방법</h2><ul class="sum">
<li>카카오로 로그인한 회원만 요청할 수 있어요.</li>
<li>모의고사는 연도·월·학년·번호를, 부교재는 교재·강·번호를 골라 요청해요. (예: 2026년 9월 고1 30번, 수능특강 라이트 20강 1번)</li>
<li>단어 시험지·변형문제나 목록에 없는 교재는 첫 화면 <a href="/#talk"><b>신간교재 요청</b></a>에 먼저 물어봐 주세요.</li>
<li>요청하면 카카오톡 '나와의 채팅'으로 분석노트 링크가 바로 와요.</li>
<li><b>하루 최대 2개: 모의고사 1개 + 부교재 1개.</b> 모의고사 2개, 부교재 2개는 안 돼요. 링크는 24시간 동안 열려요.</li><li>다른 번호는 다음 날 받을 수 있어요.</li>
<li>아직 준비되지 않은 자료는 원장님께 요청이 전달돼요. 새 번호 요청도 그날 한도에 들어가요. 완성되면 처음 요청한 1개는 카톡으로 보내 드려요.</li>
</ul></div>'''  # 광고는 요청 칸 바로 아래(이용 방법 위) — 2026-11-04 원장님 요청
page('/notes/', '자료 요청 · 영어 모의고사·수능특강 분석노트 요청 | 리카수니 자료실',
     '고1·고2·고3 영어 모의고사와 수능특강 라이트 문항별 분석노트를 카카오톡으로 받아보세요. 하루 모의고사 1개·부교재 1개.', nbody,
     [('/', '홈'), ('/notes/', '자료 요청')], '/notes/', comments=('notes', '분석노트 요청'))

# ---------- 부교재 요청방 ----------
# 새 부교재는 BOOKS 에 한 줄 추가 (name 은 lib.js NOTE_BOOKS, note-request 함수 BOOKS 와 같게)
SAMPLE = 'https://drive.google.com/file/d/105f20gSuhZvR44gCK6oW5mxn2-ZFG12J/view'  # 샘플은 수능특강 라이트로 통일
BP_SLUG = {}  # 부교재 해설이 있는 교재 이름 → 주소 (아래 '부교재 문항별 해설'에서 페이지를 만듦)
for _f in sorted(os.listdir(os.path.join(ROOT, '_tools', 'bookposts'))) if os.path.isdir(os.path.join(ROOT, '_tools', 'bookposts')) else []:
    if _f.endswith('.json'):
        _b = json.load(open(os.path.join(ROOT, '_tools', 'bookposts', _f), encoding='utf-8'))
        if _b['date'] <= TODAY: BP_SLUG[_b['book']] = _b['bslug']
BOOKS = [  # name 은 드라이브 '부교재 분석노트' 안 폴더 이름과 같게 (lib.js NOTE_BOOK_CFG, note-request 함수 BOOKS 와 같게)
    dict(cover='suteuk-light', name='수능특강 라이트', full='2026 EBS 수능특강 Light 영어', meta='22강 · 강별 Gateway + 문항별', who='고1~고2 · 수능특강 입문',
         intro='수능특강 본책 전에 유형별 감을 잡는 EBS 입문 교재예요. 강마다 Gateway와 문항별로 끊어읽기·구문·어휘·정답 근거를 정리한 분석노트를 제공해요.',
         buy='https://contents.premium.naver.com/likasuni/cocos/contents?categoryId=1a0c882e9770000nk', ready=True),
    dict(cover='haru6-go1', name='하루 6개 1등급 모의고사 고1', full='EBS 하루 6개 1등급 영어독해 모의고사 고1', meta='회차별 6문항', who='고1 · 모의고사 대비',
         intro='하루 6문항씩 모의고사 유형을 꾸준히 푸는 EBS 고1 독해 교재예요. 회차·문항별 분석노트를 준비하고 있어요.'),
    dict(cover='haru6-go2', name='하루 6개 1등급 모의고사 고2', full='EBS 하루 6개 1등급 영어독해 모의고사 고2', meta='회차별 6문항', who='고2 · 모의고사 대비',
         intro='하루 6문항씩 모의고사 유형을 꾸준히 푸는 EBS 고2 독해 교재예요. 회차·문항별 분석노트를 준비하고 있어요.'),
    dict(cover='olympos-gichul-go1', name='올림포스 전국연합학력평가 기출문제집 고1', full='EBS 올림포스 전국연합학력평가 기출문제집 고1 영어', meta='20강 · 강별 예시문제 + 1~12번', who='고1 · 모의고사 기출',
         intro='고1 전국연합학력평가 기출을 유형별 20강으로 묶은 EBS 문제집이에요. 강별 예시문제와 1~12번 분석노트를 준비하고 있어요.'),
    dict(cover='olympos-gichul-go2', name='올림포스 전국연합학력평가 기출문제집 고2', full='EBS 올림포스 전국연합학력평가 기출문제집 고2 영어', meta='20강 · 강별 예시문제 + 1~12번', who='고2 · 모의고사 기출',
         intro='고2 전국연합학력평가 기출을 유형별 20강으로 묶은 EBS 문제집이에요. 강별 예시문제와 1~12번 분석노트를 준비하고 있어요.'),
    dict(cover='olympos-basic1', name='올림포스 영어독해 기본1', full='EBS 올림포스 영어독해의 기본 1', meta='강별 문항', who='고1 · 내신 부교재',
         intro='학교 내신 부교재로 많이 쓰는 EBS 고등 기본 독해 교재예요. 강·문항별 분석노트를 준비하고 있어요.'),
    dict(cover='readingpower-basic', name='리딩파워 기본', full='리딩파워 기본', meta='강별 문항', who='고1~고2 · 독해 기본',
         intro='유형별 독해 기본기를 다지는 교재예요. 강·문항별 분석노트를 준비하고 있어요.'),
    dict(cover='readingpower-complete', name='리딩파워 완성', full='리딩파워 완성', meta='강별 문항', who='고2~고3 · 독해 완성',
         intro='유형별 독해를 실전 수준으로 완성하는 교재예요. 강·문항별 분석노트를 준비하고 있어요.'),
]
def book_words(b):  # '부교재 단어' 폴더 중 교재 이름의 단어가 모두 들어간 폴더 (가장 짧은 이름)
    ws = b['name'].split()
    cands = [f for f in BWORDS if all(w in f.replace('_', ' ') for w in ws)]
    if not cands: return []
    f = min(cands, key=len)
    def lab(t):
        m = _re.search(r'(\d+)\s*강', t) or _re.search(r'(\d+)\s*회', t)
        if '실전' in t and m: return f'실전 {m.group(1)}회'
        return f'{m.group(1)}강' if m else t.rsplit('.', 1)[0][-12:]
    def order(t):
        m = _re.search(r'(\d+)', t.split('_')[-2] if '_' in t else t)
        return (('실전' in t), int(m.group(1)) if m else 999)
    return [(lab(t), i) for t, i in sorted(BWORDS[f], key=lambda x: order(x[0]))]
# 표지 이미지: img/books/<cover>.jpg (또는 .png/.webp) 를 올리면 자동으로 표시, 없으면 기본 표지
def book_cover(b):
    for ext in ('jpg', 'jpeg', 'png', 'webp'):
        f = f'img/books/{b["cover"]}.{ext}'
        if os.path.exists(os.path.join(ROOT, f)):
            return f'<div class="book-cover"><img src="/{f}" alt="{e(b["full"])} 표지" loading="lazy" width="320" height="400"></div>'
    pub = 'EBS' if b['full'].startswith('EBS') or 'EBS' in b['full'] else '부교재'
    return (f'<div class="book-cover ph"><span class="ph-pub">{e(pub)}</span>'
            f'<b>{e(b["name"])}</b><span class="ph-who">{e(b["who"].split(" · ")[0])}</span></div>')
def book_card(b):
    wl = book_words(b)
    words = ('<div class="bw"><b>단어 학습노트 (무료)</b><div class="chips">' + ''.join(
        f'<a class="chip" href="{view(i)}" target="_blank" rel="noopener">{e(l)}</a>' for l, i in wl) + '</div></div>') if wl else ''
    q = urllib.parse.quote(b['name'])
    blog = f'<a class="btn btn-line" href="{e(b["blog"])}">교재 소개글</a>' if b.get('blog') else ''
    return (f'<section class="card book b-panel" id="book-{b["cover"]}" data-b="{b["cover"]}"><div class="book-top">{book_cover(b)}<div class="book-info">'
            f'<div class="book-hd"><h2>{e(b["full"])}</h2><span class="tag">{e(b["who"])}</span></div>'
            f'<p>{e(b["intro"])}</p>'
            f'<ul class="book-meta"><li>{e(b["meta"])}</li><li>리카수니 원장이 직접 만든 분석노트</li></ul></div></div>' + words
            + ('<div class="book-use"><div><b>무료</b><span>카톡으로 하루 1문항</span></div><div><b>유료</b><span>강 단위로 필요한 만큼 구매</span></div></div>'
               if b.get('ready') else
               '<p class="book-soon">분석노트 준비 중이에요. 필요한 강·번호를 요청해 주시면 요청이 많은 것부터 먼저 만들어요.</p>')
            + f'<div class="book-btns"><a class="btn btn-kakao" href="/notes/?book={q}">{"카톡으로 무료 요청" if b.get("ready") else "이 교재 분석노트 요청하기"}</a>'
            + (f'<a class="btn btn-navy" href="{e(b["buy"])}" target="_blank" rel="noopener">강 단위 구매</a>' if b.get('buy') else '')
            + (f'<a class="btn btn-navy" href="/books/{BP_SLUG[b["name"]]}/">문항별 해설</a>' if b['name'] in BP_SLUG else '')
            + f'<a class="btn btn-line" href="{SAMPLE}" target="_blank" rel="noopener">분석노트 샘플 보기</a>{blog}</div></section>')
bbody = ('<h1 class="page-h1">부교재 영어 분석노트 요청방</h1>'
         '<p class="lead">리카수니 원장이 직접 만든 부교재 분석노트예요. <b>문항 1개는 카톡으로 무료</b>, 강 전체가 필요하면 <b>강 단위로 구매</b>할 수 있어요.</p>'
         # 교재 책장: 표지를 누르면 그 교재 상세만 보임 (JS 없으면 모두 보임), 고른 교재는 주소(#book-…)와 브라우저에 기억
         + '<div class="shelf">' + ''.join(
             f'<button type="button" class="shelf-b" data-b="{b["cover"]}">{book_cover(b)}<span>{e(b["name"])}</span>'
             f'<em class="{"ready" if b.get("ready") else ""}">{"분석노트 제공" if b.get("ready") else "준비 중"}</em></button>' for b in BOOKS) + '</div>'
         + ''.join(book_card(b) for b in BOOKS)
         + '''<script>(function(){var t=document.querySelectorAll('.shelf-b'),p=document.querySelectorAll('.b-panel');
function show(c,go){var ok=false;t.forEach(function(b){var on=b.dataset.b==c;ok=ok||on;b.classList.toggle('on',on);b.setAttribute('aria-pressed',on)});
if(!ok)return false;p.forEach(function(x){x.hidden=x.dataset.b!=c});try{localStorage.setItem('bookSel',c)}catch(e){}
if(go){var el=document.getElementById('book-'+c);el&&el.scrollIntoView({behavior:'smooth',block:'start'})}return true}
t.forEach(function(b){b.onclick=function(){show(b.dataset.b,true);history.replaceState(null,'','#book-'+b.dataset.b)}});
var h=(location.hash.match(/^#book-(.+)/)||[])[1],s=null;try{s=localStorage.getItem('bookSel')}catch(e){}
show(h,true)||show(s)||show(t[0]&&t[0].dataset.b)})();</script>''' +
         '<div class="card"><h2>이용 방법</h2><ul class="sum">'
         "<li><b>무료 요청:</b> 카카오 로그인 후 교재·강·번호를 고르면 카카오톡 '나와의 채팅'으로 24시간 링크가 와요. 부교재는 하루 1개 (모의고사는 따로 하루 1개).</li>"
         '<li><b>유료 구매:</b> 네이버 프리미엄 콘텐츠에서 필요한 강만 골라 구매해요.</li>'
         '<li><b>샘플:</b> 먼저 샘플을 보고 분석노트 구성을 확인해 보세요.</li>'
         '<li>아직 준비되지 않은 강·번호는 원장님께 요청이 전달돼요. 1~2일 뒤 다시 요청해 주세요.</li>'
         '<li>다른 부교재 분석노트가 필요하면 아래 댓글로 교재 이름을 남겨 주세요. 요청이 많은 교재부터 추가해요.</li>'
         '</ul></div>' + ad())
if BOOKNEWS:
    # 부교재 페이지엔 신간 카드 대신 한 줄 띠만 (2026-11-23 원장님: 부교재 메뉴에 신간 소개 내용이 먼저 보여 헷갈림)
    bbody = bbody.replace('</p>', '</p>' + f'<a class="bk-news-band" href="/books/news/"><b>신간 소개</b> 새로 나온 고등 영어 교재 {len(BOOKNEWS)}권 정리 보기 →</a>', 1)
page('/books/', 'EBS 부교재 영어 분석노트 요청 · 수능특강 라이트 | 리카수니 자료실',
     '수능특강 라이트 등 EBS 부교재 영어 분석노트. 문항 1개는 카카오톡으로 무료, 강 단위 구매도 가능. 리카수니 원장 직접 제작.', bbody,
     [('/', '홈'), ('/books/', '부교재')], '/books/', comments=('books', '부교재 요청방'))

# ---------- 부교재 문항별 해설 (/books/<교재>/<강>/<번호>/, 2026-11-01~) — _tools/bookposts/*.json ----------
# 저작권: 교재 지문·선택지·전문 해석은 싣지 않아요. 유형·정답·흐름 요약·근거 위치+짧은 구절·오답 판단·어휘·구문 1개(짧게)·원장님 한 문장만.
# 학생은 교재를 펴 놓고 보는 페이지. 확인 문제는 새로 만든 문장 (Claude 추가 표시)
BPOSTS = []
_bpd = os.path.join(ROOT, '_tools', 'bookposts')
for f in sorted(os.listdir(_bpd)) if os.path.isdir(_bpd) else []:
    if f.endswith('.json'):
        b = json.load(open(os.path.join(_bpd, f), encoding='utf-8'))
        if b['date'] <= TODAY: BPOSTS.append(b)
BPOSTS.sort(key=lambda b: (b['bslug'], b['unit'], b['n']))
def bp_url(b): return f'/books/{b["bslug"]}/{b["unit"]}/{"gateway" if b["n"] == 0 else b["n"]}/'
def bp_name(b): return f'{b["full"].replace("EBS ", "").replace(" Light", " 라이트").replace("수능특강 라이트", "수능특강 라이트")} {b["unit"]}강 {b["label"]}'
def bp_list(bs):
    return '<div class="plist">' + ''.join(f'<a href="{bp_url(b)}"><b>{b["unit"]}강 {e(b["label"])} · {e(b["type"])}</b><span>정답 {b["answer"]} · {e(b["topic"])}</span></a>' for b in bs) + '</div>'
BP_CSS = _re.sub(r'\s+', ' ', """
.bp-tags{display:flex;flex-wrap:wrap;gap:6px;margin:0 0 8px}.bp-tags span{font-size:.8rem;font-weight:700;padding:3px 10px;border-radius:999px;background:#eef2ff;color:#1e3a8a}
.bp-tags span.bk{background:#fff4e5;color:#b45309}
.bp-book{font-size:.9rem;background:#f8fafc;border:1px dashed #cbd5e1;border-radius:10px;padding:10px 14px;margin:0 0 14px;color:#475569}
.bp-ev .q{font-family:Georgia,serif;background:#f1f5f9;border-left:4px solid #1e3a8a;padding:6px 12px;margin:8px 0;border-radius:0 8px 8px 0}
.bp-tr{list-style:none;padding:0;margin:0}.bp-tr li{display:flex;gap:10px;padding:8px 0;border-bottom:1px solid #eef2f7}.bp-tr li:last-child{border:0}
.bp-tr li b{flex:none;width:1.6em;color:#64748b}.bp-tr li.ok b,.bp-tr li.ok{color:#15803d;font-weight:700}
.bp-one{background:#fffaf0;border:1.5px solid #f3d38a;border-radius:12px;padding:14px 16px}.bp-one .en{font-weight:700;margin:6px 0}
.bp-q{padding:8px 0;border-bottom:1px solid #eef2f7}.bp-q:last-child{border:0}.bp-q p{margin:0 0 4px}.bp-add{font-size:.72rem;font-weight:700;background:#ede9fe;color:#6d28d9;padding:2px 8px;border-radius:999px;margin-left:6px;vertical-align:middle}
.bp-nav{display:flex;justify-content:space-between;gap:10px;flex-wrap:wrap}
""")
_bp_by = collections.defaultdict(list)
for b in BPOSTS: _bp_by[(b['bslug'], b['unit'])].append(b)
for i, b in enumerate(BPOSTS):
    url, nm = bp_url(b), bp_name(b)
    LASTMOD[url] = b.get('updated', b['date'])
    PUB[url] = b['date']
    ev, pt, one = b['evidence'], b['point'], b['one']
    sib = _bp_by[(b['bslug'], b['unit'])]
    j = sib.index(b)
    prv, nxt = (sib[j - 1] if j else None), (sib[j + 1] if j + 1 < len(sib) else None)
    req = f'/notes/?book={urllib.parse.quote(b["book"])}&unit={b["unit"]}&n={b["n"]}#note-req'
    h1 = f'{nm} 해설 · {b["type"]} 정답 {b["answer"]}'
    bpb = (f'<style>{BP_CSS}</style><div class="bp-tags"><span class="bk">{e(b["full"])}</span><span>{b["unit"]}강</span><span>{e(b["type"])}</span>'
            + (f'<span>{e(b["src"])}</span>' if b.get('src') else '') + '</div>'
            f'<h1 class="page-h1">{e(h1)}</h1><p class="lead">{e(b["lead"])}</p>'
            '<p class="bp-book"><b>교재를 펴 놓고 보세요.</b> 이 페이지는 리카수니 원장의 분석 정리예요. 지문·선택지 원문은 교재에서 확인해 주세요.</p>'
            f'<div class="card"><table class="info"><tr><th>교재</th><td>{e(b["full"])} {b["unit"]}강</td></tr>'
            f'<tr><th>문항</th><td>{e(b["label"])} · {e(b["type"])}</td></tr><tr><th>정답</th><td><b class="ans">{b["answer"]}</b></td></tr>'
            f'<tr><th>핵심</th><td>{e(b["topic"])}</td></tr></table></div>'
            '<div class="card"><h2>글의 흐름 한눈에</h2><ol class="flow">' + ''.join(f'<li><b>{e(x)}</b> {e(y)}</li>' for x, y in b['flow']) + '</ol></div>'
            f'<div class="card bp-ev"><h2>정답 근거</h2><p><b>어디를 보나요?</b> {e(ev["where"])}</p><p class="q">“{e(ev["quote"])}”</p><p>{e(ev["why"])}</p></div>'
            + ad()
            + '<div class="card"><h2>선택지 판단</h2><ul class="bp-tr">' + ''.join(f'<li class="{"ok" if x == b["answer"] else ""}"><b>{x}</b><span>{e(y)}</span></li>' for x, y in b['traps']) + '</ul></div>'
            f'<div class="card"><h2>꼭 알아야 할 구문</h2><div class="gr"><b>{e(pt["title"])}</b><p class="en">{e(pt["quote"])}</p><p>{e(pt["body"])}</p></div></div>'
            '<div class="card"><h2>핵심 어휘</h2><table class="info vocab">' + ''.join(f'<tr><th>{e(x)}</th><td>{e(y)}</td></tr>' for x, y in b['vocab']) + '</table></div>'
            f'<div class="card bp-one"><h2>원장님 분석노트 한 문장</h2><p class="en">{e(one["en"])}</p><p class="ko">{e(one["ko"])}</p><small class="muted">서술형 대비로 외워 두세요 — 리카수니 원장</small></div>'
            + ad()
            + f'<div class="card"><h2>확인 문제<span class="bp-add">Claude 추가</span></h2>' + ''.join(
                f'<div class="bp-q"><p>{k + 1}. {e(q["q"])}</p><details><summary>정답 보기</summary><p>{e(q["a"])}</p></details></div>' for k, q in enumerate(b['checks'])) + '</div>'
            + f'<div class="card"><h2>{b["unit"]}강 {e(b["label"])} 분석노트 받기</h2><p class="muted">끊어읽기·해석·구문·어휘를 정리한 원장님 분석노트(PDF)는 카카오톡으로 받아요. 하루 1개 무료.</p>'
            f'<div class="dl"><a href="{req}">카톡으로 분석노트 받기</a></div></div>'
            + '<div class="card faq"><h2>자주 묻는 질문</h2>' + ''.join(f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in b['faq']) + '</div>'
            + '<div class="card bp-nav">' + (f'<a class="btn btn-line" href="{bp_url(prv)}">← {prv["unit"]}강 {e(prv["label"])}</a>' if prv else '<span></span>')
            + f'<a class="btn btn-line" href="/books/{b["bslug"]}/">강별 해설 목록</a>'
            + (f'<a class="btn btn-navy" href="{bp_url(nxt)}">{nxt["unit"]}강 {e(nxt["label"])} →</a>' if nxt else '<span></span>') + '</div>'
            + f'<p class="meta">출처: {e(b["full"])} {b["unit"]}강 {e(b["label"])} (한국교육방송공사){" · " + e(b["src"]) if b.get("src") else ""}. 분석·정리: 리카수니 원장 (이매동 코코스학원)</p>')
    ld = [{"@context": "https://schema.org", "@type": "Article", "headline": h1, "description": b['lead'], "datePublished": b['date'],
           "dateModified": LASTMOD[url], "inLanguage": "ko", "keywords": ', '.join(b.get('keywords', [])), "mainEntityOfPage": SITE + url,
           "author": {"@type": "Person", "name": "리카수니 원장"}, "publisher": {"@type": "Organization", "name": "리카수니 자료실"}},
          {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
              {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in b['faq']]}]
    page(url, f'{nm} 해설 정답 {b["answer"]} | {b["type"]} · {b["topic"]} - 리카수니 자료실',
         f'{nm} 정답 {b["answer"]} ({b["type"]}). 수능특강 라이트(Light) {b["lead"]}'[:150], bpb,
         [('/', '홈'), ('/books/', '부교재'), (f'/books/{b["bslug"]}/', '수능특강 라이트 해설'), (url, f'{b["unit"]}강 {b["label"]}')], '/books/',
         comments=(url.strip('/'), f'{nm} 해설'), extra_ld=ld, og_type='article')
for slug in sorted({b['bslug'] for b in BPOSTS}):
    bs = [b for b in BPOSTS if b['bslug'] == slug]
    full = bs[0]['full']
    units = sorted({b['unit'] for b in bs})
    page(f'/books/{slug}/', f'{full} 문항별 해설 · 정답 · 주제 | 리카수니 자료실',
         f'{full}(수능특강 라이트) 강별·문항별 해설. 정답, 글의 흐름, 정답 근거, 오답 판단, 핵심 어휘. 리카수니 원장 분석.',
         f'<h1 class="page-h1">{e(full)} 문항별 해설</h1><p class="lead">교재를 펴 놓고 보는 리카수니 원장의 문항 분석이에요. 정답·글의 흐름·정답 근거·오답 판단·핵심 어휘를 정리했어요. '
         '지문 원문은 교재에서 확인해 주세요.</p>'
         + '<div class="chips">' + ''.join(f'<a class="chip" href="#u{u}">{u}강</a>' for u in units) + '</div>'
         + ''.join(f'<div class="card" id="u{u}"><h2>{u}강 <small class="muted">{len([b for b in bs if b["unit"] == u])}문항</small></h2>{bp_list([b for b in bs if b["unit"] == u])}</div>' for u in units)
         + ad() + f'<div class="card"><h2>분석노트 PDF 받기</h2><p class="muted">끊어읽기·해석까지 담은 분석노트는 카카오톡으로 하루 1개 무료로 받아요.</p><div class="dl"><a href="/notes/?book={urllib.parse.quote(bs[0]["book"])}#note-req">카톡으로 분석노트 요청</a></div></div>',
         [('/', '홈'), ('/books/', '부교재'), (f'/books/{slug}/', '수능특강 라이트 해설')], '/books/', comments=(f'books-{slug}', f'{full} 해설'))

# 첫 화면 '공지사항' (#push-news, 2026-11-29 원장님: 옛 '최근 알림'): _tools/notices.json(직접 쓰는 공지) + 새 문법 워크북이 공개된 날 자동 공지
# + 웹 푸시 알림(push.js 가 불러와 날짜순으로 합침). 처음엔 3개만 보이고 나머지는 '이전 공지 보기'
def notices_html():
    items = []
    _nf = os.path.join(ROOT, '_tools', 'notices.json')
    for n in (json.load(open(_nf, encoding='utf-8')) if os.path.exists(_nf) else []):
        if n['date'] <= TODAY: items.append(n)
    # 자동 '워크북 N개 추가' 공지는 뺐어요 (2026-11-30 원장님: 공지는 원장님이 원하는 내용만, _tools/notices.json 에서만)
    items.sort(key=lambda n: n['date'], reverse=True)
    li = ''.join(f'<li data-t="{n["date"]}"><a href="{e(n.get("url", "/"))}"><span class="pn-d">{int(n["date"][5:7])}/{int(n["date"][8:10])}</span>'
                 f'<b>{e(n["title"])}</b><span class="pn-b">{e(n.get("body", ""))}</span></a></li>' for n in items[:10])
    return f'<section class="card" id="push-news"{"" if li else " hidden"}><h2>공지사항</h2><ul>{li}</ul></section>'
page('/', '리카수니 자료실 | 모의고사·수능 기출문제 PDF, 영어 변형문제, 분석노트',
     '고1·고2·고3 모의고사와 수능 기출문제 전과목 PDF, 리카수니 영어 변형문제와 문항별 분석노트를 무료로. 리카수니 자료실', body.replace('{NBOOKS}', str(len(BOOKS))).replace('{NOTICES}', notices_html()).replace('{NWB}', str(sum(1 for f in _glob.glob(os.path.join(ROOT, '_tools', 'workbooks', '*.json')) if json.load(open(f, encoding='utf-8'))['date'] <= TODAY))), (), '/',
     extra_ld=[{"@context": "https://schema.org", "@type": "WebSite", "name": "리카수니 자료실",  # 검색 결과 사이트 이름
                "alternateName": ["리카수니", "Likasuni"], "url": SITE + '/'}])

# ---------- 문법 워크북 (_tools/workbooks/<slug>.json → /workbook/<slug>/, 2026-11-29 원장님) ----------
# 네이버 문법 연재 글의 수업용 워크북. 페이지엔 개념 정리·문제 미리보기를 공개(검색·광고), PDF 는 카카오 회원 하루 1개(문법·어휘·학원문법자료 각각, 2026-12-01~) 카톡 받기
# (#wb-req → lib.js wbRequest → 함수 note-request kind 'wb'). PDF 는 드라이브 비공개 '기타자료/문법 워크북/<stem>_워크북.pdf' (어휘는 '기타자료/어휘 워크북/어휘_…_워크북.pdf')
WB_CSS = _re.sub(r'\s+', ' ', """
.wb-tbl{width:100%;border-collapse:collapse;margin:8px 0 6px;font-size:.93rem}
.wb-tbl th{background:var(--navy);color:#fff;padding:8px 10px;text-align:left;font-weight:700}
.wb-tbl td{border:1px solid var(--line);padding:8px 10px;vertical-align:middle;line-height:1.5}
.wb-tbl tr:nth-child(even) td{background:#f8fafc} .wb-tbl td:first-child{font-weight:700;color:var(--navy-d)}
.wb-tbl .en{font-family:Georgia,'Times New Roman',serif;font-size:1rem} .wb-tbl .ko{display:block;color:var(--muted);font-size:.84rem}
.wb-tbl b.k{color:#dc2626}
@media(max-width:640px){.wb-tbl{font-size:.86rem}.wb-tbl th,.wb-tbl td{padding:6px 7px}}
.wb-pack{display:flex;flex-wrap:wrap;align-items:center;gap:10px 16px;background:#eef4ff;border:1px solid #c9d6f5;border-radius:12px;padding:12px 16px;margin:12px 0 4px}
.wb-pack ul{margin:0;padding-left:18px;flex:1 1 260px} .wb-pack li{margin:2px 0}
.wb-tip{border:1.5px dashed #f3d48a;background:#fffaf0;border-radius:12px;padding:12px 16px;margin:10px 0}
.wb-tip b{color:#92400e}
.wb-cards{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:1fr 1fr;gap:12px}
.wb-cards a{display:block;height:100%;border:1px solid var(--line);border-radius:12px;padding:14px 16px;background:#fff;color:inherit;text-decoration:none}
.wb-cards a:hover{border-color:#c9d6f5;box-shadow:0 2px 8px rgba(30,58,138,.08)} .wb-cards a:hover b{text-decoration:underline}
.wb-cards small{color:var(--muted);font-size:.78rem} .wb-cards b{display:block;color:var(--navy-d);font-size:1.02rem;margin:3px 0} .wb-cards span{color:#475569;font-size:.9rem}
@media(max-width:640px){.wb-cards{grid-template-columns:1fr}}
.wb-search{display:flex;gap:8px;margin:0 0 10px}
.wb-search input{flex:1;min-width:0;font-size:1rem;padding:12px 14px;border:1.5px solid #c9d6f5;border-radius:10px;outline:none}
.wb-search input:focus{border-color:var(--navy)}
.wb-chips{display:flex;flex-wrap:wrap;gap:6px;margin:0 0 12px}
.wb-chips button{font:inherit;font-size:.82rem;font-weight:700;padding:5px 11px;border-radius:999px;border:1px solid #c9d6f5;background:#eef4ff;color:var(--navy);cursor:pointer}
.wb-chips button.on{background:var(--navy);color:#fff;border-color:var(--navy)}
.wb-list{list-style:none;margin:0;padding:0;border-top:1px solid var(--line)}
.wb-list li{border-bottom:1px solid var(--line)}
.wb-list a{display:flex;align-items:center;gap:12px;padding:12px 4px;color:inherit;text-decoration:none}
.wb-list a:hover b{text-decoration:underline}
.wb-list .no{flex:none;width:30px;color:var(--muted);font-size:.85rem;text-align:right}
.wb-list .tx{flex:1;min-width:0} .wb-list b{display:block;color:var(--navy-d);font-size:1rem}
.wb-list small{display:block;color:var(--muted);font-size:.84rem;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.wb-list .tg{flex:none;display:flex;gap:4px} .wb-list .tg i{font-style:normal;font-size:.74rem;padding:2px 8px;border-radius:999px;background:#f1f5f9;color:#475569}
.wb-list .go{flex:none;font-size:.8rem;font-weight:700;color:#14532d;background:#e8f5ee;border-radius:8px;padding:4px 9px}
@media(max-width:640px){.wb-list .tg{display:none}}
.wb-empty{display:none;padding:16px 4px;color:var(--muted)}
.wb-ask{margin-top:16px;border:2px dashed #c9d6f5}.wb-ask-home{padding:16px 18px;border-radius:14px}.wb-ask-home h2{font-size:1.05rem}.wa-cats{display:flex;gap:6px;margin:4px 0 10px}.wa-cats button{border:1.5px solid #c9d6f5;background:#fff;border-radius:999px;padding:6px 14px;font-weight:700;cursor:pointer;color:var(--navy-d)}.wa-cats button.on{background:var(--navy);border-color:var(--navy);color:#fff}.wb-ask h2{margin-top:0}.wb-ask .row{display:flex;gap:8px;flex-wrap:wrap}.wb-ask input{flex:1 1 220px;min-width:0;font-size:1rem;padding:11px 14px;border:1.5px solid #c9d6f5;border-radius:10px}
.wb-cols{display:grid;grid-template-columns:1.35fr 1fr;gap:8px 28px;align-items:start}
.wb-col{min-width:0}.wb-col h2{display:flex;align-items:baseline;gap:8px;font-size:1.05rem;margin:4px 0 8px;color:var(--navy-d)}.wb-col h2 small{color:var(--muted);font-weight:600;font-size:.8rem}
.wb-col .wb-list .tg i+i{display:none}
@media(max-width:760px){.wb-cols{grid-template-columns:1fr}.wb-col+.wb-col{margin-top:14px}}
.mm{max-width:none}
.wb-pv{display:flex;gap:10px;align-items:flex-end}
.wb-pv a{display:block;width:104px;border:1px solid #c9d6f5;border-radius:6px;overflow:hidden;background:#fff;box-shadow:0 2px 8px rgba(30,58,138,.12);text-decoration:none}
.wb-pv a:hover{transform:translateY(-2px)} .wb-pv img{display:block;width:100%;height:auto}
.wb-pv small{display:block;text-align:center;font-size:.72rem;font-weight:700;color:var(--navy);padding:3px 0;background:#eef4ff}
.wb-pack .wb-go{display:flex;flex-direction:column;align-items:center;gap:8px}
""").strip()
# 복사 버튼 공통 (번역 탭에서 시작, 2026-12-08 문법·어휘 워크북에도)
import html as _html
TR_CSS = _re.sub(r'\s+', ' ', """
.tr-tbl td.cp,.tr-tbl th.cp{width:64px;text-align:center}
.tr-tbl .bad{color:#b91c1c} .tr-tbl .bad::after{content:" (X)";font-weight:700}
.tr-tbl .ex{display:block;margin-top:4px;font-size:.86rem;font-weight:400;color:#475569}
.tr-cp{font:inherit;font-size:.8rem;font-weight:700;padding:5px 10px;border-radius:8px;border:1px solid #9cc9e6;background:#e9f5fc;color:#0074b5;cursor:pointer;white-space:nowrap}
.tr-cp:hover{background:#d6edfa} .tr-cp.ok{background:#0074b5;border-color:#0074b5;color:#fff}
.tr-all{border:1px solid #cfe6f5;border-radius:12px;background:#f7fbfe;padding:14px 16px}
.tr-all pre{margin:10px 0 12px;padding:12px 14px;background:#fff;border:1px solid var(--line);border-radius:10px;font-size:.86rem;line-height:1.7;white-space:pre-wrap;word-break:keep-all;overflow-wrap:anywhere}
.tr-all .tr-cp{font-size:.92rem;padding:9px 16px}
@media(max-width:480px){.tr-tbl td.cp,.tr-tbl th.cp{width:40px;padding-left:4px;padding-right:4px}.tr-tbl td .tr-cp{padding:4px 6px;font-size:.72rem}}
""").strip()
TR_JS = ('<script>(function(){function cp(t,b){function ok(){var o=b.textContent;b.textContent="복사됨";b.classList.add("ok");setTimeout(function(){b.textContent=o;b.classList.remove("ok")},1500);'
         'try{gtag("event","tr_copy",{kind:b.dataset.k||"row"})}catch(e){}}'
         'if(navigator.clipboard&&window.isSecureContext){navigator.clipboard.writeText(t).then(ok,function(){fb()})}else fb();'
         'function fb(){var a=document.createElement("textarea");a.value=t;a.style.position="fixed";a.style.opacity="0";document.body.appendChild(a);a.select();try{document.execCommand("copy");ok()}catch(e){}document.body.removeChild(a)}}'
         'document.querySelectorAll(".tr-cp").forEach(function(b){b.addEventListener("click",function(){var t=b.dataset.t;if(b.dataset.from){t=document.getElementById(b.dataset.from).textContent}cp(t,b)})})})();</script>')
def _plain(x):  # 표 칸(문자열·{en,ko}) → 복사용 글자 (태그 빼고)
    if isinstance(x, dict): x = x.get('en', '') + (f" ({x['ko']})" if x.get('ko') else '')
    return _html.unescape(_re.sub(r'<[^>]+>', '', str(x))).strip()
def wb_copy_line(row):  # 워크북 표 한 줄 복사 (2026-12-08 원장님: 번역처럼 복사 버튼): '형태 → 뜻 · 예문 (해석)'
    t = [_plain(c) for c in row]
    return f'{t[0]} → {t[1]}' + (f' · {t[2]}' if len(t) > 2 and t[2] else '')
def wb_note(w):  # 분석노트용 전체 복사: 어휘는 V 줄, 문법은 S 줄
    tag = 'V' if w.get('cat') == 'vocab' else 'S'
    return '\n'.join(f'{tag} {_plain(r[0])}: {_plain(r[1])}' for sec in w['sections'] for r in sec['rows'] if len(r) > 1)
WBS = []
_wd = os.path.join(ROOT, '_tools', 'workbooks')
# 매일 아침 예약 작업(코코스 문법 블로그 연재)이 드라이브 '기타자료/문법 워크북/_페이지/'에 올린 페이지 json 을 가져와요
# (이 Mac 의 구글 드라이브 폴더, 새벽 3:07 sync 빌드 때 → 새 파일은 run.sh 가 커밋·배포). 다른 곳에서 빌드하면 폴더가 없어서 건너뜀
import glob as _glob
_WBD = [os.path.expanduser(f'~/Library/CloudStorage/GoogleDrive-*/내 드라이브/깃허브 홈페이지 자료실/기타자료/{x}/_페이지') for x in ('문법 워크북', '어휘 워크북')]  # 어휘 워크북 폴더 따로 (2026-11-30)
for _src in [f for d in _WBD for f in _glob.glob(d + '/*.json')]:
    try:
        _raw = open(_src, 'rb').read(); _w = json.loads(_raw.decode('utf-8'))
        _dst = os.path.join(_wd, _re.sub(r'[^a-z0-9-]', '', _w['slug']) + '.json')
        if _w.get('slug') and _w.get('stem') and (not os.path.exists(_dst) or open(_dst, 'rb').read() != _raw):
            os.makedirs(_wd, exist_ok=True); open(_dst, 'wb').write(_raw)
    except Exception as _ex:
        print('워크북 json 건너뜀', os.path.basename(_src), _ex)
for _src in [f for d in _WBD for f in _glob.glob(d + '/*-p[12].webp')]:
    _dst = os.path.join(_wd, 'img', os.path.basename(_src))  # 미리보기 그림 (1·2쪽)
    if not os.path.exists(_dst):
        os.makedirs(os.path.dirname(_dst), exist_ok=True); shutil.copyfile(_src, _dst)
for f in sorted(os.listdir(_wd)) if os.path.isdir(_wd) else []:
    if f.endswith('.json'):
        w = json.load(open(os.path.join(_wd, f), encoding='utf-8'))
        if w['date'] <= TODAY: WBS.append(w)
WBS.sort(key=lambda w: (w['date'], w['slug']), reverse=True)
def wb_card(w):
    return (f'<li><a href="/workbook/{w["slug"]}/"><small>{w["date"][5:].replace("-", ".")} · {e(w["level"])} · {e(w["pack_short"])}</small>'
            f'<b>{e(w["name"])} 워크북</b><span>{e(w["sub"])}</span></a></li>')
def wb_cell(c):
    if isinstance(c, dict): return f'<span class="en">{c["en"]}</span><span class="ko">{e(c["ko"])}</span>'
    return c
def _wpv(w):  # 미리보기 그림 (_tools/workbooks/img/<slug>-p1·p2.webp → /workbook/<slug>/images/p1·p2.webp)
    srcs = [os.path.join(_wd, 'img', f'{w["slug"]}-p{i}.webp') for i in (1, 2)]
    if not all(os.path.exists(x) for x in srcs): return False
    d = os.path.join(ROOT, 'workbook', w['slug'], 'images'); os.makedirs(d, exist_ok=True)
    for i, x in enumerate(srcs, 1): shutil.copyfile(x, os.path.join(d, f'p{i}.webp'))
    return True
def wb_row(i, w):  # 목록 한 줄 (2026-11-29 원장님: 목록형 + 검색)
    srch = ' '.join([w['name'], w['sub'], w.get('title', ''), '어휘' if w.get('cat') == 'vocab' else '문법'] + w.get('tags', []) + w.get('keywords', [])).lower()
    return (f'<li data-s="{e(srch)}"><a href="/workbook/{w["slug"]}/"><span class="no">{i}</span><span class="tx"><b>{e(w["name"])}</b>'
            f'<small>{e(w["sub"])}</small></span><span class="tg">' + ''.join(f'<i>{e(t)}</i>' for t in w.get('tags', [])[:2]) + '</span><span class="go">PDF</span></a></li>')
for w in WBS:
    url = f'/workbook/{w["slug"]}/'
    LASTMOD[url] = w.get('updated', w['date'])
    PUB[url] = w['date']
    h = [f'<style>{MEMO_CSS}{WB_CSS}{TR_CSS}</style><article class="mm card">',
         '<div class="mm-tags"><span class="mm-tag bk">' + ('어휘 워크북' if w.get('cat') == 'vocab' else '문법 워크북') + '</span>' + ''.join(f'<span class="mm-tag">{e(t)}</span>' for t in [w['level']] + w.get('tags', [])) + '</div>',
         f'<h1>{e(w["h1"])}</h1><p class="sub">{e(w["sub"])}</p>',
         f'<div class="mm-one"><small>한 줄 결론</small>{w["one"]}</div>',
         '<div class="wb-pack"><ul>' + ''.join(f'<li>{e(x)}</li>' for x in w['pack']) + '</ul>'
         + ('<div class="wb-pv">' + ''.join(f'<a href="images/p{i}.webp" target="_blank" rel="noopener" title="크게 보기"><img src="images/p{i}.webp" width="640" height="905" loading="lazy" alt="{e(w["name"])} 워크북 미리보기 {i}쪽"><small>{("어휘 정리" if w.get("cat") == "vocab" else "개념 정리") if i == 1 else "연습문제"} </small></a>' for i in (1, 2)) + '</div>' if _wpv(w) else '')
         + '<div class="wb-go"><a class="btn btn-gold btn-sm" href="#wb-req">워크북 PDF 받기</a></div></div>'
         + (f'<p style="margin:10px 0 0"><a href="{e(w["link"]["href"])}"><b>{e(w["link"]["label"])} →</b></a></p>' if w.get('link') else '')]  # 어휘 워크북: 그 회차 해설로 (2026-11-30)
    for sec in w['sections']:
        h.append(f'<h2>{e(sec["h"])}</h2>' + (f'<p>{sec["body"]}</p>' if sec.get('body') else '')
                 + '<table class="wb-tbl tr-tbl"><thead><tr>' + ''.join(f'<th>{e(x)}</th>' for x in sec['head']) + '<th class="cp">복사</th></tr></thead><tbody>'
                 + ''.join('<tr>' + ''.join(f'<td>{wb_cell(c)}</td>' for c in row) + f'<td class="cp"><button type="button" class="tr-cp" data-t="{e(wb_copy_line(row))}">복사</button></td></tr>' for row in sec['rows']) + '</tbody></table>'
                 + ('<div class="wb-tip"><b>구별 요령</b><ul style="margin:6px 0 0;padding-left:18px">' + ''.join(f'<li>{e(x)}</li>' for x in sec['tips']) + '</ul></div>' if sec.get('tips') else ''))  # 혼동 어휘 (2026-11-30)
    h.append(ad(True) + '</article>')  # 개념 정리 상자 맨 아래 (받기 버튼과 떨어진 자리)
    h.append('<section class="mm card" style="margin-top:16px"><h2 style="margin-top:0">워크북 문제 미리보기</h2>'
             f'<p class="muted">워크북 {e(w["pack_short"])} 중 일부예요. 전체 문제와 정답·해설은 PDF에 있어요.</p>'
             + ''.join(f'<div class="mm-q"><p>{i + 1}. {q["q"]}</p><details><summary>정답 보기</summary><p>{q["a"]}</p></details></div>' for i, q in enumerate(w['preview']))
             + (f'<div class="wb-tip"><b>수업에서 가장 많이 틀리는 부분</b><br>{w["tip"]}</div>' if w.get('tip') else '') + '</section>')
    _nt = wb_note(w)
    if _nt:
        h.append(f'<section class="mm card" style="margin-top:16px"><h2 style="margin-top:0">분석노트용 전체 복사</h2><div class="tr-all">'
                 f'<p style="margin:0">이 워크북 표의 {"단어와 뜻을 어휘 칸(V 줄)" if w.get("cat") == "vocab" else "형태와 뜻을 구문 줄(S 줄)"} 형식으로 한 번에 복사해요. 표의 [복사]는 한 줄씩 복사해요.</p>'
                 f'<pre id="wb-all-{e(w["slug"])}">{e(_nt)}</pre>'
                 f'<button type="button" class="tr-cp" data-k="wb_all" data-from="wb-all-{e(w["slug"])}">분석노트용 전체 복사</button></div></section>')
    h.append(f'<section class="mm card" id="wb-req" data-wb="{e(w["stem"])}" data-title="{e(w["name"])}" style="margin-top:16px"><h2>{e(w["name"])} 워크북 PDF 받기</h2><p class="muted">불러오는 중...</p></section>')
    if w.get('faq'):
        h.append('<section class="mm card" style="margin-top:16px"><h2 style="margin-top:0">자주 묻는 질문</h2><div class="faq">'
                 + ''.join(f'<details><summary>{e(q["q"])}</summary><p>{e(q["a"])}</p></details>' for q in w['faq']) + '</div></section>')
    _voc = w.get('cat') == 'vocab'; _lp, _ln = ('/vocab/', '어휘 워크북') if _voc else ('/workbook/', '문법 워크북')  # 문법·어휘 메뉴 따로 (2026-11-30)
    others = sorted([x for x in WBS if x is not w and (x.get('cat') == 'vocab') == _voc], key=lambda x: abs(x.get('no', 999) - w.get('no', 999)))[:4]  # 같은 종류, 번호가 가까운 워크북
    others.sort(key=lambda x: x.get('no', 999))
    if others:
        h.append(f'<section class="mm card" style="margin-top:16px"><h2 style="margin-top:0">다른 {_ln} <a href="{_lp}" style="font-size:.85rem;font-weight:700">전체 목록·검색 →</a></h2><ul class="wb-list">' + ''.join(wb_row(x.get('no', ''), x) for x in others) + '</ul></section>')
    ld = [{"@context": "https://schema.org", "@type": "Article", "headline": w['h1'], "description": w['desc'], "datePublished": w['date'],
           "dateModified": LASTMOD[url], "inLanguage": "ko", "author": {"@type": "Person", "name": "리카수니"},
           "publisher": {"@type": "Organization", "name": "리카수니 자료실"}, "keywords": ', '.join(w.get('keywords', [])), "mainEntityOfPage": SITE + url}]
    if w.get('faq'):
        ld.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q['q'], "acceptedAnswer": {"@type": "Answer", "text": q['a']}} for q in w['faq']]})
    h.append(TR_JS)
    page(url, f'{w["title"]} | 리카수니 자료실', w['desc'], ''.join(h),
         [('/', '홈'), (_lp, _ln), (url, w['name'])], _lp, comments=(f'wb-{w["slug"]}', f'{w["name"]} 워크북'), extra_ld=ld, og_type='article')
# 문법 워크북 /workbook/ · 어휘 워크북 /vocab/ — 메뉴·목록·검색을 따로 (2026-11-30 원장님). 어휘 상세 주소는 /workbook/<slug>/ 그대로
WBS_SORTED = sorted(WBS, key=lambda w: (w.get('no', 999), w['date']))
WB_G = [w for w in WBS_SORTED if w.get('cat') != 'vocab']
WB_V = [w for w in WBS_SORTED if w.get('cat') == 'vocab']
WB_TAGS = []
for w in WB_G:
    for t in w.get('tags', [])[:1]:  # 칩은 워크북마다 첫 태그(문법 분류)만, 나머지 태그·키워드는 검색으로
        if t not in WB_TAGS: WB_TAGS.append(t)
def _vwords(w):  # 어휘 워크북에 든 단어 (단어 하나로 검색, 2026-11-30): sections 표 첫 칸 'rise (rose-risen)' → 'rise'
    return [_re.sub(r'\s*\(.*', '', r[0]).strip() for sec in w.get('sections', []) for r in sec['rows']]
def vocab_row(i, w):
    ws = _vwords(w)
    pairs = ' · '.join(f'{a}/{b}' for a, b in zip(ws[::2], ws[1::2]))
    srch = ' '.join([w['name'], w['sub'], w.get('title', '')] + ws + [str(r[1]) for sec in w.get('sections', []) for r in sec['rows']] + w.get('tags', []) + w.get('keywords', [])).lower()
    return (f'<li data-s="{e(srch)}"><a href="/workbook/{w["slug"]}/"><span class="no">{i}</span><span class="tx"><b>{e(w["name"])}</b>'
            f'<small>{e(pairs)}</small></span><span class="go">PDF</span></a></li>')
WB_JS = '''<script>(function(){var q=document.getElementById('wb-q'),items=[].slice.call(document.querySelectorAll('.wb-list li')),em=document.getElementById('wb-empty'),cs=[].slice.call(document.querySelectorAll('.wb-chips button'));
function run(){var v=q.value.trim().toLowerCase().replace(/\s+/g,' '),n=0;items.forEach(function(li){var ok=!v||v.split(' ').every(function(w){return li.dataset.s.indexOf(w)>-1});li.style.display=ok?'':'none';if(ok)n++});em.style.display=n?'none':'block';cs.forEach(function(b){b.classList.toggle('on',b.dataset.t.toLowerCase()===v)})}
q.addEventListener('input',run);cs.forEach(function(b){b.onclick=function(){q.value=q.value.trim().toLowerCase()===b.dataset.t.toLowerCase()?'':b.dataset.t;run()}});
var p=new URLSearchParams(location.search).get('q');if(p){q.value=p;run()}})();</script>'''
def WB_ASK(cat):  # 워크북 만들어 주세요 요청 (2026-11-30 원장님): 회원이 원하는 문법·단어 → 하루 2번 제작 → 완성되면 카톡 (lib.js wbAsk, note-request kind 'wbreq')
    g = cat == 'grammar'
    return (f'<section class="card wb-ask" id="wb-ask" data-cat="{cat}"><h2>원하는 {"문법" if g else "단어"} 워크북 요청하기</h2>'
            f'<p class="muted">찾는 워크북이 없으면 {"문법 이름" if g else "헷갈리는 단어"}을 적어 주세요. 원장님이 확인한 뒤 워크북을 만들어 올리고, 완성되면 <b>카카오톡으로 보내 드려요</b>. '
            f'(카카오 로그인 · {"문법" if g else "어휘"} 요청 하루 1개)</p><p class="muted">불러오는 중...</p></section>')
_WB_HERO = '페이지에서 정리와 문제 일부를 보고, PDF는 카카오 로그인 후 카톡으로 받아요 (<b>하루 문법 1개 · 어휘 1개 · 학원문법자료 1개, 모두 3개</b>).'
page('/workbook/', '문법 워크북 PDF – 중·고등 영어 어법 개념 정리·연습문제·정답 해설 | 리카수니 자료실',
     '리카수니 원장이 수업에서 쓰는 중·고등 영어 문법 워크북 PDF. 사역동사·지각동사 등 헷갈리는 어법을 개념 정리와 연습문제 20문항, 정답·해설로 정리했어요. 카카오 로그인 후 하루 1개 카톡으로 받아요.',
     f'<style>{MEMO_CSS}{WB_CSS}</style><section class="hero"><h1>문법 워크북</h1><p>수업에서 바로 쓰는 중·고등 영어 문법 워크북이에요. 개념 정리 → 연습문제 → 정답·해설 순서로 A4에 정리했어요. ' + _WB_HERO
     + ' 헷갈리는 단어는 <a href="/vocab/"><b>어휘 워크북</b></a>에 있어요.</p></section>'
     + (f'<div class="card mm"><div class="wb-search"><input id="wb-q" type="search" placeholder="문법 검색 (예: used to, 사역동사, to부정사)" aria-label="문법 워크북 검색"></div>'
        + '<div class="wb-chips">' + ''.join(f'<button type="button" data-t="{e(t)}">{e(t)}</button>' for t in WB_TAGS) + '</div>'
        + f'<p class="meta" style="margin:0 0 6px">전체 {len(WB_G)}개 · 이름을 누르면 개념 정리와 문제 미리보기, PDF 받기가 있어요 표 내용은 <b>[복사]</b> 버튼으로 분석노트에 바로 붙여 쓸 수 있어요.</p>'
        + '<ul class="wb-list">' + ''.join(wb_row(i + 1, w) for i, w in enumerate(WB_G)) + '</ul>'
        + '<p class="wb-empty" id="wb-empty">찾는 문법 워크북이 아직 없어요. 아래 <a href="#wb-ask"><b>워크북 요청하기</b></a>에 필요한 문법을 적어 주시면 만들어서 카톡으로 보내 드려요.</p></div>' + WB_JS + WB_ASK('grammar')
        if WB_G else '<div class="card"><p class="muted">곧 첫 워크북이 올라와요.</p></div>'),
     [('/', '홈'), ('/workbook/', '문법 워크북')], '/workbook/')
page('/vocab/', '어휘 워크북 PDF – 헷갈리는 영어 단어(혼동 어휘) 정리·연습문제·정답 해설 | 리카수니 자료실',
     '리카수니 원장이 수업에서 쓰는 영어 혼동 어휘 워크북 PDF. adapt/adopt, affect/effect, rise/raise, lie/lay처럼 헷갈리는 짝을 뜻·예문·구별 요령과 연습문제 20문항, 정답·해설로 정리했어요. 단어 하나로 검색할 수 있어요.',
     f'<style>{MEMO_CSS}{WB_CSS}</style><section class="hero"><h1>어휘 워크북</h1><p>철자는 비슷한데 뜻이 다른 영어 단어를 <b>짝으로</b> 모은 워크북이에요. 뜻·예문·구별 요령 → 연습문제 → 정답·해설 순서로 A4에 정리했어요. ' + _WB_HERO + '</p></section>'
     + (f'<div class="card mm"><div class="wb-search"><input id="wb-q" type="search" placeholder="단어 검색 (예: adapt, lie, affect, 민감한)" aria-label="어휘 워크북 단어 검색"></div>'
        + f'<p class="meta" style="margin:0 0 6px">전체 {len(WB_V)}개 · 영어 단어나 우리말 뜻으로 찾을 수 있어요. 이름을 누르면 짝별 정리와 PDF 받기가 있어요 표 내용은 <b>[복사]</b> 버튼으로 분석노트에 바로 붙여 쓸 수 있어요.</p>'
        + '<ul class="wb-list">' + ''.join(vocab_row(i + 1, w) for i, w in enumerate(WB_V)) + '</ul>'
        + '<p class="wb-empty" id="wb-empty">이 단어가 든 어휘 워크북이 아직 없어요. 아래 <a href="#wb-ask"><b>워크북 요청하기</b></a>에 헷갈리는 단어를 적어 주시면 만들어서 카톡으로 보내 드려요.</p></div>' + WB_JS + WB_ASK('vocab')
        if WB_V else '<div class="card"><p class="muted">곧 첫 어휘 워크북이 올라와요.</p></div>'),
     [('/', '홈'), ('/vocab/', '어휘 워크북')], '/vocab/')

# ---------- 학원문법자료 /academy/ (2026-12-01 원장님: 워크북 메뉴 세 번째 탭) ----------
# 목록은 _tools/academy/materials.json 한 파일 ([{id, date, name, sub, level, tags, desc, files:[{part, file}]}], date 가 미래면 그날 공개).
# PDF 는 드라이브 비공개 '기타자료/학원문법자료/<file>' (Apps Script 가 매시간 비공개로 맞춤). 받기는 카카오 회원 하루 1개:
# lib.js acadRequest → 함수 note-request kind 'acad' → /academy/list.json 에서 파일 이름을 읽어 드라이브에서 찾고 24시간 /get/?t= 링크를 카톡으로.
# 하루 1개는 함수 + DB 트리거(_tools/sql/2026-12-01_note_orders_kind_acad.sql)가 막아요. 드라이브 파일 id 는 공개 파일에 쓰지 않아요.
_acf = os.path.join(ROOT, '_tools', 'academy', 'materials.json')
ACAD = sorted([m for m in (json.load(open(_acf, encoding='utf-8')) if os.path.exists(_acf) else []) if m['date'] <= TODAY], key=lambda m: (m['date'], m['id']), reverse=True)
os.makedirs(os.path.join(ROOT, 'academy'), exist_ok=True)
open(os.path.join(ROOT, 'academy', 'list.json'), 'w', encoding='utf-8').write(json.dumps(
    [{'id': m['id'], 'name': m['name'], 'files': [{'part': f['part'], 'file': f['file']} for f in m['files']]} for m in ACAD], ensure_ascii=False))
AC_CSS = _re.sub(r'\s+', ' ', """
.ac-list{list-style:none;margin:0;padding:0;border-top:1px solid var(--line)}
.ac-list>li{display:flex;flex-wrap:wrap;align-items:center;gap:10px 16px;padding:16px 4px;border-bottom:1px solid var(--line);scroll-margin-top:80px}
.ac-list .tx{flex:1 1 320px;min-width:0} .ac-list b.nm{display:block;color:var(--navy-d);font-size:1.06rem}
.ac-list .sb{display:block;color:#475569;font-size:.9rem;margin-top:2px} .ac-list p{margin:6px 0 0;color:var(--muted);font-size:.88rem;line-height:1.55}
.ac-list .pt{display:flex;flex-wrap:wrap;gap:4px;margin-top:6px} .ac-list .pt i{font-style:normal;font-size:.74rem;font-weight:700;padding:2px 8px;border-radius:999px;background:#e9f5fc;color:#0074b5}
.ac-list .go{flex:none} .ac-out{flex:1 1 100%}
.ac-lim{background:#eef4ff;border:1px solid #c9d6f5;border-radius:12px;padding:12px 16px;margin:0 0 14px;font-size:.92rem}
""").strip()
def ac_row(m):
    return (f'<li id="{e(m["id"])}" data-mat="{e(m["id"])}" data-name="{e(m["name"])}"><div class="tx"><small class="meta">{m["date"][5:].replace("-", ".")} · {e(m["level"])}</small>'
            f'<b class="nm">{e(m["name"])}</b><span class="sb">{e(m["sub"])}</span><p>{e(m["desc"])}</p>'
            '<span class="pt">' + ''.join(f'<i>{e(f["part"])} PDF</i>' for f in m['files']) + '</span></div>'
            '<div class="go"><button type="button" class="btn btn-gold btn-sm ac-go" disabled>카톡으로 받기</button></div><div class="ac-out"></div></li>')
page('/academy/', '학원문법자료 PDF – 리카수니 원장이 학원 수업에서 쓰는 영어 문법 시험지·정답 | 리카수니 자료실',
     '이매동 코코스학원 리카수니 원장이 수업에서 실제로 쓰는 영어 문법 자료 PDF(시험지·정답). 중등 불규칙동사 테스트 등. 카카오 로그인 후 하루 1개 카톡으로 받아요.',
     f'<style>{MEMO_CSS}{WB_CSS}{AC_CSS}</style><section class="hero"><h1>학원문법자료</h1><p>리카수니 원장이 학원 수업에서 실제로 쓰는 문법 시험지와 정답이에요. '
     '카카오로 로그인하면 PDF를 <b>카카오톡 \'나와의 채팅\'</b>으로 보내 드려요 (<b>하루 1개</b>, 문법·어휘 워크북 각 1개와 따로 세서 워크북 메뉴는 모두 하루 3개).</p></section>'
     + ('<div class="card mm" id="ac-box"><div class="ac-lim"><b>하루 1개</b> · 자료 1개에 시험지와 정답이 함께 와요. 같은 자료는 그날 다시 받아도 세지 않아요. 한국 시간 자정에 다시 채워져요.</div>'
        + f'<p class="meta" style="margin:0 0 6px">전체 {len(ACAD)}개</p><ul class="ac-list">' + ''.join(ac_row(m) for m in ACAD) + '</ul>'
        + '<p class="muted" id="ac-login" style="margin:14px 0 0">불러오는 중...</p></div>'
        if ACAD else '<div class="card"><p class="muted">곧 첫 학원문법자료가 올라와요.</p></div>')
     + '<p class="mt"><a href="/workbook/"><b>문법 워크북</b></a> · <a href="/vocab/"><b>어휘 워크북</b></a>도 함께 보세요.</p>',
     [('/', '홈'), ('/academy/', '학원문법자료')], '/academy/')

# ---------- 난이도별 모의고사 /levels/ (2026-12-09 원장님: 워크북 메뉴 다섯 번째 탭) ----------
# 한 회차 독해 문항을 상·중·하로 나눈 문제지 PDF(4쪽, 답 정리표·정답 포함). 회차는 순차 단어학습과 같은 60개(_tools/seqwords.json), 파일 이름도 같은 꼴
# ('2026 6월 고3 순차 단어학습_학생용.pdf' → '2026 6월 고3 모의고사_상.pdf'). 드라이브 비공개 '기타자료/모의고사 난이도 시험지(요청)/<연도> 하중상 분할 모의고사/'
# 받기: 카카오 회원 하루 1개 (다른 자료와 따로) → lib.js seqRequest(…'lvl-req', 'lvl') → 함수 note-request kind 'lvl' → 24시간 /get/?t= 카톡. 목록 /levels/list.json (파일 이름만)
os.makedirs(os.path.join(ROOT, 'levels'), exist_ok=True)
with open(os.path.join(ROOT, 'levels', 'list.json'), 'w', encoding='utf-8') as _f:  # 함수 note-request(seqWords, kind 'lvl')가 읽는 목록 (파일 이름만, 드라이브 id 없음)
    json.dump([{'g': x['g'], 'y': x['y'], 'm': x['m'], 'files': x['files']} for x in LVL], _f, ensure_ascii=False, separators=(',', ':'))
page('/levels/', '고1·고2·고3 영어 모의고사 난이도별(상·중·하) 문제지 PDF 무료 | 리카수니 자료실',
     '전국연합학력평가·모의평가 영어 독해 문항을 난이도 하·중·상으로 나눈 문제지 PDF 무료. 답 정리표·정답 포함, 2022~2026년 고1·고2·고3. 리카수니 원장 제작, 카카오 회원 하루 1개.',
     f'<style>{MEMO_CSS}{WB_CSS}</style><section class="hero"><h1>난이도별 모의고사</h1><p>리카수니 원장이 영어 모의고사 한 회차를 <b>하·중·상</b> 세 묶음으로 나눈 문제지예요. '
     f'쉬운 유형부터 풀며 실력을 확인하고, 고난도 유형만 따로 모아 연습할 수 있어요. 2022~2026년 고1·고2·고3 {len(LVL)}개 회차, 회차마다 3개씩 있어요.</p></section>'
     + lvl_pick()
     + '<div class="card"><h2>이용 방법</h2><ul class="sum">'
       '<li>문제지 4쪽 끝에 <b>답 정리표(내 답 적기)</b>와 <b>정답</b>이 있어요. 풀고 나서 채점해 보세요.</li>'
       '<li>틀린 문항은 그 회차 영어 페이지의 <b>문항별 해설</b>로 확인할 수 있어요 (받은 화면에서 바로 이어져요).</li>'
       '<li>카카오 회원 하루 1개예요. 같은 자료는 그날 다시 받아도 세지 않아요. 한국 시간 자정에 다시 채워져요.</li>'
       '</ul></div>'
     + '<p class="mt"><a href="/words/"><b>순차 단어학습</b></a> · <a href="/english/"><b>영어 모의고사 자료받기</b></a>도 함께 보세요.</p>',
     [('/', '홈'), ('/levels/', '난이도별 모의고사')], '/levels/')

# ---------- 번역 /translate/ (2026-12-08 원장님: 워크북 메뉴 네 번째 탭) ----------
# 글 파일 _tools/translate/<slug>.json → /translate/<slug>/ (date 가 미래면 그날 공개). 로그인·PDF 없이 누구나 보고 복사.
# 칸: slug·date·kind(tech 기법 / topic 주제별 표현)·name·level·tags·title·h1·sub·desc·keywords·one·sections(h·body·head·rows)
#     ·exprs[{en, ko, ex, ex_ko, v}]·practice[{q, a}]·tip·memo(분석노트 S 줄)·faq.
# 예문은 모두 새로 쓴 문장 (수업 노트 원문·출처 이름 쓰지 않음). [복사]: 표현 한 줄 'en → ko', 글 아래 '분석노트용 전체 복사'는 content.txt 의 S·V 줄 형식.
_trd = os.path.join(ROOT, '_tools', 'translate')
TRS = sorted([json.load(open(os.path.join(_trd, f), encoding='utf-8')) for f in (sorted(os.listdir(_trd)) if os.path.isdir(_trd) else []) if f.endswith('.json')], key=lambda t: (t['date'], t['slug']), reverse=True)
TRS = [t for t in TRS if t['date'] <= TODAY]
TR_KIND = {'tech': '번역 기법', 'topic': '주제별 표현'}
def tr_cell(c):
    if isinstance(c, dict):
        if 'bad' in c: return f'<span class="bad">{e(c["bad"])}</span>'
        return f'<span class="en">{c["en"]}</span><span class="ko">{e(c["ko"])}</span>'
    return c
def tr_line(x): return f'{x["en"]} → {x["ko"]}'
def tr_note(t):  # 분석노트 content.txt 에 붙일 줄: S 기법 메모 + V 표현 줄
    return '\n'.join(([f'S {t["memo"]}'] if t.get('memo') else []) + [f'V {x.get("v") or x["en"]}: {x["ko"]}' for x in t['exprs']])
def tr_row(i, t):
    srch = ' '.join([t['name'], t['sub'], t.get('title', ''), TR_KIND.get(t.get('kind'), '')] + t.get('tags', []) + t.get('keywords', [])
                    + [x['en'] for x in t['exprs']] + [x['ko'] for x in t['exprs']]).lower()
    return (f'<li data-s="{e(srch)}"><a href="/translate/{t["slug"]}/"><span class="no">{i}</span><span class="tx"><b>{e(t["name"])}</b>'
            f'<small>{e(t["sub"])}</small></span><span class="tg"><i>{e(TR_KIND.get(t.get("kind"), "번역"))}</i>' + ''.join(f'<i>{e(x)}</i>' for x in t.get('tags', [])[:1]) + f'</span><span class="go">{"PDF" if t.get("stem") else "보기"}</span></a></li>')
def _tpv(t):  # 번역 워크북 미리보기 (_tools/translate/img/<slug>-p1·p2.webp → /translate/<slug>/images/, 2026-12-08)
    srcs = [os.path.join(ROOT, '_tools', 'translate', 'img', f'{t["slug"]}-p{i}.webp') for i in (1, 2)]
    if not all(os.path.exists(x) for x in srcs): return False
    d = os.path.join(ROOT, 'translate', t['slug'], 'images'); os.makedirs(d, exist_ok=True)
    for i, x in enumerate(srcs, 1): shutil.copyfile(x, os.path.join(d, f'p{i}.webp'))
    return True
def tr_pack(t):  # 번역 워크북 PDF 구성 (tr_gen.py 와 같게)
    nb = sum(1 for s in t.get('sections', []) for r in s['rows'] for c in r if isinstance(c, dict) and 'bad' in c)
    nq = len(t['exprs']) + len(t.get('practice', [])) + min(nb, 4)
    return [f'1쪽 비교·정리 표 (직역 vs 자연스러운 번역)', f'2쪽 핵심 표현 {len(t["exprs"])}개 (예문·해석)',
            f'3쪽 연습문제 {nq}문항 (뜻 쓰기 · 직접 번역 · 어색한 번역 고쳐 쓰기)', '4쪽 정답과 모범 번역'], nq
for t in TRS:
    url = f'/translate/{t["slug"]}/'
    LASTMOD[url] = t.get('updated', t['date']); PUB[url] = t['date']
    h = [f'<style>{MEMO_CSS}{WB_CSS}{TR_CSS}</style><article class="mm card">',
         f'<div class="mm-tags"><span class="mm-tag bk">번역</span><span class="mm-tag">{e(TR_KIND.get(t.get("kind"), "번역"))}</span>' + ''.join(f'<span class="mm-tag">{e(x)}</span>' for x in [t['level']] + t.get('tags', [])) + '</div>',
         f'<h1>{e(t["h1"])}</h1><p class="sub">{e(t["sub"])}</p>',
         f'<div class="mm-one"><small>한 줄 결론</small>{t["one"]}</div>']
    if t.get('stem'):  # 번역 워크북 PDF (2026-12-08 원장님: 문법·어휘처럼 카톡으로 받기)
        _pk, _ = tr_pack(t)
        h.append('<div class="wb-pack"><ul>' + ''.join(f'<li>{e(x)}</li>' for x in _pk) + '</ul>'
                 + ('<div class="wb-pv">' + ''.join(f'<a href="images/p{i}.webp" target="_blank" rel="noopener" title="크게 보기"><img src="images/p{i}.webp" width="640" height="905" loading="lazy" alt="{e(t["name"])} 번역 워크북 미리보기 {i}쪽"><small>{"비교·정리" if i == 1 else "핵심 표현"}</small></a>' for i in (1, 2)) + '</div>' if _tpv(t) else '')
                 + '<div class="wb-go"><a class="btn btn-gold btn-sm" href="#wb-req">번역 워크북 PDF 받기</a></div></div>')
    for sec in t.get('sections', []):
        h.append(f'<h2>{e(sec["h"])}</h2>' + (f'<p>{sec["body"]}</p>' if sec.get('body') else '')
                 + '<table class="wb-tbl tr-tbl"><thead><tr>' + ''.join(f'<th>{e(x)}</th>' for x in sec['head']) + '</tr></thead><tbody>'
                 + ''.join('<tr>' + ''.join(f'<td>{tr_cell(c)}</td>' for c in row) + '</tr>' for row in sec['rows']) + '</tbody></table>')
    h.append(f'<h2>{e(t.get("exprs_h", "번역 표현 모음"))}</h2><p>[복사]를 누르면 <b>영어 표현 → 자연스러운 해석</b> 한 줄이 복사돼요.</p>'
             '<table class="wb-tbl tr-tbl"><thead><tr><th>영어 표현</th><th>자연스러운 해석</th><th class="cp">복사</th></tr></thead><tbody>'
             + ''.join(f'<tr><td><b>{e(x["en"])}</b>' + (f'<span class="ex">{e(x["ex"])}<br>{e(x.get("ex_ko", ""))}</span>' if x.get('ex') else '')
                       + f'</td><td>{e(x["ko"])}</td><td class="cp"><button type="button" class="tr-cp" data-t="{e(tr_line(x))}">복사</button></td></tr>' for x in t['exprs'])
             + '</tbody></table>')
    h.append(ad(True) + '</article>')  # 설명 상자 맨 아래 1개 (워크북과 같은 자리)
    if t.get('practice'):
        h.append('<section class="mm card" style="margin-top:16px"><h2 style="margin-top:0">직접 번역해 보기</h2>'
                 '<p class="muted">먼저 직접 옮겨 본 뒤 [정답 보기]로 자연스러운 번역과 비교해 보세요.</p>'
                 + ''.join(f'<div class="mm-q"><p>{i + 1}. {e(q["q"])}</p><details><summary>정답 보기</summary><p>{e(q["a"])}</p></details></div>' for i, q in enumerate(t['practice']))
                 + (f'<div class="wb-tip"><b>수업에서 가장 많이 틀리는 부분</b><br>{t["tip"]}</div>' if t.get('tip') else '') + '</section>')
    h.append(f'<section class="mm card" style="margin-top:16px"><h2 style="margin-top:0">분석노트용 전체 복사</h2><div class="tr-all">'
             '<p style="margin:0">이 글의 기법 메모(S 줄)와 표현(V 줄)을 분석노트 형식 그대로 한 번에 복사해요. 구문 줄과 어휘 칸에 붙여 쓰세요.</p>'
             f'<pre id="tr-all-{e(t["slug"])}">{e(tr_note(t))}</pre>'
             f'<button type="button" class="tr-cp" data-k="all" data-from="tr-all-{e(t["slug"])}">분석노트용 전체 복사</button></div></section>')
    if t.get('stem'):
        h.append(f'<section class="mm card" id="wb-req" data-wb="{e(t["stem"])}" data-title="{e(t["name"])} 번역" style="margin-top:16px"><h2>{e(t["name"])} 번역 워크북 PDF 받기</h2><p class="muted">불러오는 중...</p></section>')
    if t.get('faq'):
        h.append('<section class="mm card" style="margin-top:16px"><h2 style="margin-top:0">자주 묻는 질문</h2><div class="faq">'
                 + ''.join(f'<details><summary>{e(q["q"])}</summary><p>{e(q["a"])}</p></details>' for q in t['faq']) + '</div></section>')
    others = [x for x in TRS if x is not t][:4]
    if others:
        h.append('<section class="mm card" style="margin-top:16px"><h2 style="margin-top:0">다른 번역 글 <a href="/translate/" style="font-size:.85rem;font-weight:700">전체 목록·검색 →</a></h2><ul class="wb-list">'
                 + ''.join(tr_row(TRS.index(x) + 1, x) for x in others) + '</ul></section>')
    h.append(TR_JS)
    ld = [{"@context": "https://schema.org", "@type": "Article", "headline": t['h1'], "description": t['desc'], "datePublished": t['date'],
           "dateModified": LASTMOD[url], "inLanguage": "ko", "author": {"@type": "Person", "name": "리카수니"},
           "publisher": {"@type": "Organization", "name": "리카수니 자료실"}, "keywords": ', '.join(t.get('keywords', [])), "mainEntityOfPage": SITE + url}]
    if t.get('faq'):
        ld.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q['q'], "acceptedAnswer": {"@type": "Answer", "text": q['a']}} for q in t['faq']]})
    page(url, f'{t["title"]} | 리카수니 자료실', t['desc'], ''.join(h),
         [('/', '홈'), ('/translate/', '번역'), (url, t['name'])], '/translate/', comments=(f'tr-{t["slug"]}', f'{t["name"]} 번역'), extra_ld=ld, og_type='article')
page('/translate/', '영어 번역 표현·번역 기법 – 어색한 직역 대신 자연스러운 해석 | 리카수니 자료실',
     '리카수니 원장이 정리한 영어 번역 기법과 주제별 번역 표현. 물주구문처럼 직역하면 어색한 문장을 자연스러운 우리말로 옮기는 법과 표현을 [복사] 버튼으로 바로 가져가요.',
     f'<style>{MEMO_CSS}{WB_CSS}{TR_CSS}</style><section class="hero"><h1>번역</h1><p>직역하면 어색한 영어 문장을 <b>자연스러운 우리말</b>로 옮기는 기법과 표현을 한 주제씩 정리했어요. '
     '표현마다 [복사] 버튼이 있고, 글 아래 <b>분석노트용 전체 복사</b>로 해석·어휘 정리에 바로 붙여 쓸 수 있어요. 글은 로그인 없이 볼 수 있고, <b>A4 번역 워크북 PDF</b>(연습문제·모범 번역)는 카카오 회원이 하루 1개 카톡으로 받아요.</p></section>'
     + (f'<div class="card mm"><div class="wb-search"><input id="wb-q" type="search" placeholder="번역 표현 검색 (예: allow, 물주구문, 주범)" aria-label="번역 검색"></div>'
        + f'<p class="meta" style="margin:0 0 6px">전체 {len(TRS)}개 · 영어 표현이나 우리말 해석으로 찾을 수 있어요.</p>'
        + '<ul class="wb-list">' + ''.join(tr_row(i + 1, t) for i, t in enumerate(TRS)) + '</ul>'
        + '<p class="wb-empty" id="wb-empty">찾는 번역 표현이 아직 없어요. 글 아래 댓글로 알려 주시면 정리해서 올릴게요.</p></div>' + WB_JS
        if TRS else '<div class="card"><p class="muted">곧 첫 번역 글이 올라와요.</p></div>')
     + '<p class="mt"><a href="/workbook/"><b>문법 워크북</b></a> · <a href="/vocab/"><b>어휘 워크북</b></a>도 함께 보세요.</p>',
     [('/', '홈'), ('/translate/', '번역')], '/translate/')

# ---------- 전치사 /preposition/ (2026-12-11 원장님: 워크북 메뉴 다섯 번째 탭, 카톡으로 PDF 받기) ----------
# 글 파일 _tools/preposition/<slug>.json → /preposition/<slug>/ (date 가 미래면 그날 공개). 글은 누구나, PDF 는 카카오 회원 하루 1개.
# 칸: slug·stem(전치사_…)·date·no·prep·name·level·tags·title·h1·sub·desc·keywords·one·sections(h·body·head·rows, 예문 칸 {en, ko})
#     ·exprs_h·exprs[{en, ko, ex, ex_ko}]·practice[{q, a}](빈칸 '( )')·tip·faq.
# 원자료(전치사 책 스캔)는 구성 참고만 — 설명·예문은 모두 새로 써요. 출처 이름·학원명 넣지 않음. 이모티콘 없이.
# PDF: /usr/bin/python3 _tools/prep_gen.py _tools/preposition/<slug>.json → 드라이브 '기타자료/전치사 워크북/<stem>_워크북.pdf' + 미리보기 img/<slug>-p1·p2.webp
_prd = os.path.join(ROOT, '_tools', 'preposition')
PRS = sorted([json.load(open(os.path.join(_prd, f), encoding='utf-8')) for f in (sorted(os.listdir(_prd)) if os.path.isdir(_prd) else []) if f.endswith('.json')], key=lambda t: (t['date'], t['slug']), reverse=True)
PRS = [t for t in PRS if t['date'] <= TODAY]
def pr_row(i, t):
    srch = ' '.join([t['name'], t['sub'], t.get('title', ''), t.get('prep', '')] + t.get('tags', []) + t.get('keywords', [])
                    + [x['en'] for x in t['exprs']] + [x['ko'] for x in t['exprs']]).lower()
    return (f'<li data-s="{e(srch)}"><a href="/preposition/{t["slug"]}/"><span class="no">{i}</span><span class="tx"><b>{e(t["name"])}</b>'
            f'<small>{e(t["sub"])}</small></span><span class="tg"><i>{e(t.get("prep", "전치사"))}</i>' + ''.join(f'<i>{e(x)}</i>' for x in t.get('tags', [])[1:2]) + f'</span><span class="go">{"PDF" if t.get("stem") else "보기"}</span></a></li>')
def _ppv(t):  # 전치사 워크북 미리보기 (_tools/preposition/img/<slug>-p1·p2.webp → /preposition/<slug>/images/)
    srcs = [os.path.join(ROOT, '_tools', 'preposition', 'img', f'{t["slug"]}-p{i}.webp') for i in (1, 2)]
    if not all(os.path.exists(x) for x in srcs): return False
    d = os.path.join(ROOT, 'preposition', t['slug'], 'images'); os.makedirs(d, exist_ok=True)
    for i, x in enumerate(srcs, 1): shutil.copyfile(x, os.path.join(d, f'p{i}.webp'))
    return True
def pr_pack(t):  # 전치사 워크북 PDF 구성 (prep_gen.py 와 같게)
    nq = len(t['exprs']) + len(t.get('practice', []))
    return ['1쪽 핵심 그림 · 뜻 넓히기 · at/on/in 비교 표', f'2쪽 꼭 나오는 표현 {len(t["exprs"])}개 (예문·해석)',
            f'3쪽 연습문제 {nq}문항 (표현 뜻 쓰기 · 빈칸에 알맞은 전치사)', '4쪽 정답과 해설']
for t in PRS:
    url = f'/preposition/{t["slug"]}/'
    LASTMOD[url] = t.get('updated', t['date']); PUB[url] = t['date']
    h = [f'<style>{MEMO_CSS}{WB_CSS}{TR_CSS}</style><article class="mm card">',
         f'<div class="mm-tags"><span class="mm-tag bk">전치사</span>' + ''.join(f'<span class="mm-tag">{e(x)}</span>' for x in [t['level']] + t.get('tags', [])) + '</div>',
         f'<h1>{e(t["h1"])}</h1><p class="sub">{e(t["sub"])}</p>',
         f'<div class="mm-one"><small>한 줄 정리</small>{t["one"]}</div>']
    if t.get('stem'):
        h.append('<div class="wb-pack"><ul>' + ''.join(f'<li>{e(x)}</li>' for x in pr_pack(t)) + '</ul>'
                 + ('<div class="wb-pv">' + ''.join(f'<a href="images/p{i}.webp" target="_blank" rel="noopener" title="크게 보기"><img src="images/p{i}.webp" width="640" height="905" loading="lazy" alt="{e(t["name"])} 전치사 워크북 미리보기 {i}쪽"><small>{"핵심 그림" if i == 1 else "꼭 나오는 표현"}</small></a>' for i in (1, 2)) + '</div>' if _ppv(t) else '')
                 + '<div class="wb-go"><a class="btn btn-gold btn-sm" href="#wb-req">전치사 워크북 PDF 받기</a></div></div>')
    for sec in t.get('sections', []):
        h.append(f'<h2>{e(sec["h"])}</h2>' + (f'<p>{sec["body"]}</p>' if sec.get('body') else '')
                 + '<table class="wb-tbl tr-tbl"><thead><tr>' + ''.join(f'<th>{e(x)}</th>' for x in sec['head']) + '</tr></thead><tbody>'
                 + ''.join('<tr>' + ''.join(f'<td>{tr_cell(c)}</td>' for c in row) + '</tr>' for row in sec['rows']) + '</tbody></table>')
    h.append(f'<h2>{e(t.get("exprs_h", "꼭 나오는 표현"))}</h2><p>[복사]를 누르면 <b>표현 → 뜻</b> 한 줄이 복사돼요.</p>'
             '<table class="wb-tbl tr-tbl"><thead><tr><th>표현</th><th>뜻</th><th class="cp">복사</th></tr></thead><tbody>'
             + ''.join(f'<tr><td><b>{e(x["en"])}</b>' + (f'<span class="ex">{e(x["ex"])}<br>{e(x.get("ex_ko", ""))}</span>' if x.get('ex') else '')
                       + f'</td><td>{e(x["ko"])}</td><td class="cp"><button type="button" class="tr-cp" data-t="{e(tr_line(x))}">복사</button></td></tr>' for x in t['exprs'])
             + '</tbody></table>')
    h.append(ad(True) + '</article>')
    if t.get('practice'):
        h.append('<section class="mm card" style="margin-top:16px"><h2 style="margin-top:0">빈칸에 알맞은 전치사</h2>'
                 '<p class="muted">( ) 안에 들어갈 전치사를 먼저 떠올린 뒤 [정답 보기]로 확인하세요.</p>'
                 + ''.join(f'<div class="mm-q"><p>{i + 1}. {e(q["q"])}</p><details><summary>정답 보기</summary><p>{e(q["a"])}</p></details></div>' for i, q in enumerate(t['practice']))
                 + (f'<div class="wb-tip"><b>수업에서 가장 많이 틀리는 부분</b><br>{t["tip"]}</div>' if t.get('tip') else '') + '</section>')
    if t.get('stem'):
        h.append(f'<section class="mm card" id="wb-req" data-wb="{e(t["stem"])}" data-title="{e(t["name"])} 전치사" style="margin-top:16px"><h2>{e(t["name"])} 전치사 워크북 PDF 받기</h2><p class="muted">불러오는 중...</p></section>')
    if t.get('faq'):
        h.append('<section class="mm card" style="margin-top:16px"><h2 style="margin-top:0">자주 묻는 질문</h2><div class="faq">'
                 + ''.join(f'<details><summary>{e(q["q"])}</summary><p>{e(q["a"])}</p></details>' for q in t['faq']) + '</div></section>')
    others = [x for x in PRS if x is not t][:4]
    if others:
        h.append('<section class="mm card" style="margin-top:16px"><h2 style="margin-top:0">다른 전치사 <a href="/preposition/" style="font-size:.85rem;font-weight:700">전체 목록·검색 →</a></h2><ul class="wb-list">'
                 + ''.join(pr_row(PRS.index(x) + 1, x) for x in others) + '</ul></section>')
    h.append(TR_JS)
    ld = [{"@context": "https://schema.org", "@type": "Article", "headline": t['h1'], "description": t['desc'], "datePublished": t['date'],
           "dateModified": LASTMOD[url], "inLanguage": "ko", "author": {"@type": "Person", "name": "리카수니"},
           "publisher": {"@type": "Organization", "name": "리카수니 자료실"}, "keywords": ', '.join(t.get('keywords', [])), "mainEntityOfPage": SITE + url}]
    if t.get('faq'):
        ld.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q['q'], "acceptedAnswer": {"@type": "Answer", "text": q['a']}} for q in t['faq']]})
    page(url, f'{t["title"]} | 리카수니 자료실', t['desc'], ''.join(h),
         [('/', '홈'), ('/preposition/', '전치사'), (url, t['name'])], '/preposition/', comments=(f'pr-{t["slug"]}', f'{t["name"]} 전치사'), extra_ld=ld, og_type='article')
page('/preposition/', '영어 전치사 정리 – 핵심 그림으로 이해하는 on·in·at 뜻과 쓰임 | 리카수니 자료실',
     '리카수니 원장이 정리한 영어 전치사. 전치사마다 핵심 그림 하나에서 여러 뜻이 나오는 과정을 표로 보고, 자주 나오는 표현과 빈칸 문제로 익혀요. 워크북 PDF는 카톡으로 받아요.',
     f'<style>{MEMO_CSS}{WB_CSS}{TR_CSS}</style><section class="hero"><h1>전치사</h1><p>전치사를 뜻 여러 개로 외우지 않고, <b>핵심 그림 하나</b>에서 뜻이 넓어지는 과정으로 정리했어요. '
     '글은 로그인 없이 볼 수 있고, 표현마다 [복사] 버튼이 있어요. <b>A4 전치사 워크북 PDF</b>(연습문제·정답)는 카카오 회원이 하루 1개 카톡으로 받아요.</p></section>'
     + (f'<div class="card mm"><div class="wb-search"><input id="wb-q" type="search" placeholder="전치사 검색 (예: on, depend on, 제시간에)" aria-label="전치사 검색"></div>'
        + f'<p class="meta" style="margin:0 0 6px">전체 {len(PRS)}개 · 전치사나 표현, 우리말 뜻으로 찾을 수 있어요.</p>'
        + '<ul class="wb-list">' + ''.join(pr_row(i + 1, t) for i, t in enumerate(PRS)) + '</ul>'
        + '<p class="wb-empty" id="wb-empty">찾는 전치사가 아직 없어요. 글 아래 댓글로 알려 주시면 정리해서 올릴게요.</p></div>' + WB_JS
        if PRS else '<div class="card"><p class="muted">곧 첫 전치사 글이 올라와요.</p></div>')
     + '<p class="mt"><a href="/workbook/"><b>문법 워크북</b></a> · <a href="/translate/"><b>번역</b></a>도 함께 보세요.</p>',
     [('/', '홈'), ('/preposition/', '전치사')], '/preposition/')

# ---------- 📦 내 자료함 /my/ (2026-11-30 원장님): 로그인한 학생이 요청·받은 자료를 한곳에서 (내용은 lib.js myPage 가 그림, 검색엔진 제외) ----------
_WBMAP = json.dumps({**{w['stem']: {'s': w['slug'], 'n': w['name']} for w in WBS},
                     **{t['stem']: {'s': t['slug'], 'n': t['name'], 'u': f'/translate/{t["slug"]}/'} for t in TRS if t.get('stem')},
                     **{t['stem']: {'s': t['slug'], 'n': t['name'], 'u': f'/preposition/{t["slug"]}/'} for t in PRS if t.get('stem')}}, ensure_ascii=False)  # 전치사 워크북도 u (2026-12-11)  # 번역 워크북은 u (2026-12-08)  # 워크북 파일 이름 → 주소·자료실 제목
page('/my/', '내 자료함 | 리카수니 자료실', '내가 요청한 분석노트·워크북과 받은 자료를 한곳에서 확인해요.',
     '<style>.my-sec{margin:0 0 18px}.my-sec h2{font-size:1.05rem;margin:0 0 8px;color:var(--navy-d)}.my-sec h2 small{color:var(--muted);font-weight:600;font-size:.8rem}'
     '.my-list{list-style:none;margin:0;padding:0;border-top:1px solid var(--line)}.my-list li{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:6px 12px;padding:10px 2px;border-bottom:1px solid var(--line)}'
     '.my-list li>span:first-child{flex:1 1 220px;min-width:0;font-weight:600;color:var(--navy-d)}.my-go{display:flex;flex-wrap:wrap;gap:6px}.my-how ol{margin:6px 0 8px;padding-left:20px;line-height:1.75}.my-how li{margin:0 0 6px}.my-how h2{font-size:1.05rem;margin:0 0 6px}</style>'
     '<section class="hero"><h1>내 자료함</h1><p>요청한 자료가 완성됐는지, 지금 만드는 중인지, 최근에 받은 자료가 무엇인지 한곳에서 볼 수 있어요. 받은 분석노트는 다운로드 없이 전자책으로 다시 볼 수 있어요.</p></section>'
     f'<script>window.WB_MAP={_WBMAP};</script><div class="card" id="my-box"><p class="muted">불러오는 중...</p></div>'
     '<section class="card my-how" id="how"><h2>내 자료함 이렇게 써요</h2><ol>'
     '<li><b>카카오로 로그인해요.</b> 로그인하면 화면 오른쪽 위에 <b>내 자료함</b> 버튼이 생겨요. (휴대폰에선 📦 모양만 보여요)</li>'
     '<li><b>✅ 받을 수 있어요</b>: 요청한 분석노트가 완성되면 여기에 나타나요. <b>[카톡으로 받기]</b>를 누르면 카카오톡 \'나와의 채팅\'으로 와요.</li>'
     '<li><b>⏳ 원장님이 만드는 중</b>: 아직 만드는 자료와 요청한 날짜가 보여요. 보통 1~2일 걸리고, 처음 요청한 1개는 완성되면 카톡으로 자동으로 보내 드려요.</li>'
     '<li><b>받은 자료</b>: 최근 30일 동안 받은 분석노트·워크북이 모여 있어요. 모의고사 분석노트는 <b>[전자책 보기]</b>로 다운로드 없이 바로 다시 볼 수 있어요.</li>'
     '<li><b>카톡 링크가 닫혔다면</b>: 카톡 링크는 24시간 동안만 열려요. 지난 자료는 <b>[다시 받기]</b>를 누르세요. (다시 받기도 그날 받는 개수에 들어가요: 분석노트 모의고사 1개·부교재 1개, 워크북 문법 1개·어휘 1개·학원문법자료 1개)</li>'
     '</ol><p class="meta">카톡이 안 온다면 카카오 로그인 때 <b>\'카카오톡 메시지 전송\'</b>에 동의했는지 확인해 주세요. 궁금한 점은 첫 화면 <a href="/#talk">신간교재 요청</a> 게시판에 남겨 주세요.</p></section>',
     [('/', '홈'), ('/my/', '내 자료함')], '/my/')

# ---------- sitemap / robots ----------
# 사이트맵: 구글이 새 사이트를 조금씩 읽으니 내용 많은 페이지만, 중요한 순서로 (얇은 영어 외 과목 페이지는 사이트엔 그대로 두고 사이트맵에서만 뺌)
def _sm_rank(p):
    q = p.strip('/').split('/')
    if p == '/': return 0
    if q[0] == 'naesin': return 1
    if p in ('/english/', '/posts/', '/books/', '/variants/', '/words/', '/exams/', '/notes/', '/memo/', '/news/', '/workbook/', '/vocab/', '/academy/', '/translate/', '/preposition/', '/levels/'): return 2
    if q[0] == 'workbook': return 3  # 문법 워크북
    if q[0] == 'translate': return 3  # 번역 글
    if q[0] == 'preposition': return 3  # 전치사 글
    if q[0] == 'news': return 3  # 학원 소식
    if p in ('/books/news/', '/sale/'): return 2  # 신간 소개 목록 · 판매교재
    if q[0] == 'books' and len(q) == 3 and q[1] == 'news': return 3  # 교재 소식
    if q[0] == 'books' and len(q) == 2 and q[1] not in ('news', 'kit'): return 2  # 부교재 해설 목록
    if q[0] == 'books' and len(q) == 4: return 3  # 부교재 문항별 해설
    if q[0] == 'memo': return 3  # 원장님 노트
    if q[0] in ('moe', 'suneung') and q[-1].isdigit() or '-' in q[-1] and q[-2:-1] == ['eng']: return 3  # 문항별 해설
    if q[0] in ('moe', 'suneung') and q[-1] == 'eng': return 4  # 회차별 영어
    if q[0] in ('moe', 'suneung') and (len(q) <= 3 and (q[0] == 'moe' or len(q) <= 2)): return 5  # 학년 목록·회차·수능 학년도
    return None
_sm = sorted([p for p in PAGES if _sm_rank(p) is not None], key=lambda p: (_sm_rank(p), -PAGES.index(p) if _sm_rank(p) in (3, 4) else PAGES.index(p)))
urls = ''.join(f'<url><loc>{SITE}{p}</loc>' + (f'<lastmod>{LASTMOD[p]}</lastmod>' if p in LASTMOD else '') + '</url>' for p in _sm)
open(os.path.join(ROOT, 'sitemap.xml'), 'w').write(
    f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>')
# RSS: 네이버 서치어드바이저 제출용 — 최근 공개된 해설·원장님 노트·소식 50개 (새 글을 빨리 수집하게)
_ri = sorted([p for p in PUB if p in META and PUB[p] <= TODAY], key=lambda p: (PUB[p], LASTMOD.get(p, '')), reverse=True)[:50]
def _rfc(d): return datetime.datetime.fromisoformat(d[:10] + 'T06:00:00+09:00').strftime('%a, %d %b %Y %H:%M:%S +0900')
def _x(t): return t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
open(os.path.join(ROOT, 'rss.xml'), 'w').write(
    '<?xml version="1.0" encoding="UTF-8"?><rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom"><channel>'
    f'<title>리카수니 자료실</title><link>{SITE}/</link><description>모의고사·수능 영어 문항별 해설, 분석노트 전자책, 원장님 노트 (이매동 코코스학원 리카수니 원장)</description>'
    f'<language>ko</language><atom:link href="{SITE}/rss.xml" rel="self" type="application/rss+xml"/>'
    + (f'<lastBuildDate>{_rfc(PUB[_ri[0]])}</lastBuildDate>' if _ri else '')
    + ''.join(f'<item><title>{_x(META[p][0])}</title><link>{SITE}{p}</link><guid isPermaLink="true">{SITE}{p}</guid>'
              f'<description>{_x(META[p][1])}</description><pubDate>{_rfc(PUB[p])}</pubDate></item>' for p in _ri)
    + '</channel></rss>')
open(os.path.join(ROOT, 'robots.txt'), 'w').write(f'User-agent: *\nAllow: /\nDisallow: /admin.html\nDisallow: /get/\nDisallow: /notes/pv/\nDisallow: /my/\nSitemap: {SITE}/sitemap.xml\n')
json.dump(EBOOK, open(os.path.join(ROOT, 'notes', 'view', 'list.json'), 'w'), sort_keys=True)  # [전자책 보기] 버튼용
# 해설 주소 목록 (번호 키 → 해설 주소, 세트는 번호마다): 받기 화면·요청 직후 화면의 '해설 보기' 큰 버튼용 (2026-12-07 원장님: 받은 뒤 한 장 더)
json.dump({nv_key(p['k'], x): post_url(p) for p in POSTS if p['subj'] == '영어' for x in range(p['n'], p.get('n2', p['n']) + 1)},
          open(os.path.join(ROOT, 'notes', 'view', 'posts.json'), 'w'), sort_keys=True)
# 분석노트 미리보기 목록 (notes/pv/*.jpg → index.json, 첫 화면 '받을 수 있어요' 칸의 [미리보기] 버튼이 읽음)
_pvd = os.path.join(ROOT, 'notes', 'pv'); os.makedirs(_pvd, exist_ok=True)
json.dump(sorted(_ud.normalize('NFC', f[:-4]) for f in os.listdir(_pvd) if f.endswith('.jpg')), open(os.path.join(_pvd, 'index.json'), 'w'))  # macOS 가 한글 파일 이름을 자모 분리(NFD)로 돌려줄 수 있어 NFC 로 맞춤 (화면의 키와 같게)
print('pages', len(PAGES), 'sessions', len(sessions), 'files', len(R))
