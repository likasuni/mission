# 교실일지 07 미래엔영어 파워보카 (2026-12-10) — 홈페이지 글 생성
IMG = 'https://data.likasuni.com/img/cocos/2026-12-miraen-voca-{}.jpg'
SUMMARY = '미래엔영어 반은 파워보카 2에서 단어 하나를 문장 두 개로 쓰고, 선생님이 철자와 빠진 말을 바로 고친 뒤 리딩 교재에서는 배운 문법으로 이야기를 요약합니다.'
TITLE = '분당 초등 영어학원 미래엔영어 파워보카｜단어 하나를 문장 두 개로, 철자와 빠진 말까지 고칩니다 (이매동 코코스학원)'
LABELS = '미래엔영어,이매동 초등영어학원,코코스 교실일지'
H2 = '<h2 style="font-size:22px;font-weight:800;color:#1f3a8a;border-bottom:2px solid #dbe3f5;padding-bottom:6px;margin:30px 0 12px;">{}</h2>'
BOX = 'box-sizing:border-box;overflow:hidden;width:100%;max-width:100%;'
def fig(n, alt, cap):
    return (f'<div style="{BOX}margin:18px 0;text-align:center;"><img src="{IMG.format(n)}" alt="{alt}" style="max-width:100%;height:auto;border-radius:10px;border:1px solid #e3e8f2;">'
            f'<div style="font-size:14px;color:#222;margin-top:6px;">{cap}</div></div>')
def table(head, rows):
    s = f'<div style="{BOX}overflow-x:auto;margin:14px 0;"><table style="width:100%;border-collapse:collapse;font-size:15.5px;"><tr>'
    s += ''.join(f'<th style="background:#1f3a8a;color:#fff;padding:8px 10px;text-align:left;">{h}</th>' for h in head) + '</tr>'
    for r in rows:
        s += '<tr>' + ''.join(f'<td style="border-bottom:1px solid #e3e8f2;padding:8px 10px;vertical-align:top;">{c}</td>' for c in r) + '</tr>'
    return s + '</table></div>'
R = lambda t: f'<span style="color:#d6336c;font-weight:700;">{t}</span>'
parts = [
 f'<div style="{BOX}font-family:\'Pretendard\',\'Malgun Gothic\',\'Apple SD Gothic Neo\',sans-serif;color:#222;line-height:1.85;font-size:17px;word-break:keep-all;">',
 f'<p class="cocos-summary" style="margin:0 0 14px;font-weight:800;color:#1B2A4A;">{SUMMARY}</p>',
 f'<div style="{BOX}margin:0 0 16px;text-align:center;"><img src="{IMG.format("thumb")}" alt="미래엔영어 파워보카 단어 하나를 문장 두 개로" style="max-width:100%;width:480px;height:auto;border-radius:12px;"></div>',
 '<p style="font-size:14px;font-weight:800;color:#2563eb;margin:0 0 6px;">코코스 교실일지 07</p>',
 '<p>안녕하세요, 분당 이매동 코코스학원 리카수니 원장입니다. 교실일지 06에서는 미래엔영어 반의 구미데이·스위트데이를 보여 드렸습니다. 오늘은 다시 공부 이야기로, 미래엔영어 반 아이들이 쓴 <b>단어 교재 네 쪽과 리딩 교재 세 쪽</b>을 채점한 그대로 보여 드립니다.</p>',
 fig('cover', '미래엔 파워보카 초등 2단계 레벨 2 표지', '미래엔 Power VOCA 초등 2단계 Level 2 (60일 완성)'),
 f'<div style="{BOX}background:#1f3a8a;color:#fff;border-radius:12px;padding:18px 20px;margin:22px 0;"><div style="font-size:19px;font-weight:800;margin-bottom:6px;">미래엔영어 반 어휘·리딩 수업</div><div style="{BOX}">· <b>파워보카 2 Step 2</b> — Unit 01~06, 단어 하나로 문장 두 개 쓰기<br>· <b>리딩 교재</b> — 과거형·have to·like -ing 연습 → 그림 보고 말하기 → 이야기 요약 쓰기</div></div>',
 H2.format('1. 단어 하나를 문장 두 개로'),
 '<p>파워보카의 Step 2는 단어만 외우는 쪽이 아닙니다. 한 번호에 우리말 문장이 두 줄 있습니다. 첫 줄은 짧은 문장의 빈칸에 <b>단어 하나</b>를 쓰고, 둘째 줄은 거기에 말이 더 붙은 문장을 <b>처음부터 끝까지</b> 영어로 씁니다.</p>',
 table(['', '우리말', '아이가 쓴 영어'], [
   ['1단계', '나는 순가락이 필요하다.', 'I want a <b>spoon</b>.'],
   ['2단계', '나는 <b>나무</b> 숟가락이 필요하다.', 'I want a <b>wooden</b> spoon.'],
   ['1단계', '그는 슬퍼 보인다.', 'He looks <b>sad</b>.'],
   ['2단계', '<b>너는</b> 슬퍼 보인다.', '<b>You look</b> sad.'],
 ]).replace('순가락', '숟가락'),
 '<p>둘째 줄을 쓰려면 단어 뜻만으로는 부족합니다. 어느 자리에 무엇을 붙이는지, 주어가 바뀌면 동사가 어떻게 바뀌는지(He looks → You look)를 함께 써야 합니다.</p>',
 fig('p94', '미래엔영어 파워보카 Step 2 Unit 01 02 문장 쓰기와 채점', '파워보카 2 Step 2 · 94쪽 (Unit 01~02)'),
 H2.format('2. 채점에서 고친 것 — 철자와 빠진 말'),
 '<p>문장을 다 쓰면 선생님이 한 줄씩 채점하면서 틀린 곳을 고칩니다. 이번 네 쪽에서 고친 것을 모아 보니 크게 두 가지였습니다.</p>',
 table(['종류', '아이가 쓴 것', '고친 것'], [
   ['철자', 'Cut the watermelon in heif.', f'in {R("half")}'],
   ['철자', 'They spy out a sceret.', f'a {R("secret")}'],
   ['철자', 'It is very dry uarly spring.', f'{R("early")} spring'],
   ['철자', 'I am eghteen.', f'{R("eighteen")}'],
   ['비슷한 단어', 'It is hard to study last at night.', f'{R("late")} at night (밤늦게)'],
   ['빠진 말', 'His voice is loud. (너무 크다)', f'His voice is {R("too")} loud.'],
   ['빠진 말', 'They met her at a station. (기차역)', f'at a {R("train")} station'],
   ['빠진 말', 'Please help my homework.', f'Please help {R("me with")} my homework.'],
   ['빠진 말', 'Be careful use the oven.', f'Be careful {R("when you")} use the oven.'],
   ['빠진 말', 'I am eighteen. (서양식 나이로)', f'I am eighteen {R("in western age")}.'],
   ['뜻 확인', 'She came along with me. (그와 함께)', f'with {R("him")}'],
 ]),
 '<p>철자는 heif, uarly처럼 소리는 비슷한데 글자가 다른 경우가 많았고, 빠진 말은 우리말 문장에 있는 <b>“너무”, “기차역”, “~할 때”</b> 같은 말을 영어로 옮기지 않은 경우였습니다. 짧은 문장은 다 맞히는 아이도 둘째 줄에서 이런 실수가 나옵니다. 그래서 둘째 줄을 꼭 쓰게 합니다.</p>',
 fig('p95', '미래엔영어 파워보카 Unit 02 03 채점과 고친 문장', '95쪽 (Unit 02~03) · late, early, list of food, him을 고쳤습니다'),
 fig('p97', '미래엔영어 파워보카 Unit 05 06 채점과 고친 문장', '97쪽 (Unit 05~06) · train station, help me with, when you use를 더했습니다'),
 H2.format('3. 리딩 교재 — 배운 문법으로 이야기 요약하기'),
 '<p>미래엔영어 반 리딩 교재입니다. 먼저 Grammar Practice에서 세 가지 문법을 연습했습니다.</p>',
 table(['문법', '아이가 쓴 문장'], [
   ['과거형', 'I am lazy. → I <b>was</b> lazy. / The prince <b>saved</b> her.'],
   ['have to / has to', 'He <b>has to</b> fly to the south. / We <b>have to</b> go out.'],
   ['like + -ing', 'I like <b>eating</b> cookies. / He doesn\'t like <b>walking</b>.'],
 ]),
 fig('grammar', '미래엔영어 리딩 교재 Grammar Practice 과거형 have to like -ing', 'Grammar Practice · 과거형, have to, like + -ing'),
 '<p>다음 쪽에서는 그림 여섯 장을 보고 이야기를 영어로 말하고 썼고(My Story), 그다음 쪽에서 <b>시작 → 문제 → 해결 → 끝</b> 네 칸으로 이야기를 요약했습니다(Focus Skill). 그림 보고 쓴 문장과 요약 문장 안에 앞에서 연습한 문법이 다시 나옵니다.</p>',
 f'<div style="{BOX}background:#f7f8fb;border:1px solid #dfe3ec;border-radius:10px;padding:14px 18px;margin:12px 0;">· “Thank you. You <b>saved</b> me.” — 과거형<br>· “I like <b>eating</b> sausages.” — like + -ing<br>· “I\'m sorry. I <b>was</b> bad.” — be동사 과거형</div>',
 fig('mystory', '미래엔영어 리딩 교재 My Story 그림 보고 영어로 쓰기', 'My Story · 그림 여섯 장을 보고 쓴 문장'),
 fig('summary', '미래엔영어 리딩 교재 Focus Skill 이야기 요약 Beginning Problem Solution Ending', 'Focus Skill · 시작–문제–해결–끝 이야기 요약'),
 H2.format('원장 한마디'),
 '<p>초등 단어 공부는 “뜻을 아느냐”에서 끝나기 쉽습니다. 그런데 중학교에 가면 영어 서술형은 조건에 맞춰 <b>문장 전체</b>를 쓰고, 철자 하나와 빠진 단어 하나로 감점됩니다. 미래엔영어 반에서 단어를 문장 두 개로 쓰게 하고, 문법을 이야기 요약에서 다시 쓰게 하는 이유입니다.</p>',
 '<p>집에서는 아이 단어 교재의 <b>둘째 줄</b>을 한번 봐 주세요. 우리말 문장의 말이 영어 문장에 다 들어갔는지, 고친 철자를 다음 날 다시 맞게 쓰는지 확인하면 됩니다.</p>',
 '<p style="font-size:15px;"><a href="https://www.cocosedu.co.kr/2026/12/15-30.html" style="color:#2563eb;font-weight:700;">교실일지 06 · 구미데이·스위트데이 →</a> · <a href="https://www.cocosedu.co.kr/2026/12/blog-post.html" style="color:#2563eb;font-weight:700;">교실일지 03 · 미래엔영어 개인별 지도 →</a> · <a href="https://www.cocosedu.co.kr/2026/12/1-100-200-1-100.html" style="color:#2563eb;font-weight:700;">교실일지 02 · 불규칙동사 200칸 →</a></p>',
]
src = open('blog_queue/cocos-2026-12-miraen-gummy-sweet-day.html').read()
tail = src[src.index('\n<div style="box-sizing:border-box;overflow:hidden;width:100%;max-width:100%;background:#f7f8fb;'):]
open('blog_queue/cocos-2026-12-miraen-voca07.html', 'w').write('\n'.join(parts) + '\n' + tail)
print(TITLE); print(LABELS)
