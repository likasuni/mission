# 2026-12-07 원장 제공 중등 수학 시간표 반영 (학생 이름·'예비' 표현 없이)
import sys, json, urllib.request, urllib.parse
sys.path.insert(0, '..'); sys.path.insert(0, '.')
import blogger_post as bp
tok = bp.access_token()
B = 'https://www.googleapis.com/blogger/v3/blogs/489843540806914986/'
def get(path):
    r = urllib.request.Request(B + 'posts/bypath?path=' + urllib.parse.quote(path), headers={'Authorization': 'Bearer ' + tok})
    return json.load(urllib.request.urlopen(r))
def patch(pid, content):
    r = urllib.request.Request(B + 'posts/' + pid, data=json.dumps({'content': content}).encode(), method='PATCH',
                               headers={'Authorization': 'Bearer ' + tok, 'Content-Type': 'application/json'})
    return json.load(urllib.request.urlopen(r))
M = '<span class="cp-chip" style="background: #1a73e8; color: white;">수학</span>'
EDITS = {
 '/2026/11/1-5-7.html': [
  ('수학은 화·수·목, 영어는 월·금. 매일 5시 30분에 시작합니다.', '영어는 월·금 5시 30분, 수학은 화·목 7시·수 5시에 시작합니다.'),
  ('<td><b>화</b></td><td>' + M + '</td><td>5:30 ~ 7:30</td>', '<td><b>화</b></td><td>' + M + '</td><td>7:00 ~ 9:00</td>'),
  ('<td><b>수</b></td><td>' + M + '</td><td>5:30 ~ 8:30</td><td>3시간</td>', '<td><b>수</b></td><td>' + M + '</td><td>5:00 ~ 8:00<br><span style="font-size:13px;">교무실 클리닉 1시간 + 수업 2시간</span></td><td>3시간</td>'),
  ('<td><b>목</b></td><td>' + M + '</td><td>5:30 ~ 7:30</td>', '<td><b>목</b></td><td>' + M + '</td><td>7:00 ~ 9:00</td>'),
  ('<p class="cp-subtitle">주 5일, 매일 5시 30분.', '<p class="cp-subtitle">주 5일, 월~금 매일 수업.'),
  ('<div class="cp-quote">주 5일, 매일 5시 30분.<br />', '<div class="cp-quote">주 5일, 월요일부터 금요일까지.<br />'),
  ('<p>수학: 화 2시간, 수 3시간, 목 2시간</p>', '<p>수학: 화·목 7:00~9:00, 수 5:00~8:00 (교무실 클리닉 1시간 + 수업 2시간)</p>'),
  ('<p>영어: 월 3시간, 금 3시간</p>', '<p>영어: 월·금 5:30~8:30</p>'),
  ('<p>시간: 매일 오후 5시 30분 시작 (조정될 수 있음)</p>', '<p>시간은 학교 일정에 따라 조정될 수 있습니다.</p>'),
 ],
 '/2026/12/2027-1-5.html': [
  ('>화·목 17:30~19:30, 수 17:30~20:30<', '>화·목 19:00~21:00, 수 17:00~20:00 (교무실 클리닉 1시간 포함)<'),
  ('>월~금 매일 17:30 시작<', '>월~금 매일 (영어 17:30, 수학 화·목 19:00·수 17:00 시작)<'),
 ],
 '/2026/09/1123.html': [
  ('<b>주 3회 · 2시간</b><span>월수금반 · 화수목반 (요일 협의 가능)</span>', '<b>주 3회 · 7시간</b><span>초6 월수금반 · 중1/중3 화수목반</span>'),
  ('<b>요일 구성</b><span>월수금반 또는 화수목반, 하루 2시간 (요일 조정 협의 가능)</span>',
   '<b>시간표</b><span>초6: 월·금 15:00~17:00, 수 14:00~17:00<br>중1: 화·목 17:00~19:00, 수 16:00~19:00<br>중3(2027 고1 준비): 화·목 19:00~21:00, 수 17:00~20:00</span>'),
  ('<b>수요일 관리</b><span>모든 반 공통 — 문제 풀이 집중 세션, 오답 정리와 취약 단원 밀착 클리닉</span>',
   '<b>수요일 관리</b><span>모든 반 공통 — 2시간 수업 + 교무실 1시간(오답 정리와 취약 단원 밀착 클리닉). 초6·중1은 수업 뒤, 중3은 수업 앞에 교무실 시간을 둡니다.</span>'),
 ],
}
backup = {}
for path, reps in EDITS.items():
    d = get(path); c = d['content']; backup[path] = c
    for a, b in reps:
        n = c.count(a)
        if n == 0: print('!! 없음', path, a[:60]); continue
        c = c.replace(a, b)
    r = patch(d['id'], c)
    left = [x for x in ['5:30 ~ 7:30', '17:30~19:30', '매일 5시 30분', '하루 2시간'] if x in r['content']]
    print('OK', path, '남은 옛 표기:', left)
json.dump(backup, open('cocos_trust/backup_math_schedule_2026-12-07.json', 'w'), ensure_ascii=False)
