# 2027학년도 수능 채점 결과 정리 (2026-12-10 평가원 발표, 보도 기사로 수치 대조) — 홈페이지 글 생성
# 원장 초안 참조. 확인 안 된 수치(사탐 선택 69.1%, 과탐 최대 8점, 국어 작년 최고점자 수)와 미확정 수업(겨울방학 특강)은 뺌.
B = 'box-sizing:border-box;overflow:hidden;width:100%;max-width:100%;'
TITLE = '2027학년도 수능 채점 결과｜영어 1등급 9.76%, 국어 130·수학 127 등급컷과 수학 변별력 (분당 이매동 코코스학원)'
LABELS = '수능,학습안내,고1영어,이매동 영어학원'
SUMMARY = '2027학년도 수능 채점 결과 영어 1등급은 9.76%로 지난해의 3배를 넘었고, 1등급 컷은 국어 130점·수학 127점이며 수학 최고점자는 605명으로 줄었습니다.'
H2 = '<h2 style="font-size:22px;font-weight:800;color:#1f3a8a;border-bottom:2px solid #dbe3f5;padding-bottom:6px;margin:30px 0 12px;">{}</h2>'
def table(head, rows):
    s = f'<div style="{B}overflow-x:auto;margin:14px 0;"><table style="width:100%;border-collapse:collapse;font-size:15.5px;"><tr>'
    s += ''.join(f'<th style="background:#1f3a8a;color:#fff;padding:8px 10px;text-align:left;">{h}</th>' for h in head) + '</tr>'
    for r in rows:
        s += '<tr>' + ''.join(f'<td style="border-bottom:1px solid #e3e8f2;padding:8px 10px;vertical-align:top;">{c}</td>' for c in r) + '</tr>'
    return s + '</table></div>'
def box(t):
    return f'<div style="{B}background:#f7f8fb;border:1px solid #dfe3ec;border-radius:10px;padding:14px 18px;margin:12px 0;">{t}</div>'
A = lambda u, t: f'<a href="{u}" target="_blank" rel="noopener" style="color:#1f3a8a;font-weight:700;">{t}</a>'
parts = [
 f'<div style="{B}font-family:\'Pretendard\',\'Malgun Gothic\',\'Apple SD Gothic Neo\',sans-serif;color:#222;line-height:1.85;font-size:17px;word-break:keep-all;">',
 f'<p class="cocos-summary" style="margin:0 0 14px;font-weight:800;color:#1B2A4A;">{SUMMARY}</p>',
 f'<div style="{B}margin:0 0 16px;text-align:center;"><img src="https://data.likasuni.com/img/cocos/2026-12-suneung2027-result-thumb.jpg" alt="2027학년도 수능 채점 결과 영어 1등급 9.76%" style="max-width:100%;width:480px;height:auto;border-radius:12px;"></div>',
 f'<div style="{B}background:#fffbe6;border:2px dashed #e6c200;border-radius:10px;padding:12px 16px;margin:0 0 16px;font-size:16px;">📄 12월 11일 성적표를 받았다면 → <a href="https://www.likasuni.com/2026/12/2027.html" target="_blank" rel="noopener" style="color:#1f3a8a;font-weight:800;">2027 수능 성적표 보는 법 (표준점수·백분위·등급)</a></div>',
 '<p>안녕하세요, 분당 이매동 코코스학원 리카수니 원장입니다. 12월 10일(목) 한국교육과정평가원이 2027학년도 수능 채점 결과를 발표했고, 수험생은 12월 11일(금) 성적통지표를 받습니다. 발표 수치를 영역별로 정리했습니다. 숫자는 평가원 발표를 전한 기사들끼리 서로 맞춰 본 것만 실었습니다.</p>',
 f'<div style="{B}background:#1f3a8a;color:#fff;border-radius:12px;padding:18px 20px;margin:22px 0;"><div style="font-size:19px;font-weight:800;margin-bottom:6px;">한 줄로 보면</div><div style="{B}">영어는 지난해보다 쉬워져 1등급이 3배 넘게 늘었고, 국어는 최고점이 내려갔습니다. 수학은 최고점이 그대로이면서 만점자가 줄어 정시에서 차이를 만드는 영역이 됐습니다.</div></div>',
 H2.format('1. 영역별 한눈에 보기'),
 table(['영역', '1등급 구분 점수', '1등급 비율', '표준점수 최고점', '최고점자'], [
   ['국어', '표준점수 130점', '4.75%', '139점 (지난해 147점)', '208명'],
   ['수학', '표준점수 127점', '5.49%', '139점 (지난해와 같음)', '605명 (지난해 780명)'],
   ['영어', '원점수 90점 (절대평가)', '9.76% (47,006명)', '—', '—'],
 ]),
 H2.format('2. 영어 — 1등급 9.76%, 1·2등급 합쳐 30.36%'),
 '<p>영어 응시자 481,630명 가운데 <b>47,006명(9.76%)</b>이 원점수 90점 이상으로 1등급을 받았습니다. 지난해 1등급 비율은 3.11%였으니 3배가 넘습니다. 절대평가가 시작된 2018학년도 이후로는 2021학년도(12.66%), 2018학년도(10.03%)에 이어 세 번째로 높습니다.</p>',
 '<p>2등급(80점 이상)까지 합하면 146,236명, <b>30.36%</b>로 절대평가 도입 이후 처음 30%를 넘었습니다.</p>',
 box('<b>영어 원장이 보는 점</b><br>· 1등급 비율이 한 해 만에 3.11% → 9.76%로 움직였습니다. 해마다 난이도가 크게 달라지니, 어려운 해에도 90점을 넘길 실력을 목표로 잡아야 합니다.<br>· 1등급이 많아지면 정시에서는 영어 점수 차가 작아집니다. 반대로 수시의 수능 최저학력기준을 맞출 때는 영어 등급이 여전히 그대로 쓰입니다.'),
 H2.format('3. 국어·수학 — 수학이 차이를 만들었습니다'),
 '<p><b>국어</b>는 1등급 구분 표준점수가 130점(23,019명, 4.75%)이고, 표준점수 최고점은 139점으로 지난해 147점보다 8점 내려갔습니다. 최고점을 받은 학생은 208명입니다.</p>',
 '<p><b>수학</b>은 1등급 구분 표준점수가 127점(25,586명, 5.49%)이고, 최고점은 지난해와 같은 139점입니다. 최고점자는 605명으로 지난해 780명보다 175명(22.4%) 줄었습니다. 국어와 영어가 쉬워진 해라 수학 점수가 정시 합격을 가르는 영역이 됐다는 분석이 많습니다.</p>',
 H2.format('4. 탐구 — 과목에 따라 점수 차가 커졌습니다'),
 table(['', '사회탐구', '과학탐구'], [
   ['1등급 구분 표준점수', '63점(생활과 윤리) ~ 68점(정치와 법)', '65점(물리학Ⅰ) ~ 69점(화학Ⅱ)'],
   ['표준점수 최고점', '65점(생활과 윤리) ~ 77점(정치와 법), 차이 12점 (지난해 6점)', '과탐 최고는 화학Ⅱ 75점'],
   ['응시가 많은 과목', '사회·문화 271,115명, 생활과 윤리 228,617명', '지구과학Ⅰ 75,550명, 생명과학Ⅰ 67,068명'],
 ]),
 '<p>생활과 윤리는 1등급 비율이 10.66%인데 2등급은 0.68%에 그쳐, 높은 점수에 학생이 몰렸습니다. 같은 1등급이라도 과목마다 표준점수가 달라, 대학별 변환표준점수를 꼭 확인해야 합니다.</p>',
 H2.format('5. 중3·고1·고2가 지금 볼 것'),
 '<p>이번 결과에서 보이는 흐름은 단순합니다. 영어는 1등급을 안정적으로 받아 두고, 국어·수학의 어려운 문항에서 점수를 지키는 학생이 유리합니다.</p>',
 box('· <b>중3</b>: 고1 3월 모의고사(영어 45문항 70분)가 첫 시험입니다. 겨울방학에 어휘와 구문을 먼저 잡아 두면 모의고사와 첫 내신을 함께 준비할 수 있습니다.<br>· <b>고1·고2</b>: 영어는 어려운 해 기준으로 90점을 넘기는지 모의고사로 확인하고, 수학은 고난도 문항까지 풀어 보는 시간을 따로 두세요.'),
 '<p>코코스학원 2027년 고1 준비반은 영어·수학·영어수학 통합 중에서 고를 수 있고, 영어반은 수능 문법 실전문제와 미니 모의고사로 수업합니다. 아이에게 맞는 순서가 궁금하시면 상담 때 함께 정리해 드립니다.</p>',
 f'<p style="font-size:14px;color:#222;">※ 수치 출처: 한국교육과정평가원 2027학년도 수능 채점 결과 발표(2026.12.10)를 전한 보도 — {A("https://www.hankyung.com/article/2026121018661","한국경제")}, {A("https://www.edpl.co.kr/news/articleView.html?idxno=22299","교육플러스")}, {A("https://gosiweek.com/article/1065590746853564","고시위크")}, {A("https://www.segye.com/newsView/20261210516097","세계일보(수학)")}, {A("https://www.segye.com/newsView/20261210516098","세계일보(사탐)")}. 대학별 반영 방법은 각 대학 모집요강을 확인하세요.</p>',
 '<p style="font-size:15px;">함께 보시면 좋은 글<br>· <a href="https://www.cocosedu.co.kr/2026/11/1-3-45-70-1.html" style="color:#1f3a8a;font-weight:700;">고1 3월 모의고사 영어 준비</a><br>· <a href="https://www.cocosedu.co.kr/2026/11/1-3-3.html" style="color:#1f3a8a;font-weight:700;">중3 겨울방학 영어 공부 순서</a><br>· <a href="https://www.cocosedu.co.kr/2026/11/1-5-7.html" style="color:#1f3a8a;font-weight:700;">2027년 고1 준비반 모집 안내</a></p>',
]
src = open('blog_queue/cocos-2026-12-go1-prep-first-class.html').read()
tail = src[src.index('\n<div style="box-sizing:border-box;overflow:hidden;width:100%;max-width:100%;background:#f7f8fb;border:1px solid #dfe3ec;border-radius:10px;padding:14px 18px;margin:12px 0;"><b>코코스학원 이매관 안내</b>'):]
tail = tail.replace('이매동·야탑동·판교 인근 중3 학생 상담 가능', '이매동·야탑동·판교 인근 중·고등 학생 상담 가능')
html = '\n'.join(parts) + '\n' + tail
import re
t = re.sub('<[^>]+>', '', html)
for bad in ['예비', '선행', '1등급 완성', '성적을 책임', '100% 소화', '완벽 대비', '가장 중요', '독보적', '검증된', '특강']:
    assert bad not in t, bad
open('blog_queue/cocos-2026-12-suneung2027-result.html', 'w').write(html + '\n')
print(TITLE); print(LABELS); print(len(html))
