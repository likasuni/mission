/* 리카수니 블로그(www.likasuni.com) 첫 화면 위젯 — 블로그 가젯은 이 파일을 불러오기만 해요 (_tools/blogger_widgets/home-hub.html 두 줄).
   이 파일은 build.py 가 _tools/blog/home.tpl.js 로 만들어요 (직접 고치지 말고 틀을 고쳐요). 자료실 첫 화면과 같은 순서:
   큰 제목·세 사이트 입구 → 최근 영어 모의고사 → 워크북 PDF 받기 (자료 요청 버튼은 아래 게시판 board.js 안). 2026-11-30 */
(function () {
  var D = {"moe": [["/moe/go1/2026-10/eng/", "2026년 10월 고1 모의고사"], ["/moe/go2/2026-10/eng/", "2026년 10월 고2 모의고사"], ["/moe/go3/2026-10/eng/", "2026년 10월 고3 모의고사"], ["/moe/go1/2026-09/eng/", "2026년 9월 고1 모의고사"], ["/moe/go2/2026-09/eng/", "2026년 9월 고2 모의고사"], ["/moe/go3/2027-09/eng/", "2026년 9월 고3 모의고사"]], "g": [["/workbook/passive-prepositions-other-than-by/", "수동태 by 이외의 전치사"], ["/workbook/dummy-it-subject-vs-object/", "가주어 it vs 가목적어 it"], ["/workbook/it-that-emphasis-vs-dummy-subject/", "It ~ that 강조구문 vs 가주어 진주어"]], "v": [["/workbook/confusing-words-10/", "헷갈리는 어휘 ⑩ moderate·modest 등 8쌍"], ["/workbook/confusing-words-9/", "헷갈리는 어휘 ⑨ interpret·interrupt 등 8쌍"], ["/workbook/confusing-words-8/", "헷갈리는 어휘 ⑧ numerous·numerical 등 8쌍"]], "a": [["/academy/#irregular-verbs-96", "중등 영어 불규칙동사 테스트"]], "sale": [{"id": "2026-10-go2", "kind": "note", "title": "2026 고2 10모 영어 분석노트 (2026년 10월 고2 모의고사 PDF)", "tag": "고2 · 2026년 10월 · 전국연합학력평가", "spec": "18~45번 전 문항 · PDF 53쪽", "price": 3900, "price_label": "특가", "thumb": "/sale/img/2026-10-go2.jpg", "buy": "https://contents.premium.naver.com/likasuni/cocos/contents/261202211922362zu", "points": ["혼자서도 지문을 처음부터 끝까지 막힘없이 읽어 낼 수 있게 정리했어요", "문장마다 정확한 해석과 꼭 알아야 할 구문 설명", "정답이 왜 정답인지, 지문 속 근거로 짚어 주는 풀이", "어휘·숙어 정리와 서술형 대비까지 한 권에", "리카수니 원장이 실제 수업에서 쓰는 분석 자료 그대로"]}, {"id": "2026-10-go1", "kind": "note", "title": "2026 고1 10모 영어 분석노트 (2026년 10월 고1 모의고사 PDF)", "tag": "고1 · 2026년 10월 · 전국연합학력평가", "spec": "18~45번 전 문항 · PDF 52쪽", "price": 3900, "price_label": "특가", "thumb": "/sale/img/2026-10-go1.jpg", "buy": "https://contents.premium.naver.com/likasuni/cocos/contents/261202112808864yf", "points": ["혼자서도 지문을 처음부터 끝까지 막힘없이 읽어 낼 수 있게 정리했어요", "문장마다 정확한 해석과 꼭 알아야 할 구문 설명", "정답이 왜 정답인지, 지문 속 근거로 짚어 주는 풀이", "어휘·숙어 정리와 서술형 대비까지 한 권에", "리카수니 원장이 실제 수업에서 쓰는 분석 자료 그대로"]}, {"id": "grammar-g1", "kind": "grammar", "title": "수능문법 실전문제 고1 · 챕터별", "tag": "고1 · 문법교재 · 학생용 / 교사용", "spec": "고1 모의고사 기출 어법 170제 · 11개 챕터 · PDF 228쪽", "price": 9900, "price_label": "판매가", "thumb": "/sale/img/grammar-g1-s.jpg", "buy": "https://contents.premium.naver.com/likasuni/cocos/contents/261202215615406it", "buys": [{"label": "학생용", "url": "https://contents.premium.naver.com/likasuni/cocos/contents/261202215615406it"}, {"label": "교사용", "url": "https://contents.premium.naver.com/likasuni/cocos/contents/261202221345527fl"}], "points": ["고1 모의고사 기출 어법 170제를 출제 문법별 11개 챕터로 묶었어요", "챕터마다 핵심 문법 규칙과 ○/× 기출 예문, 문항마다 문법 정리 노트", "책 뒤에 전 문항 정답 및 해설(해설·해석·어휘)", "교사용: 문항마다 정답 표시와 선택지별 모범 답안(구문 분석·해석), 지문 단어 뜻", "학생용은 개인 학습용, 교사용은 구매한 선생님 본인 수업용(담당 학생용 인쇄 가능)"]}], "saleKinds": [["note", "모의고사 분석노트", "무료 분석노트는 카톡으로 하루 1개씩, 판매교재는 한 회차 전 문항을 한 번에"], ["grammar", "수능문법 교재", "모의고사 기출 어법을 문법별로 — 학년별 한 권 (학생용 · 교사용)"]]};
  var S = 'https://data.likasuni.com';
  var CSS = "#lk{box-sizing:border-box;width:100%;max-width:100%;overflow:hidden;margin:0 0 24px;font-family:\"Pretendard Variable\",Pretendard,-apple-system,BlinkMacSystemFont,\"Apple SD Gothic Neo\",\"Malgun Gothic\",sans-serif;color:#272733;line-height:1.55;letter-spacing:-.01em}\n#lk *{box-sizing:border-box;min-width:0}\n#lk a{text-decoration:none!important}\n/* 첫 줄: 코코스학원 홈페이지처럼 흰 바탕 · 큰 제목 · 버튼 두 개 · 세 칸 줄 */\n#lk .hero{width:100%;max-width:100%;overflow:hidden;padding:34px 28px 8px;background:#ffffff;border-radius:14px}\n#lk .eyebrow{margin:0 0 14px!important;padding:0!important;font-size:14px;font-weight:700;color:#536471}\n#lk .hero h2{margin:0!important;padding:0!important;border:0!important;background:none!important;font-family:inherit!important;font-size:40px!important;font-weight:800!important;line-height:1.28!important;letter-spacing:-.035em!important;color:#182c44!important}\n#lk .hero h2 em{font-style:normal;color:#2456c7}\n#lk .hero h2::before,#lk .hero h2::after{content:none!important;display:none!important}\n#lk .hero p.lead{margin:18px 0 26px!important;padding:0!important;font-size:16.5px;line-height:1.75;color:#536471}\n#lk .cta{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;max-width:640px}\n#lk .cta a{display:flex;align-items:center;justify-content:center;min-height:54px;padding:0 14px;border-radius:5px;font-size:16px;font-weight:700}\n#lk .cta .p{background:#2456c7;color:#fff!important}\n#lk .cta .p:hover{background:#1b45a6}\n#lk .cta .o{background:#fff;color:#182c44!important;border:1px solid #c9d2e3}\n#lk .cta .o:hover{border-color:#2456c7}\n#lk .sites{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));margin:30px 0 0;border-top:1px solid #e1e6ef}\n#lk .st{display:flex;flex-direction:column;align-items:center;text-align:center;gap:4px;padding:24px 10px 26px;color:#182c44!important}\n#lk .st+.st{border-left:1px solid #e1e6ef}\n#lk .st b{font-size:26px;font-weight:800;line-height:1.25;letter-spacing:-.03em;word-break:keep-all}\n#lk .st strong{font-size:15px;font-weight:700;color:#182c44}\n#lk .st span{font-size:13.5px;line-height:1.5;color:#536471;word-break:keep-all}\n#lk .st em{margin-top:6px;font-style:normal;font-size:13.5px;font-weight:700;color:#2456c7}\n#lk .st:hover b{color:#2456c7}\n/* 게시글 화면 버튼 */\n#lk .post{display:flex;flex-wrap:wrap;gap:8px}\n#lk .post a{display:inline-flex;align-items:center;min-height:44px;padding:0 18px;border-radius:5px;font-weight:700;font-size:15px}\n#lk .post .b1{background:#fff;color:#182c44!important;border:1px solid #c9d2e3}\n#lk .post .b2{background:#2456c7;color:#fff!important}\n@media(max-width:760px){\n #lk .hero{padding:24px 16px 4px}\n #lk .hero h2{font-size:30px!important}\n #lk .hero p.lead{font-size:15px;margin:14px 0 20px!important}\n #lk .hero p.lead br{display:none}\n #lk .cta{gap:8px}\n #lk .cta a{min-height:50px;padding:0 8px;font-size:14.5px;white-space:nowrap}\n #lk .sites{margin-top:22px}\n #lk .st{padding:18px 4px 20px}\n #lk .st b{font-size:20px}\n #lk .st strong{font-size:13.5px}\n #lk .st span{font-size:12px}\n}\n/* 최근 영어 모의고사 · 워크북 (자료실 첫 화면과 같은 순서, 2026-11-30) */\n#lk .sec{width:100%;max-width:100%;overflow:hidden;margin-top:14px;padding:20px;border-radius:14px;background:#fff;border:1px solid #e1e6ef}\n#lk .sec-hd{display:flex;flex-wrap:wrap;align-items:baseline;gap:4px 10px;margin:0 0 12px}\n#lk .sec-hd b{font-size:19px;font-weight:800;color:#182c44}\n#lk .sec-hd span{font-size:14px;color:#536471}\n#lk .sec-hd a{margin-left:auto;font-size:14px;font-weight:700;color:#2456c7!important;white-space:nowrap}\n#lk .moe{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px}\n#lk .moe a{display:flex;align-items:center;justify-content:center;text-align:center;min-height:52px;padding:8px 6px;border-radius:8px;border:1px solid #d6def0;background:#f7f9fd;color:#182c44!important;font-size:15px;font-weight:700;word-break:keep-all}\n#lk .moe a:hover{border-color:#2456c7;color:#2456c7!important}\n#lk .wb{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:6px 28px}\n#lk .wb h3{margin:0 0 4px!important;padding:0!important;border:0!important;background:none!important;font-family:inherit!important;font-size:16px!important;font-weight:800!important;color:#182c44!important}\n#lk .wb h3::before,#lk .wb h3::after{content:none!important;display:none!important}\n#lk .wb ul{list-style:none!important;margin:0!important;padding:0!important}\n#lk .wb li{list-style:none!important;margin:0!important;padding:0!important;border-top:1px dashed #e1e6ef}\n#lk .wb li::before{content:none!important;display:none!important}\n#lk .wb li:first-child{border-top:0}\n#lk .wb li a{display:block;padding:8px 0;color:#182c44!important;font-size:15px;font-weight:700;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}\n#lk .wb li a:hover{color:#2456c7!important}\n#lk .wb .all{display:inline-block;margin-top:4px;font-size:14px;font-weight:700;color:#2456c7!important}\n#lk .sec-ft{margin:12px 0 0!important;padding:0!important;font-size:13.5px;color:#536471}\n#lk .sec-ft a{color:#2456c7!important;font-weight:700}\n@media(max-width:760px){\n #lk .sec{padding:16px 14px}\n #lk .moe{grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}\n #lk .moe a{font-size:13.5px;min-height:48px}\n #lk .wb{grid-template-columns:minmax(0,1fr)}\n #lk .wb>div+div{margin-top:12px;padding-top:12px;border-top:1px dashed #e1e6ef}\n}\n/* 휴대폰: 큰 제목 칸을 줄여 최근 모의고사가 첫 화면에 걸쳐 보이게 (2026-11-30 원장님) */\n@media(max-width:760px){\n #lk .hero{padding:18px 16px 0}\n #lk .eyebrow{margin:0 0 8px!important;font-size:13px}\n #lk .hero h2{font-size:24px!important;line-height:1.3!important}\n #lk .hero p.lead{display:none}\n #lk .cta{margin-top:14px}\n #lk .cta a{min-height:46px}\n #lk .sites{margin-top:14px}\n #lk .st{padding:12px 4px 14px;gap:2px}\n #lk .st b{font-size:18px}\n #lk .st span{display:none}\n #lk .st em{margin-top:2px;font-size:12.5px}\n #lk .sec{margin-top:10px}\n}\n/* 코코스 로고 색 큰 띠(하늘색 #01A0E9 · 노랑 #FFE103) + 큰 흰 제목 (2026-12-01 원장님: 성남학원찾기 첫 화면 모양, 색은 코코스 로고). 흰 글씨가 읽히게 글 쪽(왼쪽)은 조금 짙은 파랑 */\n#lk .hero{padding:0;border:1px solid #e1e6ef}\n#lk .band{padding:52px 44px 48px;background:linear-gradient(105deg,#0074b5 0%,#0086cb 48%,#01a0e9 100%)}\n#lk .chips{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 18px!important;padding:0!important}\n#lk .chips span{padding:7px 14px;border-radius:999px;background:#ffe103;font-size:14px;font-weight:800;color:#10243f}\n#lk .chips span+span{background:rgba(255,255,255,.18);font-weight:700;color:#fff}\n#lk .hero h2{font-size:46px!important;line-height:1.25!important;color:#fff!important}\n#lk .hero h2 em{color:#fff}\n#lk .hero h2 em:last-of-type{color:#ffe103}\n#lk .hero p.lead{margin:16px 0 28px!important;font-size:17px;color:#fff}\n#lk .cta .p{background:#ffe103;color:#10243f!important}\n#lk .cta .p:hover{background:#fff06a}\n#lk .cta .o{background:rgba(255,255,255,.14);color:#fff!important;border:1px solid rgba(255,255,255,.7)}\n#lk .cta .o:hover{border-color:#fff;background:rgba(255,255,255,.24)}\n#lk .cta a{border-radius:10px}\n#lk .sites{margin:0;border-top:0;padding:0 20px}\n@media(max-width:760px){\n #lk .band{padding:26px 18px 24px}\n #lk .chips{margin:0 0 12px!important}\n #lk .chips span{padding:5px 11px;font-size:12.5px}\n #lk .hero h2{font-size:27px!important;line-height:1.3!important}\n #lk .sites{padding:0 6px;margin-top:0}\n}\n/* 큰 띠를 화면 양 끝까지 + 낮게, 버튼 두 개는 오른쪽에 한 줄씩 (2026-12-01 원장님). 양 끝 맞춤은 아래 스크립트 fit() 이 함 */\n#lk{overflow:visible}\n#lk .hero.band{display:grid;grid-template-columns:minmax(0,1fr) 300px;gap:32px;align-items:center;border:0;border-radius:14px;overflow:visible;padding-top:34px;padding-bottom:34px;padding-left:44px;padding-right:44px}\n#lk .band .cta{display:flex;flex-direction:column;gap:10px;max-width:none;margin:0}\n#lk .band .cta a{min-height:52px}\n#lk .hero h2{font-size:38px!important;word-break:keep-all}\n#lk .hero p.lead{margin:12px 0 0!important}\n#lk .sitebox{margin-top:14px;background:#fff;border:1px solid #e1e6ef;border-radius:14px;overflow:hidden}\n@media(max-width:760px){\n #lk .hero.band{grid-template-columns:minmax(0,1fr);gap:16px;padding-top:22px;padding-bottom:22px}\n #lk .band .cta{flex-direction:row}\n #lk .band .cta a{flex:1 1 0;min-height:46px}\n #lk .hero h2{font-size:26px!important}\n #lk .sitebox{margin-top:10px}\n}\n/* 글자 크기·굵기 단계 (2026-12-01 원장님이 참고 사이트에서 확인: 프리텐다드, 큰 제목 700 · 묶음 제목 700 · 소개 문구 600 · 본문 500 · 버튼 500). 크기는 낮은 띠·본문 폭에 맞게 줄여 적용 */\n#lk .hero h2{font-size:46px!important;font-weight:700!important;line-height:1.26!important;letter-spacing:-.03em!important}\n#lk .hero p.lead{font-size:20px;font-weight:500;line-height:1.6}\n#lk .chips span{font-weight:600}\n#lk .band .cta a{font-size:16px;font-weight:600}\n#lk .sec-hd b{font-size:28px;font-weight:700;letter-spacing:-.03em}\n#lk .sec-hd span{font-size:16px;font-weight:500}\n#lk .st b{font-weight:700}\n#lk .st strong{font-weight:600}\n#lk .moe a{font-weight:600;font-size:16px}\n#lk .wb h3{font-weight:700!important;font-size:18px!important}\n#lk .wb li a{font-weight:500;font-size:16px}\n@media(max-width:760px){\n #lk .hero h2{font-size:27px!important}\n #lk .sec-hd b{font-size:21px}\n #lk .sec-hd span{font-size:14px}\n #lk .moe a{font-size:14px}\n #lk .wb li a{font-size:15px}\n}\n/* 최근 영어 모의고사 칸: '10월 고1' 크게, 연도는 작게 (2026-12-01) */\n#lk .moe a{flex-direction:column;gap:1px;line-height:1.3}\n#lk .moe a b{font-size:18px;font-weight:700;color:#10243f}\n#lk .moe a small{font-size:13px;font-weight:500;color:#6b7686}\n#lk .moe a:hover b{color:#0074b5}\n@media(max-width:760px){#lk .moe a b{font-size:16.5px}#lk .moe a small{font-size:12.5px}}";
  var HERO = "<div class=\"hero band\"><div class=\"bt\"><p class=\"chips\"><span>리카수니 영어</span><span>분당 이매동 · 코코스학원 원장</span></p><h2>영어 공부 자료부터<br><em>우리 동네 학원 찾기까지</em> <em>한곳에서</em></h2><p class=\"lead\">학생은 모의고사 해설과 분석노트를 자료실에서 무료로, <br>학부모님은 코코스학원 수업 안내와 성남 학원 찾기를 이용해 보세요.</p></div><div class=\"cta\"><a class=\"p\" href=\"https://data.likasuni.com/\">자료실 바로 가기 →</a><a class=\"o\" href=\"https://www.cocosedu.co.kr/\">무료 레벨테스트 안내</a></div></div><div class=\"sitebox\"><div class=\"sites\"><a class=\"st\" href=\"https://data.likasuni.com/\"><b>자료실</b><strong>학생용 영어 자료</strong><span>해설·분석노트·변형문제</span><em>바로 가기 ›</em></a><a class=\"st\" href=\"https://www.cocosedu.co.kr/\"><b>코코스학원</b><strong>이매동 초·중·고</strong><span>국영수과 · 학년별 수업</span><em>바로 가기 ›</em></a><a class=\"st\" href=\"https://snhw.co.kr/\"><b>학원 찾기</b><strong>성남학원찾기</strong><span>분당·수정·중원 동네·과목별</span><em>바로 가기 ›</em></a></div></div>";
  var root = document.getElementById('lk'); if (!root || root.getAttribute('data-on')) return;
  root.setAttribute('data-on', '1');
  if (!document.querySelector('link[href*="pretendard"]')) { var l = document.createElement('link'); l.rel = 'stylesheet'; l.href = 'https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css'; document.head.appendChild(l); }
  var st = document.createElement('style'); st.textContent = CSS; document.head.appendChild(st);
  // 블로그 전체 글꼴을 프리텐다드로 (2026-12-01 원장님: 메뉴·본문 글꼴을 깔끔한 고딕으로 통일). 이 스크립트는 모든 화면에서 불리므로 여기서 한 번에 입혀요.
  // 아이콘 글꼴(i·svg·icon 클래스)은 건드리지 않아요. 메뉴는 굵기를 가볍게(500), 간격을 넓게.
  var PF = '"Pretendard Variable",Pretendard,-apple-system,BlinkMacSystemFont,"Apple SD Gothic Neo","Malgun Gothic",sans-serif';
  var gf = document.createElement('style');
  gf.textContent = 'html body,body h1,body h2,body h3,body h4,body h5,body p,body li,body a,body button,body input,body textarea,body select,body label,body td,body th,body blockquote,body div:not([class*="icon"]),body span:not([class*="icon"]){font-family:' + PF + '!important}'
    + 'body{letter-spacing:-.01em}'
    // '신간 소개'(최근 글) 가젯 색도 하늘색 계열로 (2026-12-01) — Blogger 에 붙어 있는 옛 코드(남색 #1a2a6c)를 여기서 덮어써요. 원본 recent-posts.html 도 같은 색으로 고쳐 둠
    + '#lkh .hd b,#lkh .more,#lkh .pr-t,#lkh .pr-b b,#lkh .srch .x:hover{color:#0074b5!important}'
    + '#lkh .hd a,#lkh .pr-sample,#lkh .ttl a:hover,#lkh .go,#lkh .pt{color:#0074b5!important}'
    + '#lkh .pr-btn.s,#lkh .tg.g,#lkh .c.own .av,#lkh .srch button{background:#0074b5!important}'
    + '#lkh .pr-btn.s:hover,#lkh .srch button:hover{background:#0086cb!important}'
    + '#lkh .go:hover{background:#0074b5!important;border-color:#0074b5!important;color:#fff!important}'
    + '#lkh .srch input:focus,#lkh .srch .x:hover{border-color:#0074b5!important}'
    // 바닥글 띠(Blogger 에 붙은 footer.html, 옛 남색)도 같은 하늘색·노랑으로 덮어써요 (2026-12-01). 원본 footer.html 도 같은 색
    + '#lkf .band{background:linear-gradient(105deg,#0074b5 0%,#0086cb 48%,#01a0e9 100%)!important}#lkf .band small{color:#fff!important}'
    + '#lkf .b1{background:#ffe103!important;color:#10243f!important}#lkf .b2{background:rgba(255,255,255,.14)!important;border-color:rgba(255,255,255,.7)!important}'
    + '.cgm-item .cgm-direct{font-weight:500!important;font-size:17px!important;padding-left:20px!important;padding-right:20px!important;letter-spacing:-.01em!important}';
  document.head.appendChild(gf);
  var p = location.pathname;
  // 게시글·페이지 화면에서는 버튼 두 개만
  if (/^\/\d{4}\/\d{1,2}\/[^\/]+\.html$/.test(p) || /^\/p\/[^\/]+\.html$/.test(p)) {
    root.innerHTML = '<div class="post"><a class="b1" href="https://www.likasuni.com/">\u2190 블로그 홈</a><a class="b2" href="' + S + '/">리카수니 자료실</a></div>';
    return;
  }
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function li(a) { return a.map(function (x) { return '<li><a href="' + S + esc(x[0]) + '">' + esc(x[1]) + '</a></li>'; }).join(''); }
  var h = HERO;
  // 직접 광고: 세 사이트 입구 아래 · 최근 영어 모의고사 위 (2026-12-03 원장님). 블로그(likasuni.com)에서만, 슬롯은 요청 게시판과 같은 8157681795
  var ON_BLOG = /(^|\.)likasuni\.com$/.test(location.hostname) && location.hostname !== 'data.likasuni.com';
  if (ON_BLOG) h += '<div class="lk-ad" style="box-sizing:border-box;width:100%;max-width:100%;overflow:hidden;margin-top:14px;text-align:center"><ins class="adsbygoogle" style="display:block" data-ad-client="ca-pub-3951386769813957" data-ad-slot="8157681795" data-ad-format="auto" data-full-width-responsive="true"></ins></div>';
  if (D.moe.length) h += '<div class="sec"><div class="sec-hd"><b>최근 영어 모의고사</b><span>해설 · 분석노트 · 변형문제 · 단어</span><a href="' + S + '/english/">전체 회차 \u203a</a></div><div class="moe">'
    + D.moe.map(function (x) {
      var m = /^(\d{4})(?:년|학년도)\s*(\d+월|수능)?\s*(고\d)?/.exec(x[1]) || [];
      var big = m[2] ? m[2] + (m[3] ? ' ' + m[3] : '') : x[1], sub = m[1] ? m[1] + (m[2] === '수능' ? '학년도' : '년') + ' · 영어' : '';
      return '<a href="' + S + esc(x[0]) + '"><b>' + esc(big) + '</b>' + (sub ? '<small>' + esc(sub) + '</small>' : '') + '</a>';
    }).join('') + '</div><p style="margin:12px 0 0;font-size:15px"><a href="' + S + '/exams/" style="color:#0074b5;font-weight:600;text-decoration:none">전과목 기출문제 찾기 (국어·수학·영어·탐구) \u203a</a></p></div>';  // 기출 고르기 화면 입구 (2026-12-01)
  // 워크북 칸: 자료실 첫 화면처럼 [문법 워크북][어휘 워크북][학원문법자료] 버튼 3개, 누른 칸만 보임 (2026-12-01 원장님)
  var WT = [['g', '문법 워크북', '/workbook/'], ['v', '어휘 워크북', '/vocab/'], ['a', '학원문법자료', '/academy/']].filter(function (t) { return (D[t[0]] || []).length; });
  if (WT.length) h += '<div class="sec"><div class="sec-hd"><b>워크북 PDF 받기</b><span>하루 문법 1개 · 어휘 1개 · 학원문법자료 1개, 카톡으로 받기</span></div>'
    + '<style>#lk .wb{display:block!important}#lk .wbt{display:flex;gap:6px;margin:0 0 10px;flex-wrap:wrap}'
    + '#lk .wbt button{font-family:inherit!important;padding:8px 14px;border-radius:6px;background:#fff;border:1px solid #dfe5ee;font-size:15px;font-weight:700;color:#182c44;cursor:pointer;line-height:1.3}'
    + '#lk .wbt button.on{background:#182c44;border-color:#182c44;color:#fff}#lk .wb>div{display:none}#lk .wb>div.on{display:block}'
    + '#lk .wb>div+div{margin-top:0!important;padding-top:0!important;border-top:0!important}#lk .wb h3{display:none!important}'
    + '@media(max-width:480px){#lk .wbt{gap:4px}#lk .wbt button{flex:1;padding:8px 4px;font-size:13.5px}}</style>'
    + '<div class="wbt">' + WT.map(function (t, i) { return '<button type="button" data-t="' + t[0] + '"' + (i ? '' : ' class="on"') + '>' + t[1] + '</button>'; }).join('') + '</div><div class="wb">'
    + WT.map(function (t, i) { return '<div data-t="' + t[0] + '"' + (i ? '' : ' class="on"') + '><h3>' + t[1] + '</h3><ul>' + li(D[t[0]]) + '</ul><a class="all" href="' + S + t[2] + '">' + t[1] + ' 전체 보기 →</a></div>'; }).join('')
    + '</div><p class="sec-ft">원하는 주제가 없으면 <a href="' + S + '/workbook/#wb-ask">워크북 요청하기</a> — 만들어서 카톡으로 보내 드려요.</p></div>';
  root.innerHTML = h;
  if (root.querySelector('.lk-ad ins')) {
    if (!document.querySelector('script[src*="adsbygoogle.js"]')) { var ld = document.createElement('script'); ld.async = true; ld.crossOrigin = 'anonymous'; ld.src = 'https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-3951386769813957'; document.head.appendChild(ld); }
    try { (window.adsbygoogle = window.adsbygoogle || []).push({}); } catch (e) {}
  }
  [].forEach.call(root.querySelectorAll('.wbt button'), function (b) { b.onclick = function () { var t = b.getAttribute('data-t');
    [].forEach.call(root.querySelectorAll('.wbt button, .wb>div'), function (x) { x.classList.toggle('on', x.getAttribute('data-t') === t); }); }; });
  // 큰 띠를 화면 양 끝까지: 블로그 본문 폭 밖으로 띠만 넓히고, 안쪽 글은 본문 폭에 맞춰요
  function fit() {
    var b = root.querySelector('.band'); if (!b) return;
    var r = root.getBoundingClientRect(), W = document.documentElement.clientWidth;
    if (!(r.width > 0) || r.left < 0 || r.right > W + 1) return;
    b.style.maxWidth = 'none'; b.style.marginLeft = (-r.left) + 'px'; b.style.width = W + 'px';
    b.style.paddingLeft = Math.max(r.left, 16) + 'px'; b.style.paddingRight = Math.max(W - r.right, 16) + 'px'; b.style.borderRadius = '0';
  }
  // 첫 화면 '신간 소개'(Blogger 가젯 #lkh, 옛 최근 글) 자리를 판매교재 홍보 칸으로 바꿔요 (2026-12-02 원장님). 라벨 화면의 #lkh 는 글 목록이라 그대로 둬요.
  // 신간 소개는 자료실 /books/news/ 에 그대로 있어요. 상품은 _tools/sale.json (자료실 /sale/ 와 같은 데이터)
  if ((p === '/' || p === '') && (D.sale || []).length) {
    var sst = document.createElement('style');
    sst.textContent = '#lkh{display:none!important}'
      + '#lks{box-sizing:border-box;width:100%;max-width:100%;overflow:hidden;margin:14px 0 24px;background:#fff;border:1px solid #dce5ed;border-radius:14px;color:#1b2237;line-height:1.55;text-align:left}'
      + '#lks *{box-sizing:border-box;min-width:0}#lks a{text-decoration:none!important}'
      + '#lks .hd{display:flex;align-items:center;flex-wrap:wrap;gap:6px 10px;padding:14px 18px;border-bottom:1px solid #e8ecf3}'
      + '#lks .hd b{font-size:17px;font-weight:800;color:#0074b5}#lks .hd span{font-size:13.5px;color:#66748a}#lks .hd a{margin-left:auto;font-size:14px;font-weight:700;color:#0074b5!important}'
      + '#lks .fs{margin:0!important;padding:10px 18px!important;background:#f5fafd;border-bottom:1px solid #e8ecf3;font-size:14px;color:#475569;line-height:1.6}#lks .fs b{color:#0074b5;margin-right:8px}'
      + '#lks .it{display:grid;grid-template-columns:170px minmax(0,1fr) auto;gap:16px 22px;align-items:center;padding:18px}'
      + '#lks .it+.it{border-top:1px solid #eef1f6}'
      + '#lks .th img{display:block;width:100%;height:auto;border-radius:10px;border:1px solid #e5e7eb;margin:0!important;padding:0!important;box-shadow:none!important}'
      + '#lks .tg{display:inline-block;padding:3px 10px;border-radius:999px;background:#e9f5fc;color:#0074b5;font-size:13px;font-weight:700}'
      + '#lks h3{margin:8px 0 4px!important;padding:0!important;border:0!important;background:none!important;font-size:21px!important;font-weight:800!important;line-height:1.4!important;color:#182c44!important}'
      + '#lks .sp{margin:0 0 6px!important;font-size:15px;font-weight:700;color:#334155}'
      + '#lks ul{margin:0!important;padding:0 0 0 18px!important;font-size:14.5px;color:#475569;line-height:1.7}#lks li{margin:0!important;padding:0!important;list-style:disc!important}'
      + '#lks .bx{display:flex;flex-direction:column;align-items:stretch;gap:8px;min-width:190px}'
      + '#lks .pr{display:flex;align-items:center;justify-content:center;gap:8px;padding:10px;border:2px solid #d92d20;border-radius:12px;background:#fff6f5}'
      + '#lks .pr span{padding:2px 9px;border-radius:999px;background:#d92d20;color:#fff;font-size:13px;font-weight:800}#lks .pr b{font-size:25px;font-weight:900;color:#b42318;letter-spacing:-.02em}'
      + '#lks .bx a{display:flex;align-items:center;justify-content:center;min-height:44px;padding:8px 14px;border-radius:10px;font-size:15px;font-weight:800}'
      + '#lks .bx a.b1{background:#03c75a;color:#fff!important}#lks .bx a.b2{background:#fff;color:#0074b5!important;border:1px solid #0074b5}'
      + '#lks .nt{margin:0!important;padding:11px 18px!important;background:#fff6f5;border-top:1px solid #f6d5d1;font-size:13.5px;color:#7a271a;line-height:1.6}'
      + '#lks .tb{display:flex;gap:6px;padding:10px 12px 0;border-bottom:1px solid #d6e6f2}'
      + '#lks .tb button{flex:1 1 0;min-height:46px;padding:8px 10px;border:1px solid #cfdbe8;border-bottom:0;border-radius:10px 10px 0 0;background:#f3f7fb;color:#475569;font:inherit;font-weight:800;font-size:15px;cursor:pointer;margin-bottom:-1px}'
      + '#lks .tb button[aria-selected=true]{background:#fff;color:#0074b5;border-color:#0074b5;box-shadow:inset 0 3px 0 #0074b5}'
      + '#lks .tb button i{font-style:normal;margin-left:6px;padding:0 7px;border-radius:999px;background:#e2e8f0;color:#475569;font-size:12px}#lks .tb button[aria-selected=true] i{background:#0074b5;color:#fff}#lks [data-sp][hidden]{display:none!important}'
      + '@media(max-width:760px){#lks .it{grid-template-columns:110px minmax(0,1fr);padding:14px}#lks .bx{grid-column:1/-1;min-width:0}#lks h3{font-size:18px!important}#lks ul{display:none}}';
    document.head.appendChild(sst);
    var won = function (n) { return String(n).replace(/\B(?=(\d{3})+(?!\d))/g, ','); };
    var K = D.saleKinds || [['note', '모의고사 분석노트', '']];
    var row = function (x) {
      var bs = (x.buys && x.buys.length) ? x.buys.map(function (b) { return [b.label ? b.label + ' 구매' : '구매하기', b.url]; }) : [['구매하기', x.buy]];
      return '<div class="it"><a class="th" href="' + S + '/sale/#' + esc(x.id) + '"><img src="' + S + esc(x.thumb) + '" alt="' + esc(x.title) + ' PDF" loading="lazy" width="720" height="720"></a>'
        + '<div><span class="tg">' + esc(x.tag) + '</span><h3>' + esc(x.title) + '</h3><p class="sp">' + esc(x.spec) + '</p>'
        + '<ul>' + (x.points || []).slice(0, 3).map(function (t) { return '<li>' + esc(t) + '</li>'; }).join('') + '</ul></div>'
        + '<div class="bx">' + (x.price ? '<p class="pr"><span>' + esc(x.price_label || '판매가') + '</span><b>' + won(x.price) + '원</b></p>' : '')
        + bs.map(function (b) { return '<a class="b1" href="' + esc(b[1]) + '" target="_blank" rel="noopener">' + esc(b[0]) + '</a>'; }).join('')
        + '<a class="b2" href="' + S + '/sale/#' + esc(x.id) + '">미리보기 · 자세히</a></div></div>';
    };
    // 탭: [모의고사 분석노트] [수능문법 교재] (2026-12-02 원장님) — 처음엔 분석노트
    var sh = '<div class="hd"><b>판매교재</b><span>기다리지 않고 바로 받는 리카수니 PDF</span><a href="' + S + '/sale/">모두 보기 →</a></div>'
      + '<div class="tb" role="tablist">' + K.map(function (k, i) {
        var n = D.sale.filter(function (x) { return (x.kind || 'note') === k[0]; }).length;
        return '<button type="button" role="tab" data-st="' + k[0] + '" aria-selected="' + (i === 0) + '">' + esc(k[1]) + '<i>' + n + '</i></button>';
      }).join('') + '</div>'
      + K.map(function (k, i) {
        var xs = D.sale.filter(function (x) { return (x.kind || 'note') === k[0]; });
        return '<div data-sp="' + k[0] + '"' + (i ? ' hidden' : '') + '><p class="fs"><b>' + esc(k[1]) + '</b>' + esc(k[2] || '') + '</p>'
          + (xs.map(row).join('') || '<p class="fs">곧 올라와요.</p>') + '</div>';
      }).join('')
      + '<p class="nt"><b>구매 전 확인</b> · PDF 파일(디지털 콘텐츠)이라 결제 후 환불이 불가해요. 미리보기를 확인하고 신중하게 구매해 주세요. 결제는 네이버 프리미엄콘텐츠에서 진행돼요.</p>';
    var put = function () {
      if (document.getElementById('lks')) return true;
      var k = document.getElementById('lkh'); if (!k) return false;
      var box = document.createElement('section'); box.id = 'lks'; box.setAttribute('aria-label', '판매교재'); box.innerHTML = sh;
      k.parentNode.insertBefore(box, k);
      var wt = k.closest ? k.closest('.widget') : null; wt = wt && wt.querySelector('.widget-title'); if (wt && !wt.contains(k)) wt.style.display = 'none';  // 가젯 제목 '신간 소개' 숨김
      box.querySelectorAll('.tb button').forEach(function (b) { b.addEventListener('click', function () {
        box.querySelectorAll('.tb button').forEach(function (c) { c.setAttribute('aria-selected', c === b); });
        box.querySelectorAll('[data-sp]').forEach(function (p) { p.hidden = p.getAttribute('data-sp') !== b.getAttribute('data-st'); });
        if (window.gtag) try { gtag('event', 'blog_sale_tab', { tab: b.getAttribute('data-st') }); } catch (x) {}
      }); });
      box.addEventListener('click', function (e) { var a = e.target.closest ? e.target.closest('a') : null; if (a && window.gtag) try { gtag('event', 'blog_sale', { to: a.getAttribute('href') }); } catch (x) {} });
      return true;
    };
    if (!put()) document.addEventListener('DOMContentLoaded', put);
  }
  fit(); window.addEventListener('resize', fit); window.addEventListener('load', fit);
  root.addEventListener('click', function (e) { var a = e.target.closest ? e.target.closest('a') : null; if (a && window.gtag) try { gtag('event', 'blog_home', { to: a.getAttribute('href') }); } catch (x) {} });
})();
