# 이매중 2학년 과학 2학기 1차(중간) 분석 글 5편 생성 (2026-12-06)
# 쓰는 법: python3 gen_imaems_g2_science.py [links.json]
import json, sys, os

Q = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'blog_queue')
L = {'main': '#', 'q2': '#', 'q9': '#', 'q18': '#', 'seo': '#'}
if len(sys.argv) > 1:
    L.update(json.load(open(sys.argv[1])))

NAVY = '#1B2A4A'
WRAP0 = "<div style=\"box-sizing:border-box;overflow:hidden;width:100%;max-width:100%;font-family:'Pretendard','Malgun Gothic','Apple SD Gothic Neo',sans-serif;color:#1F2430;line-height:1.8;font-size:16.5px;word-break:keep-all;\">"
B = 'box-sizing:border-box;max-width:100%;'


def p(t):
    return '<p style="margin:0 0 14px;">' + t + '</p>'


def h(n, t, right=''):
    r = ('<span style="font-size:13px;font-weight:500;color:#5B6475;margin-left:auto;">' + right + '</span>') if right else ''
    return ('<div style="' + B + 'display:flex;align-items:center;flex-wrap:wrap;gap:8px;margin:30px 0 12px;"><span style="box-sizing:border-box;display:inline-flex;align-items:center;justify-content:center;width:26px;height:26px;border-radius:50%;background:#1B2A4A;color:#fff;font-size:14px;font-weight:800;flex:none;">'
            + str(n) + '</span><span style="font-size:21px;font-weight:800;color:#1B2A4A;">' + t + '</span>' + r + '</div>')


def stats(items, label_top=False):
    out = '<div style="' + B + 'display:flex;flex-wrap:wrap;gap:8px;margin:10px 0;">'
    for a, b in items:
        if label_top:
            out += '<div style="box-sizing:border-box;flex:1 1 calc(25% - 6px);min-width:120px;border:1px solid #D5DBE6;border-radius:10px;padding:10px 14px;background:#fff;"><div style="font-size:13px;color:#5B6475;">' + a + '</div><div style="font-size:19px;font-weight:900;color:#1B2A4A;">' + b + '</div></div>'
        else:
            out += '<div style="box-sizing:border-box;flex:1 1 calc(25% - 6px);min-width:120px;border:1px solid #D5DBE6;border-radius:10px;padding:12px 14px;background:#fff;"><div style="font-size:20px;font-weight:900;color:#1B2A4A;line-height:1.25;">' + a + '</div><div style="font-size:13.5px;color:#5B6475;margin-top:2px;">' + b + '</div></div>'
    return out + '</div>'


def big(num, unit, text):
    return ('<div style="' + B + 'display:flex;flex-wrap:wrap;align-items:center;gap:10px 18px;background:#1B2A4A;color:#fff;border-radius:14px;padding:18px 20px;margin:16px 0;"><div style="font-size:44px;font-weight:900;color:#FFC857;line-height:1;white-space:nowrap;">'
            + num + '<span style="font-size:18px;color:#fff;font-weight:700;">' + unit + '</span></div><div style="box-sizing:border-box;flex:1 1 240px;font-size:16.5px;line-height:1.7;">' + text + '</div></div>')


def g(t):
    return '<b style="color:#FFC857;">' + t + '</b>'


TH = 'background:#E9EDF5;color:#1B2A4A;text-align:left;padding:8px 10px;font-size:14px;white-space:nowrap;'
TD = 'padding:8px 10px;border-bottom:1px solid #D5DBE6;vertical-align:top;'
TD1 = TD + 'font-weight:800;color:#1B2A4A;white-space:nowrap;'


def table(head, rows):
    out = '<div style="' + B + 'overflow-x:auto;"><table style="box-sizing:border-box;width:100%;border-collapse:collapse;font-size:15px;"><tr>'
    out += ''.join('<th style="' + TH + '">' + x + '</th>' for x in head) + '</tr>'
    for r in rows:
        out += '<tr>' + ''.join('<td style="' + (TD1 if i == 0 else TD) + '">' + x + '</td>' for i, x in enumerate(r)) + '</tr>'
    return out + '</table></div>'


def stackbar(parts):
    out = '<div style="' + B + 'display:flex;height:34px;border-radius:8px;overflow:hidden;margin:4px 0 10px;">'
    for name, pts, col in parts:
        out += '<div style="box-sizing:border-box;width:' + str(pts) + '%;background:' + col + ';color:#fff;font-size:13px;font-weight:700;display:flex;align-items:center;justify-content:center;white-space:nowrap;overflow:hidden;">' + name + '</div>'
    return out + '</div>'


def comp_table(rows):
    th = 'text-align:left;font-weight:500;color:#5B6475;font-size:13px;padding:6px 8px;border-bottom:1px solid #D5DBE6;'
    td = 'padding:8px;border-bottom:1px solid #D5DBE6;vertical-align:top;'
    out = '<div style="' + B + 'overflow-x:auto;"><table style="box-sizing:border-box;width:100%;border-collapse:collapse;font-size:15px;"><tr><th style="' + th + '">구분</th><th style="' + th + '">문항·내용</th><th style="' + th + 'text-align:right;">배점</th></tr>'
    for name, col, content, pts in rows:
        out += ('<tr><td style="' + td + '"><span style="display:inline-block;width:11px;height:11px;border-radius:3px;background:' + col + ';margin-right:6px;vertical-align:-1px;"></span>' + name
                + '</td><td style="' + td + '">' + content + '</td><td style="' + td + 'text-align:right;font-weight:800;white-space:nowrap;">' + pts + '점</td></tr>')
    return out + '</table></div>'


def bars(rows, mx):
    out = '<div style="' + B + '">'
    for name, n, pts, gold in rows:
        w = round(pts / mx * 100, 1)
        out += ('<div style="' + B + 'display:flex;align-items:center;gap:10px;margin:7px 0;font-size:15px;"><div style="box-sizing:border-box;flex:0 0 132px;">' + name
                + '</div><div style="box-sizing:border-box;flex:1 1 auto;height:16px;background:#E9EDF5;border-radius:5px;overflow:hidden;"><div style="height:100%;width:' + str(w) + '%;background:' + ('#FFC857' if gold else '#2E4372')
                + ';"></div></div><div style="box-sizing:border-box;flex:0 0 84px;text-align:right;color:#5B6475;font-size:13.5px;">' + str(n) + '문항 ' + str(pts) + '점</div></div>')
    return out + '</div>'


def note(lines):
    return '<div style="' + B + 'border:1px solid #D5DBE6;border-top:4px solid #FFC857;border-radius:10px;padding:14px 18px;margin:14px 0;background:#fff;">' + '<br>'.join('· ' + x for x in lines) + '</div>'


def cards(items):
    out = '<div style="' + B + 'display:flex;flex-wrap:wrap;gap:10px;">'
    for t, body, foot in items:
        out += ('<div style="box-sizing:border-box;flex:1 1 200px;border:1px solid #D5DBE6;border-top:4px solid #FFC857;border-radius:10px;padding:12px 14px;background:#fff;"><div style="font-size:16px;font-weight:900;color:#1B2A4A;margin-bottom:4px;">' + t
                + '</div><div style="font-size:15px;line-height:1.65;">' + body + '</div><div style="font-size:13px;color:#5B6475;margin-top:6px;">' + foot + '</div></div>')
    return out + '</div>'


def split(no, tag, head, body):
    return ('<div style="' + B + 'display:flex;flex-wrap:wrap;border:1px solid #D5DBE6;border-radius:10px;overflow:hidden;margin:10px 0;background:#fff;"><div style="box-sizing:border-box;flex:0 0 96px;background:#1B2A4A;color:#fff;display:flex;flex-direction:column;align-items:center;justify-content:center;padding:12px 6px;text-align:center;"><div style="font-size:18px;font-weight:900;line-height:1.2;">'
            + no + '</div><div style="font-size:12.5px;opacity:.85;margin-top:4px;">' + tag + '</div></div><div style="box-sizing:border-box;flex:1 1 220px;padding:12px 16px;"><div style="font-size:16.5px;font-weight:900;color:#1B2A4A;margin-bottom:4px;">'
            + head + '</div><div style="font-size:15.5px;line-height:1.7;">' + body + '</div></div></div>')


def olist(items):
    return '<div style="' + B + 'background:#FFF4D9;border:1.5px solid #FFC857;border-radius:12px;padding:12px 18px 12px 8px;"><ol style="margin:0;padding-left:26px;">' + ''.join('<li style="margin:6px 0;"><b style="color:#1B2A4A;">' + a + '</b> ' + b + '</li>' for a, b in items) + '</ol></div>'


def methods(items):
    return '<div style="' + B + 'display:flex;flex-wrap:wrap;gap:12px 16px;">' + ''.join('<div style="box-sizing:border-box;flex:1 1 280px;border-left:4px solid #1B2A4A;padding:4px 0 4px 12px;"><div style="font-weight:800;color:#1B2A4A;">' + a + '</div><div style="font-size:15px;">' + b + '</div></div>' for a, b in items) + '</div>'


def trap(t):
    return '<div style="' + B + 'border:1px solid #f3d38a;border-left:6px solid #E0A526;border-radius:10px;padding:12px 16px;background:#fffaf0;margin:10px 0;">' + t + '</div>'


def linkbox(title, sub, links):
    s = '<div style="' + B + 'background:#FFF4D9;border:1.5px solid #FFC857;border-radius:10px;padding:14px 18px;margin:20px 0;"><b>' + title + '</b><br>' + (sub + '<br>' if sub else '')
    s += '<br>'.join('<a href="' + u + '" style="color:#1B2A4A;font-weight:700;">' + t + ' →</a>' for t, u in links)
    return s + '</div>'


def check(lines):
    return '<div style="' + B + 'background:#f0fdf4;border:1px solid #bbf7d0;border-radius:10px;padding:14px 18px;margin:12px 0;">' + '<br>'.join('☐ ' + x for x in lines) + '</div>'


def small(t):
    return '<p style="font-size:14px;color:#666;margin:10px 0;">' + t + '</p>'


CTA = '''<div style="box-sizing:border-box;max-width:100%;background:#1B2A4A;color:#fff;border-radius:14px;padding:20px;margin:26px 0 10px;text-align:center;">
<div style="font-size:19px;font-weight:800;margin-bottom:8px;">상담·등록 문의</div>
<div>
<a href="https://talk.naver.com/profile/c/cocos" target="_blank" rel="noopener" style="display:inline-block;background:#fff;color:#1B2A4A;font-weight:800;padding:10px 18px;border-radius:8px;text-decoration:none;margin:4px;">네이버 톡톡 상담</a>
<a href="tel:0317060505" style="display:inline-block;background:#fff;color:#1B2A4A;font-weight:800;padding:10px 18px;border-radius:8px;text-decoration:none;margin:4px;">031-706-0505</a>
<a href="https://www.cocosedu.co.kr/p/blog-page_08.html" style="display:inline-block;background:#FFC857;color:#1f2a44;font-weight:800;padding:10px 18px;border-radius:8px;text-decoration:none;margin:4px;">무료 레벨테스트 예약</a>
</div>
<div style="font-size:14px;color:#dbe4ff;margin-top:10px;">경기 성남시 분당구 판교로 476 2층 코코스학원 이매관<br>상담 평일 14:00~22:00, 토 10:00~18:00 · 교습비는 상담 시 안내</div>
</div>
</div>'''

FOOT_MAIN = small('※ 학교 정답지가 공개되지 않아 정답은 코코스학원 풀이 기준입니다. 시험 문제 원문은 학교에 저작권이 있어 싣지 않았습니다. 평가 비율·수행평가·기말 일정은 이매중학교 가정통신문 「2026학년도 2학기 평가 계획 안내」(2026.9.2)와 2차 정기시험 안내를 따랐습니다.')
FOOT_Q = small('※ 학교 정답지가 공개되지 않아 정답은 코코스학원 풀이 기준입니다. 시험 문제 원문은 학교에 저작권이 있어 필요한 부분만 짧게 옮겼습니다.')

INTRO_Q = '안녕하세요, 이매동 코코스학원 리카수니 원장입니다. 이매중학교 2학년 <b>2학기 1차 정기시험(과학, 9월 22일)</b>에서 점수를 가른 문항을 골라 하나씩 분석합니다. 이번 글은 <b>{}</b>입니다.'

SCI_METHODS = [
    ('원리 중심 개념 이해', '실험 도구와 과정마다 “왜 이렇게 하는지”를 원리로 연결해 설명'),
    ('당일 완전 학습', '그날 배운 개념과 유형은 당일 테스트로 확인하고 귀가'),
    ('학교별 기출 워크북', '이매동 학교별 기출 경향을 분석한 코코스 자체 워크북으로 실전 연습'),
    ('수요일 오답 클리닉', '모든 반 공통 문제 풀이 세션에서 오답 정리와 취약 단원 보완'),
]


def series_links(skip):
    items = [('q2', '2번 광합성 실험 과정 — 도구마다 이유가 있다 (5점)'),
             ('q9', '9번 낮과 밤의 기체 교환 (5점)'),
             ('q18', '18번 그래프로 저항 구하기 (5점)'),
             ('seo', '논술형 — 알루미늄 캔과 정전기 유도 (6점)')]
    links = [(t, L[k]) for k, t in items if k != skip]
    links.append(('시험 전체 분석(23문항 한눈에 보기)', L['main']))
    return linkbox('이매중 2학년 과학 2학기 중간, 꼭 봐야 할 문항 분석', '', links)


# ---------------- 본문: 전체 분석 ----------------
main = WRAP0 + '\n' + '\n'.join([
    p('안녕하세요, 이매동 코코스학원 리카수니 원장입니다. 이매중학교 2학년 학생들이 <b>9월 22일 2학기 1차 정기시험(과학)</b>을 치렀습니다. 시험지를 한 문항씩 모두 풀고 분석해, 어떤 시험이었고 어디서 점수가 갈렸는지 한눈에 보실 수 있도록 정리했습니다. 2학년은 <b>12월 10일(목)</b> 2차 정기시험(기말)에서 과학을 봅니다. 기말 전에 이 학교의 출제 방식을 먼저 확인해 보세요.'),
    h(1, '시험 개요'),
    stats([('23문항', '6쪽 · 100점 만점'), ('22 · 94점', '선택형(문항당 3~5점)'), ('1 · 6점', '논술형((1) 2점 · (2) 4점)'), ('30%', '학기 성적 중 1차 지필 비율')]),
    big('45', '점', '5점짜리 9문항이 45점이고, ' + g('9문항 모두 실험·그래프·회로 그림') + '을 보고 판단합니다.<br>용어를 외운 것만으로는 부족하고, ' + g('그림 속 과정을 해석') + '해야 점수가 나오는 시험입니다.'),
    h(2, '문항 구성', '배점 기준'),
    stackbar([('실험 26', 26, '#2E4372'), ('13', 13, '#1B2A4A'), ('11', 11, '#4F6699'), ('정전기 18', 18, '#E0A526'), ('회로 22', 22, '#C98A12'), ('10', 10, '#9AA4B5')]),
    comp_table([
        ('광합성 실험과 조건', '#2E4372', '1~5번, 7번 — 촛불과 식물, 검정말 녹말 확인, 시금치 잎 띄우기, 환경 요인 그래프', '26'),
        ('광합성과 호흡', '#1B2A4A', '6·8·9번 — 광합성 식, 광합성·호흡 비교, 낮과 밤의 기체 교환', '13'),
        ('양분의 생성·이동·저장', '#4F6699', '10~12번 — 포도당·녹말·설탕, 체관, 저장 기관', '11'),
        ('정전기', '#E0A526', '13~15번, 논술형 — 마찰 전기, 정전기 유도, 검전기, 알루미늄 캔', '18'),
        ('전류·전압과 회로', '#C98A12', '16·17·19~21번 — 물 흐름 모형, 전류 방향, 가정 전기 배선, 전구 연결, 전류계', '22'),
        ('전압·전류·저항 관계', '#9AA4B5', '18·22번 — 그래프로 저항 구하기, 실험 표 해석', '10'),
    ]),
    note(['<b>식물과 에너지 50점, 전기 50점</b>으로 정확히 반씩 나왔습니다.', '두 단원 모두 <b>실험 과정과 결과 해석</b>이 중심입니다.']),
    h(3, '유형 분포', '배점 기준'),
    bars([('ㄱ·ㄴ·ㄷ 있는 대로', 11, 46, False), ('옳은 것 고르기', 6, 28, False), ('옳지 않은 것', 3, 13, False), ('짝짓기 표', 2, 7, False), ('논술형', 1, 6, True)], 46),
    note(['<b>절반 가까이(11문항 46점)</b>가 ㄱ·ㄴ·ㄷ 보기를 있는 대로 고르는 형식입니다.', '보기 하나하나를 <b>맞다·틀리다로 판정</b>해야 하고, 하나만 잘못 봐도 틀립니다.', '계산 문항은 많지 않지만 <b>그래프 눈금과 단위(mA·A)</b>에서 실수가 납니다.', '논술형은 <b>조건 세 가지</b>를 모두 넣어 써야 합니다.']),
    h(4, '이매중 출제의 세 가지 원칙'),
    cards([
        ('① 실험은 과정의 이유', '알루미늄 포일·에탄올·아이오딘 용액·탄산수소 나트륨 수용액을 <b>왜 쓰는지</b> 묻습니다. 결과만 외우면 보기 판정이 막힙니다.', '2·4·5번'),
        ('② 이름 바꿔치기', '이산화 탄소↔산소, 포도당↔녹말↔설탕, 물관↔체관, 전류↔전자의 방향처럼 <b>짝을 바꿔 넣은 보기</b>가 많습니다.', '6·9·10·17번'),
        ('③ 그림에서 숫자 읽기', '그래프에서 저항을 구하고, 표의 <b>mA를 A로 바꿔</b> 저항을 계산합니다.', '18·22번'),
    ]),
    h(5, '점수가 갈린 세 곳'),
    split('2번', '실험 · 5점', '알루미늄 포일·에탄올·아이오딘 — 도구마다 이유가 있다', '검정말 실험의 과정 (가)~(다)를 보기 네 개로 묻습니다. 에탄올 물중탕은 <b>잎을 탈색</b>하려는 것이고, 아이오딘 용액은 <b>녹말만</b> 확인합니다. “녹말과 산소를 확인”처럼 반쯤 맞는 보기를 걸러 내야 합니다.'),
    split('9번', '그림 · 5점', '낮에는 둘 다, 밤에는 호흡만', '그림 속 화살표 A~D가 각각 어떤 기체인지, 낮에 광합성과 호흡 중 무엇이 더 많은지 판단합니다. 광합성에서 나온 <b>산소가 호흡에 다시 쓰인다</b>는 연결이 정답입니다.'),
    split('18번', '그래프 · 5점', '기울기는 저항이 아니다', '전류-전압 그래프에서 니크롬선 A·B의 저항을 직접 구해야 합니다. A는 <b>5Ω</b>, B는 <b>15Ω</b>이고, 그래프 기울기는 저항이 아니라 <b>저항의 역수</b>입니다.'),
    h(6, '논술형 6점 — 특징과 감점 포인트'),
    table(['문항', '내용', '감점 포인트', '배점'], [
        ['논술형 (1)', '(-)로 대전된 플라스틱 자를 빈 알루미늄 캔에 가까이 할 때 캔이 어떻게 되는지', '이동 방향(A 또는 B)을 반드시 포함', '2점'],
        ['논술형 (2)', '알루미늄 캔이 움직이는 원인', '조건 세 가지 — 전자의 이동 방향, A·B쪽 전하의 종류, 캔과 자 사이 전기력 — 를 모두 써야 함', '4점'],
    ]),
    note(['이매중 2학년 과학은 <b>수행평가가 40%</b>이고, 그중 <b>저항·전류·전압 관계(논술형) 20점</b>과 <b>식물의 광합성과 호흡(논술형) 20점</b>이 이번 시험 단원과 같습니다.', '지필 논술형을 연습하면 수행평가 논술까지 함께 준비됩니다.']),
    h(7, '이 학교에서 점수가 갈리는 지점'),
    olist([
        ('실험은 결과보다 “왜”를 묻습니다.', '도구와 과정마다 쓰는 이유를 말로 설명할 수 있어야 합니다.'),
        ('ㄱ·ㄴ·ㄷ 보기를 하나씩 판정해야 합니다.', '11문항 46점이 이 형식이라, 아는 개념도 보기 하나에서 틀립니다.'),
        ('비슷한 이름을 바꾼 보기에서 갈립니다.', '기체·양분·관다발·전하의 이름을 짝으로 정확히 묶어 외워야 합니다.'),
        ('같은 단원이 수행평가 논술로 다시 나옵니다.', '광합성과 호흡, 저항·전류·전압 관계를 근거 문장으로 써 보는 연습이 필요합니다.'),
    ]),
    h(8, '코코스학원은 이렇게 준비시킵니다'),
    p('코코스학원 과학은 <b>최유림 선생님</b>이 초6부터 고등 통합과학·수능 과학까지 지도합니다. 한 반은 최대 7명입니다.'),
    methods(SCI_METHODS),
    h(9, '학부모님께 드리는 확인 질문'),
    linkbox('꼭 봐야 할 문항 분석 4편', '점수를 가른 문항을 하나씩 자세히 풀었습니다.', [
        ('2번 광합성 실험 과정 — 도구마다 이유가 있다 (5점)', L['q2']),
        ('9번 낮과 밤의 기체 교환 (5점)', L['q9']),
        ('18번 그래프로 저항 구하기 (5점)', L['q18']),
        ('논술형 — 알루미늄 캔과 정전기 유도 (6점)', L['seo']),
    ]),
    check(['실험 문제에서 결과는 아는데 <b>왜 그 과정을 하는지</b> 설명하지 못하나요?', '<b>이산화 탄소와 산소</b>, <b>포도당·녹말·설탕</b>을 자주 바꿔 쓰나요?', '그래프나 표에서 <b>단위(mA·A)</b>를 놓쳐 계산이 틀린 적이 있나요?']),
    p('하나라도 해당된다면 이매중 과학 내신에서 점수를 잃기 쉬운 부분입니다. 상담 때 아이의 시험지를 가져오시면 어디서 점수를 잃었는지 함께 봐 드리고, 지금 실력에 맞는 출발점을 안내해 드립니다.'),
    FOOT_MAIN,
    CTA])

# ---------------- 2번 ----------------
q2 = WRAP0 + '\n' + '\n'.join([
    p(INTRO_Q.format('2번 광합성 실험 과정')),
    stats([('문항', '2번'), ('유형', '실험 과정 · 있는 대로'), ('배점', '5점'), ('정답', '③ ㄱ, ㄴ, ㄷ')], True),
    big('4', '개', '보기 ' + g('네 개를 모두') + ' 맞다·틀리다로 판정해야 합니다.<br>실험 도구마다 ' + g('쓰는 이유') + '를 알아야 풀리는 문항입니다.'),
    h(1, '실험 과정 정리'),
    table(['과정', '하는 일', '이유'], [
        ['(가)', '검정말 시험관 두 개 중 B만 알루미늄 포일로 감싸 햇빛에 1시간', 'B는 빛을 막아 광합성을 못 하게 한 비교 대상'],
        ['(나)', '검정말을 에탄올이 든 시험관에 넣어 물중탕', '잎을 탈색해 색 변화를 잘 보이게'],
        ['(다)', '잎에 아이오딘-아이오딘화 칼륨 용액', '녹말이 있으면 청람색'],
    ]),
    h(2, '보기 판정'),
    table(['보기', '판정', '근거'], [
        ['ㄱ', '○', '빛이 있든 없든 살아 있는 검정말은 A·B 모두 호흡을 합니다.'],
        ['ㄴ', '○', '햇빛이 잘 비치는 곳에 두는 것은 광합성에 빛이 필요하기 때문입니다.'],
        ['ㄷ', '○', '(나) 에탄올 물중탕은 잎을 탈색하기 위한 과정입니다.'],
        ['ㄹ', '×', '아이오딘 용액은 <b>녹말</b>만 확인합니다. 산소는 확인할 수 없습니다.'],
    ]),
    h(3, '함정 포인트'),
    trap('ㄹ은 “녹말과 산소”처럼 <b>맞는 말에 틀린 말을 하나 붙인</b> 보기입니다. 앞부분만 보고 고르면 틀립니다. ㄱ도 “빛을 막은 B는 아무것도 안 한다”고 생각하면 놓칩니다. 호흡은 빛과 관계없이 늘 일어납니다. 바로 다음 3번에서는 청람색으로 변하는 시험관이 <b>A</b>이고 원인 물질이 <b>녹말</b>인지를 다시 묻습니다.'),
    h(4, '이렇게 대비하세요'),
    olist([
        ('도구마다 “왜”를 한 줄로.', '알루미늄 포일·에탄올·아이오딘 용액·탄산수소 나트륨 수용액의 역할을 카드로 정리합니다.'),
        ('검출 약품과 검출 물질 짝짓기.', '아이오딘 용액은 녹말, 석회수는 이산화 탄소처럼 하나씩 묶습니다.'),
        ('“늘 일어나는 것” 기억하기.', '호흡은 낮과 밤, 빛과 관계없이 일어납니다.'),
    ]),
    h(5, '코코스학원 수업에서는'),
    methods(SCI_METHODS[:2]),
    series_links('q2'), FOOT_Q, CTA])

# ---------------- 9번 ----------------
q9 = WRAP0 + '\n' + '\n'.join([
    p(INTRO_Q.format('9번 낮과 밤의 기체 교환')),
    stats([('문항', '9번'), ('유형', '그림 해석 · 옳은 것'), ('배점', '5점'), ('정답', '④')], True),
    big('2', '가지', '낮에는 ' + g('광합성과 호흡') + '이 함께, 밤에는 ' + g('호흡만') + ' 일어납니다.<br>그림 속 화살표 A~D가 어떤 기체인지 먼저 정해야 합니다.'),
    h(1, '그림 정리'),
    table(['때', '일어나는 일', '들어가는 기체', '나오는 기체'], [
        ['낮', '(가) 광합성 + (나) 호흡, 광합성이 더 많음', 'A 이산화 탄소', 'B 산소'],
        ['밤', '(나) 호흡만', 'C 산소', 'D 이산화 탄소'],
    ]),
    h(2, '선택지 판정'),
    table(['선택지', '판정', '근거'], [
        ['①', '×', '(가) 광합성은 빛이 있어야 일어납니다.'],
        ['②', '×', 'A는 이산화 탄소지만 C는 산소입니다.'],
        ['③', '×', '낮에는 광합성 (가)가 호흡 (나)보다 많습니다.'],
        ['④', '○', '광합성에서 나온 산소가 호흡에 다시 쓰이기도 합니다.'],
        ['⑤', '×', '낮에도 호흡은 하므로 이산화 탄소가 생깁니다. 다만 광합성에 쓰여 밖으로 덜 나올 뿐입니다.'],
    ]),
    h(3, '함정 포인트'),
    trap('“낮에는 광합성, 밤에는 호흡”으로만 외우면 ⑤를 고르게 됩니다. 식물은 <b>낮에도 호흡</b>합니다. 같은 시험 8번도 “호흡은 빛이 없을 때만 일어난다”를 틀린 설명으로 냈습니다. 이매중은 이 오개념을 두 문항에서 확인했습니다.'),
    h(4, '이렇게 대비하세요'),
    olist([
        ('표 한 장으로 비교.', '광합성과 호흡을 장소(엽록체·마이토콘드리아), 시간, 들어가고 나오는 기체로 나란히 적습니다.'),
        ('화살표에 이름 붙이기.', '그림 문제는 선택지보다 먼저 화살표마다 기체 이름을 적습니다.'),
        ('“~만”이 들어간 보기 의심하기.', '“빛이 없을 때만”, “A에서만”처럼 범위를 좁힌 말이 함정인 경우가 많습니다.'),
    ]),
    h(5, '코코스학원 수업에서는'),
    methods([SCI_METHODS[0], SCI_METHODS[3]]),
    series_links('q9'), FOOT_Q, CTA])

# ---------------- 18번 ----------------
q18 = WRAP0 + '\n' + '\n'.join([
    p(INTRO_Q.format('18번 그래프로 저항 구하기')),
    stats([('문항', '18번'), ('유형', '그래프 · 있는 대로'), ('배점', '5점'), ('정답', '① ㄱ, ㄹ')], True),
    big('15', 'Ω', '니크롬선 B의 저항입니다. 그래프에서 ' + g('직접 읽어 계산') + '해야 나오는 값입니다.<br>' + g('기울기 = 저항') + '으로 착각하면 ㄴ을 고르게 됩니다.'),
    h(1, '그래프 읽기'),
    table(['니크롬선', '그래프에서 읽은 값', '저항 (전압 ÷ 전류)'], [
        ['A', '2V일 때 0.4A, 5V일 때 1.0A', '5Ω'],
        ['B', '3V일 때 0.2A, 6V일 때 0.4A', '15Ω'],
    ]),
    h(2, '보기 판정'),
    table(['보기', '판정', '근거'], [
        ['ㄱ', '○', 'A의 저항은 5V ÷ 1.0A = 5Ω입니다.'],
        ['ㄴ', '×', '전류-전압 그래프의 기울기는 전류 ÷ 전압으로, 저항의 <b>역수</b>입니다.'],
        ['ㄷ', '×', '굵기가 같으면 길수록 저항이 큽니다. 저항이 더 큰 <b>B가 더 깁니다</b>.'],
        ['ㄹ', '○', 'B의 저항이 15Ω이므로 18V ÷ 15Ω = 1.2A입니다.'],
    ]),
    h(3, '함정 포인트'),
    trap('같은 시험 22번도 비슷한 함정을 냈습니다. 표의 전류가 <b>mA</b>로 적혀 있어 1.5V ÷ 150mA를 그대로 나누면 “0.01Ω”이 나옵니다. 150mA는 0.15A이므로 저항은 <b>10Ω</b>입니다. 단위를 바꾸지 않으면 틀린 보기를 맞다고 고르게 됩니다.'),
    h(4, '이렇게 대비하세요'),
    olist([
        ('눈금 두 점 이상 읽기.', '그래프 위에서 정확히 만나는 점을 찾아 전압과 전류를 함께 적습니다.'),
        ('기울기의 뜻 말로 쓰기.', '“전류-전압 그래프의 기울기가 클수록 저항이 작다”를 문장으로 정리합니다.'),
        ('단위 먼저 통일.', 'mA는 1000으로 나눠 A로 바꾼 뒤 계산합니다.'),
    ]),
    h(5, '코코스학원 수업에서는'),
    methods([SCI_METHODS[1], SCI_METHODS[2]]),
    series_links('q18'), FOOT_Q, CTA])

# ---------------- 논술형 ----------------
seo = WRAP0 + '\n' + '\n'.join([
    p(INTRO_Q.format('논술형 — 알루미늄 캔과 정전기 유도')),
    stats([('문항', '논술형 1'), ('유형', '현상 서술'), ('배점', '6점'), ('구성', '(1) 2점 · (2) 4점')], True),
    big('3', '가지', '(2)는 ' + g('전자의 이동 방향, A·B쪽 전하, 전기력') + '을 모두 넣어야 합니다.<br>하나라도 빠지면 감점되는 ' + g('조건형 서술') + '입니다.'),
    h(1, '실험 상황'),
    table(['과정', '내용'], [
        ['(가)', '책상 위에 빈 알루미늄 캔을 눕혀 놓습니다.'],
        ['(나)', '플라스틱 자를 털가죽으로 여러 번 문지릅니다.'],
        ['(다)', '(-)전하로 대전된 플라스틱 자를 캔의 A쪽 가까이 가져갑니다.'],
    ]),
    h(2, '모범 답안 예시'),
    table(['문항', '답안 예시'], [
        ['(1) 2점', '알루미늄 캔은 플라스틱 자 쪽인 <b>A 방향</b>으로 굴러온다.'],
        ['(2) 4점', '(-)전하를 띤 자가 가까이 오면 캔 속 <b>전자가 밀려나 B쪽으로 이동</b>한다. 그래서 자와 가까운 <b>A쪽은 (+)전하, B쪽은 (-)전하</b>를 띤다. 자와 A쪽 사이에 <b>서로 끌어당기는 전기력</b>이 작용해 캔이 자 쪽으로 움직인다.'],
    ]),
    h(3, '감점 포인트'),
    trap('① “(+)전하가 A쪽으로 이동한다”고 쓰면 틀립니다. 금속에서 움직이는 것은 <b>전자</b>입니다. ② 방향만 쓰고 이유를 빼거나, 전하의 종류를 A·B 한쪽만 쓰면 조건을 채우지 못합니다. ③ “밀어낸다”와 “끌어당긴다”를 섞어 쓰지 않도록, 자와 A쪽 사이의 힘이 무엇인지 분명히 씁니다.'),
    h(4, '같은 단원 객관식도 함께'),
    p('같은 시험 13~15번도 정전기를 다뤘습니다. 14번은 대전체가 (-)일 때와 (+)일 때 <b>전자가 어느 쪽으로 가는지</b>, 15번은 (+)대전체를 검전기에 가까이 할 때 금속박이 왜 벌어지는지를 묻습니다. 원자핵은 움직이지 않는다는 점이 두 문항 모두의 열쇠입니다.'),
    h(5, '이렇게 대비하세요'),
    olist([
        ('그림에 전자 화살표 그리기.', '대전체를 가까이 하면 전자가 어디로 가는지 먼저 그립니다.'),
        ('조건 번호 붙여 쓰기.', '답을 쓴 뒤 조건 1·2·3이 문장에 다 들어갔는지 번호로 확인합니다.'),
        ('수행평가와 연결.', '이매중 2학년 수행평가에도 저항·전류·전압 관계 논술 20점이 있어, 근거 문장 쓰기 연습이 두 번 쓰입니다.'),
    ]),
    h(6, '코코스학원 수업에서는'),
    methods([SCI_METHODS[0], SCI_METHODS[3]]),
    series_links('seo'), FOOT_Q, CTA])

files = {
    'cocos-2026-12-imaems-g2-science.html': main,
    'cocos-2026-12-imaems-g2-sci-q2.html': q2,
    'cocos-2026-12-imaems-g2-sci-q9.html': q9,
    'cocos-2026-12-imaems-g2-sci-q18.html': q18,
    'cocos-2026-12-imaems-g2-sci-seo.html': seo,
}
for f, s in files.items():
    open(os.path.join(Q, f), 'w').write(s + '\n')
    print(f, len(s))
