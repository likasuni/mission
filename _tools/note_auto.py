"""요청받은 모의고사 번호 중 전자책이 빠진 것을 새벽마다 채우기 (2026-12-12 원장님, run.sh sync 가 빌드 전에 불러요).

    python3 _tools/note_auto.py          # 만들기
    python3 _tools/note_auto.py --dry    # 무엇을 만들지 보기만

- 매시간 자동 카톡이 "완료" 확인보다 먼저 나가면 전자책 단계가 빠져서 생긴 장치예요.
- 요청 번호는 자료실에 공개된 요청 댓글('[자료 요청] 2026년 3월 고1 영어 모의고사 36번 …')에서 읽어요 (열쇠 필요 없음). 2025년 시행 회차부터.
- 드라이브에 PDF 가 있고 해설(_tools/posts)이 있는 번호만: 전자책(note_view) + 미리보기(note_preview). 공개일이 미래인 해설은 오늘로 당겨요.
- 해설이 없거나 드라이브에 PDF 가 없는 번호는 만들지 않고 기록(로그)에만 남겨요. 부교재는 하지 않아요 (저작권 — 미리보기만, "완료" 때).
"""
import datetime, json, os, re, subprocess, sys, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
IDX = os.path.join(ROOT, 'notes', 'view', 'index.json')
DRY = '--dry' in sys.argv
SET = {'41': '41-42', '42': '41-42', '43': '43-45', '44': '43-45', '45': '43-45'}  # 장문 세트는 한 파일


def requested():
    key = re.search(r'sb_publishable_[\w-]+', open(os.path.join(ROOT, 'board.js'), encoding='utf-8').read()).group(0)
    q = urllib.parse.urlencode({'select': 'content', 'content': 'like.[자료 요청]*', 'order': 'created_at.desc', 'limit': '1000'})
    req = urllib.request.Request('https://iiyhmskvdjgstoikonwu.supabase.co/rest/v1/comments?' + q, headers={'apikey': key})
    out = set()
    for c in json.load(urllib.request.urlopen(req, timeout=30)):
        a = re.match(r'\[자료 요청\] (\d{4})년 (\d+)월 고([123]) 영어 모의고사 (\d+)번 분석노트', c['content'])
        b = re.match(r'\[자료 요청\] (\d{4})학년도 수능 영어 (\d+)번 분석노트', c['content'])
        if a and int(a[1]) >= 2025: out.add((int(a[3]), int(a[1]), int(a[2]), SET.get(a[4], a[4])))
        if b and int(b[1]) >= 2027: out.add((3, int(b[1]), 0, SET.get(b[2], b[2])))
    return sorted(out, key=lambda t: (t[:3], int(t[3].split('-')[0])))


def post_path(g, y, m, n):  # 고3 6·9월 해설 파일은 학년도(시행 연도 + 1)
    exam = f'sn-{y}' if m == 0 else f'moe-{g}-{y + 1 if g == 3 and m in (6, 9) else y}-{m}'
    return os.path.join(HERE, 'posts', f'{exam}-eng-{n}.json')


def run(script, *args):
    r = subprocess.run([sys.executable, os.path.join(HERE, script), *map(str, args)], capture_output=True, text=True, timeout=180)
    return r.returncode == 0, (r.stdout + r.stderr).strip()


def main():
    idx = json.load(open(IDX, encoding='utf-8'))
    today = (datetime.datetime.utcnow() + datetime.timedelta(hours=9)).strftime('%Y-%m-%d')
    made, nopost, nopdf, bad = [], [], [], []
    for g, y, m, n in requested():
        key, name = f'moe-g{g}-{y}-{m}-{n}', (f'{y}학년도 수능 {n}번' if m == 0 else f'{y}년 {m}월 고{g} {n}번')
        if key in idx:
            continue
        p = post_path(g, y, m, n)
        if not os.path.exists(p):
            nopost.append(name); continue
        if DRY:
            made.append(name); continue
        try:
            ok, msg = run('note_view.py', g, y, m, n)
            if key not in json.load(open(IDX, encoding='utf-8')):
                (nopdf if 'PDF 없음' in msg or '폴더를 찾지 못했어요' in msg else bad).append(name); continue
            s = open(p, encoding='utf-8').read()
            d = re.search(r'"date":\s*"(\d{4}-\d\d-\d\d)"', s)
            if d and d[1] > today:
                open(p, 'w', encoding='utf-8').write(s[:d.start(1)] + today + s[d.end(1):])
            made.append(name)
            first = n.split('-')[0]
            if not os.path.exists(os.path.join(ROOT, 'notes', 'pv', f'moe-g{g}-{y}-{m}-{first}.jpg')) and not run('note_preview.py', g, y, m, first)[0]:
                bad.append(name + ' 미리보기')
        except subprocess.TimeoutExpired:
            bad.append(name + ' 시간 초과')
    print('전자책', '만들 것' if DRY else '새로 만듦', f'{len(made)}개', ', '.join(made))
    for t, l in (('드라이브에 PDF 없음', nopdf), ('해설 없음', nopost), ('실패', bad)):
        if l: print(f'  {t}: ' + ', '.join(l))


if __name__ == '__main__':
    main()
