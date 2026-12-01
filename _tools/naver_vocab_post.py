"""어휘 워크북 → 네이버 블로그 붙여 넣기용 HTML (2026-12-01 원장님: 문법 워크북 네이버 글과 같은 구조로)
틀: 문법 '가정법 과거 vs 과거완료' 네이버 글 — 제목(h2)·부제 → 남색 '한 줄 결론' → 인사 → 짝마다 질문형 소제목(h3)+굵은 답+표
→ 한눈에 비교하기 → 수업에서 가장 많이 틀리는 부분 → ✏️ 확인 문제 → 남색 '오늘의 정리' → 초록 워크북 링크 → 학원 안내 → 태그

    python3 _tools/naver_vocab_post.py "<드라이브 어휘 워크북/_도구/confusing-words-N.json>" "헷갈리는 영어 어휘 ⑤<br>A · B 외 7쌍"
    → _tools/naver_posts/<slug>_naver.html + thumb-vocab-<slug>.png (두 번째 인자가 있을 때)
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
F = "font-family:'Malgun Gothic','맑은 고딕',sans-serif;"
TD = f"padding:10px 8px;border:1px solid #d5d9e3;font-size:15px;line-height:1.6;vertical-align:middle;{F}"
TH = f"background-color:#0e1b3d;color:#fff;padding:10px 8px;font-size:15px;border:1px solid #d5d9e3;{F}"
P = f"{F}font-size:16px;line-height:1.85;color:#222;margin:10px 0;"
H3 = f"{F}font-size:20px;color:#1a73e8;margin:30px 0 8px;"
BOX = "width:100%;border-collapse:collapse;margin:18px 0;"


def b(s):  # 워크북의 <b class="k"> → <b>
    return re.sub(r'<b class="k">', '<b>', s)


def plain(s):
    return re.sub(r'<[^>]+>', '', s)


def table(head, rows, first_bold=True):
    h = '<tr>' + ''.join(f'<th style="{TH}">{c}</th>' for c in head) + '</tr>'
    body = ''
    for r in rows:
        cells = ''.join((f'<td style="{TD}font-weight:bold;color:#0e1b3d;">{c}</td>' if i == 0 and first_bold else f'<td style="{TD}color:#333;">{c}</td>')
                        for i, c in enumerate(r))
        body += f'<tr>{cells}</tr>'
    return f'<table width="100%" style="width:100%;border-collapse:collapse;margin:14px 0;" cellpadding="0" cellspacing="0">{h}{body}</table>'


def ex(e):
    return f'<span style="font-size:15.5px;color:#111;">{b(e["en"])}</span><br><span style="font-size:13.5px;color:#888;">{e["ko"]}</span>'


def head_word(w):  # 'deprive A of B' → deprive, 'rise (rose-risen)' → rise, 'conform (to)' → conform
    return re.split(r'\s+(?:\(|A\b)', w)[0].strip()


def main(path):
    t = json.load(open(path, encoding='utf-8'))
    slug, wb = t['slug'], t['wb']
    pairs = []  # (rowA, rowB, tip)
    for s in t['sections']:
        rows, tips = s['rows'], s.get('tips', [])
        n = len(rows) // 2
        for i in range(n):
            pairs.append((rows[2 * i], rows[2 * i + 1], tips[i] if len(tips) == n else ''))
    names = [(head_word(a[0]), head_word(c[0])) for a, c, _ in pairs]
    k1, k2 = names[0], names[1] if len(names) > 1 else names[0]
    title = f'{k1[0]} {k1[1]} 차이, {k2[0]} {k2[1]} 차이 총정리 | 헷갈리는 영어 어휘 8쌍 뜻·예문·구별 요령 (이매동 영어학원 코코스학원)'
    h2 = f'{k1[0]} {k1[1]} 차이, {k2[0]} {k2[1]} 차이 총정리'
    others = ', '.join(f'{x} {y}' for x, y in names[2:5])
    one = t['one'].replace('<b>', '<b style="color:#FFC857;">')
    o = [f'<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><title>{title}</title></head><body style="{F}max-width:760px;margin:20px auto;padding:0 16px;background:#fff;">',
         f'<!-- 블로그 제목: {title} -->',
         f'<p style="{F}font-size:13px;color:#999;margin:6px 0;">※ 맨 위에 썸네일 이미지(thumb-vocab-{slug}.png)를 먼저 올려 주세요.</p>',
         f'<h2 style="{F}font-size:26px;color:#0e1b3d;margin:16px 0 4px;line-height:1.4;">{h2}</h2>',
         f'<p style="{F}font-size:14px;color:#888;margin:0 0 14px;">{others} 등 헷갈리는 영어 어휘 8쌍 뜻·예문·구별 요령 — 이매동 영어학원 코코스학원</p>',
         f'<table width="100%" style="{BOX}" cellpadding="0" cellspacing="0"><tr><td width="100%" style="width:100%;background-color:#0e1b3d;padding:18px 20px;{F}"><span style="color:#FFC857;font-weight:bold;font-size:15px;">한 줄 결론</span><br><span style="color:#fff;font-size:17px;line-height:1.8;">{one}</span></td></tr></table>',
         f'<p style="{P}">자, 오늘은 수능·모의고사 어휘 문항에 자주 나오는 헷갈리는 짝 8개를 정리해 볼게요. {plain(t["sub"]).split(" — ")[0]}이에요. 이매동 영어학원 코코스학원 수업에서 제가 늘 하는 말이 있어요. "철자가 비슷한 단어는 <b>다른 부분에 동그라미</b>부터 쳐라." 바뀐 글자 하나가 뜻을 바꿔요.</p>']
    for (a, c, tip), (x, y) in zip(pairs, names):
        o.append(f'<h3 style="{H3}">{x} vs {y}, 어떻게 다른가요?</h3>')
        o.append(f'<p style="{P}font-weight:bold;">{x} = ‘{a[1]}’, {y} = ‘{c[1]}’. 철자는 비슷해도 뜻이 달라요.</p>')
        o.append(table(['단어', '뜻', '예문'], [[a[0], a[1], ex(a[2])], [c[0], c[1], ex(c[2])]]))
        if tip:
            o.append(f'<p style="{P}font-size:15px;color:#555;">구별 요령: {tip}</p>')
    o.append(f'<h3 style="{H3}">한눈에 비교하기</h3>')
    o.append(table(['짝', '뜻', '구별 요령'], [[f'{a[0]} / {c[0]}', f'{a[1]} / {c[1]}', tip or '—'] for a, c, tip in pairs]))
    # 수업에서 가장 많이 틀리는 부분: tip + 쓰임 고치기(B) 문항 2개
    o.append(f'<h3 style="{H3}">수업에서 학생들이 가장 많이 틀리는 부분</h3>')
    o.append(f'<p style="{P}">{t["tip"]}</p>')
    bs = [(q, a) for q, a in zip(wb['B'], wb['ans']['B']) if a[0] != 'O'][:2]
    if bs:
        lines = ''.join(f'<br>· {q.replace("<u>", "<u><b>").replace("</u>", "</b></u>")}<br>&nbsp;&nbsp;→ <b>{a[0]}</b> ({a[1]})' for q, a in bs)
        o.append(f'<p style="{P}">시험은 이렇게 짝을 바꿔 넣어 틀리게 만들어요.{lines}</p>')
    o.append(f'<p style="{P}">{wb["check"]}</p>')
    # 확인 문제: A 3개
    qs = list(zip(wb['A'], wb['ans']['A']))[::3][:3]
    qh = ''.join(f'<span style="font-size:16px;color:#222;line-height:1.8;">{i}. {q}</span><br>' for i, (q, _) in enumerate(qs, 1))
    ah = ''.join(f'<span style="font-size:15px;color:#444;line-height:1.8;">{i}. <b>{a[0]}</b> — {a[1]}</span><br>' for i, (_, a) in enumerate(qs, 1))
    o.append(f'<table width="100%" style="width:100%;border-collapse:collapse;margin:22px 0;" cellpadding="0" cellspacing="0"><tr><td width="100%" style="width:100%;background-color:#fff8e1;border:2px dashed #FFC857;padding:18px 20px;{F}"><span style="font-weight:bold;font-size:17px;color:#0e1b3d;">✏️ 확인 문제</span><br><br>{qh}<br><span style="font-size:15px;color:#555;font-weight:bold;">정답</span><br>{ah}</td></tr></table>')
    summ = ''.join(f'<span style="color:#fff;font-size:16px;line-height:1.9;">✔ {a[0].split(" (")[0]} = {a[1].split(",")[0]} / {c[0].split(" (")[0]} = {c[1].split(",")[0]}</span><br>' for a, c, _ in pairs)
    o.append(f'<table width="100%" style="{BOX}" cellpadding="0" cellspacing="0"><tr><td width="100%" style="width:100%;background-color:#0e1b3d;padding:18px 20px;{F}"><span style="color:#FFC857;font-weight:bold;font-size:15px;">오늘의 정리</span><br>{summ}</td></tr></table>')
    url = f'https://data.likasuni.com/workbook/{slug}/'
    o.append(f'<table width="100%" style="{BOX}" cellpadding="0" cellspacing="0"><tr><td width="100%" style="width:100%;background-color:#e8f5ee;padding:12px 18px;{F}"><span style="font-size:15px;color:#1e5e3b;line-height:1.7;">📘 이 어휘의 수업용 워크북 PDF(8쌍 정리·연습문제 20문항·정답 해설)는 리카수니 자료실에서 받을 수 있어요 → <a href="{url}" style="color:#1e5e3b;font-weight:bold;">{url}</a></span></td></tr></table>')
    o.append(f'<table width="100%" style="{BOX}" cellpadding="0" cellspacing="0"><tr><td width="100%" style="width:100%;background-color:#f3f6fc;padding:18px 20px;{F}border-left:5px solid #0e1b3d;"><span style="font-size:16px;color:#222;line-height:1.8;font-weight:bold;">중·고등 영어 어휘와 어법이 헷갈린다면 이매동 영어학원 코코스학원에서 무료 레벨테스트로 상담해 보세요.</span><br><span style="font-size:15px;color:#444;line-height:1.8;">코코스학원 이매관 · 경기 성남시 분당구 판교로 476 2층<br>상담 전화 031-706-0505<br><a href="https://naver.me/G7VuNstM" style="color:#1a73e8;font-weight:bold;">코코스학원 플레이스 바로가기</a> https://naver.me/G7VuNstM</span></td></tr></table>')
    tags = ' '.join(f'#{x}{y}차이' for x, y in names[:5]) + ' #혼동어휘 #헷갈리는영어단어 #수능어휘 #모의고사어휘 #영어어휘 #고등영어 #이매동영어학원 #코코스학원 #분당영어학원 #이매고 #송림고'
    o.append(f'<p style="{P}color:#1a73e8;font-size:15px;">{tags}</p>')
    o.append('</body></html>')
    out = os.path.join(HERE, 'naver_posts', f'{slug}_naver.html')
    open(out, 'w', encoding='utf-8').write('\n'.join(o) + '\n')
    print(out)
    print('제목:', title)


def thumb(slug, top):  # 대표 사진 thumb-vocab-<slug>.png (naver_post.py 와 같은 남색 정사각형)
    import subprocess, tempfile
    sys.path.insert(0, HERE)
    import naver_post as NP
    with tempfile.NamedTemporaryFile('w', suffix='.html', delete=False, encoding='utf-8') as f:
        f.write(NP.THUMB.format(t=top, b='혼동 어휘 워크북', s='뜻 · 구별 요령 · 연습문제', f='워크북 PDF · data.likasuni.com'))
    out = os.path.join(HERE, 'naver_posts', f'thumb-vocab-{slug}.png')
    subprocess.run([NP.CHROME, '--headless', '--no-sandbox', '--disable-gpu', '--hide-scrollbars', '--window-size=1080,1080',
                    f'--screenshot={out}', 'file://' + f.name], capture_output=True)
    os.unlink(f.name); print(out)


if __name__ == '__main__':
    main(sys.argv[1])
    if len(sys.argv) > 2:  # 두 번째 인자 = 썸네일 위 두 줄 (예: "헷갈리는 영어 어휘 ⑤<br>A · B 외 7쌍")
        thumb(json.load(open(sys.argv[1], encoding='utf-8'))['slug'], sys.argv[2])
