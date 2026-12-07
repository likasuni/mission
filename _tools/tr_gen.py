"""번역 워크북 PDF 생성기 (2026-12-08 원장님: 번역 글도 문법·어휘처럼 PDF 를 카톡으로 받게, 이 Mac 용)

    /usr/bin/python3 _tools/tr_gen.py _tools/translate/<slug>.json [...]

자료실 글 json(_tools/translate/<slug>.json) 하나로 A4 4쪽을 만들어요 (따로 쓸 칸 없음, json 에 "stem" 만 있으면 돼요).
  1쪽 비교·정리 표(sections) · 2쪽 핵심 표현(exprs, □ 체크) · 3쪽 연습문제 A 뜻 쓰기 + B 직접 번역 · 4쪽 정답과 해설
→ 드라이브 '기타자료/번역 워크북/<stem>_워크북.pdf' (함수 note-request 가 이 폴더에서 찾아 카톡 발송)
→ 미리보기 _tools/translate/img/<slug>-p1.webp·-p2.webp (자료실 글 '워크북 구성' 칸)
디자인은 문법·어휘 워크북과 같은 _tools/tr_wb.css (드라이브 '어휘 워크북/_도구/wb.css' 복사본).
쪽이 넘치면 그 쪽 글자를 조금씩 줄이고(최대 78%), 그래도 넘치면 멈춰요 → 표현·문제 수를 줄여 다시.
PDF 는 맥의 구글 크롬 headless, 미리보기는 Quick Look(qlmanage) + Pillow.
"""
import json, sys, os, re, glob, subprocess, tempfile, html as H
import pypdf
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG = os.path.join(ROOT, '_tools', 'translate', 'img')
CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
FOOT = "리카수니 · 이매동 영어학원 코코스학원 &nbsp;|&nbsp; data.likasuni.com"
KIND = {'tech': '번역 기법', 'topic': '주제별 표현'}


def drive_dir():
    d = glob.glob(os.path.expanduser('~/Library/CloudStorage/GoogleDrive-*/내 드라이브/깃허브 홈페이지 자료실/기타자료'))
    assert d, '구글 드라이브 기타자료 폴더를 못 찾았어요'
    out = os.path.join(d[0], '번역 워크북'); os.makedirs(out, exist_ok=True)
    return out


CSS = open(os.path.join(ROOT, '_tools', 'tr_wb.css'), encoding='utf-8').read().replace(
    "font-family:'Noto Sans CJK KR',sans-serif", "font-family:'Noto Sans CJK KR','Apple SD Gothic Neo',sans-serif") + """
.body{transform-origin:top left}
.lead{font-size:10pt;color:#374151;margin:-2px 0 6px;line-height:1.55}
td.bad{color:#b42318}td.bad i{font-style:normal;font-weight:800;margin-left:4px}
td.ok{color:#0e1b3d;font-weight:600}
.ex{font-family:'DejaVu Sans','Helvetica Neue',sans-serif;font-size:9.2pt}.exk{color:#6b7280;font-size:8.6pt}
td.f .chk{display:inline-block;width:9px;height:9px;border:1.2px solid #9aa3b5;border-radius:2px;margin-right:5px;vertical-align:-1px}
.cols{columns:2;column-gap:18px}.cols .q{break-inside:avoid}
.qa .blank{flex:1;border-bottom:1px solid #b8c0cf;margin-left:6px;min-width:60px}
"""


def plain(c):
    return re.sub(r'<[^>]+>', '', c) if isinstance(c, str) else c


def cell(c, j):
    if isinstance(c, dict) and 'bad' in c:
        return f'<td class="bad">{c["bad"]}<i>(X)</i></td>'
    if isinstance(c, dict):
        return f'<td><span class="ex">{c["en"]}</span><br><span class="exk">{H.escape(c.get("ko", ""))}</span></td>'
    return f'<td{" class=f" if j == 0 else ""}>{c}</td>'


def build(t):
    name, n = t['name'], 4
    short = f'번역 {t.get("no", "")}'.strip()
    top = lambda sub: f'<div class="top"><span class="series"><b>번역 워크북</b>{H.escape(short)} · {KIND.get(t.get("kind"), "")}</span><span class="tt">{sub}</span></div>'
    foot = lambda i: f'<div class="foot"><span>{FOOT}</span><span>{i} / {n}</span></div>'
    page = lambda i, sub, body: f'<div class="page">{top(sub)}<div class="body">{body}</div>{foot(i)}</div>'
    # 1쪽: 표지 + 한 줄 결론 + 비교·정리 표
    b1 = (f'<div class="cover"><span class="k">{H.escape(t["level"])}</span><h1>{H.escape(name)}</h1><p>{H.escape(t["sub"])}</p></div>'
          '<div class="name"><span>학교 / 학년 :</span><span>이름 :</span><span>날짜 :</span></div>'
          f'<div class="tip" style="margin:0 0 6px"><b>한 줄 결론</b> {t["one"]}</div>')
    for i, s in enumerate(t['sections'], 1):
        hh = re.sub(r'^[①-⑩]\s*', '', s['h'])
        b1 += (f'<h2><span class="n">{i}</span>{H.escape(hh)}</h2>'
               + (f'<p class="lead">{s["body"]}</p>' if s.get('body') else '')
               + '<table><tr>' + ''.join(f'<th>{H.escape(x)}</th>' for x in s['head']) + '</tr>'
               + ''.join('<tr>' + ''.join(cell(c, j) for j, c in enumerate(r)) + '</tr>' for r in s['rows']) + '</table>')
    # 2쪽: 핵심 표현
    ex = t['exprs']
    eh = re.sub(r'^[①-⑩]\s*', '', t.get('exprs_h', '핵심 표현'))
    b2 = (f'<h2><span class="n">{len(t["sections"]) + 1}</span>{H.escape(eh)} <small>외운 표현은 □에 표시하세요</small></h2>'
          '<table><tr><th style="width:30%">표현</th><th style="width:26%">자연스러운 해석</th><th>예문</th></tr>'
          + ''.join(f'<tr><td class="f"><span class="chk"></span><span class="ex">{H.escape(x["en"])}</span></td><td>{H.escape(x["ko"])}</td>'
                    f'<td><span class="ex">{H.escape(x.get("ex", ""))}</span><br><span class="exk">{H.escape(x.get("ex_ko", ""))}</span></td></tr>' for x in ex)
          + '</table>' + (f'<div class="tip"><b>자주 틀리는 부분</b> {t["tip"]}</div>' if t.get('tip') else ''))
    # 3쪽: A 뜻 쓰기 · B 직접 번역
    qa = ''.join(f'<p class="q qa"><span class="no">{i}.</span><span class="en">{H.escape(x["en"])}</span><span class="blank"></span></p>' for i, x in enumerate(ex, 1))
    k = len(ex)
    qb = ''.join(f'<p class="q"><span class="no">{i}.</span><span class="en">{H.escape(p["q"])}</span></p><div class="line"></div><div class="line"></div>'
                 for i, p in enumerate(t['practice'], k + 1))
    # C: 어색한 직역 고쳐 쓰기 (비교 표에서 (X) 칸이 있는 줄, 최대 4개)
    fx = [(r[0], r[j]['bad'], plain(r[j + 1])) for s in t['sections'] for r in s['rows'] for j in range(len(r) - 1)
          if isinstance(r[j], dict) and 'bad' in r[j] and isinstance(r[0], str)][:4]
    c0 = k + len(t['practice']) + 1
    qc = ''.join(f'<p class="q"><span class="no">{i}.</span><span><span class="en">{x}</span><br><span class="kr" style="color:#b42318">{H.escape(b)} (X)</span></span></p><div class="line"></div>'
                 for i, (x, b, _) in enumerate(fx, c0))
    b3 = (f'<h2><span class="n">A</span>표현 뜻 쓰기 <small>(1~{k})</small></h2><p class="inst">※ 영어 표현을 자연스러운 우리말로 쓰세요.</p><div class="cols">{qa}</div>'
          f'<h2><span class="n">B</span>직접 번역해 보기 <small>({k + 1}~{k + len(t["practice"])})</small></h2>'
          f'<p class="inst">※ 한 단어씩 옮기지 말고, 우리말 기사·교과서 문장처럼 자연스럽게 쓰세요.</p>{qb}'
          + (f'<h2><span class="n">C</span>어색한 번역 고쳐 쓰기 <small>({c0}~{c0 + len(fx) - 1})</small></h2><p class="inst">※ 빨간 번역은 단어만 옮긴 직역이에요. 자연스러운 우리말로 고쳐 쓰세요.</p>{qc}' if fx else ''))
    # 4쪽: 정답과 해설
    b4 = ('<h2><span class="n">✓</span>정답과 해설</h2><p class="secA">A. 표현 뜻 쓰기</p><div class="cols">'
          + ''.join(f'<p class="ans"><span class="no">{i}.</span><span><b>{H.escape(x["ko"])}</b></span></p>' for i, x in enumerate(ex, 1))
          + '</div><p class="secA">B. 직접 번역해 보기 (모범 번역)</p>'
          + ''.join(f'<p class="ans"><span class="no">{i}.</span><span><b style="color:#0e1b3d">{H.escape(p["a"])}</b></span></p>' for i, p in enumerate(t['practice'], k + 1))
          + (f'<p class="secA">C. 어색한 번역 고쳐 쓰기</p>' + ''.join(f'<p class="ans"><span class="no">{i}.</span><span><b style="color:#0e1b3d">{H.escape(a)}</b></span></p>' for i, (_, _, a) in enumerate(fx, c0)) if fx else '')
          + '<p class="inst" style="margin-top:6px">※ 뜻이 같고 우리말이 자연스러우면 정답이에요. 표현은 조금 달라도 괜찮아요.</p>'
          + ''.join(f'<p class="ans"><span class="no">Q.</span><span><b style="color:#0e1b3d">{H.escape(q["q"])}</b> <span class="why">— {H.escape(q["a"])}</span></span></p>' for q in t.get('faq', [])[:2])
          + '<div class="promo"><b>영어 지문을 자연스럽게 해석하고 싶다면?</b> 이매동 영어학원 코코스학원에서 무료 레벨테스트로 상담해 보세요.<br>'
          '코코스학원 이매관 · 경기 성남시 분당구 판교로 476 2층 · 상담 031-706-0505<br>'
          '번역 표현과 분석노트는 <b>리카수니 자료실 data.likasuni.com/translate/</b>에서 볼 수 있어요.</div>')
    pages = [page(1, '비교·정리', b1), page(2, '핵심 표현', b2), page(3, '연습문제', b3), page(4, '정답과 해설', b4)]
    # 넘치는 쪽은 글자를 조금씩 줄임 (최대 78%), 그래도 넘치면 body 에 data-over 표시
    fit = ("<script>document.querySelectorAll('.page').forEach(function(p,i){var b=p.querySelector('.body'),lim=p.clientHeight-p.querySelector('.foot').offsetHeight-40,z=1;"
           "while(b.offsetTop+b.scrollHeight*z>lim&&z>0.78){z-=0.02;b.style.zoom=z}if(b.offsetTop+b.scrollHeight*z>lim)document.body.setAttribute('data-over',(document.body.getAttribute('data-over')||'')+(i+1))})</script>")
    return f'<!DOCTYPE html><html lang="ko"><head><meta charset="UTF-8"><title>{H.escape(name)} 번역 워크북</title><style>{CSS}</style></head><body>{"".join(pages)}{fit}</body></html>'


def preview(pdf, slug):
    fnt = ImageFont.truetype('/System/Library/Fonts/AppleSDGothicNeo.ttc', 18, index=6)
    r = pypdf.PdfReader(pdf)
    os.makedirs(IMG, exist_ok=True)
    with tempfile.TemporaryDirectory() as d:
        for i in (1, 2):
            one = os.path.join(d, f'p{i}.pdf'); wr = pypdf.PdfWriter(); wr.add_page(r.pages[i - 1]); wr.write(one)
            subprocess.run(['qlmanage', '-t', '-s', '1400', '-o', d, one], check=True, capture_output=True)
            im = Image.open(one + '.png').convert('RGB'); w0, h0 = im.size
            im = im.resize((640, int(h0 * 640 / w0)), Image.LANCZOS); w0, h0 = im.size
            dr = ImageDraw.Draw(im, 'RGBA'); band = 44
            dr.rectangle([0, h0 - band, w0, h0], fill=(14, 27, 61, 230))
            tx = f'리카수니 자료실 · 번역 워크북 미리보기 {i}/4쪽'; tw = dr.textlength(tx, font=fnt)
            dr.text(((w0 - tw) / 2, h0 - band + 11), tx, font=fnt, fill=(255, 200, 87))
            im.save(os.path.join(IMG, f'{slug}-p{i}.webp'), 'WEBP', quality=78)


if __name__ == '__main__':
    out_dir = drive_dir()
    for f in [a for a in sys.argv[1:] if not a.startswith('--')]:
        t = json.load(open(f, encoding='utf-8'))
        assert re.fullmatch(r'번역_[\w가-힣.-]{2,70}', t.get('stem', '')), 'json 에 stem("번역_…") 이 필요해요'
        with tempfile.TemporaryDirectory() as d:
            hp = os.path.join(d, 'tr.html'); open(hp, 'w', encoding='utf-8').write(build(t))
            dom = subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--virtual-time-budget=3000', '--dump-dom', 'file://' + hp],
                                 check=True, capture_output=True, text=True).stdout
            m = re.search(r'data-over="(\d+)"', dom)
            assert not m, f'{m.group(1) if m else ""}쪽 내용이 넘쳐요 → 표현·문제 수나 문장 길이를 줄여 다시'
            pdf = os.path.join(d, 'tr.pdf')
            subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--virtual-time-budget=3000', '--no-pdf-header-footer', f'--print-to-pdf={pdf}', 'file://' + hp],
                           check=True, capture_output=True)
            n = len(pypdf.PdfReader(pdf).pages)
            assert n == 4, f'{n}쪽이 나왔어요 (4쪽이어야 해요)'
            out = os.path.join(out_dir, f'{t["stem"]}_워크북.pdf')
            open(out, 'wb').write(open(pdf, 'rb').read())
            preview(out, t['slug'])
        print('ok', t['slug'], '→', out)
