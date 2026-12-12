# 하탑중1 수학 분석 5편 발행 → 서로 링크 채워 업데이트 (rateLimit이면 10분 뒤 재시도)
import json, subprocess, time, os
os.chdir(os.path.expanduser('~/Documents/mission/_tools'))
PY = os.path.expanduser('~/.local/share/uv/python/cpython-3.12-macos-aarch64-none/bin/python3.12')
env = dict(os.environ, BLOGGER_BLOG_ID='489843540806914986')
for K in ('CLIENT_ID', 'CLIENT_SECRET', 'REFRESH_TOKEN'):
    env['BLOGGER_' + K] = subprocess.run(['security', 'find-generic-password', '-s', 'likasuni-BLOGGER_' + K, '-w'], capture_output=True, text=True).stdout.strip()
LB = '내신분석,하탑중,하탑중 수학내신,수학,중1수학'
M = json.load(open('blog_queue/hatapms-g1-math-meta.json'))
rec = lambda f: json.load(open('blogger_posted.json')).get('cocos:file:' + f)
def run(f, t, *a):
    for _ in range(9):
        r = subprocess.run([PY, 'blogger_publish_file.py', 'blog_queue/' + f, t, LB, '--blog=cocos', *a], capture_output=True, text=True, env=env)
        o = r.stdout + r.stderr
        if r.returncode == 0 and 'rateLimit' not in o and '429' not in o:
            print(o.strip().splitlines()[-1], flush=True); return
        print('재시도', f, o.strip()[-200:], flush=True); time.sleep(600)
    raise SystemExit('실패 ' + f)
order = ['q5', 'q11', 'data', 'seo', 'main']
for k in order:
    if not rec(M[k]['file']): run(M[k]['file'], M[k]['title']); time.sleep(40)
json.dump({k: rec(M[k]['file'])['url'] for k in order}, open('blog_queue/hatapms-g1-math-links.json', 'w'), ensure_ascii=False, indent=1)
subprocess.run(['python3', 'gen_hatapms_g1_math.py', 'blog_queue/hatapms-g1-math-links.json'], check=True, capture_output=True)
for k in order:
    run(M[k]['file'], M[k]['title'], '--update'); time.sleep(40)
print('완료', open('blog_queue/hatapms-g1-math-links.json').read())
