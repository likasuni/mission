#!/usr/bin/env python3
"""리카수니 자료실 → Threads(@likasunicocos) 자동 발행. 이 Mac 에서만 돌아요 (열쇠가 맥 키체인에 있음).

쓰는 법
  python3 _tools/threads_post.py check        키체인·계정·게시/답글 권한 확인 (글은 올리지 않음)
  python3 _tools/threads_post.py run --dry    오늘 올릴 글을 화면에만 보여 줌
  python3 _tools/threads_post.py run          평일 08:25~20:00(한국 시간) 사이, 하루 1건 발행 + 첫 답글
  python3 _tools/threads_post.py run --force  요일·시간 상관없이 지금 1건

글 고르는 순서: ① _tools/threads_queue/*.json (date 가 오늘 이전, 아직 안 올린 것 중 가장 이른 것)
               ② 없으면 최근 14일 안에 해설이 공개된 영어 회차 안내 (회차 페이지에서 실제 제공 방식을 세어 씀)
               ③ 그것도 없으면 건너뜀
기록: _tools/threads_posted.json (자료 주소·게시물 ID·답글 ID). 답글만 실패하면 다음 실행 때 답글만 다시 달아요.
토큰은 키체인(likasuni-threads-publisher / likasunicocos)에서만 읽고, 화면·로그·파일에 쓰지 않아요.
"""
import datetime, glob, json, os, re, subprocess, sys, time, urllib.error, urllib.parse, urllib.request
from zoneinfo import ZoneInfo

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
QUEUE = os.path.join(ROOT, '_tools', 'threads_queue')
STATE = os.path.join(ROOT, '_tools', 'threads_posted.json')
SITE = 'https://data.likasuni.com'
API = 'https://graph.threads.net'
KC_SERVICE, KC_ACCOUNT = 'likasuni-threads-publisher', 'likasunicocos'
KST = ZoneInfo('Asia/Seoul')
LIMIT = 500          # Threads 글자 수 한도
_TOKEN = ''


def now():
    return datetime.datetime.now(KST)


def log(*a):
    s = ' '.join(str(x) for x in a)
    if _TOKEN:
        s = s.replace(_TOKEN, '***')      # 혹시라도 토큰이 섞이면 가림
    print(now().strftime('%F %T'), '[threads]', s, flush=True)


def notify(msg, title='리카수니 Threads 자동 발행'):
    try:
        subprocess.run(['osascript', '-e', 'display notification %s with title %s' % (json.dumps(msg, ensure_ascii=False), json.dumps(title, ensure_ascii=False))],
                       capture_output=True, timeout=10)
    except Exception:
        pass


def token():
    global _TOKEN
    if _TOKEN:
        return _TOKEN
    try:
        r = subprocess.run(['security', 'find-generic-password', '-s', KC_SERVICE, '-a', KC_ACCOUNT, '-w'],
                           capture_output=True, text=True, timeout=60)
    except Exception as e:
        raise SystemExit('키체인을 읽지 못했어요 (security 명령 실패: %s)' % type(e).__name__)
    t = r.stdout.strip()
    if r.returncode != 0 or not t:
        raise SystemExit('키체인 항목을 읽지 못했어요 (%s / %s). 키체인 창이 뜨면 [항상 허용]을 눌러 주세요.' % (KC_SERVICE, KC_ACCOUNT))
    _TOKEN = t
    return t


class ApiError(Exception):
    pass


def api(method, path, **params):
    """Threads API 호출. 주소·토큰은 어디에도 찍지 않고, 실패하면 API 가 준 설명만 올려요."""
    params['access_token'] = token()
    data = urllib.parse.urlencode(params).encode()
    url = API + path
    if method == 'GET':
        url, data = url + '?' + data.decode(), None
    req = urllib.request.Request(url, data=data, method=method)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read().decode() or '{}')
    except urllib.error.HTTPError as e:
        try:
            err = json.loads(e.read().decode()).get('error', {})
            msg = '%s (code %s)' % (err.get('message', ''), err.get('code', ''))
        except Exception:
            msg = 'HTTP %s' % e.code
        raise ApiError(msg.replace(token(), '***')) from None
    except Exception as e:
        raise ApiError('연결 실패: %s' % type(e).__name__) from None


# ───────── 기록
def load_state():
    try:
        return json.load(open(STATE, encoding='utf-8'))
    except Exception:
        return {'posts': []}


def save_state(st):
    with open(STATE, 'w', encoding='utf-8') as f:
        json.dump(st, f, ensure_ascii=False, indent=1)
        f.write('\n')


def git(*a):
    try:
        return subprocess.run(['git', '-C', ROOT] + list(a), capture_output=True, text=True, timeout=120)
    except Exception:
        return None


def commit_state(msg):
    git('add', '--', STATE)
    r = git('commit', '-q', '-m', msg, '--', STATE)
    if r is not None and r.returncode == 0:
        git('push', '-q')


# ───────── 글 만들기
def with_from(url):
    """주소에 from=threads 붙이기: 쿼리가 있으면 &, # 이 있으면 그 앞에."""
    base, sep, frag = url.partition('#')
    if re.search(r'[?&]from=threads\b', base):
        return url
    base += ('&' if '?' in base else '?') + 'from=threads'
    return base + sep + frag


def full(url):
    return url if url.startswith('http') else SITE + url


def page_facts(path):
    """영어 회차 페이지(만들어진 HTML)에서 실제 제공 방식을 세요. path 예: /moe/go1/2026-10/eng/"""
    f = os.path.join(ROOT, path.strip('/'), 'index.html')
    if not os.path.exists(f):
        return None
    h = open(f, encoding='utf-8').read()
    a, b, c = h.find('id="notes"'), h.find('id="read"'), h.find('id="var"')
    notes = h[a:b] if 0 < a < b else ''
    read = h[b:c] if 0 < b < c else (h[b:] if b > 0 else '')
    pick = lambda cls, s: re.findall(r'class="nb %s"[^>]*>\s*(?:📘\s*)?([^<]+?)\s*<' % cls, s)
    return {'open': pick('open', notes), 'req': pick('req', notes), 'ebook': pick('rd eb', read), 'read': pick('rd', read)}


def exam_info(key):
    """sn-2027 / moe-1-2026-10 → (이름, 영어 회차 주소)"""
    m = re.fullmatch(r'sn-(\d{4})', key)
    if m:
        return '%s학년도 수능 영어' % m.group(1), '/suneung/%s/eng/' % m.group(1)
    m = re.fullmatch(r'moe-(\d)-(\d{4})-(\d+)', key)
    if not m:
        return None
    g, y, mo = int(m.group(1)), int(m.group(2)), int(m.group(3))
    shown = y - 1 if (g == 3 and mo in (6, 9)) else y      # 고3 6·9월 모의평가는 시행 연도로 보여요
    return '%d년 %d월 고%d 영어' % (shown, mo, g), '/moe/go%d/%d-%02d/eng/' % (g, y, mo)


def nums(a, n=4):
    s = '·'.join(x.replace('번', '') for x in a[:n]) + '번'
    return s + (' 등 %d개' % len(a) if len(a) > n else '')


def auto_item(st, today):
    """최근 14일 안에 해설이 공개된 영어 회차 가운데 아직 소개하지 않은 것 1개."""
    done = {p.get('url') for p in st['posts']}
    newest = {}
    for f in glob.glob(os.path.join(ROOT, '_tools', 'posts', '*-eng-*.json')):
        try:
            d = json.load(open(f, encoding='utf-8'))
        except Exception:
            continue
        key, date = d.get('exam') or os.path.basename(f).split('-eng-')[0], str(d.get('date', ''))
        if date and date <= today and date > newest.get(key, ''):
            newest[key] = date
    since = (datetime.date.fromisoformat(today) - datetime.timedelta(days=14)).isoformat()
    for key, date in sorted(newest.items(), key=lambda x: x[1], reverse=True):
        info = exam_info(key)
        if date < since or not info or info[1] in done:
            continue
        name, path = info
        fx = page_facts(path)
        if not fx or not (fx['ebook'] or fx['read']):
            continue
        lines = ['%s｜문항별 해설·분석노트' % name, '']
        n_read = len(fx['ebook']) + len(fx['read'])
        lines.append('📘 화면에서 바로 보기: 해설 %d개' % n_read + (' (분석노트 전자책 %d개)' % len(fx['ebook']) if fx['ebook'] else ''))
        if fx['open']:
            lines.append('⬇️ 바로 열리는 분석노트 PDF: %s' % nums(fx['open']))
        if fx['req']:
            lines.append('🟠 인쇄용 분석노트 PDF: 번호 골라 요청 → 카톡으로 (%d개 번호)' % len(fx['req']))
        lines += ['', '시험 범위에 있는 번호부터 골라 보세요.', '주소는 첫 댓글에 둘게요 👇']
        return {'date': today, 'url': path, 'text': '\n'.join(lines), 'reply': '%s 자료, 번호 골라 보기' % name, 'src': 'auto'}
    return None


def queue_item(st, today):
    done = {p.get('url') for p in st['posts']}
    items = []
    for f in sorted(glob.glob(os.path.join(QUEUE, '*.json'))):
        try:
            d = json.load(open(f, encoding='utf-8'))
        except Exception as e:
            log('대기 글을 읽지 못해 건너뜀:', os.path.basename(f), type(e).__name__)
            continue
        if d.get('skip') or not d.get('url') or not d.get('text') or d['url'] in done:
            continue
        if str(d.get('date', '')) <= today:
            d['src'] = 'queue:' + os.path.basename(f)
            items.append(d)
    items.sort(key=lambda d: str(d.get('date', '')))
    return items[0] if items else None


def reply_text(item):
    lines = ['%s 👉 %s' % (item.get('reply') or '자료 보러 가기', with_from(full(item['url'])))]
    for label, u in item.get('more', []):
        lines.append('%s 👉 %s' % (label, with_from(full(u))))
    return '\n'.join(lines)


def problems(item):
    out = []
    if len(item['text']) > LIMIT:
        out.append('본문이 %d자예요 (한도 %d자)' % (len(item['text']), LIMIT))
    if re.search(r'https?://|data\.likasuni\.com', item['text']):
        out.append('본문에 링크가 들어 있어요')
    if len(reply_text(item)) > LIMIT:
        out.append('답글이 너무 길어요')
    return out


def live(url):
    """자료 페이지가 실제로 열리는지 (공개 전 글을 소개하지 않으려고)."""
    try:
        req = urllib.request.Request(full(url).split('#')[0], headers={'User-Agent': 'Mozilla/5.0 likasuni-threads'})
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status == 200
    except Exception:
        return False


# ───────── 발행
def publish(text, reply_to=None, image=None):
    p = {'media_type': 'TEXT', 'text': text}
    if image and not reply_to:
        p = {'media_type': 'IMAGE', 'image_url': image, 'text': text}
    if reply_to:
        p['reply_to_id'] = reply_to
    cid = api('POST', '/v1.0/me/threads', **p)['id']
    time.sleep(30 if image and not reply_to else 5)
    return api('POST', '/v1.0/me/threads_publish', creation_id=cid)['id']


def do_reply(entry, item_reply):
    last = ''
    for i in range(3):
        time.sleep(10 + 20 * i)
        try:
            entry['reply_id'] = publish(item_reply, reply_to=entry['post_id'])
            return True
        except ApiError as e:
            last = str(e)
    log('첫 답글 실패:', last)
    return False


def refresh_token(st, today):
    """장기 토큰(60일)을 7일마다 연장해 키체인에 다시 넣어요."""
    last = st.get('token_refreshed', '')
    if last and (datetime.date.fromisoformat(today) - datetime.date.fromisoformat(last)).days < 7:
        return
    global _TOKEN
    try:
        new = api('GET', '/refresh_access_token', grant_type='th_refresh_token').get('access_token')
        if not new:
            return
        if new != token():
            r = subprocess.run(['security', 'add-generic-password', '-U', '-s', KC_SERVICE, '-a', KC_ACCOUNT, '-w', new],
                               capture_output=True, timeout=60)
            if r.returncode != 0:
                log('연장한 토큰을 키체인에 넣지 못했어요 (기존 토큰은 그대로 써요)')
                return
            _TOKEN = new
        st['token_refreshed'] = today
        log('토큰 사용 기간을 연장했어요')
    except ApiError as e:
        log('토큰 연장은 건너뜀:', e)


def posted_today_elsewhere(today):
    """다른 통로(직접 올린 글, 다른 자동화)로 오늘 이미 올린 글이 있는지."""
    try:
        r = api('GET', '/v1.0/me/threads', fields='id,timestamp,is_reply', limit='10')
    except ApiError as e:
        log('오늘 올린 글 확인 실패 (계속):', e)
        return False
    for p in r.get('data', []):
        try:
            t = datetime.datetime.strptime(p['timestamp'], '%Y-%m-%dT%H:%M:%S%z').astimezone(KST)
        except Exception:
            continue
        if t.strftime('%F') == today and not p.get('is_reply'):
            return True
    return False


def check():
    ok = True
    token()
    print('1. 키체인 읽기: 성공')
    try:
        me = api('GET', '/v1.0/me', fields='id,username')
        good = me.get('username') == KC_ACCOUNT
        print('2. 대상 계정: @%s %s' % (me.get('username'), '(맞아요)' if good else '(다른 계정이에요!)'))
        ok &= good
    except ApiError as e:
        print('2. 대상 계정: 실패 -', e); ok = False
    for no, name, field in (('3', '게시 권한(threads_content_publish)', 'quota_usage,config'),
                            ('4', '답글 권한(threads_manage_replies)', 'reply_quota_usage,reply_config')):
        try:
            d = (api('GET', '/v1.0/me/threads_publishing_limit', fields=field).get('data') or [{}])[0]
            used = d.get(field.split(',')[0])
            print('%s. %s: 확인됨 (최근 24시간 사용 %s건)' % (no, name, used))
        except ApiError as e:
            print('%s. %s: 실패 - %s' % (no, name, e)); ok = False
    print('결과:', '모두 통과 — 자동 발행할 수 있어요.' if ok else '막힌 단계가 있어요. 위 실패 줄을 확인해 주세요.')
    return 0 if ok else 1


def run(dry=False, force=False):
    t = now()
    today = t.strftime('%F')
    if not force and not dry:
        if t.weekday() > 4:
            log('주말이라 쉬어요'); return 0
        if not (8 * 60 + 25 <= t.hour * 60 + t.minute <= 20 * 60):
            log('발행 시간(08:25~20:00)이 아니라 쉬어요'); return 0
    if not dry:
        git('pull', '--no-rebase', '-q')
    if os.path.exists(os.path.join(QUEUE, 'PAUSED')):      # 멈춤 표시 파일이 있으면 아무것도 올리지 않아요
        log('멈춤 상태예요 (_tools/threads_queue/PAUSED). 다시 켜려면 이 파일을 지워요.')
        return 0
    st = load_state()

    # 1) 답글만 빠진 글이 있으면 답글부터
    for e in st['posts']:
        if e.get('post_id') and not e.get('reply_id') and e.get('reply_text'):
            if dry:
                print('[답글 다시 달기]', e['url']); continue
            log('답글이 빠진 글에 답글만 다시 달아요:', e['url'])
            if do_reply(e, e['reply_text']):
                save_state(st); commit_state('Threads 첫 답글 다시 달기')
            else:
                notify('첫 답글을 달지 못했어요. 다음 실행 때 다시 시도해요.')

    if any(e.get('date') == today for e in st['posts']):
        log('오늘은 이미 올렸어요'); return 0

    item = queue_item(st, today) or auto_item(st, today)
    if not item:
        log('새로 소개할 자료가 없어서 건너뛰어요'); return 0
    bad = problems(item)
    if bad:
        log('글에 문제가 있어 올리지 않아요:', '; '.join(bad), '(%s)' % item.get('src'))
        notify('대기 글에 문제가 있어 건너뛰었어요: ' + bad[0]); return 1
    rt = reply_text(item)
    if dry:
        print('── 본문 (%d자, %s) ──\n%s\n── 첫 답글 ──\n%s' % (len(item['text']), item.get('src'), item['text'], rt))
        if item.get('image'):
            print('── 사진 ──\n' + item['image'])
        return 0
    if not live(item['url']):
        log('자료 페이지가 아직 열리지 않아 건너뛰어요:', item['url']); return 0
    refresh_token(st, today)
    if not force and posted_today_elsewhere(today):
        log('오늘 이미 이 계정에 올라온 글이 있어서 건너뛰어요 (하루 1건)')
        save_state(st); return 0

    try:
        pid = publish(item['text'], image=item.get('image'))
    except ApiError as e:
        log('게시 실패:', e); notify('게시 실패: %s' % e); save_state(st); return 1
    entry = {'date': today, 'url': item['url'], 'post_id': pid, 'reply_id': None, 'reply_text': rt,
             'first': item['text'].split('\n')[0], 'src': item.get('src')}
    st['posts'].append(entry)
    save_state(st)                      # 답글 전에 먼저 기록 (중복 게시 방지)
    log('게시:', entry['first'], '→ 게시물 ID', pid)
    ok = do_reply(entry, rt)
    save_state(st)
    commit_state('Threads 발행 기록 (%s)' % today)
    if ok:
        log('첫 답글 ID', entry['reply_id']); notify('올렸어요: ' + entry['first'])
    else:
        notify('글은 올렸는데 첫 답글이 실패했어요. 다음 실행 때 답글만 다시 달아요.')
    return 0 if ok else 1


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    if cmd == 'check':
        sys.exit(check())
    if cmd == 'run':
        sys.exit(run(dry='--dry' in sys.argv, force='--force' in sys.argv))
    print(__doc__)
    sys.exit(2)
