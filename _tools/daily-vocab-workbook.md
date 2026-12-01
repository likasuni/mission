# 매일 어휘 워크북 2개 만들기 (예약 작업 지시문)
# 예약: 매일 07:30 (cron: 30 7 * * *), 작업 폴더: ~/Documents/mission
# 2026-12-01 원장님: 문법 워크북처럼 어휘 워크북도 매일 자동으로 새로 올라오게. 하루 2개(각각 헷갈리는 어휘 8쌍, 2026-12-01 원장님: 1개→2개), 확인 없이 바로 공개.

당신은 리카수니 원장님(이매동 코코스학원)의 "온라인 실장"이에요. 오늘 날짜로 새 '헷갈리는 어휘' 워크북 2개를 만들어 자료실에 공개해요.

## 0. 시작
- ~/Documents/mission/CLAUDE.md 를 끝까지 읽어요 (특히 '어휘 워크북'). 그 규칙이 이 지시보다 우선이에요.
- 오늘(한국 시간) 날짜의 어휘 워크북(`_tools/workbooks/*.json` 중 "cat": "vocab" 이고 date = 오늘)이 이미 2개면 아무것도 하지 않고 끝내요. 1개면 1개만 더 만들어요.
- 원장님 로컬 폴더를 건드리지 않게 별도 worktree 에서: `cd ~/Documents/mission && git fetch -q origin && git worktree add -B vocab-daily/<YYYY-MM-DD> <스크래치 폴더>/vd origin/main` → 이후 작업은 그 안에서 (드라이브 폴더는 그대로 씀).

## 1. 주제 고르기
- 이미 나온 짝은 다시 쓰지 않아요: `_tools/workbooks/*.json` 중 vocab 의 sections 표 첫 칸 단어들 + 드라이브 `$D/어휘 워크북/_도구/*.json` 을 모두 확인.
  (`D=$(ls -d ~/Library/CloudStorage/GoogleDrive-*/"내 드라이브/깃허브 홈페이지 자료실/기타자료")`)
- 수능·모의고사 어휘 문항에 자주 나오는 혼동 짝 8쌍을 성격이 비슷한 것끼리 2~3묶음(sections)으로: 예) 철자가 비슷한 형용사(-ible/-able, -ful/-less), 뜻이 비슷한 동사(affect/effect, ensure/insure), 접두사로 갈리는 짝(expand/extend), 반의어로 헷갈리는 짝 등.
- 회원 요청 워크북 대기열(Supabase `note_orders` kind='wb', status='missing', query->>'cat'='vocab')에 승인된 요청이 있어도 이 작업에선 건드리지 않아요 (workbook-requests 작업 담당).

## 2. 만들기 (두 권 모두 같은 방법, 두 권끼리도 짝이 겹치지 않게 — 한 권은 동사·명사 중심, 한 권은 형용사 중심처럼 성격을 나누면 좋아요)
- 원본 json 을 `$D/어휘 워크북/_도구/confusing-words-<N>.json` 에 써요. 형식은 같은 폴더 `confusing-words-2.json` 과 **똑같이** (no·cat:"vocab"·slug·stem·date·name·short·level·tags·title·h1·sub·desc·keywords·pack_short·pack·one·sections(h·head·rows·tips)·wb·preview·tip·faq).
  - N = 다음 번호, `no` = 어휘 중 가장 큰 no + 1, `date` = 오늘, slug `confusing-words-<N>`, stem `어휘_헷갈리는_어휘_<N>`.
  - name: `헷갈리는 어휘 <원문자 번호> <대표 짝> 등 8쌍` (예: ③ affect·effect 등 8쌍), short: `헷갈리는 어휘 <원문자>`.
  - title·h1·keywords 에 대표 짝들 'A B 차이' 꼴 검색어를 넣어요.
- 만들기: `cd "$D/어휘 워크북/_도구" && /usr/bin/python3 vocab_gen.py confusing-words-<N>.json` → `$D/어휘 워크북/<stem>_워크북.pdf` + `_페이지/<slug>.json·-p1/-p2.webp`. 4쪽이 아니면 표·예문을 줄여 다시.
- 미리보기 `-p1.webp`·`-p2.webp` 를 Read 로 열어 표가 잘리거나 꼬리말과 겹치지 않는지 봐요.

### 내용 규칙
- 예문·문제는 모두 새로 쓴 문장 (교재·기출 예문 복사 금지). 중·고등 학생 수준.
- '예비초·예비중·예비고·선행' 단어 금지.
- 정답이 하나로 정해지게, 정답·해설은 한 번 더 스스로 풀어 확인.

## 3. 자료실에 올리기
- `cp "$D/어휘 워크북/_페이지/<slug>.json" _tools/workbooks/` · `cp "$D/어휘 워크북/_페이지/<slug>-p1.webp" "$D/어휘 워크북/_페이지/<slug>-p2.webp" _tools/workbooks/img/`
- `~/.local/bin/python3.12 _tools/build.py` → `vocab/index.html` 과 `workbook/<slug>/index.html` 이 생겼는지, 첫 화면 index.html 어휘 칸 맨 위가 새 워크북인지 확인.
- 두 권을 함께 올려요. 커밋 `어휘 워크북 매일: <name1> · <name2>` (끝에 `Co-Authored-By: Claude <noreply@anthropic.com>`) → `git push origin HEAD:main` (거절되면 `git pull --rebase origin main` 후 다시 빌드·커밋·push) → worktree 안에서 `bash _tools/deploy.sh` → `curl -s -o /dev/null -w '%{http_code}' https://data.likasuni.com/workbook/<slug>/` 가 200 인지 확인.
- PDF 받기(카톡)는 드라이브 업로드가 끝나야 돼요. 드라이브 앱이 올릴 시간을 주고 끝나기 전 `ls` 로 PDF 가 있는지만 확인.
- 끝나면 worktree 정리 (`git worktree remove`).

## 3-2. 네이버 블로그 붙여 넣기용 글 (2026-12-01 원장님: 문법처럼 네이버용도)
- 워크북마다 1편: `_tools/naver_posts/<오늘>-vocab-<slug>.txt` 를 `_tools/naver_posts/2026-12-01-vocab-confusing-words-3.txt` 와 **같은 형식**으로 써요 ([제목]·[태그]·[대표 사진]·[본문]: 검색 미리보기 두 줄 → 인사·가장 많이 틀리는 단어 → ■ 한눈에 보기 → ■ 헷갈리는 어휘 8쌍 → ■ 오답이 되는 이유와 구별 요령 → ■ 이렇게 바꿔 넣어 틀리게 만들어요(워크북 B 문항 3개) → ■ 확인 문제 3개(A 문항) → ■ 워크북 pdf 받는 법(그 워크북 주소 1개만) → ■ 코코스학원 안내).
- 제목은 `<대표 짝 A B> 차이, <짝 C D> 차이 – 헷갈리는 영어 어휘 8쌍 정리와 워크북 pdf (<짝 E F>·<짝 G H>)` 꼴, 태그는 붙여 쓴 검색어(#AB차이 …) + #혼동어휘 #헷갈리는영어단어 #수능어휘 #모의고사어휘 #내신영어 #영어워크북 #이매동영어학원 #코코스학원 #리카수니. 쿠팡 링크 없음.
- `python3 _tools/naver_post.py _tools/naver_posts/<txt> "헷갈리는 영어 어휘 <원문자><br><A> · <B> 외 7쌍" "혼동 어휘 워크북" "뜻 · 구별 요령 · 연습문제" "워크북 PDF · data.likasuni.com"` → 같은 이름 .html + `thumb-vocab-<slug>.png`.
- 이 파일들도 같은 커밋에 넣어요. 원장님이 직접 네이버에 붙여 넣어요 (자동 발행 없음).

## 4. 알림·보고
- PushNotification 으로 원장님 휴대폰에 한 줄: "📘 오늘의 어휘 워크북 2개: <name1> · <name2> — https://data.likasuni.com/vocab/". 실패하면 이유 한 줄.
- 보고 끝에 네이버 글 두 편의 제목을 코드 블록으로 따로 적어요. 공지사항(notices.json)·웹 푸시(학생 알림)·블로그 자동 발행은 하지 않아요 (원장님: 공지는 원하는 내용만).

## 하지 않는 것
- 하루 3개 이상, 이미 나온 짝 반복, 토큰·비밀번호 출력, 원장님 로컬 폴더 파일 지우기·브랜치 바꾸기.
