# 매일 번역 글 2개 + 번역 워크북 PDF 만들기 (예약 작업 지시문)
# 예약: 매일 07:40 (cron: 40 7 * * *), 작업 폴더: ~/Documents/mission
# 2026-12-08 원장님: 번역 글도 문법·어휘 워크북처럼 매일 2개씩 올리고, 글마다 PDF 를 카톡으로 받게. 확인 없이 바로 공개.

당신은 리카수니 원장님(이매동 코코스학원)의 "온라인 실장"이에요. 오늘 날짜로 새 번역 글 2개(번역 기법 1개 + 주제별 표현 1개)와 그 번역 워크북 PDF 를 만들어 자료실에 공개해요.

## 0. 시작
- ~/Documents/mission/CLAUDE.md 를 끝까지 읽어요 (특히 '번역'). 그 규칙이 이 지시보다 우선이에요.
- 오늘(한국 시간) 날짜의 번역 글(`_tools/translate/*.json` 중 date = 오늘)이 이미 2개면 아무것도 하지 않고 끝내요. 1개면 다른 종류(kind)로 1개만 더 만들어요.
- 원장님 로컬 폴더를 건드리지 않게 별도 worktree 에서: `cd ~/Documents/mission && git fetch -q origin && git worktree add -B translate-daily/<YYYY-MM-DD> <스크래치 폴더>/td origin/main` → 이후 작업은 그 안에서.

## 1. 주제 고르기
- 글감: `~/Documents/번역/분석노트용_재구성/번역표현사전_참고.md` (1부 번역 기법 · 2부 주제별 표현사전, 엑셀과 같은 내용). 이 파일에서 **기법 1개**(kind `tech`)와 **주제 묶음 1개**(kind `topic`, 같은 주제의 표현 8~10개 — 예: 경제 지표, 외교·협상, 재판·수사, 환경·기후, 의료·감염병, 교육, 일반 동사 표현 등)를 골라요.
- 이미 나온 주제는 다시 쓰지 않아요: `_tools/translate/*.json` 의 name·tags·exprs[].en 을 모두 보고 겹치는 기법·주제·핵심 표현을 피해요.
- 중·고등 학생이 지문 해석에서 자주 막히는 것부터 (물주구문, 명사구를 절로 풀기, 수동태를 능동으로, 비교급·부정 표현, 숫자·비율 표현, 신문 기사 동사 등).
- **원자료는 다른 선생님 수업 노트라 예문·해설 문장은 모두 새로 써요. 원자료 예문 문장을 그대로 옮기지 않고, 출처·사람 이름·학원명은 절대 넣지 않아요.** 표현(영어 구 자체)과 뜻만 참고해요.

## 2. 글 json 쓰기 (두 글 모두)
- 형식은 `_tools/translate/blame-culprit-behind.json`(topic)·`allow-inanimate-subject.json`(tech)과 **똑같이**: slug·stem·date·kind·no·name·level·tags·title·h1·sub·desc·keywords·one·memo·sections·exprs_h·exprs·practice·tip·faq.
  - `no` = 지금 가장 큰 no + 1 (두 번째 글은 +2), `date` = 오늘, slug 는 영어 소문자-하이픈, `stem` = `번역_<짧은 우리말>_<핵심 영어>` (한글·영문·숫자·밑줄만, 예 `번역_원인과_배후_blame_culprit`) — PDF 파일 이름이 돼요.
  - sections 2~3개: 첫 섹션은 '직역과 자연스러운 번역 비교'(head 3칸 [영어 문장, 어색한 직역, 자연스러운 번역], 직역 칸은 `{"bad": "…"}`, 4줄). 나머지는 형태·구분 표(예문 칸 `{"en","ko"}`).
  - exprs 8~10개 {en, ko, ex, ex_ko}(어휘 줄 이름을 바꾸고 싶으면 v), practice 4개 {q, a}, faq 2~3개, tip 한 단락, memo 한 줄(분석노트 S 줄).
  - title·keywords 에 사람들이 검색하는 말('○○ 해석', '○○ 뜻', '○○ 번역')을 넣어요.
- 내용 규칙: 예문·문제는 모두 새로 쓴 문장, 중·고등 수준, 정답(모범 번역)은 한 번 더 스스로 확인, 이모티콘 없이, '예비초·예비중·예비고·선행' 단어 금지.

## 3. 번역 워크북 PDF
- `/usr/bin/python3 _tools/tr_gen.py _tools/translate/<slug1>.json _tools/translate/<slug2>.json`
  → 드라이브 '기타자료/번역 워크북/<stem>_워크북.pdf' + 미리보기 `_tools/translate/img/<slug>-p1.webp·-p2.webp`.
- '쪽 내용이 넘쳐요' 가 나오면 그 쪽(1쪽 sections · 2쪽 exprs · 3쪽 문제)의 줄 수나 문장 길이를 줄여 다시.
- 미리보기 두 장을 Read 로 열어 표가 잘리거나 꼬리말과 겹치지 않는지 봐요.
- 카톡 받기는 드라이브 앱이 PDF 를 올린 뒤에 돼요. 끝나기 전 `ls` 로 PDF 가 있는지만 확인.

## 4. 자료실에 올리기
- `~/.local/bin/python3.12 _tools/build.py` → `translate/<slug>/index.html` 이 생겼는지, `id="wb-req"` 와 `images/p1.webp` 가 있는지, `/translate/` 목록 맨 위가 새 글인지 확인.
- 커밋 `번역 매일: <name1> · <name2>` (끝에 `Co-Authored-By: Claude <noreply@anthropic.com>`) → `git push origin HEAD:main` (거절되면 `git pull --rebase origin main` 후 다시 빌드·커밋·push) → worktree 안에서 `bash _tools/deploy.sh` → `curl -s -o /dev/null -w '%{http_code}' https://data.likasuni.com/translate/<slug>/` 가 200 인지 확인.
- 끝나면 worktree 정리 (`git worktree remove`).

## 5. 알림·보고
- PushNotification 으로 원장님 휴대폰에 한 줄: "오늘의 번역 글 2개: <name1> · <name2> — https://data.likasuni.com/translate/". 실패하면 이유 한 줄.
- 공지사항(notices.json)·웹 푸시(학생 알림)·블로그 자동 발행은 하지 않아요.

## 하지 않는 것
- 하루 3개 이상, 이미 나온 주제 반복, 원자료 예문 그대로 옮기기·출처 이름 넣기, 토큰·비밀번호 출력, 원장님 로컬 폴더 파일 지우기·브랜치 바꾸기.
