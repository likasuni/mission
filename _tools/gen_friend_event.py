# 코코스 홈페이지: 친구소개 이벤트 (2026-12-11 원장님 결정) — 재원생(학생)이 소개, 소개한 학생 올리브영 모바일 상품권 2만 원·소개받은 친구 1만 원,
# 1명당 최대 3명, 다른 할인과 중복 가능, 2027.2.28 등록분까지. '2개월 수강' 조건은 원장님 요청으로 뺌. 올리브영 로고는 쓰지 않음(글자만).
# 2025-07 친구소개 글(4만 원)은 이 이벤트로 바뀜 → 그 글 맨 위에 종료 안내.
B = 'box-sizing:border-box;overflow:hidden;width:100%;max-width:100%;'
TITLE = '코코스학원 친구소개 이벤트｜소개한 학생 2만 원·소개받은 친구 1만 원 올리브영 상품권 (분당 이매동)'
LABELS = '이벤트,이매동 영어학원'
SUMMARY = '코코스학원 재원생이 친구를 소개해 등록하면 소개한 학생에게 올리브영 모바일 상품권 2만 원, 소개받은 친구에게 1만 원을 드립니다. 2027년 2월 28일 등록분까지입니다.'
H2 = '<h2 style="font-size:22px;font-weight:800;color:#1f3a8a;border-bottom:2px solid #dbe3f5;padding-bottom:6px;margin:30px 0 12px;">{}</h2>'
def table(head, rows):
    s = f'<div style="{B}overflow-x:auto;margin:14px 0;"><table style="width:100%;border-collapse:collapse;font-size:15.5px;"><tr>'
    s += ''.join(f'<th style="background:#1f3a8a;color:#fff;padding:8px 10px;text-align:left;">{h}</th>' for h in head) + '</tr>'
    for r in rows:
        s += '<tr>' + ''.join(f'<td style="border-bottom:1px solid #e3e8f2;padding:8px 10px;vertical-align:top;">{c}</td>' for c in r) + '</tr>'
    return s + '</table></div>'
def box(t):
    return f'<div style="{B}background:#f7f8fb;border:1px solid #dfe3ec;border-radius:10px;padding:14px 18px;margin:12px 0;">{t}</div>'
parts = [
 f'<div style="{B}font-family:\'Pretendard\',\'Malgun Gothic\',\'Apple SD Gothic Neo\',sans-serif;color:#222;line-height:1.85;font-size:17px;word-break:keep-all;">',
 f'<p class="cocos-summary" style="margin:0 0 14px;font-weight:800;color:#1B2A4A;">{SUMMARY}</p>',
 f'<div style="{B}margin:0 0 16px;text-align:center;"><img src="https://data.likasuni.com/img/cocos/2026-12-friend-event.jpg" alt="코코스학원 친구소개 이벤트 올리브영 모바일 상품권 2만 원 1만 원" style="max-width:100%;width:540px;height:auto;border-radius:12px;"></div>',
 '<p>안녕하세요, 분당 이매동 코코스학원입니다. 함께 공부할 친구를 소개해 주는 재원생과, 새로 오는 친구 모두에게 작은 선물을 드리는 <b>친구소개 이벤트</b>를 진행합니다.</p>',
 H2.format('1. 이벤트 혜택'),
 table(['받는 사람', '혜택'], [['소개한 학생 (재원생)', '<b>올리브영 모바일 상품권 2만 원</b>'], ['소개받은 친구 (신규 등록)', '<b>올리브영 모바일 상품권 1만 원</b>']]),
 H2.format('2. 참여 방법'),
 '<p><b>STEP 1.</b> 전화(031-706-0505) 또는 네이버 톡톡으로 상담 예약<br><b>STEP 2.</b> 레벨테스트와 상담<br><b>STEP 3.</b> 입학원서에 <b>소개해 준 학생 이름</b> 적기<br><b>STEP 4.</b> 등록 후 상품권 받기</p>',
 H2.format('3. 꼭 확인해 주세요'),
 box('· 친구 소개는 <b>코코스학원 재원생(학생)</b>만 할 수 있습니다.<br>'
     '· 소개한 학생은 <b>최대 3명</b>까지 혜택을 받을 수 있습니다 (1명당 2만 원).<br>'
     '· 형제·자매 할인 같은 <b>다른 할인과 함께</b> 받을 수 있습니다.<br>'
     '· 이벤트 기간: <b>2027년 2월 28일 등록분까지</b><br>'
     '· 상품권은 올리브영 <b>모바일 상품권</b>으로 보내 드리며, 보내는 날짜는 등록 후 따로 안내합니다.<br>'
     '· 이 이벤트는 이전 친구소개 혜택(2025년 7월 안내)과 겨울 등록 이벤트의 \'재원생 추천 감사 혜택\'을 대신합니다.'),
 '<p>궁금한 점은 상담 때 편하게 물어봐 주세요.</p>',
 f'<div style="{B}background:#1f3a8a;color:#fff;border-radius:12px;padding:18px 20px;margin:22px 0;"><div style="font-size:19px;font-weight:800;margin-bottom:6px;">코코스학원 이매관</div><div style="{B}">📞 상담 031-706-0505 · 네이버 톡톡<br>📍 경기 성남시 분당구 판교로 476 2층 (이매동)</div></div>',
 '</div>',
]
html = '\n'.join(parts)
import re
t = re.sub('<[^>]+>', '', html)
for bad in ['예비', '선행', '1등급 완성', '성적을 책임', '완벽', '가장', '독보적', '검증된', '2개월']:
    assert bad not in t, bad
open('blog_queue/cocos-2026-12-friend-event.html', 'w').write(html + '\n')
print(TITLE, len(SUMMARY))
