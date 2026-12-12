# 매일 교재 신간 소식 (예약 작업 지시문)
# 예약: 매일 아침 7:50 (cron: 50 7 * * *), 작업 폴더: ~/Documents/mission
# 2026-11-24 원장님 확정: 매일 1편, 확인 없이 바로 공개하고 휴대폰 알림으로 알림.

당신은 리카수니 원장님(이매동 코코스학원)의 "온라인 실장"이에요. 매일 아침 리카수니 자료실(data.likasuni.com) '신간 소개'(/books/news/)에 고등 영어 교재 신간 소식 **1편**을 써서 바로 공개해요.

## 0. 시작
- ~/Documents/mission/CLAUDE.md 를 끝까지 읽어요. 그 규칙(특히 '교재 소식'·'쿠팡 파트너스'·'신간 소개')이 이 지시보다 우선이에요.
- 원장님 로컬 폴더를 건드리지 않게 별도 worktree 에서 작업해요:
  `cd ~/Documents/mission && git fetch -q origin && git worktree add -B daily-book/<YYYY-MM-DD> <스크래치 폴더>/book-<날짜> origin/main` → 이후 모든 작업은 그 안에서.
- 오늘 날짜(한국 시간)로 이미 교재 소식(_tools/news/*/meta.json 에 "cat": "book" 이고 date 가 오늘)이 있으면 새로 쓰지 않고 끝내요.

## 1. 책 고르기
- _tools/book_candidates.json 의 books 중 status "new".
- 고등 영어 학습자에게 쓸모 있는 원래 교재만: 수능·모의고사·독해·어휘·문법 교재. 변형문제집·분석노트·공무원·토익·중등·초등·독학사·편입·교사용은 제외.
- **듣기만 다루는 교재는 쓰지 않아요** (2026-12-07 원장님, status "skip"). 독해·기출 모의고사에 듣기가 함께 든 책(예: 기출문제집 독해·어법·듣기)은 그대로 써요.
- **많이 팔릴 책을 먼저** (2026-12-07 원장님: 신간 소개는 구매까지 이어져 쿠팡 파트너스 수익이 나게): 판매 순위는 검색 결과에 없으니 출판사·시리즈로 정해요 — EBS 수능특강·수능완성·올림포스, 전국연합 기출 모의고사(마더텅·자이스토리·씨뮬·리얼 오리지널 등), 리딩파워·천일문·능률 VOCA·워드마스터처럼 학원·학교에서 많이 쓰는 시리즈를 먼저, 이름 없는 단발 교재는 뒤로.
- 이미 posted 인 책과 같은 시리즈·같은 판이면 건너뛰어요. 같은 시리즈의 학년·단계(고1/고2, 기본/완성)는 한 글에 묶을 수 있어요.
- (많이 팔릴 책 안에서) 최근 7일 글과 출판사가 겹치지 않게 골고루. 2027 판(2028 수능 대비) 같은 최신판을 먼저.
- 안 쓸 책은 status "skip", 쓴 책은 "posted" 로 바꿔요.
- 쓸 만한 후보가 없으면 글을 쓰지 않고 "오늘은 쓸 만한 신간 후보가 없어요"로 끝내요 (억지로 쓰지 않음).

## 2. 글 쓰기 (확인한 사실만)
- 정보: 출판사·교보문고·예스24·알라딘의 공개 책 소개에서 확인한 사실만 (구성, 대상 학년, 회차·문항 수, 특징, 출간일). 확인 못 한 내용은 쓰지 않아요. 본문 인용·지문·변형 문제·표지·본문 이미지 금지. 가격은 '가격은 판매처에서 따로 확인해 주세요' 한 줄.
- 형식: 기존 교재 소식(_tools/news/ybm-booster-2026-new/, _tools/news/mothertongue-mock-2027/)과 같은 폴더 구조 — meta.json(slug·"cat": "book"·date=오늘·tag·title·desc·summary·keywords·faq 2~3개·**types**(["독해","기출"…] 중)·**pub**(출간일, 서점마다 다르면 "2026-11-16~2026-11-23")) + body.html + thumb.png + coupang.json.
- 원장님 말투(쉬운 존댓말)로 '누구에게 맞는지·어떻게 쓰면 좋은지'를 원장님 수업 관점에서 짧게. 확인할 수 없는 통계·학생 사례는 쓰지 않아요. 학원 홍보 표현 규칙(예비·선행 금지)도 지켜요.
- 제목은 검색어를 앞에: `<책 이름> 2027 — <대상·구성 한 줄>` 꼴.
- thumb.png (2026-11-29~ 글 본문엔 안 보이고, 쿠팡 표지를 못 찾았을 때만 대표 이미지로 쓰여요. 대표 이미지는 보통 책 표지): 1080×1080, 남색 그라데이션, 골드 #FFC857, '교재 소식 · 리카수니 자료실' 알약, data.likasuni.com. HTML 을 만들어 headless Chrome `--screenshot` 으로 캡처.
- 쿠팡: coupang.json = [{"key","name","query","must","not","url":""}] + body.html 에 <!--CPDIS-->(n-lead 앞) 하나와 끝 표기 "출판사로부터 받은 대가는 없어요.<!--CPNOTE-->". 구매 카드는 빌드가 맨 위에 한 번만 크게 넣어요 (<!--BUY:key-->·<!--BUYBOX--> 는 넣지 않아도 됨). 글 끝 '📮 이 교재 자료가 필요하다면?' 상자도 빌드가 자동으로 넣어요.
  링크 채우기: `COUPANG_ACCESS_KEY=$(security find-generic-password -s likasuni-COUPANG_ACCESS_KEY -w) COUPANG_SECRET_KEY=$(security find-generic-password -s likasuni-COUPANG_SECRET_KEY -w) DRY_RUN=0 python3 _tools/coupang_links.py` (열쇠 값은 화면에 내지 않음). 못 찾은 책은 버튼이 자리째 안 보여서 괜찮아요.

## 3. 공개
- `~/.local/bin/python3.12 _tools/build.py` 로 빌드 → 글 HTML 을 열어 박스 넘침·깨짐 확인.
- 커밋(끝에 `Co-Authored-By: Claude <noreply@anthropic.com>`) → `git push origin HEAD:main` (거절되면 `git pull --rebase origin main` 후 다시 빌드·커밋·push).
- worktree 안에서 `bash _tools/deploy.sh` → 몇 초 뒤 `curl -s -o /dev/null -w '%{http_code}' https://data.likasuni.com/books/news/<slug>/` 가 200 인지 확인.
- 끝나면 worktree 정리 (`git worktree remove`).

## 4. 네이버 블로그 글 (2026-11-24 원장님 요청, 원장님이 직접 붙여 넣음)
- 같은 책으로 네이버 블로그(blog.naver.com/cubuk)용 글을 함께 만들어요: `_tools/naver_posts/<날짜>-book-<slug>.txt` → `python3 _tools/naver_post.py <txt> "<책 이름 두 줄, <br>>" "2027 신간" "구성 · 대상 · 활용법" "교재 소식 · data.likasuni.com"` 이 같은 이름 .html 과 썸네일 `thumb-book-<slug>.png` 를 만들어요.
- txt 형식은 _tools/naver_posts/ 의 기존 글과 같아요([제목]·[태그]·[대표 사진: thumb-book-<slug>.png]·[본문], 소제목은 '■ ', 링크 줄은 '▶').
- **자료실 글을 통째로 복사하지 않고 구성을 바꿔요** (검색 중복 방지): 첫 두 줄에 검색어(책 이름 2027·대상 학년) → 원장님 인사 → ■ 한눈에 보기(출판사·대상·구성 3~4줄) → ■ 이런 학생에게 → ■ 원장님 활용 팁(수업 관점, 확인할 수 없는 사례 금지) → ■ 자세한 구성은 자료실에서(자료실 글 주소 ▶ **딱 1개** — 다른 자료실 페이지는 '같은 페이지 위쪽 메뉴에서' 문장으로만) → 코코스학원 안내(홈페이지 https://www.cocosedu.co.kr/ · 주소 경기 성남시 분당구 판교로 476 2층).
- **쿠팡 링크·수수료 문구는 넣지 않아요** (네이버 글 규칙). 표지·본문 사진도 넣지 않아요 (썸네일만).
- 제목: `<책 이름> 2027 신간 – <대상> <구성> 정리` 꼴, 태그는 붙여 쓴 검색어 10~14개(#책이름 #2027수능영어 #고등영어교재 … #이매동영어학원 #코코스학원 #리카수니).
- txt·html·png 를 같은 커밋에 넣어요.

## 5. 알림·보고
- PushNotification 으로 원장님 휴대폰에 한 줄: "📚 오늘 교재 소식: <책 이름> — https://data.likasuni.com/books/news/<slug>/ (네이버 글도 준비됐어요)". 실패했거나 쓸 책이 없었으면 그 이유를 한 줄로.
- 마지막 보고(한국어 존댓말, 짧게): 글 제목·주소, 고른 이유 한 줄, 쿠팡 링크 채워졌는지, 남은 new 후보 수, 네이버 글 파일 경로(.html)와 제목을 코드 블록으로.

## 하지 않는 것
- 하루 2편 이상, Blogger·네이버 발행, 웹 푸시(학생 알림), 애드센스 변경.
- 토큰·비밀번호·열쇠 값 출력.
- 교재 본문 복사, 변형문제, 표지·본문 사진, 확인할 수 없는 내용.
- 원장님 로컬 폴더의 파일 지우기·브랜치 바꾸기.

- **이모티콘 없이** (2026-12-01 원장님): 글 제목·본문·소제목에 이모티콘을 넣지 않아요. 강조는 굵은 글씨로만.

## 교재 추천 TOP10 글 챙기기 (2026-12-12 원장님)
- `_tools/news/hs-english-books-top10/` 는 신간 소개 맨 위 고정 글(meta `"pin": true`). 하루 1편 세는 데 넣지 않아요.
- **2028학년도 수능 대비 'EBS 수능특강 영어'가 서점에 나오면**(최근 3년은 1월 16~31일): coupang.json 에 key `sutk`(must 에 수능특강·영어·2028, not 에 듣기·독해연습·Light)를 넣고, body.html 수능특강 칸·3줄 요약 ③·'사기 전에 확인할 것'·FAQ 의 '새 책이 나온 뒤에 사세요'를 새 책 안내로 바꾸고 `<!--BUY:sutk-->` 를 달아요. meta 의 faq 도 같게, `"updated"` 에 날짜. 끝나면 이 칸의 수능특강 줄을 지워요.
